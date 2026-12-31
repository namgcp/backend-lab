package vn.backendlab.kafka;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.IntPredicate;
import java.util.regex.Pattern;

/**
 * Sợi dây giữa ứng dụng và Kafka: một proxy TCP. Nó đọc từng gói của giao thức Kafka (4 byte độ dài rồi tới thân),
 * đủ để biết gói nào là lời gửi đơn (Produce, mã 0) và lời đáp nào là của gói đó. Nó không sửa gói nào, chỉ cho qua hoặc chặn.
 *
 * THONG: cho qua. DUT: cắt mọi kết nối, gọi lại thì bị từ chối. IM: kết nối còn đó nhưng gói nào vào cũng biến mất;
 * lúc nối lại thì các kết nối cũ bị cắt (gói đã mất không quay lại).
 */
final class Wire implements AutoCloseable {
    private static final int PRODUCE = 0;
    private static final Pattern CODE = Pattern.compile("\"ma\":\"([^\"]+)\"");
    private final EventLog log;
    private final String round;
    private final int port;
    private final InetSocketAddress broker;
    private final Set<Line> lines = ConcurrentHashMap.newKeySet();
    /** Lời gửi đơn đã qua tới Kafka, và lời đáp Kafka đã trả. */
    final AtomicInteger requests = new AtomicInteger(), replies = new AtomicInteger();
    /** Lời đáp thứ mấy thì bị chặn: nhận số thứ tự của lời đáp Produce, đếm từ 1. */
    private volatile IntPredicate cutReply = n -> false;
    private volatile boolean silent;
    private volatile ServerSocket door;

    Wire(EventLog log, String round, int port, InetSocketAddress broker) throws IOException {
        this.log = log;
        this.round = round;
        this.port = port;
        this.broker = broker;
        open();
    }

    int port() { return door.getLocalPort(); }

    private void open() throws IOException {
        var socket = new ServerSocket();
        socket.setReuseAddress(true);
        socket.bind(new InetSocketAddress("127.0.0.1", port));
        door = socket;
        Thread.ofVirtual().start(() -> {
            while (true) {
                Socket client;
                try { client = socket.accept(); } catch (IOException closed) { return; }
                try { admit(socket, new Line(client)); } catch (IOException failure) { quiet(client); }
            }
        });
    }

    /** Cuộc gọi đang nối dở đúng lúc dây đứt thì cũng đứt, đừng để lọt qua. */
    private synchronized void admit(ServerSocket through, Line line) {
        if (through.isClosed()) {
            line.close();
            return;
        }
        lines.add(line);
        line.start();
    }

    synchronized void cut() {
        quiet(door);
        lines.forEach(Line::close);
        log.add(round, "day", "NET", "state", "dut");
    }

    synchronized void silence() {
        silent = true;
        log.add(round, "day", "NET", "state", "im");
    }

    synchronized void restore() throws IOException {
        if (silent) {
            lines.forEach(Line::close);
            silent = false;
        }
        if (door.isClosed()) open();
        log.add(round, "day", "NET", "state", "thong");
    }

    void cutReplies(IntPredicate which) {
        cutReply = which;
        log.add(round, "day", "NET", "state", "chan-loi-dap");
    }

    void letRepliesThrough() {
        cutReply = n -> false;
        log.add(round, "day", "NET", "state", "thong");
    }

    @Override
    public void close() {
        quiet(door);
        lines.forEach(Line::close);
    }

    private static void quiet(AutoCloseable thing) { try { thing.close(); } catch (Exception ignored) { } }

    private final class Line {
        private final Socket client, kafka;
        private final Map<Integer, List<String>> waiting = new ConcurrentHashMap<>();

        Line(Socket client) throws IOException {
            this.client = client;
            kafka = new Socket();
            kafka.connect(broker, 5000);
            client.setTcpNoDelay(true);
            kafka.setTcpNoDelay(true);
        }

        void start() {
            Thread.ofVirtual().start(() -> pump(client, kafka, this::request));
            Thread.ofVirtual().start(() -> pump(kafka, client, this::reply));
        }

        void close() {
            lines.remove(this);
            quiet(client);
            quiet(kafka);
        }

        interface Gate { boolean pass(ByteBuffer frame) throws IOException; }

        private void pump(Socket from, Socket to, Gate gate) {
            try (var in = new DataInputStream(new BufferedInputStream(from.getInputStream()))) {
                var out = to.getOutputStream();
                while (true) {
                    int size = in.readInt();
                    var frame = ByteBuffer.allocate(size + 4).putInt(size);
                    in.readFully(frame.array(), 4, size);
                    if (gate.pass(frame.position(4).slice())) out.write(frame.array());
                }
            } catch (IOException ended) {
                close();
            }
        }

        /** Đầu gói đi: mã loại (2 byte), phiên bản (2), số hiệu (4). */
        private boolean request(ByteBuffer frame) {
            boolean produce = frame.getShort(0) == PRODUCE;
            var codes = produce ? codes(frame) : List.<String>of();
            if (silent) {
                if (produce) log.add(round, "day", "REQUEST_LOST", "codes", codes);
                return false;
            }
            if (produce) {
                waiting.put(frame.getInt(4), codes);
                log.add(round, "day", "REQUEST_PASSED", "n", requests.incrementAndGet(), "codes", codes, "bytes", frame.capacity());
            }
            return true;
        }

        /** Đầu gói về: số hiệu của gói đi. */
        private boolean reply(ByteBuffer frame) throws IOException {
            if (silent) return false;
            var codes = waiting.remove(frame.getInt(0));
            if (codes == null) return true;
            int n = replies.incrementAndGet();
            if (cutReply.test(n)) {
                log.add(round, "day", "REPLY_CUT", "n", n, "codes", codes);
                throw new IOException("chặn lời đáp");
            }
            log.add(round, "day", "REPLY_PASSED", "n", n, "codes", codes);
            return true;
        }

        private static List<String> codes(ByteBuffer frame) {
            var bytes = new byte[Math.min(frame.capacity(), 300_000)];
            frame.duplicate().position(0).get(bytes);
            return CODE.matcher(new String(bytes, StandardCharsets.ISO_8859_1)).results().map(m -> m.group(1)).toList();
        }
    }
}
