package vn.backendlab.kafka;

import org.apache.kafka.clients.admin.NewTopic;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.KafkaAdmin;

/** Hai buổi đầu dùng topic một partition, buổi ba dùng topic ba partition. Tiền nằm ở topic riêng. */
@Configuration
@ConditionalOnProperty(name = "lab.role", havingValue = "topics")
class Topics {
    @Bean
    KafkaAdmin.NewTopics all() {
        return new KafkaAdmin.NewTopics(topic("mot-bep", 1), topic("ba-bep-mot-quyen", 1), topic("ba-bep-ba-quyen", 3), topic("thanh-toan", 3));
    }

    private static NewTopic topic(String name, int partitions) {
        return TopicBuilder.name(name).partitions(partitions).replicas(1).build();
    }

    @Bean
    LabApplication.Job done() {
        return () -> EventLog.emit("TOPICS_READY", "-", "-");
    }
}
