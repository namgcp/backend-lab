package vn.backendlab.kafka;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import org.junit.jupiter.api.Test;

class RoadTest {
    /** Kafka giả: nhận gói nào thì trả lại nguyên gói đó. */
    private static ServerSocket echo() throws IOException {
        var broker = new ServerSocket(0);
        Thread.ofPlatform().daemon().start(() -> {
            while (true) {
                Socket line;
                try { line = broker.accept(); } catch (IOException closed) { return; }
                Thread.ofPlatform().daemon().start(() -> {
                    try (line) {
                        var in = new DataInputStream(line.getInputStream());
                        var out = new DataOutputStream(line.getOutputStream());
                        while (true) {
                            var frame = in.readNBytes(in.readInt());
                            out.writeInt(frame.length);
                            out.write(frame);
                        }
                    } catch (IOException ended) { }
                });
            }
        });
        return broker;
    }

    /** Mỗi chiều giữ 30 ms. Năm gói đi nối đuôi thì cả năm cùng về sau chừng 60 ms, không phải 300: đường dài chứ không hẹp. */
    @Test
    void delaysEveryParcelButKeepsThemMoving() throws Exception {
        try (var broker = echo(); var road = new Road(0, 30, new InetSocketAddress("127.0.0.1", broker.getLocalPort())); var app = new Socket("127.0.0.1", road.port())) {
            var out = new DataOutputStream(app.getOutputStream());
            var in = new DataInputStream(app.getInputStream());
            long began = System.nanoTime();
            for (int i = 0; i < 5; i++) {
                out.writeInt(12);
                out.writeShort(18);
                out.writeShort(0);
                out.writeInt(i);
                out.writeInt(100 + i);
            }
            for (int i = 0; i < 5; i++) {
                assertThat(in.readInt()).isEqualTo(12);
                in.readInt();
                assertThat(in.readInt()).isEqualTo(i);
                assertThat(in.readInt()).isEqualTo(100 + i);
            }
            assertThat((System.nanoTime() - began) / 1_000_000).isBetween(59L, 250L);
        }
    }

    @Test
    void sameNumberSameOrder() throws Exception {
        assertThat(Orders.order(7)).isEqualTo(Orders.order(7)).isNotEqualTo(Orders.order(8));
        assertThat(new String(Orders.order(7), StandardCharsets.UTF_8)).startsWith("{\"ma\":\"D-000007\"");
        assertThat(Orders.photo(3)).isEqualTo(Orders.photo(3)).startsWith(0xFF, 0xD8);
    }

    @Test
    void averageHidesTheUnluckyOne() {
        var waits = new double[100];
        java.util.Arrays.fill(waits, 50);
        waits[99] = 1050;
        assertThat(Waits.mean(waits)).isEqualTo(60);
        assertThat(Waits.percentile(waits, 50)).isEqualTo(50);
        assertThat(Waits.percentile(waits, 99)).isEqualTo(50);
        assertThat(Waits.percentile(waits, 100)).isEqualTo(1050);
    }

    @Test
    void readsLog() {
        assertThat(LogTap.parse("ProducerConfig values: \n\tlinger.ms = 5\n\tclient.id = dong-5-1\n")).containsEntry("linger.ms", "5").hasSize(2);
        assertThat(LogTap.round("dong-5-1")).isEqualTo("dong-5");
        assertThat(LogTap.round("dong-khong-gom-1")).isEqualTo("dong-khong-gom");
    }
}
