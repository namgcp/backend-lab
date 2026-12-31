package vn.backendlab.kafka;

import java.util.concurrent.TimeUnit;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.common.TopicPartition;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.stereotype.Component;

/** Hỏi Kafka: vị trí đã lưu của một nhóm. null là Kafka không giữ vị trí nào. */
@Component
class Books implements AutoCloseable {
    final AdminClient client;

    Books(KafkaAdmin admin) {
        client = AdminClient.create(admin.getConfigurationProperties());
    }

    Long committed(String group, String topic) {
        try {
            var saved = client.listConsumerGroupOffsets(group).partitionsToOffsetAndMetadata().get(10, TimeUnit.SECONDS).get(new TopicPartition(topic, 0));
            return saved == null ? null : saved.offset();
        } catch (java.util.concurrent.ExecutionException failure) {
            if (failure.getCause() instanceof org.apache.kafka.common.errors.GroupIdNotFoundException) return null;
            throw new IllegalStateException(failure);
        } catch (Exception failure) {
            throw new IllegalStateException(failure);
        }
    }

    @Override
    public void close() { client.close(); }
}
