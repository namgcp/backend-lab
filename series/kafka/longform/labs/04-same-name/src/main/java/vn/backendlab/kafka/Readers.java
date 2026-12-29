package vn.backendlab.kafka;

import java.util.Collection;
import java.util.HashMap;
import java.util.TreeSet;
import org.apache.kafka.clients.consumer.Consumer;
import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.common.TopicPartition;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.config.ContainerCustomizer;
import org.springframework.kafka.core.ConsumerFactory;
import org.springframework.kafka.listener.ConcurrentMessageListenerContainer;
import org.springframework.kafka.listener.ConsumerAwareRebalanceListener;

/** Phần chung của bếp và tích điểm: ghi lại mình đang cầm partition nào, và nếu được dặn giờ thì tua tới giờ đó. */
@Configuration
class Readers {
    @Bean
    ContainerCustomizer<Object, Object, ConcurrentMessageListenerContainer<Object, Object>> watchPartitions(
            ConsumerFactory<?, ?> factory, @Value("${lab.from-ms}") long from) {
        return container -> {
            var config = new HashMap<>(factory.getConfigurationProperties());
            var real = new ConsumerConfig(config).values();
            EventLog.emit(System.currentTimeMillis(), "CONFIG", "group", config.get("group.id"), "group.protocol", real.get("group.protocol"),
                "partition.assignment.strategy", String.valueOf(real.get("partition.assignment.strategy")),
                "auto.offset.reset", real.get("auto.offset.reset"), "set_by_lab", config.containsKey("group.protocol"));
            container.getContainerProperties().setConsumerRebalanceListener(new Watcher(from));
        };
    }

    static final class Watcher implements ConsumerAwareRebalanceListener {
        private final long from;
        private final TreeSet<Integer> holding = new TreeSet<>();

        Watcher(long from) {
            this.from = from;
        }

        @Override
        public void onPartitionsAssigned(Consumer<?, ?> consumer, Collection<TopicPartition> given) {
            given.forEach(p -> holding.add(p.partition()));
            report("ASSIGNED", consumer, given);
            if (from < 0) return;
            var ask = new HashMap<TopicPartition, Long>();
            given.forEach(p -> ask.put(p, from));
            var ends = consumer.endOffsets(given);
            consumer.offsetsForTimes(ask).forEach((p, found) -> {
                long to = found == null ? ends.get(p) : found.offset();
                consumer.seek(p, to);
                EventLog.emit(System.currentTimeMillis(), "SEEK", "partition", p.partition(), "from_at", from, "offset", to, "end", ends.get(p));
            });
        }

        @Override
        public void onPartitionsRevokedAfterCommit(Consumer<?, ?> consumer, Collection<TopicPartition> taken) {
            taken.forEach(p -> holding.remove(p.partition()));
            report("REVOKED", consumer, taken);
        }

        @Override
        public void onPartitionsLost(Consumer<?, ?> consumer, Collection<TopicPartition> taken) {
            taken.forEach(p -> holding.remove(p.partition()));
            report("LOST", consumer, taken);
        }

        private void report(String type, Consumer<?, ?> consumer, Collection<TopicPartition> changed) {
            EventLog.emit(System.currentTimeMillis(), type, "partitions", changed.stream().map(TopicPartition::partition).sorted().toList(),
                "holding", holding, "member", consumer.groupMetadata().memberId());
        }
    }
}
