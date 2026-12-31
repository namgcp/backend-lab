package vn.backendlab.kafka;

import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.concurrent.TimeUnit;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

/** Buổi trưa đông: 240 đơn, 25 ms một đơn. Key là mã đơn. Ở topic ba partition, đơn đặt qua app còn sinh thêm một dòng thanh toán. */
@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "party")
public class Party implements LabApplication.Job {
    static final int ORDERS = 240;
    static final long GAP_MS = 25;
    private static final List<String> MENU = List.of("Phở bò", "Bún chả", "Phở bò", "Cơm tấm", "Bún chả",
        "Phở bò", "Bánh mì", "Phở bò", "Bún chả", "Cơm tấm");

    private final KafkaTemplate<String, String> kafka;
    private final String topic;

    public Party(KafkaTemplate<String, String> kafka, @Value("${lab.topic}") String topic) {
        this.kafka = kafka;
        this.topic = topic;
    }

    static ProducerRecord<String, String> order(String topic, int n) {
        var record = new ProducerRecord<>(topic, id(n), "{\"mon\":\"" + MENU.get((n - 1) % MENU.size()) + "\",\"ban\":" + (n * 7 % 30 + 1) + "}");
        record.headers().add("nguon", (paid(n) ? "app" : "tai-quay").getBytes(StandardCharsets.UTF_8));
        return record;
    }

    static String id(int n) {
        return String.format("DT-%03d", n);
    }

    static boolean paid(int n) {
        return n % 3 != 0;
    }

    @Override
    public void run() throws Exception {
        boolean pay = topic.equals("ba-bep-ba-quyen");
        kafka.partitionsFor(topic);  // Kết nối trước, để đơn đầu không tính thời gian khởi động.
        if (pay) kafka.partitionsFor("thanh-toan");
        long start = System.nanoTime();
        for (int n = 1; n <= ORDERS; n++) {
            long wait = start + TimeUnit.MILLISECONDS.toNanos((n - 1) * GAP_MS) - System.nanoTime();
            if (wait > 0) TimeUnit.NANOSECONDS.sleep(wait);
            send("SENT", order(topic, n));
            if (pay && paid(n)) send("PAID", new ProducerRecord<>("thanh-toan", id(n), "{\"tien\":55000}"));
        }
    }

    private void send(String event, ProducerRecord<String, String> record) throws Exception {
        var meta = kafka.send(record).get(5, TimeUnit.SECONDS).getRecordMetadata();
        EventLog.emit(event, record.key(), "partition=" + meta.partition() + " offset=" + meta.offset());
    }
}
