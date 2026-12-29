package vn.backendlab.kafka;

import java.util.Map;
import java.util.TreeMap;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/** Ứng dụng thống kê ra đời sau: nhóm đọc riêng, đọc lại từ đơn đầu tiên. */
@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "stats")
public class DishStats {
    private final Map<String, Integer> sold = new TreeMap<>();

    @KafkaListener(topics = "${lab.lunch-topic}", groupId = "thong-ke")
    public void order(ConsumerRecord<String, String> record) {
        sold.merge(record.value(), 1, Integer::sum);
        EventLog.emit("STATS", record.key(), "offset=" + record.offset() + " " + sold);
    }
}
