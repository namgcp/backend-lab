package vn.backendlab.kafka;

import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "consumer")
public class OrderConsumer {
    @KafkaListener(topics = "${lab.topic}")
    public void receive(ConsumerRecord<String, String> record) {
        EventLog.emit("RECEIVED", record.key(), record.value() + " topic=" + record.topic()
            + " partition=" + record.partition() + " offset=" + record.offset());
    }
}
