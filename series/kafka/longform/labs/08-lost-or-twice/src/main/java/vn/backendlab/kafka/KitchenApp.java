package vn.backendlab.kafka;

import java.nio.file.Path;
import java.util.Collection;
import org.apache.kafka.clients.consumer.Consumer;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.common.TopicPartition;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.config.ContainerCustomizer;
import org.springframework.kafka.listener.ConcurrentMessageListenerContainer;
import org.springframework.kafka.listener.ConsumerAwareRebalanceListener;
import org.springframework.kafka.support.Acknowledgment;

/** Ứng dụng bếp. Mỗi lần nhận một đơn (record listener), nấu bao lâu thì đơn đã ghi sẵn. */
@Configuration
@Profile("bep")
class KitchenApp {
    /** Ghi lại cấu hình của Spring và từng lần được giao sổ, trả sổ. */
    @Bean
    ContainerCustomizer<Object, Object, ConcurrentMessageListenerContainer<Object, Object>> watch(EventLog log, @Value("${lab.round}") String round, @Value("${lab.who}") String who) {
        return container -> {
            var settings = container.getContainerProperties();
            log.add(round, who, "CONTAINER", "ack_mode", settings.getAckMode().toString(), "sync_commits", settings.isSyncCommits(), "concurrency", container.getConcurrency());
            settings.setConsumerRebalanceListener(new ConsumerAwareRebalanceListener() {
                @Override
                public void onPartitionsAssigned(Consumer<?, ?> consumer, Collection<TopicPartition> books) { note("ASSIGNED", books); }

                @Override
                public void onPartitionsRevokedBeforeCommit(Consumer<?, ?> consumer, Collection<TopicPartition> books) { note("REVOKED", books); }

                @Override
                public void onPartitionsLost(Consumer<?, ?> consumer, Collection<TopicPartition> books) { note("LOST", books); }

                private void note(String type, Collection<TopicPartition> books) { log.add(round, who, type, "books", books.stream().map(TopicPartition::partition).sorted().toList()); }
            });
        };
    }

    /**
     * Một đơn đi qua bếp. dedupe: "" không khử lặp; "bung-truoc" bưng rồi mới ghi sổ; "ghi-truoc" ghi sổ rồi mới bưng; "mot-viec" đặt vào ô mang số đơn.
     * Tới đúng đơn trapOrder và đúng điểm trapPoint thì bếp đứng im, để người điều khiển giết tiến trình (SIGKILL) tại đó.
     */
    @Bean
    Stove stove(EventLog log, @Value("${lab.outside}") String dir, @Value("${lab.round}") String round, @Value("${lab.who}") String who, @Value("${lab.dedupe:}") String dedupe,
                @Value("${lab.oven:false}") boolean oven, @Value("${lab.trap-order:0}") int trapOrder, @Value("${lab.trap-point:}") String trapPoint) {
        return new Stove(log, Outside.of(Path.of(dir), round), round, who, dedupe, oven, trapOrder, trapPoint);
    }

    record Stove(EventLog log, Outside outside, String round, String who, String dedupe, boolean oven, int trapOrder, String trapPoint) {
        void take(ConsumerRecord<String, String> record, Acknowledgment reportFirst) throws InterruptedException {
            var parts = record.value().split(":");
            int order = Integer.parseInt(parts[0]);
            long ms = Long.parseLong(parts[1]);
            point(order, "cam-don");
            if (!dedupe.isEmpty() && (dedupe.equals("mot-viec") ? outside.placed(order) : outside.noted(order))) {
                log.add(round, who, "SKIP", "order", order, "book", record.partition());
                return;
            }
            if (reportFirst != null) {
                reportFirst.acknowledge();
                log.add(round, who, "REPORTED", "order", order);
                point(order, "bao-roi-chua-nau");
            }
            log.add(round, who, "START", "order", order, "book", record.partition());
            if (oven) {
                outside.bake(ms);
            } else {
                Thread.sleep(ms / 2);
                point(order, "dang-nau");
                Thread.sleep(ms - ms / 2);
            }
            point(order, "nau-xong");
            if (dedupe.equals("ghi-truoc")) {
                note(order);
                point(order, "giua-hai-viec");
            }
            if (!dedupe.equals("mot-viec")) outside.serve(order);
            else if (!outside.place(order, who)) {
                log.add(round, who, "REFUSED", "order", order);
                return;
            }
            log.add(round, who, "SERVED", "order", order, "book", record.partition());
            if (dedupe.equals("bung-truoc")) {
                point(order, "giua-hai-viec");
                note(order);
            }
            point(order, "bung-roi");
        }

        private void note(int order) {
            outside.note(order);
            log.add(round, who, "NOTED", "order", order);
        }

        private void point(int order, String name) throws InterruptedException {
            if (order != trapOrder || !name.equals(trapPoint)) return;
            log.add(round, who, "POINT", "order", order, "at", name);
            Thread.sleep(Long.MAX_VALUE);
        }
    }

    /** Nấu xong, listener trả về, rồi Spring mới báo cho Kafka. */
    @Configuration
    @Profile("bep")
    @ConditionalOnProperty(name = "lab.report-first", havingValue = "false", matchIfMissing = true)
    static class ReportAfter {
        private final Stove stove;
        ReportAfter(Stove stove) { this.stove = stove; }

        @KafkaListener(id = "bep", groupId = "bep-${lab.round}", topics = "${lab.round}")
        void on(ConsumerRecord<String, String> order) throws InterruptedException { stove.take(order, null); }
    }

    /** Báo cho Kafka trước, rồi mới nấu. */
    @Configuration
    @Profile("bep")
    @ConditionalOnProperty(name = "lab.report-first", havingValue = "true")
    static class ReportFirst {
        private final Stove stove;
        ReportFirst(Stove stove) { this.stove = stove; }

        @KafkaListener(id = "bep", groupId = "bep-${lab.round}", topics = "${lab.round}")
        void on(ConsumerRecord<String, String> order, Acknowledgment ack) throws InterruptedException { stove.take(order, ack); }
    }
}
