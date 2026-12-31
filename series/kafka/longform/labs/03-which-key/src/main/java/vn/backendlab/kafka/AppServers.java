package vn.backendlab.kafka;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.springframework.kafka.core.DefaultKafkaProducerFactory;
import org.springframework.kafka.core.KafkaTemplate;

/** Các máy chủ của ứng dụng đặt món. Mỗi máy một producer riêng. Không đặt partition bằng tay: để client tự chọn. */
final class AppServers implements AutoCloseable {
    private final EventLog log;
    private final String round;
    private final Plan.KeyRule rule;
    private final List<DefaultKafkaProducerFactory<String, String>> factories = new ArrayList<>();
    private final List<KafkaTemplate<String, String>> servers = new ArrayList<>();
    private final List<CompletableFuture<?>> pending = new ArrayList<>();
    int sent;

    AppServers(EventLog log, String round, Plan.KeyRule rule, int count, Map<String, Object> base, Map<String, Object> extra) {
        this.log = log;
        this.round = round;
        this.rule = rule;
        var config = new HashMap<>(base);
        config.putAll(extra);
        var real = new ProducerConfig(config).values();
        log.add(System.currentTimeMillis(), round, "app", "PRODUCER_CONFIG", "servers", count,
            "partitioner.class", String.valueOf(real.get("partitioner.class")), "batch.size", real.get("batch.size"), "linger.ms", real.get("linger.ms"),
            "partitioner.adaptive.partitioning.enable", real.get("partitioner.adaptive.partitioning.enable"),
            "partitioner.ignore.keys", real.get("partitioner.ignore.keys"), "metadata.max.age.ms", real.get("metadata.max.age.ms"));
        for (int i = 0; i < count; i++) {
            var factory = new DefaultKafkaProducerFactory<String, String>(config);
            var server = new KafkaTemplate<>(factory);
            server.partitionsFor(round);  // Kết nối trước, để dòng đầu không tính thời gian khởi động.
            factories.add(factory);
            servers.add(server);
        }
    }

    /** Số quyển mà máy chủ biết ít nhất, theo metadata nó đang giữ. */
    int fewestKnownPartitions() {
        return servers.stream().mapToInt(s -> s.partitionsFor(round).size()).min().orElseThrow();
    }

    void send(Plan.Line line) {
        var server = servers.get(line.server());
        String key = rule.key(line);
        int known = server.partitionsFor(round).size();
        long pressed = System.currentTimeMillis();
        sent++;
        pending.add(server.send(round, key, line.value()).thenAccept(result -> {
            var meta = result.getRecordMetadata();
            log.add(pressed, round, "app-" + (line.server() + 1), "SENT", "order", line.order(), "action", line.action(), "floor", line.floor(),
                "key", key, "partition", meta.partition(), "offset", meta.offset(), "known_partitions", known,
                "acked_after", System.currentTimeMillis() - pressed);
        }));
    }

    void flush() throws Exception {
        for (var one : pending) one.get(30, TimeUnit.SECONDS);
    }

    @Override
    public void close() {
        factories.forEach(DefaultKafkaProducerFactory::destroy);
    }
}
