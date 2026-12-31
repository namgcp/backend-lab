package vn.backendlab.kafka;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.ByteBuffer;
import java.util.List;
import java.util.Map;
import java.util.Queue;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.locks.LockSupport;
import org.apache.kafka.common.protocol.ByteBufferAccessor;
import org.apache.kafka.common.record.internal.MemoryRecords;
import org.apache.kafka.common.requests.ProduceRequest;
import org.apache.kafka.common.requests.RequestHeader;

/**
 * Con đường giữa ứng dụng và Kafka: một proxy TCP. Gói nào vào cũng được giữ thêm oneWayMs rồi mới đi tiếp, cả chiều đi lẫn chiều về,
 * đúng thứ tự, không giới hạn số byte mỗi giây. Nó không sửa gói. Gói nào là lời gửi đơn (Produce) thì nó mở ra đếm:
 * một gói Produce là một chuyến, trong chuyến có một hay nhiều túi (record batch, mỗi túi của một quyển), trong túi có nhiều đơn.
 */
final class Road implements AutoCloseable {
    /** Số đếm của một lượt đo. bytes: nguyên gói Produce trên đường, kể cả 4 byte độ dài, không kể đầu gói TCP/IP. */
    static final class Count {
        final String round;
        final int lap;
        /** Mỗi chuyến một dòng: giờ đi ngang proxy (nanoTime), số túi, số đơn, số byte. */
        private final Queue<long[]> trips = new ConcurrentLinkedQueue<>();

        Count(String round, int lap) {
            this.round = round;
            this.lap = lap;
        }

        int trips() { return trips.size(); }
        long sum(int column) { return trips.stream().mapToLong(t -> t[column]).sum(); }
        private List<Long> column(int column) { return trips.stream().map(t -> t[column]).toList(); }

        /** Cả lượt đo vào một sự kiện, để tệp bằng chứng đừng phình ra. at_ms tính từ đầu lượt đo. */
        void write(EventLog log, long start) {
            log.add(round, "duong", "TRIPS", "lap", lap, "at_ms", trips.stream().map(t -> Waits.round((t[0] - start) / 1e6)).toList(), "bags", column(1), "orders", column(2), "bytes", column(3));
        }
    }

    record Load(int bags, int orders) { }
    private record Parcel(long due, byte[] bytes) { }

    private final long delay;
    private final InetSocketAddress broker;
    private final ServerSocket door;
    /** Lượt đang đo của từng ứng dụng, tìm theo client.id ghi trong đầu gói. Không có lượt nào thì chuyến không được tính (khởi động). */
    private final Map<String, Count> counting = new ConcurrentHashMap<>();

    Road(int port, double oneWayMs, InetSocketAddress broker) throws IOException {
        this.delay = (long) (oneWayMs * 1_000_000);
        this.broker = broker;
        door = new ServerSocket();
        door.setReuseAddress(true);
        door.bind(new InetSocketAddress("127.0.0.1", port));
        daemon(() -> {
            while (true) {
                Socket client;
                try { client = door.accept(); } catch (IOException closed) { return; }
                try { join(client); } catch (IOException failure) { quiet(client); }
            }
        });
    }

    int port() { return door.getLocalPort(); }

    Count count(String round, int lap) {
        var fresh = new Count(round, lap);
        counting.put(round, fresh);
        return fresh;
    }

    void stop(String round) { counting.remove(round); }

    private void join(Socket client) throws IOException {
        var kafka = new Socket();
        kafka.connect(broker, 5000);
        client.setTcpNoDelay(true);
        kafka.setTcpNoDelay(true);
        lane(client, kafka, true);
        lane(kafka, client, false);
    }

    private void lane(Socket from, Socket to, boolean going) {
        var parcels = new LinkedBlockingQueue<Parcel>();
        daemon(() -> {
            try (var in = new DataInputStream(new BufferedInputStream(from.getInputStream(), 1 << 17))) {
                while (true) {
                    int size = in.readInt();
                    long now = System.nanoTime();
                    var frame = ByteBuffer.allocate(size + 4).putInt(size);
                    in.readFully(frame.array(), 4, size);
                    parcels.add(new Parcel(now + delay, frame.array()));
                    if (going) look(frame.array(), now);
                }
            } catch (IOException ended) {
                quiet(from);
                quiet(to);
                parcels.add(new Parcel(0, null));
            }
        });
        daemon(() -> {
            try {
                var out = to.getOutputStream();
                while (true) {
                    var parcel = parcels.take();
                    if (parcel.bytes == null) return;
                    long left;
                    while ((left = parcel.due - System.nanoTime()) > 0) LockSupport.parkNanos(left);
                    out.write(parcel.bytes);
                }
            } catch (IOException | InterruptedException ended) {
                quiet(from);
                quiet(to);
            }
        });
    }

    private void look(byte[] frame, long arrived) {
        var body = ByteBuffer.wrap(frame, 4, frame.length - 4).slice();
        if (body.getShort(0) != 0) return;
        var header = RequestHeader.parse(body);
        var count = counting.get(LogTap.round(header.clientId()));
        if (count == null) return;
        var load = load(ProduceRequest.parse(new ByteBufferAccessor(body), header.apiVersion()));
        count.trips.add(new long[] {arrived, load.bags, load.orders, frame.length});
    }

    static Load load(ProduceRequest request) {
        int bags = 0, orders = 0;
        for (var topic : request.data().topicData())
            for (var book : topic.partitionData())
                for (var bag : ((MemoryRecords) book.records()).batches()) {
                    bags++;
                    orders += bag.countOrNull();
                }
        return new Load(bags, orders);
    }

    @Override
    public void close() { quiet(door); }

    private static void daemon(Runnable work) { Thread.ofPlatform().daemon().start(work); }

    private static void quiet(AutoCloseable thing) { try { thing.close(); } catch (Exception ignored) { } }
}
