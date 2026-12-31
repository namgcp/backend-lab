package vn.backendlab.kafka;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class WireTest {
    private final EventLog log = new EventLog();
    /** Kafka giả: nhận gói nào cũng đếm, rồi đáp lại đúng số hiệu. */
    private final AtomicInteger received = new AtomicInteger();
    private ServerSocket broker;
    private Wire wire;

    @BeforeEach
    void open() throws Exception {
        broker = new ServerSocket(0);
        Thread.ofVirtual().start(() -> {
            while (true) {
                Socket line;
                try { line = broker.accept(); } catch (IOException closed) { return; }
                Thread.ofVirtual().start(() -> {
                    try (line) {
                        var in = new DataInputStream(line.getInputStream());
                        var out = new DataOutputStream(line.getOutputStream());
                        while (true) {
                            var frame = in.readNBytes(in.readInt());
                            if (frame.length < 8) return;
                            received.incrementAndGet();
                            out.writeInt(4);
                            out.write(frame, 4, 4);
                        }
                    } catch (IOException ended) { }
                });
            }
        });
        wire = new Wire(log, "thu", 0, new InetSocketAddress("127.0.0.1", broker.getLocalPort()));
    }

    @AfterEach
    void close() throws Exception {
        wire.close();
        broker.close();
    }

    private Socket call() throws IOException {
        var socket = new Socket("127.0.0.1", wire.port());
        socket.setSoTimeout(500);
        return socket;
    }

    private static void ask(Socket socket, int api, int id) throws IOException {
        var body = "{\"ma\":\"T-1\",\"khach\":\"x\"}".getBytes(StandardCharsets.UTF_8);
        var out = new DataOutputStream(socket.getOutputStream());
        out.writeInt(8 + body.length);
        out.writeShort(api);
        out.writeShort(12);
        out.writeInt(id);
        out.write(body);
    }

    private static int answer(Socket socket) throws IOException {
        var in = new DataInputStream(socket.getInputStream());
        in.readInt();
        return in.readInt();
    }

    /** Lời gửi đơn vẫn tới Kafka, chỉ lời đáp của nó bị mất. Lời đáp của loại gói khác không bị đụng. */
    @Test
    void cutsOnlyTheReplyToAnOrder() throws Exception {
        wire.cutReplies(n -> n == 2);
        try (var app = call()) {
            ask(app, 18, 1);
            assertThat(answer(app)).isEqualTo(1);
            ask(app, 0, 2);
            assertThat(answer(app)).isEqualTo(2);
            ask(app, 0, 3);
            assertThatThrownBy(() -> answer(app)).isInstanceOf(IOException.class);
        }
        assertThat(received).hasValue(3);
        assertThat(log.of("thu", "REQUEST_PASSED")).hasSize(2).allMatch(e -> e.get("codes").toString().equals("[T-1]"));
        assertThat(log.of("thu", "REPLY_CUT")).hasSize(1);
    }

    @Test
    void refusesWhileCutAndServesAgainAfter() throws Exception {
        try (var app = call()) {
            wire.cut();
            assertThatThrownBy(() -> answer(app)).isInstanceOf(IOException.class);
            assertThatThrownBy(this::call).isInstanceOf(IOException.class);
        }
        wire.restore();
        try (var app = call()) {
            ask(app, 0, 9);
            assertThat(answer(app)).isEqualTo(9);
        }
    }

    @Test
    void swallowsWhileSilent() throws Exception {
        try (var app = call()) {
            wire.silence();
            ask(app, 0, 7);
            assertThatThrownBy(() -> answer(app)).isInstanceOf(java.net.SocketTimeoutException.class);
            assertThat(received).hasValue(0);
            assertThat(log.of("thu", "REQUEST_LOST")).hasSize(1);
        }
    }

    @Test
    void readsLogAndOrders() {
        assertThat(LogTap.parse("ProducerConfig values: \n\tacks = -1\n\tclient.id = chua-toi-1\n")).containsEntry("acks", "-1").hasSize(2);
        assertThat(LogTap.round("[Producer clientId=mot-lan-acks-1-1] Got error")).isEqualTo("mot-lan-acks-1");
        assertThat(Book.field("{\"ma\":\"T-1\",\"khach\":\"chu-thinh\",\"lan\":2,\"ghichu\":\"\"}", "lan")).isEqualTo("2");
        assertThat(Book.field("{\"ma\":\"T-1\",\"khach\":\"chu-thinh\",\"lan\":2,\"ghichu\":\"\"}", "ma")).isEqualTo("T-1");
    }
}
