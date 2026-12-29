package vn.backendlab.kafka;

import java.util.concurrent.CompletableFuture;
import org.junit.jupiter.api.Test;
import org.springframework.kafka.core.KafkaTemplate;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.Mockito.*;

class OrderProducerTest {
    @Test
    @SuppressWarnings("unchecked")
    void asynchronousFailureMustNotBeReportedAsSuccess() {
        KafkaTemplate<String, String> template = mock(KafkaTemplate.class);
        when(template.send("don-hang", "DH-TEST", "Phở bò"))
            .thenReturn(CompletableFuture.failedFuture(new IllegalStateException("broker unavailable")));
        assertEquals(2, new OrderProducer(template, "don-hang", "DH-TEST").send());
    }
}
