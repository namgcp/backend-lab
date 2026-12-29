package vn.backendlab.kafka;

import static vn.backendlab.kafka.Plan.KeyRule.*;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.NewPartitions;
import org.springframework.boot.SpringBootVersion;
import org.springframework.kafka.config.ConcurrentKafkaListenerContainerFactory;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.core.ProducerFactory;
import org.springframework.stereotype.Component;

/** Chín buổi trưa, mỗi buổi một topic mới ba partition. */
@Component
class KeysDemo {
    /** Khi nào thêm quyển thứ tư. */
    enum Grow { KHONG, NGAY, LAM_HET_ROI_THEM }

    /** Các buổi thêm quyển cho client hỏi lại số partition mỗi 2 giây; mặc định của Kafka là 5 phút. */
    private static final Map<String, Object> FAST_METADATA = Map.of("metadata.max.age.ms", 2000);
    private static final int GROW_AT_LINE = 360;

    private final EventLog log = new EventLog();
    private final Map<String, Object> summaries = new LinkedHashMap<>();
    private final ConcurrentKafkaListenerContainerFactory<String, String> kitchens;
    private final Map<String, Object> producer;
    private final KafkaAdmin admin;

    @SuppressWarnings("unchecked")
    KeysDemo(ConcurrentKafkaListenerContainerFactory<?, ?> kitchens, ProducerFactory<?, ?> producer, KafkaAdmin admin) {
        this.kitchens = (ConcurrentKafkaListenerContainerFactory<String, String>) kitchens;
        this.producer = producer.getConfigurationProperties();
        this.admin = admin;
    }

    void run() throws Exception {
        try {
            // a) Một đơn ba dòng, 40 dòng một giây, ba bếp làm được 60.
            noon("trong-mot-may", TRONG, 1, 3, Plan.threeLines(25, 1), Grow.KHONG);
            noon("trong-ba-may", TRONG, 3, 3, Plan.threeLines(25, 3), Grow.KHONG);
            noon("ma-don", MA_DON, 3, 3, Plan.threeLines(25, 3), Grow.KHONG);
            // b) Công ty đặt 100 suất trong 240.
            noon("cong-ty-ma-cong-ty", MA_CONG_TY, 1, 3, Plan.companyNoon(), Grow.KHONG);
            noon("cong-ty-ma-don", MA_DON, 1, 3, Plan.companyNoon(), Grow.KHONG);
            noon("cong-ty-theo-tang", CONG_TY_VA_TANG, 1, 3, Plan.companyNoon(), Grow.KHONG);
            // c) Quá tải (80 dòng một giây, ba bếp làm được 60), bốn bếp đứng sẵn.
            noon("giu-ba-quyen", MA_DON, 3, 4, Plan.threeLines(12.5, 3), Grow.KHONG);
            noon("them-quyen", MA_DON, 3, 4, Plan.threeLines(12.5, 3), Grow.NGAY);
            noon("lam-het-roi-them", MA_DON, 3, 4, Plan.threeLines(12.5, 3), Grow.LAM_HET_ROI_THEM);
        } finally {
            Files.createDirectories(Path.of("artifacts"));
            Files.writeString(Path.of("artifacts/keys-raw.json"), log.json());
        }
        var client = new Properties();
        try (var stream = org.apache.kafka.clients.producer.KafkaProducer.class.getResourceAsStream("/kafka/kafka-version.properties")) {
            client.load(stream);
        }
        String runtime = "java=" + Runtime.version().feature() + " boot=" + SpringBootVersion.getVersion() + " spring-kafka="
            + KafkaTemplate.class.getPackage().getImplementationVersion() + " kafka-clients=" + client.getProperty("version");
        Files.writeString(Path.of("artifacts/keys.json"), "{\"run\":\"spring-long03-keys-" + Instant.now() + "\",\"passed\":true,\"runtime\":\"" + runtime
            + "\",\"work_ms\":" + Kitchens.WORK_MS + ",\n\"rounds\":" + EventLog.json(summaries) + ",\n\"events\":" + log.json() + "}\n");
        System.out.println("ĐẠT, bằng chứng: artifacts/keys.json");
    }

    private void noon(String round, Plan.KeyRule rule, int servers, int cooks, List<Plan.Line> plan, Grow grow) throws Exception {
        var fast = round.equals("giu-ba-quyen") || grow != Grow.KHONG ? FAST_METADATA : Map.<String, Object>of();
        admin.createOrModifyTopics(TopicBuilder.name(round).partitions(3).replicas(1).build());
        try (var kitchen = new Kitchens(log, round, cooks, kitchens, fast);
             var app = new AppServers(log, round, rule, servers, producer, fast);
             var client = AdminClient.create(admin.getConfigurationProperties())) {
            until("chia quyển " + round, () -> kitchen.assigned() == 3);
            Thread.sleep(1500);  // Để nhóm bếp yên vị trước khi mở hàng.
            long start = System.nanoTime();
            long paused = 0;
            for (int i = 0; i < plan.size(); i++) {
                if (i == GROW_AT_LINE && grow != Grow.KHONG) {
                    long stop = System.nanoTime();
                    if (grow == Grow.LAM_HET_ROI_THEM) {
                        app.flush();
                        log.add(System.currentTimeMillis(), round, "chu-quan", "PAUSED");
                        until("làm hết sổ cũ", () -> kitchen.done.get() == app.sent);
                    }
                    client.createPartitions(Map.of(round, NewPartitions.increaseTo(4))).all().get(10, TimeUnit.SECONDS);
                    log.add(System.currentTimeMillis(), round, "chu-quan", "GROWN", "partitions", 4);
                    if (grow == Grow.LAM_HET_ROI_THEM) {
                        until("mọi bên thấy bốn quyển", () -> app.fewestKnownPartitions() == 4 && kitchen.assigned() == 4);
                        log.add(System.currentTimeMillis(), round, "chu-quan", "RESUMED");
                        paused = System.nanoTime() - stop;
                    }
                }
                long wait = start + paused + (long) (plan.get(i).atMs() * 1_000_000) - System.nanoTime();
                if (wait > 0) TimeUnit.NANOSECONDS.sleep(wait);
                app.send(plan.get(i));
            }
            app.flush();
            until("bếp làm hết " + round, () -> kitchen.done.get() >= plan.size());
            Thread.sleep(300);
            for (var order : kitchen.board.stillOpen()) log.add(System.currentTimeMillis(), round, "bang-don", "STILL_OPEN", "order", order);
        }
        var summary = Summary.of(log, round);
        summaries.put(round, summary);
        System.out.println(round + " " + EventLog.json(summary));
        check(log.of(round, "COOKED").size() == plan.size() && log.of(round, "COOKED").stream().map(e -> e.get("order") + "/" + e.get("action")).distinct().count() == plan.size(),
            round + ": mỗi dòng được làm đúng một lần");
        check(summary.get("log_out_of_order").equals(0), round + ": trong một quyển, dòng của cùng một đơn nằm đúng thứ tự khách bấm");
        if (rule != TRONG && grow != Grow.NGAY) check(summary.get("orders_wrong").equals(0), round + ": không đơn nào bị xử lý sai thứ tự");
    }

    private static void until(String what, BooleanSupplier done) throws InterruptedException {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(90);
        while (!done.getAsBoolean()) {
            if (System.nanoTime() > deadline) throw new IllegalStateException("Quá lâu: " + what);
            Thread.sleep(10);
        }
    }

    private static void check(boolean ok, String what) {
        System.out.println((ok ? "PASS " : "FAIL ") + what);
        if (!ok) throw new IllegalStateException(what);
    }
}
