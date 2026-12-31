package vn.backendlab.kafka;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.TreeMap;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.ConfigEntry;
import org.apache.kafka.clients.admin.DescribeConfigsOptions;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.common.GroupState;
import org.apache.kafka.common.TopicPartition;
import org.apache.kafka.common.config.ConfigResource;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.apache.kafka.common.serialization.StringSerializer;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.SpringBootVersion;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.ConsumerFactory;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.listener.ContainerProperties;
import org.springframework.kafka.listener.KafkaMessageListenerContainer;
import org.springframework.kafka.listener.MessageListener;
import org.springframework.stereotype.Component;

/** Chạy lần lượt các buổi. Mỗi buổi: tạo topic, bật một ứng dụng con với tệp settings/<buổi>.yml, gộp sự kiện, đếm, kiểm tra. */
@Component
@Profile("!bep & !dat-mon & !tich-diem")
class Director implements LabApplication.Role {
    private static final String MB1 = "1048588";
    private static final String MB3 = "3145728";
    private static final Path CHILD = Path.of("artifacts", "child.bin");
    private static final Map<String, String> OLD_ENV = Map.of("SPRING_KAFKA_CONSUMER_MAXPOLLRECORDS", "500");

    private final EventLog log;
    private final KafkaAdmin admin;
    private final KafkaTemplate<String, String> kafka;
    private final ConsumerFactory<String, String> readers;
    private final boolean onlyNames;
    private final Map<String, Object> summaries = new LinkedHashMap<>();

    @SuppressWarnings("unchecked")
    Director(EventLog log, KafkaAdmin admin, KafkaTemplate<?, ?> kafka, ConsumerFactory<?, ?> readers, @Value("${lab.only-names:false}") boolean onlyNames) {
        this.onlyNames = onlyNames;
        this.log = log;
        this.admin = admin;
        this.kafka = (KafkaTemplate<String, String>) kafka;
        this.readers = (ConsumerFactory<String, String>) readers;
    }

    @Override
    public void run() throws Exception {
        if (onlyNames) {  // Chạy thử nhanh phần a, không ghi bằng chứng.
            name("ten-theo-id", Map.of(), "bep");
            name("ten-binh-thuong", Map.of(), "tich-diem");
            return;
        }
        plainClients();
        // a) Tệp ghi tên nhóm tich-diem. Ứng dụng thật sự xưng tên gì?
        name("ten-binh-thuong", Map.of(), "tich-diem");
        name("ten-theo-id", Map.of(), "bep");
        name("ten-tach-id", Map.of(), "tich-diem");
        name("ten-bien-moi-truong", Map.of("SPRING_KAFKA_CONSUMER_GROUPID", "bep"), "bep");
        // b) Mỗi mẻ lấy mấy đơn: max.poll.records ghi ở tám chỗ khác nhau.
        kitchen("khong-ghi", Map.of(), 500);
        kitchen("sai-tang", Map.of(), 500);
        kitchen("sai-chinh-ta", Map.of(), 500);
        kitchen("dung-cho", Map.of(), 10);
        kitchen("tang-chung", Map.of(), 10);
        kitchen("hai-dong-mot-tep", Map.of(), 500);
        kitchen("bien-moi-truong", OLD_ENV, 500);
        kitchen("ghi-trong-code", OLD_ENV, 10);
        // c) Đơn kèm ảnh 1,5 triệu byte. Tệp của broker cho 4 MB; sổ có con số riêng.
        party("nhu-cu", MB1, 17, 17);
        party("chi-noi-so", MB3, 17, 17);
        party("chi-noi-ung-dung", MB1, 20, 17);
        party("doi-tra-loi", MB1, 17, 17);
        party("noi-ca-hai", MB3, 20, 20);
        party("bo-rieng-cua-so", null, 20, 20);
        // d) Cửa mở, nhưng địa chỉ broker đưa lại thì chỉ đúng với máy khác.
        address("dia-chi-sai", 4, 0);
        address("dia-chi-dung", 4, 4);

        var client = new Properties();
        try (var stream = KafkaProducer.class.getResourceAsStream("/kafka/kafka-version.properties")) {
            client.load(stream);
        }
        String runtime = "java=" + Runtime.version().feature() + " boot=" + SpringBootVersion.getVersion() + " spring-kafka="
            + KafkaTemplate.class.getPackage().getImplementationVersion() + " kafka-clients=" + client.getProperty("version");
        Files.writeString(Path.of("artifacts/settings.json"), "{\"run\":\"spring-long05-settings-" + Instant.now() + "\",\"passed\":true,\"runtime\":\"" + runtime
            + "\",\"work_ms\":" + KitchenApp.WORK_MS + ",\n\"rounds\":" + EventLog.json(summaries) + ",\n\"events\":" + log.json() + "}\n");
        System.out.println("ĐẠT, bằng chứng: artifacts/settings.json");
    }

