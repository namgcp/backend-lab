package vn.backendlab.kafka;

import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/** Bếp đọc đơn từ Kafka. Mỗi đơn giả lập 50 ms làm việc. */
@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "kitchen-kafka")
public class LunchKitchen {
    static final long WORK_MS = 50;

    @KafkaListener(topics = "${lab.lunch-topic}", groupId = "bep")
    public void order(ConsumerRecord<String, String> record) throws InterruptedException {
        Thread.sleep(WORK_MS);
        EventLog.emit("KITCHEN", record.key(), record.value() + " offset=" + record.offset());
    }
}
