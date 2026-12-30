package vn.backendlab.kafka;

import java.util.Collection;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.apache.kafka.clients.consumer.Consumer;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.common.TopicPartition;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.context.event.EventListener;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.config.ContainerCustomizer;
import org.springframework.kafka.event.ConsumerStoppedEvent;
import org.springframework.kafka.listener.ConcurrentMessageListenerContainer;
import org.springframework.kafka.listener.ConsumerAwareRebalanceListener;
import org.springframework.kafka.listener.ContainerProperties.AssignmentCommitOption;
import org.springframework.kafka.support.Acknowledgment;

/** Ứng dụng bếp. Một bếp, một quyển sổ, mỗi lần nhận một đơn (record listener). */
@Configuration
@Profile("bep")
class KitchenApp {
    /** Đơn đang nấu dở lúc mất điện: nấu lâu, để cú giết chắc chắn rơi vào giữa đơn này. */
    static final long UNFINISHED_MS = 20_000;

    @Bean
    ContainerCustomizer<Object, Object, ConcurrentMessageListenerContainer<Object, Object>> watch(
            EventLog log, Books books, @Value("${lab.round}") String round, @Value("${lab.shift}") String who, @Value("${lab.assignment-commit:}") String assignmentCommit) {
        return container -> {
            var settings = container.getContainerProperties();
            if (!assignmentCommit.isEmpty()) settings.setAssignmentCommitOption(AssignmentCommitOption.valueOf(assignmentCommit));
            var handler = container.getCommonErrorHandler();
            log.add(round, who, "CONTAINER", "ack_mode", settings.getAckMode().toString(), "sync_commits", settings.isSyncCommits(),
                "assignment_commit", settings.getAssignmentCommitOption().toString(), "stop_immediate", settings.isStopImmediate(), "shutdown_timeout_ms", settings.getShutdownTimeout(),
                "concurrency", container.getConcurrency(), "error_handler", handler == null ? "không khai, Spring Kafka tự dùng DefaultErrorHandler" : handler.getClass().getSimpleName());
            settings.setConsumerRebalanceListener(new ConsumerAwareRebalanceListener() {
                @Override
                public void onPartitionsAssigned(Consumer<?, ?> consumer, Collection<TopicPartition> given) {
                    log.add(round, who, "ASSIGNED", "partitions", given.stream().map(TopicPartition::partition).sorted().toList(), "committed", books.committed("bep-" + round, round));
                }
            });
        };
    }

    @Bean
    Stove stove(EventLog log, Books books, @Value("${lab.round}") String round, @Value("${lab.shift}") String who, @Value("${lab.work-ms}") long work,
                @Value("${lab.cut-at:0}") int cutAt, @Value("${lab.cut-work-ms:0}") long cutWork, @Value("${lab.fail-at:0}") int failAt) {
        return new Stove(log, books, round, who, work, cutAt, cutWork, failAt);
    }

    record Stove(EventLog log, Books books, String round, String who, long work, int cutAt, long cutWork, int failAt) {
        /** position: consumer đọc tiếp từ đâu ở lần poll sau. committed: Kafka đang giữ vị trí nào cho nhóm. Hỏi cùng lúc. */
        void cook(ConsumerRecord<String, String> record, Long position) {
            int order = Integer.parseInt(record.key());
            log.add(round, who, "START", "order", order, "offset", record.offset(), "position", position, "committed", books.committed("bep-" + round, round));
            if (order == failAt) throw new IllegalStateException("Đơn " + order + " bếp không đọc được");
            try {
                Thread.sleep(order == cutAt ? cutWork : work);
            } catch (InterruptedException stop) {
                Thread.currentThread().interrupt();
                throw new IllegalStateException(stop);
            }
            log.add(round, who, "DONE", "order", order, "offset", record.offset());
        }
    }

    static long position(ConsumerRecord<?, ?> record, Consumer<?, ?> consumer) {
        return consumer.position(new TopicPartition(record.topic(), record.partition()));
    }

    /** Nấu xong mới trả về. Ai lưu vị trí, lưu lúc nào: tùy cấu hình của buổi. */
    @Configuration
    @Profile("bep")
    @ConditionalOnProperty(name = "lab.style", havingValue = "thuong", matchIfMissing = true)
    static class Plain {
        private final Stove stove;
        Plain(Stove stove) { this.stove = stove; }

        @KafkaListener(id = "bep", groupId = "bep-${lab.round}", topics = "${lab.round}")
        void on(ConsumerRecord<String, String> order, Consumer<?, ?> consumer) { stove.cook(order, position(order, consumer)); }
    }

    /** Nấu xong rồi mới báo. */
    @Configuration
    @Profile("bep")
    @ConditionalOnProperty(name = "lab.style", havingValue = "bao-sau")
    static class CookThenAck {
        private final Stove stove;
        CookThenAck(Stove stove) { this.stove = stove; }

        @KafkaListener(id = "bep", groupId = "bep-${lab.round}", topics = "${lab.round}")
        void on(ConsumerRecord<String, String> order, Consumer<?, ?> consumer, Acknowledgment ack) {
            stove.cook(order, position(order, consumer));
            ack.acknowledge();
        }
    }

    /** Báo trước, nấu sau. */
    @Configuration
    @Profile("bep")
    @ConditionalOnProperty(name = "lab.style", havingValue = "bao-truoc")
    static class AckThenCook {
        private final Stove stove;
        AckThenCook(Stove stove) { this.stove = stove; }

        @KafkaListener(id = "bep", groupId = "bep-${lab.round}", topics = "${lab.round}")
        void on(ConsumerRecord<String, String> order, Consumer<?, ?> consumer, Acknowledgment ack) {
            ack.acknowledge();
            stove.cook(order, position(order, consumer));
        }
    }

    /** Giao đơn cho một luồng khác rồi trả về ngay. Với Spring, listener trả về nghĩa là xong. */
    @Configuration
    @Profile("bep")
    @ConditionalOnProperty(name = "lab.style", havingValue = "giao-viec")
    static class HandOff {
        private final Stove stove;
        private final ExecutorService helper = Executors.newSingleThreadExecutor();
        HandOff(Stove stove) { this.stove = stove; }

        @KafkaListener(id = "bep", groupId = "bep-${lab.round}", topics = "${lab.round}")
        void on(ConsumerRecord<String, String> order, Consumer<?, ?> consumer) {
            stove.log().add(stove.round(), stove.who(), "HANDED", "order", Integer.parseInt(order.key()), "offset", order.offset(), "position", position(order, consumer));
            helper.submit(() -> stove.cook(order, null));
        }

        @jakarta.annotation.PreDestroy
        void close() { helper.shutdown(); }
    }

    @Configuration
    @Profile("bep")
    static class Watcher {
        private final EventLog log;
        private final String round;
        private final String who;
        Watcher(EventLog log, @Value("${lab.round}") String round, @Value("${lab.shift}") String who) { this.log = log; this.round = round; this.who = who; }

        @EventListener
        void stopped(ConsumerStoppedEvent event) { log.add(round, who, "CONSUMER_STOPPED", "reason", event.getReason().toString()); }
    }
}
