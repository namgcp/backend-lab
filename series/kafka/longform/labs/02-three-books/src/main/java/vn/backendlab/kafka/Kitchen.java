package vn.backendlab.kafka;

import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/** Một bếp là một tiến trình riêng, mỗi đơn giả lập 50 ms làm việc. Các bếp cùng buổi dùng chung group. */
@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "kitchen")
public class Kitchen {
    static final long WORK_MS = 50;

    @KafkaListener(topics = "${lab.topic}", groupId = "${lab.group}")
    public void order(ConsumerRecord<String, String> record) throws InterruptedException {
        Thread.sleep(WORK_MS);
        EventLog.emit("COOKED", record.key(), "partition=" + record.partition() + " offset=" + record.offset());
    }
}
