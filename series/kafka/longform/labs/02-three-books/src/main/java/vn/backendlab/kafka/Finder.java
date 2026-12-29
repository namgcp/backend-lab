package vn.backendlab.kafka;

import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.common.TopicPartition;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.core.ConsumerFactory;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.stereotype.Component;

/** Lấy đúng một dòng theo topic, partition, offset; đếm số dòng mỗi partition; hỏi Kafka bếp nào giữ partition nào. */
@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "finder")
public class Finder implements LabApplication.Job {
    private static final long ROW = 15;
    private final ConsumerFactory<String, String> consumers;
    private final KafkaAdmin admin;

    public Finder(ConsumerFactory<String, String> consumers, KafkaAdmin admin) {
        this.consumers = consumers;
        this.admin = admin;
    }

    @Override
    public void run() throws Exception {
        try (var client = AdminClient.create(admin.getConfigurationProperties())) {
            for (String group : List.of("mot-bep", "ba-bep-mot-quyen", "ba-bep-ba-quyen")) {
                var members = client.describeConsumerGroups(List.of(group)).describedGroups().get(group).get().members();
                for (var member : members) EventLog.emit("MEMBER", group, member.consumerId() + " partitions=" + member.assignment().topicPartitions());
            }
        }
        try (var consumer = consumers.createConsumer("tra-cuu", null)) {
            for (var topic : List.of(new TopicPartition("ba-bep-mot-quyen", 0), new TopicPartition("ba-bep-ba-quyen", 0),
                    new TopicPartition("ba-bep-ba-quyen", 1), new TopicPartition("ba-bep-ba-quyen", 2),
                    new TopicPartition("thanh-toan", 0), new TopicPartition("thanh-toan", 1), new TopicPartition("thanh-toan", 2))) {
                consumer.assign(List.of(topic));
                EventLog.emit("END", topic.topic(), "partition=" + topic.partition() + " end=" + consumer.endOffsets(List.of(topic)).get(topic));
                consumer.seek(topic, ROW);
                var found = consumer.poll(Duration.ofSeconds(5)).records(topic).getFirst();
                var header = found.headers().lastHeader("nguon");
                EventLog.emit("FOUND", found.key(), "topic=" + found.topic() + " partition=" + found.partition() + " offset=" + found.offset()
                    + " " + found.timestampType() + "=" + found.timestamp() + " value=" + found.value().replace('"', '\'')
                    + " nguon=" + (header == null ? "-" : new String(header.value(), StandardCharsets.UTF_8)));
            }
        }
    }
}
