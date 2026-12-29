package vn.backendlab.kafka;

import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.concurrent.TimeUnit;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnExpression;
import org.springframework.http.MediaType;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/** Giờ trưa: 60 đơn, mỗi 200 ms một đơn, không thử lại. Chỉ khác nhau ở chỗ giao đơn cho ai. */
@Component
@ConditionalOnExpression("'${lab.role}'.startsWith('rush-')")
public class LunchRush {
    static final int ORDERS = 60;
    static final long GAP_MS = 200;
    private static final List<String> MENU = List.of("Phở bò", "Bún chả", "Phở bò", "Cơm tấm", "Bún chả",
        "Phở bò", "Bánh mì", "Phở bò", "Bún chả", "Cơm tấm");

    private final KafkaTemplate<String, String> kafka;
    private final RestClient http;
    private final String role;
    private final String topic;

    public LunchRush(KafkaTemplate<String, String> kafka, @Value("${lab.role}") String role,
            @Value("${lab.lunch-topic}") String topic, @Value("${lab.kitchen-url}") String kitchenUrl) {
        this.kafka = kafka;
        this.role = role;
        this.topic = topic;
        this.http = RestClient.create(kitchenUrl);
    }

    static String dish(int n) {
        return MENU.get((n - 1) % MENU.size());
    }

    public int run() throws InterruptedException {
        if (role.equals("rush-kafka")) kafka.partitionsFor(topic);  // Kết nối trước, để đơn đầu không tính thời gian khởi động.
        long start = System.nanoTime();
        for (int n = 1; n <= ORDERS; n++) {
            long due = start + TimeUnit.MILLISECONDS.toNanos((n - 1) * GAP_MS);
            long wait = due - System.nanoTime();
            if (wait > 0) TimeUnit.NANOSECONDS.sleep(wait);
            String id = String.format("DT-%03d", n);
            try {
                String where = role.equals("rush-kafka") ? viaKafka(id, dish(n)) : direct(id, dish(n));
                EventLog.emit("ORDER_OK", id, where);
            } catch (Exception error) {
                Throwable cause = error;
                while (cause.getCause() != null) cause = cause.getCause();
                EventLog.emit("ORDER_FAILED", id, cause.getClass().getSimpleName());
            }
        }
        return 0;
    }

    private String direct(String id, String dish) {
        http.post().uri("/orders/{id}", id).contentType(new MediaType("text", "plain", StandardCharsets.UTF_8)).body(dish).retrieve().toBodilessEntity();
        return "bếp trả lời";
    }

    private String viaKafka(String id, String dish) throws Exception {
        var meta = kafka.send(topic, id, dish).get(5, TimeUnit.SECONDS).getRecordMetadata();
        return "partition=" + meta.partition() + " offset=" + meta.offset();
    }
}
