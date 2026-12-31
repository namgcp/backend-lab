package vn.backendlab.kafka;

import java.util.Collection;
import org.apache.kafka.clients.consumer.Consumer;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.common.TopicPartition;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.config.ContainerCustomizer;
import org.springframework.kafka.listener.ConcurrentMessageListenerContainer;
import org.springframework.kafka.listener.ConsumerAwareRebalanceListener;

/** Ứng dụng bếp. Mỗi lần nhận một đơn (record listener), nấu bao lâu thì đơn đã ghi sẵn. */
@Configuration
@Profile("bep")
class KitchenApp {
    private final EventLog log;
    private final String round;
    private final String who;

    KitchenApp(EventLog log, @Value("${lab.round}") String round, @Value("${lab.who}") String who) {
        this.log = log;
        this.round = round;
        this.who = who;
    }

    /** Ghi lại từng lần Kafka giao sổ, đòi sổ. LOST: sổ đã thuộc về người khác, tới lúc bếp quay lại mới biết. */
    @Bean
    ContainerCustomizer<Object, Object, ConcurrentMessageListenerContainer<Object, Object>> watch() {
        return container -> {
            var settings = container.getContainerProperties();
            var handler = container.getCommonErrorHandler();
            log.add(round, who, "CONTAINER", "ack_mode", settings.getAckMode().toString(), "sync_commits", settings.isSyncCommits(), "concurrency", container.getConcurrency(),
                "error_handler", handler == null ? "không khai, Spring Kafka tự dùng DefaultErrorHandler" : handler.getClass().getSimpleName());
            settings.setConsumerRebalanceListener(new ConsumerAwareRebalanceListener() {
                @Override
                public void onPartitionsAssigned(Consumer<?, ?> consumer, Collection<TopicPartition> books) { note("ASSIGNED", books); }

                @Override
                public void onPartitionsRevokedBeforeCommit(Consumer<?, ?> consumer, Collection<TopicPartition> books) { note("REVOKED", books); }

                @Override
                public void onPartitionsLost(Consumer<?, ?> consumer, Collection<TopicPartition> books) { note("LOST", books); }
            });
        };
    }

    private void note(String type, Collection<TopicPartition> books) {
        log.add(round, who, type, "books", books.stream().map(TopicPartition::partition).sorted().toList(), "hand", Thread.currentThread().getName());
    }

    @KafkaListener(id = "bep", groupId = "bep-${lab.round}", topics = "${lab.round}")
    void cook(ConsumerRecord<String, String> order) throws InterruptedException {
        int number = Integer.parseInt(order.key());
        String hand = Thread.currentThread().getName();
        log.add(round, who, "START", "order", number, "book", order.partition(), "offset", order.offset(), "hand", hand);
        Thread.sleep(Long.parseLong(order.value()));
        log.add(round, who, "DONE", "order", number, "book", order.partition(), "hand", hand);
    }
}