    /** Client Kafka trần, không qua Spring, chỉ khai đúng phần bắt buộc. LogTap ghi lại toàn bộ giá trị nó in ra. */
    private void plainClients() {
        var server = admin.getConfigurationProperties().get("bootstrap.servers");
        new KafkaConsumer<>(Map.<String, Object>of("bootstrap.servers", server, "group.id", "tran", "client.id", "consumer-tran"), new StringDeserializer(), new StringDeserializer()).close();
        new KafkaProducer<>(Map.<String, Object>of("bootstrap.servers", server, "client.id", "producer-tran"), new StringSerializer(), new StringSerializer()).close();
    }

    /** Một bếp thật (nhóm bep) đang chờ đơn, ứng dụng tích điểm bật lên, rồi khách gọi 120 đơn. Bếp có thấy đủ không? */
    private void name(String round, Map<String, String> env, String expected) throws Exception {
        admin.createOrModifyTopics(TopicBuilder.name(round).partitions(2).replicas(1).build());
        Files.deleteIfExists(PointsApp.STOP);
        var settings = new ContainerProperties(round);
        settings.setGroupId("bep");
        settings.setClientId("bep-that");
        settings.setMessageListener((MessageListener<String, String>) order ->
            log.add(System.currentTimeMillis(), round, "bep", "COOKED", "order", order.key(), "partition", order.partition(), "offset", order.offset()));
        var stove = new KafkaMessageListenerContainer<>(readers, settings);
        stove.setBeanName("bep-that");
        try (var client = AdminClient.create(admin.getConfigurationProperties())) {
            stove.start();
            until("bếp cầm sổ", () -> stove.getAssignedPartitions() != null && stove.getAssignedPartitions().size() == 2);
            var process = start("tich-diem", round, env, 0);
            try {
                until("tích điểm vào nhóm " + expected, () -> !process.isAlive() || settled(client, expected));
                for (var group : List.of("bep", "tich-diem")) {
                    var members = members(client, group);
                    log.add(System.currentTimeMillis(), round, "kafka", "MEMBERS", "group", group, "members", members);
                }
                for (int n = 1; n <= 120; n++) kafka.send(round, OrderApp.id(n), "{\"don\":\"" + OrderApp.id(n) + "\"}");
                kafka.flush();
                until("đọc hết", () -> !process.isAlive() || (committed(client, "bep", round) == 120 && committed(client, expected, round) == 120));
                Files.writeString(PointsApp.STOP, "");
            } catch (Exception failure) {
                process.destroy();
                throw failure;
            }
            finish(process, round);
        } finally {
            stove.stop();
            Files.deleteIfExists(PointsApp.STOP);
        }
        var effective = log.of(round, "CONFIG").stream().map(e -> ((Map<?, ?>) e.get("values")).get("group.id")).distinct().toList();
        var out = new LinkedHashMap<String, Object>();
        out.put("file_group", "tich-diem");
        out.put("effective_group", effective);
        out.put("pressed", 120);
        out.put("cooked", log.of(round, "COOKED").size());
        out.put("points", log.of(round, "POINT").size());
        summary(round, out);
        check(effective.equals(List.of(expected)), round + ": ứng dụng xưng tên " + expected);
        check(expected.equals("bep") ? log.of(round, "COOKED").size() < 120 : log.of(round, "COOKED").size() == 120, round + ": bếp nấu " + out.get("cooked") + " trong 120 đơn");
    }

