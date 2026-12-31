package vn.backendlab.kafka;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.core.env.ConfigurableEnvironment;
import org.springframework.kafka.annotation.KafkaListener;

/** Ứng dụng tích điểm. Tệp cấu hình luôn ghi group-id là tich-diem. Ba cách viết listener, chọn bằng lab.listener. */
@Configuration
@Profile("tich-diem")
class PointsApp {
    static final Path STOP = Path.of("artifacts", "stop");

    static class Points {
        private final EventLog log;
        private final String round;
        Points(EventLog log, String round) { this.log = log; this.round = round; }

        void add(ConsumerRecord<String, String> order) {
            log.add(System.currentTimeMillis(), round, "tich-diem", "POINT", "order", order.key(), "partition", order.partition(), "offset", order.offset());
        }
    }

    @Configuration
    @Profile("tich-diem")
    @ConditionalOnProperty(name = "lab.listener", havingValue = "tron", matchIfMissing = true)
    static class Plain {
        private final Points points;
        Plain(Points points) { this.points = points; }

        @KafkaListener(topics = "${lab.round}")
        void on(ConsumerRecord<String, String> order) { points.add(order); }
    }

    /** Chép từ bếp, còn nguyên id. Mặc định của Spring: id cũng là tên nhóm, thắng group-id trong tệp. */
    @Configuration
    @Profile("tich-diem")
    @ConditionalOnProperty(name = "lab.listener", havingValue = "id-bep")
    static class WithId {
        private final Points points;
        WithId(Points points) { this.points = points; }

        @KafkaListener(id = "bep", topics = "${lab.round}")
        void on(ConsumerRecord<String, String> order) { points.add(order); }
    }

    @Configuration
    @Profile("tich-diem")
    @ConditionalOnProperty(name = "lab.listener", havingValue = "id-bep-tach")
    static class WithIdNotGroup {
        private final Points points;
        WithIdNotGroup(Points points) { this.points = points; }

        @KafkaListener(id = "bep", idIsGroup = false, topics = "${lab.round}")
        void on(ConsumerRecord<String, String> order) { points.add(order); }
    }

    @Bean
    Points points(EventLog log, @Value("${lab.round}") String round) {
        return new Points(log, round);
    }

    @Bean
    LabApplication.Role pointsRole(EventLog log, ConfigurableEnvironment env, @Value("${lab.round}") String round) {
        return () -> {
            for (var name : List.of("spring.kafka.consumer.group-id")) {
                KitchenApp.sources(env, name).forEach((origin, value) -> log.add(System.currentTimeMillis(), round, "spring", "ORIGIN", "name", name, "value", value, "origin", origin));
            }
            long deadline = System.nanoTime() + 90_000_000_000L;
            while (!Files.exists(STOP)) {
                if (System.nanoTime() > deadline) throw new IllegalStateException("tích điểm chạy quá lâu");
                Thread.sleep(50);
            }
        };
    }
}
