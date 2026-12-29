package vn.backendlab.kafka;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.kafka.core.KafkaTemplate;
import static org.junit.jupiter.api.Assertions.assertNotNull;

@SpringBootTest(properties = "lab.role=producer")
class ApplicationContextTest {
    @Autowired KafkaTemplate<String, String> kafkaTemplate;

    @Test
    void bootMustProvideKafkaInfrastructureWithoutSendingAnOrder() {
        assertNotNull(kafkaTemplate);
    }
}