    private static Map<String, Object> members(AdminClient client, String group) {
        try {
            var out = new TreeMap<String, Object>();
            var described = client.describeConsumerGroups(List.of(group)).describedGroups().get(group).get(10, TimeUnit.SECONDS);
            if (described.groupState() != GroupState.STABLE) return Map.of();  // Đang chia lại quyển: phân công cũ còn hiện, chưa đáng tin.
            for (var m : described.members()) {
                out.put(m.clientId(), m.assignment().topicPartitions().stream().map(TopicPartition::partition).sorted().toList());
            }
            return out;
        } catch (Exception missing) {
            return Map.of();  // Nhóm chưa có ai.
        }
    }

    private static boolean settled(AdminClient client, String group) {
        var now = members(client, group);
        return now.keySet().stream().anyMatch(id -> !id.startsWith("bep-that")) && now.values().stream().mapToInt(v -> ((List<?>) v).size()).sum() == 2;
    }

    private static long committed(AdminClient client, String group, String topic) {
        try {
            return client.listConsumerGroupOffsets(group).partitionsToOffsetAndMetadata().get(10, TimeUnit.SECONDS).entrySet().stream()
                .filter(e -> e.getKey().topic().equals(topic) && e.getValue() != null).mapToLong(e -> e.getValue().offset()).sum();
        } catch (Exception missing) {
            return -1;
        }
    }

    private static void until(String what, BooleanSupplier done) throws InterruptedException {
        long deadline = System.nanoTime() + 60_000_000_000L;
        while (!done.getAsBoolean()) {
            if (System.nanoTime() > deadline) throw new IllegalStateException("Quá lâu: " + what);
            Thread.sleep(100);
        }
    }

    private void kitchen(String round, Map<String, String> env, int expected) throws Exception {
        admin.createOrModifyTopics(TopicBuilder.name(round).partitions(2).replicas(1).build());
        for (int n = 1; n <= KitchenApp.ORDERS; n++) kafka.send(round, OrderApp.id(n), "{\"don\":\"" + OrderApp.id(n) + "\"}");
        kafka.flush();
        child("bep", round, env, 0);
        var cooked = log.of(round, "COOKED");
        long start = cooked.getFirst().at() - KitchenApp.WORK_MS;
        long arrived = log.of(round, "ARRIVED").getFirst().at();
        long given = log.of(round, "ASSIGNED").stream().filter(e -> e.who().equals("bep-2")).findFirst().orElseThrow().at();
        var effective = log.of(round, "CONFIG").stream().filter(e -> e.get("client").equals("ConsumerConfig"))
            .map(e -> Integer.parseInt(((Map<?, ?>) e.get("values")).get("max.poll.records").toString())).distinct().toList();
        var out = new LinkedHashMap<String, Object>();
        out.put("effective_max_poll_records", effective);
        out.put("biggest_poll", log.of(round, "POLLED").stream().mapToLong(e -> e.num("orders")).max().orElseThrow());
        out.put("helper_waited_ms", given - arrived);
        out.put("finished_ms", cooked.getLast().at() - start);
        out.put("per_kitchen", count(cooked.stream().map(EventLog.Event::who).toList()));
        out.put("cooked", cooked.size());
        out.put("distinct", cooked.stream().map(e -> e.get("order")).distinct().count());
        out.put("unused_lines", log.of(round, "UNUSED").stream().map(e -> e.get("level") + " " + e.get("message")).toList());
        out.put("warnings", log.of(round, "LOG").size());
        summary(round, out);
        check(effective.equals(List.of(expected)), round + ": giá trị có hiệu lực là " + expected);
        check(out.get("distinct").equals((long) KitchenApp.ORDERS), round + ": không sót đơn nào");
    }

    /** topicLimit = null: sổ không có con số riêng. */
    private void party(String round, String topicLimit, int told, int inBook) throws Exception {
        var topic = TopicBuilder.name(round).partitions(1).replicas(1);
        if (topicLimit != null) topic.config("max.message.bytes", topicLimit);
        admin.createOrModifyTopics(topic.build());
        describe(round);
        child("dat-mon", round, Map.of(), 20);
        orders(round, 20, told, inBook);
    }

    private void address(String round, int told, int inBook) throws Exception {
        admin.createOrModifyTopics(TopicBuilder.name(round).partitions(1).replicas(1).build());
        child("dat-mon", round, Map.of(), 4);
        orders(round, 4, told, inBook);
    }

