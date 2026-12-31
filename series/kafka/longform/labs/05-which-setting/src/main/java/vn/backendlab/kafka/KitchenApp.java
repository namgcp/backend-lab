package vn.backendlab.kafka;

import java.util.Collection;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;
import org.apache.kafka.clients.consumer.Consumer;
import org.apache.kafka.clients.consumer.ConsumerInterceptor;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.apache.kafka.clients.consumer.OffsetAndMetadata;
import org.apache.kafka.common.TopicPartition;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.boot.context.properties.source.ConfigurationPropertyName;
import org.springframework.boot.context.properties.source.ConfigurationPropertySources;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.core.env.ConfigurableEnvironment;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.kafka.config.ContainerCustomizer;
import org.springframework.kafka.config.KafkaListenerEndpointRegistry;
import org.springframework.kafka.core.DefaultKafkaConsumerFactory;
import org.springframework.kafka.listener.ConcurrentMessageListenerContainer;
import org.springframework.kafka.listener.ConsumerAwareRebalanceListener;
import org.springframework.boot.kafka.autoconfigure.DefaultKafkaConsumerFactoryCustomizer;

/** Ứng dụng bếp. bep-1 mở hàng với 400 đơn chờ sẵn; hai giây sau bep-2 vào phụ, cùng group. Mỗi đơn làm 50 ms. */
@Configuration
@Profile("bep")
class KitchenApp {
    static final long WORK_MS = 50;
    static final long HELPER_AFTER_MS = 2000;
    static final int ORDERS = 400;

    /** Đếm số đơn mỗi lần poll trả về. Chỉ nhìn, không sửa. */
    public static class PollCounter implements ConsumerInterceptor<String, String> {
        static EventLog log;
        static String round;

        @Override
        public ConsumerRecords<String, String> onConsume(ConsumerRecords<String, String> records) {
            log.add(System.currentTimeMillis(), round, me(), "POLLED", "orders", records.count());
            return records;
        }

        @Override public void onCommit(Map<TopicPartition, OffsetAndMetadata> offsets) { }
        @Override public void close() { }
        @Override public void configure(Map<String, ?> configs) { }
    }

    /** Luồng của container có tên bep-1-0-C-1. */
    static String me() {
        return Thread.currentThread().getName().substring(0, 5);
    }

    @Bean
    DefaultKafkaConsumerFactoryCustomizer countPolls(EventLog log, @Value("${lab.round}") String round) {
        PollCounter.log = log;
        PollCounter.round = round;
        return factory -> factory.updateConfigs(Map.of("interceptor.classes", PollCounter.class.getName()));
    }

    @Bean
    ContainerCustomizer<Object, Object, ConcurrentMessageListenerContainer<Object, Object>> seeAssignments(EventLog log, @Value("${lab.round}") String round) {
        return container -> container.getContainerProperties().setConsumerRebalanceListener(new ConsumerAwareRebalanceListener() {
            @Override
            public void onPartitionsAssigned(Consumer<?, ?> consumer, Collection<TopicPartition> given) {
                log.add(System.currentTimeMillis(), round, me(), "ASSIGNED", "partitions", given.stream().map(TopicPartition::partition).sorted().toList());
            }
        });
    }

    /** Hai bếp, không ghi gì về cấu hình client trong code. */
    @Configuration
    @Profile("bep")
    @ConditionalOnProperty(name = "lab.number-in-code", havingValue = "false", matchIfMissing = true)
    static class PlainListeners {
        private final Stove stove;
        PlainListeners(Stove stove) { this.stove = stove; }

        @KafkaListener(id = "bep-1", groupId = "bep", topics = "${lab.round}")
        void first(ConsumerRecord<String, String> order) { stove.cook(order); }

        @KafkaListener(id = "bep-2", groupId = "bep", topics = "${lab.round}", autoStartup = "false")
        void second(ConsumerRecord<String, String> order) { stove.cook(order); }
    }

    /** Hai bếp, số đơn mỗi mẻ ghi ngay trên annotation. */
    @Configuration
    @Profile("bep")
    @ConditionalOnProperty(name = "lab.number-in-code", havingValue = "true")
    static class ListenersWithNumber {
        private final Stove stove;
        ListenersWithNumber(Stove stove) { this.stove = stove; }

        @KafkaListener(id = "bep-1", groupId = "bep", topics = "${lab.round}", properties = "max.poll.records=10")
        void first(ConsumerRecord<String, String> order) { stove.cook(order); }

        @KafkaListener(id = "bep-2", groupId = "bep", topics = "${lab.round}", autoStartup = "false", properties = "max.poll.records=10")
        void second(ConsumerRecord<String, String> order) { stove.cook(order); }
    }

    @Bean
    Stove stove(EventLog log, @Value("${lab.round}") String round) {
        return new Stove(log, round);
    }

    static class Stove {
        final AtomicInteger done = new AtomicInteger();
        private final EventLog log;
        private final String round;
        Stove(EventLog log, String round) { this.log = log; this.round = round; }

        void cook(ConsumerRecord<String, String> order) {
            try {
                Thread.sleep(WORK_MS);
            } catch (InterruptedException stop) {
                Thread.currentThread().interrupt();
                throw new IllegalStateException(stop);
            }
            log.add(System.currentTimeMillis(), round, me(), "COOKED", "order", order.key(), "partition", order.partition(), "offset", order.offset());
            done.incrementAndGet();
        }
    }

    @Bean
    LabApplication.Role kitchen(EventLog log, Stove stove, KafkaListenerEndpointRegistry registry, ConfigurableEnvironment env,
                                DefaultKafkaConsumerFactory<?, ?> factory, @Value("${lab.round}") String round) {
        return () -> {
            for (var name : List.of("spring.kafka.consumer.max-poll-records", "spring.kafka.consumer.properties.max.poll.records", "spring.kafka.properties.max.poll.records")) {
                sources(env, name).forEach((origin, value) -> log.add(System.currentTimeMillis(), round, "spring", "ORIGIN", "name", name, "value", value, "origin", origin));
            }
            log.add(System.currentTimeMillis(), round, "spring", "FACTORY", "max.poll.records", factory.getConfigurationProperties().get("max.poll.records"));
            until(() -> stove.done.get() > 0);
            Thread.sleep(HELPER_AFTER_MS);
            log.add(System.currentTimeMillis(), round, "bep-2", "ARRIVED");
            registry.getListenerContainer("bep-2").start();
            until(() -> stove.done.get() >= ORDERS && !log.of(round, "ASSIGNED").stream().filter(e -> e.who().equals("bep-2")).toList().isEmpty());
            Thread.sleep(500);
        };
    }

    /** Mọi nơi có khai mục này, nơi thắng đứng đầu. Actuator /env cho thấy cùng thông tin. */
    static Map<String, Object> sources(ConfigurableEnvironment env, String name) {
        var found = new LinkedHashMap<String, Object>();
        for (var source : ConfigurationPropertySources.get(env)) {
            var property = source.getConfigurationProperty(ConfigurationPropertyName.of(name));
            if (property != null) found.putIfAbsent(String.valueOf(property.getOrigin()), property.getValue());
        }
        return found;
    }

    private static void until(java.util.function.BooleanSupplier done) throws InterruptedException {
        long deadline = System.nanoTime() + 90_000_000_000L;
        while (!done.getAsBoolean()) {
            if (System.nanoTime() > deadline) throw new IllegalStateException("bếp chạy quá lâu");
            Thread.sleep(10);
        }
    }
}
