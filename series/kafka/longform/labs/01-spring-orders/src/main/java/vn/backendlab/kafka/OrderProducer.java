package vn.backendlab.kafka;

import java.util.concurrent.TimeUnit;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "producer", matchIfMissing = true)
public class OrderProducer {
    private final KafkaTemplate<String, String> kafkaTemplate;
    private final String topic;
    private final String orderId;

    public OrderProducer(KafkaTemplate<String, String> kafkaTemplate,
            @Value("${lab.topic}") String topic, @Value("${lab.order-id}") String orderId) {
        this.kafkaTemplate = kafkaTemplate;
        this.topic = topic;
        this.orderId = orderId;
    }

    public int send() {
        try {
            var result = kafkaTemplate.send(topic, orderId, "Phở bò").get(12, TimeUnit.SECONDS);
            var metadata = result.getRecordMetadata();
            EventLog.emit("SENT", orderId, "topic=" + metadata.topic()
                + " partition=" + metadata.partition() + " offset=" + metadata.offset());
            return 0;
        } catch (Exception error) {
            if (error instanceof InterruptedException) Thread.currentThread().interrupt();
            Throwable cause = error;
            while (cause.getCause() != null) cause = cause.getCause();
            EventLog.emit("SEND_FAILED", orderId, cause.getClass().getSimpleName());
            return 2;
        }
    }
}