    private void orders(String round, int total, int told, int inBook) {
        // Bếp đọc bằng consumer mặc định của Spring Boot, không nới gì.
        var props = new Properties();
        props.put("max.poll.records", "500");
        try (var reader = readers.createConsumer("doc-" + round, "doc-" + round, null, props)) {
            var book = List.of(new TopicPartition(round, 0));
            reader.assign(book);
            reader.seekToBeginning(book);
            long end = reader.endOffsets(book).get(book.getFirst());
            while (reader.position(book.getFirst()) < end) {
                for (var r : reader.poll(Duration.ofMillis(500))) {
                    log.add(System.currentTimeMillis(), round, "bep", "READ", "order", r.key(), "offset", r.offset(), "bytes", r.serializedValueSize());
                }
            }
        }
        var replies = log.of(round, "REPLIED");
        var said = replies.stream().filter(e -> e.get("reply").equals("da-nhan")).map(e -> e.get("order")).toList();
        var read = log.of(round, "READ").stream().map(e -> e.get("order")).toList();
        var lost = new ArrayList<>(said);
        lost.removeAll(read);
        var out = new LinkedHashMap<String, Object>();
        out.put("pressed", replies.size());
        out.put("told_received", said.size());
        out.put("told_error", replies.size() - said.size());
        out.put("in_book", read.size());
        out.put("told_received_but_lost", lost);
        out.put("reply_errors", replies.stream().map(e -> e.get("error")).filter(e -> e != null).distinct().toList());
        out.put("late_errors", log.of(round, "SENT_FAILED").stream().map(e -> e.get("error")).distinct().toList());
        summary(round, out);
        check(replies.size() == total && said.size() == told, round + ": " + told + " khách được báo đã nhận");
        check(read.size() == inBook, round + ": " + inBook + " đơn nằm trong sổ");
    }

    private void describe(String round) throws Exception {
        try (var client = AdminClient.create(admin.getConfigurationProperties())) {
            var topic = new ConfigResource(ConfigResource.Type.TOPIC, round);
            var broker = new ConfigResource(ConfigResource.Type.BROKER, "1");
            var all = client.describeConfigs(List.of(topic, broker), new DescribeConfigsOptions().includeSynonyms(true)).all().get(20, TimeUnit.SECONDS);
            entry(round, "topic", all.get(topic).get("max.message.bytes"));
            entry(round, "topic", all.get(topic).get("retention.ms"));
            entry(round, "broker", all.get(broker).get("message.max.bytes"));
        }
    }

    private void entry(String round, String who, ConfigEntry e) {
        log.add(System.currentTimeMillis(), round, who, "DESCRIBED", "name", e.name(), "value", e.value(), "source", e.source().toString(),
            "chain", e.synonyms().stream().map(s -> s.name() + "=" + s.value() + " " + s.source()).toList());
    }

    private void child(String profile, String round, Map<String, String> env, int orders) throws Exception {
        finish(start(profile, round, env, orders), round);
    }

    private Process start(String profile, String round, Map<String, String> env, int orders) throws Exception {
        Files.deleteIfExists(CHILD);
        var jar = System.getProperty("java.class.path").split(File.pathSeparator)[0];
        var builder = new ProcessBuilder("java", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8", "-jar", jar, "--spring.profiles.active=" + profile,
            "--spring.config.additional-location=file:settings/" + round + ".yml", "--lab.round=" + round, "--lab.orders=" + orders, "--lab.out=" + CHILD);
        builder.environment().putAll(env);
        Files.createDirectories(Path.of("artifacts/logs"));
        return builder.redirectErrorStream(true).redirectOutput(Path.of("artifacts/logs", round + ".log").toFile()).start();
    }

    private void finish(Process process, String round) throws Exception {
        try {
            check(process.waitFor(150, TimeUnit.SECONDS) && process.exitValue() == 0, round + ": ứng dụng con chạy xong");
        } finally {
            process.destroy();
        }
        log.load(CHILD);
        Files.delete(CHILD);
    }

    private void summary(String round, Map<String, Object> out) {
        summaries.put(round, out);
        System.out.println(round + " " + EventLog.json(out));
    }

    private static Map<String, Integer> count(List<String> names) {
        var out = new TreeMap<String, Integer>();
        for (var name : names) out.merge(name, 1, Integer::sum);
        return out;
    }

    private static void check(boolean ok, String what) {
        System.out.println((ok ? "PASS " : "FAIL ") + what);
        if (!ok) throw new IllegalStateException(what);
    }
}
