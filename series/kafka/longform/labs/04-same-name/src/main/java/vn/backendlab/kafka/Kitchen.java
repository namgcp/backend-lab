package vn.backendlab.kafka;

import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/** Một bếp là một tiến trình. Đọc đơn, mất workMs để nấu. */
@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "kitchen")
class Kitchen {
    @Value("${lab.work-ms}") long work;

    @KafkaListener(topics = "${lab.topic}")
    void cook(ConsumerRecord<String, String> record) throws InterruptedException {
        if (work > 0) Thread.sleep(work);
        EventLog.emit(System.currentTimeMillis(), "COOKED", "order", record.key(), "partition", record.partition(), "offset", record.offset());
    }
}
