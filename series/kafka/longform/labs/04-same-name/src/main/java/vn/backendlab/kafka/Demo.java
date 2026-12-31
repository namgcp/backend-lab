package vn.backendlab.kafka;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.TreeMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.ConsumerGroupDescription;
import org.apache.kafka.clients.admin.OffsetSpec;
import org.apache.kafka.clients.consumer.OffsetAndMetadata;
import org.apache.kafka.common.GroupState;
import org.apache.kafka.common.TopicPartition;
import org.apache.kafka.common.config.ConfigResource;
import org.springframework.boot.SpringBootVersion;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;
import vn.backendlab.kafka.Ledger.Row;

/** Người điều khiển: mở từng tiến trình, đợi chia partition xong, tắt, tua, và gom sự kiện. Mỗi cảnh một topic mới ba partition. */
@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "demo", matchIfMissing = true)
class Demo implements LabApplication.Job {
    private interface Check { boolean ok() throws Exception; }

    private final class App {
        final String round, who, group;
        final Process process;
        boolean stopped;

        App(String round, String who, String role, String group, Map<String, Object> env, String... args) throws IOException {
            this.round = round;
            this.who = who;
            this.group = group;
            var command = new ArrayList<>(List.of("java", "-Xmx160m", "-XX:TieredStopAtLevel=1", "-Dstdout.encoding=UTF-8", "-jar", "target/same-name-1.0.0.jar"));
            command.addAll(List.of(args));
            var builder = new ProcessBuilder(command).redirectErrorStream(true);
            builder.environment().put("LAB_ROLE", role);
            builder.environment().put("LAB_TOPIC", round);
            if (group != null) builder.environment().put("LAB_GROUP", group);
            env.forEach((k, v) -> builder.environment().put("LAB_" + k, v.toString()));
            log.add(round, who, "START", "role", role, "group", group == null ? "" : group);
            process = builder.start();
            apps.add(this);
            Thread.ofVirtual().start(() -> {
                try (var reader = new BufferedReader(new InputStreamReader(process.getInputStream(), StandardCharsets.UTF_8))) {
                    for (String line; (line = reader.readLine()) != null; ) if (!log.read(round, who, line)) System.err.println(round + "/" + who + ": " + line);
                } catch (IOException ignored) { }
            });
        }

        /** Tắt đàng hoàng (SIGTERM): Spring dừng listener, rời group rồi mới thoát. */
        void stop() throws Exception {
            if (stopped) return;
            stopped = true;
            log.add(round, who, "STOP");
            process.toHandle().destroy();
            if (!process.waitFor(30, TimeUnit.SECONDS)) throw new IllegalStateException(who + " không chịu tắt");
            log.add(round, who, "STOPPED");
        }

        void finish() throws Exception {
            if (!process.waitFor(180, TimeUnit.SECONDS) || process.exitValue() != 0) throw new IllegalStateException(who + " không hoàn tất");
        }

        int count(String event) {
            return (int) log.of(round, who, event).stream().filter(e -> e.who().equals(who)).count();
        }
    }

    private final EventLog log = new EventLog();
    private final List<App> apps = new CopyOnWriteArrayList<>();
    private final Map<String, Object> rounds = new LinkedHashMap<>();
    private final KafkaAdmin kafkaAdmin;
    private AdminClient admin;

    Demo(KafkaAdmin kafkaAdmin) {
        this.kafkaAdmin = kafkaAdmin;
    }

    @Override
    public void run() throws Exception {
        long began = System.currentTimeMillis();
        try (var client = AdminClient.create(kafkaAdmin.getConfigurationProperties())) {
            admin = client;
            catchUp("khong-ai-doc-lai", false);
            catchUp("co-nguoi-doc-lai", true);
            sameName();
            pullKitchenBack();
            redoPoints();
            for (int i = 1; i <= 5; i++) joining("vao-dan-" + i);
            for (int i = 1; i <= 2; i++) joining("vao-dan-moi-" + i, "--spring.kafka.consumer.properties.group.protocol=consumer");
            month();
        } finally {
            apps.forEach(a -> a.process.toHandle().destroy());
            Files.createDirectories(Path.of("artifacts"));
            Files.writeString(Path.of("artifacts/replay-raw.json"), log.json());
        }
        var version = new Properties();
        try (var stream = AdminClient.class.getResourceAsStream("/kafka/kafka-version.properties")) {
            version.load(stream);
        }
        String runtime = "java=" + Runtime.version().feature() + " boot=" + SpringBootVersion.getVersion() + " spring-kafka="
            + KafkaTemplate.class.getPackage().getImplementationVersion() + " kafka-clients=" + version.getProperty("version");
        Files.writeString(Path.of("artifacts/replay.json"), "{\"run\":\"spring-long04-replay-" + Instant.now() + "\",\"passed\":true,\"runtime\":\"" + runtime
            + "\",\"seconds\":" + (System.currentTimeMillis() - began) / 1000 + ",\n\"rounds\":" + EventLog.json(rounds) + ",\n\"events\":" + log.json() + "}\n");
        System.out.println("ĐẠT, bằng chứng: artifacts/replay.json");
    }

    // ---- a) Nhóm mới đọc lại 3000 đơn cũ trong lúc ba bếp đang nấu 480 đơn của buổi tối.

    private void catchUp(String round, boolean replay) throws Exception {
        topic(round, Map.of());
        String kitchen = "bep-" + round;
        new App(round, "khach-cu", "customers", null, Map.of("FIRST", 1, "LAST", 3000)).finish();
        var before = new App(round, "don-cu", "kitchen", kitchen, Map.of("WORK_MS", 0));
        until("nấu hết đơn cũ", () -> before.count("COOKED") >= 3000);
        before.stop();
        var cooks = kitchens(round, kitchen, 3);
        settle(round, kitchen, cooks);
        App points = replay ? new App(round, "tich-diem", "points", "tich-diem-" + round, Map.of("WORK_MS", 1)) : null;
        var customers = new App(round, "khach", "customers", null, Map.of("FIRST", 3001, "LAST", 3480, "GAP_MS", 25));
        customers.finish();
        until("bếp nấu hết", () -> log.of(round, "bep-", "COOKED").size() >= 480);
        if (replay) until("tích điểm đọc hết", () -> points.count("POINT") >= 3480);
        quiet();
        long opened = log.of(round, "khach", "SENT").stream().filter(e -> e.who().equals("khach")).mapToLong(EventLog.Event::at).min().orElseThrow();
        int changes = (int) log.of(round, "bep-", "REVOKED").stream().filter(e -> e.at() >= opened).count();
        stopAll(round);
        var out = new LinkedHashMap<String, Object>();
        out.put("evening_cooked", log.of(round, "bep-", "COOKED").size());
        out.put("evening_distinct", distinct(round, "bep-", "COOKED"));
        out.put("kitchen_revoked_during_evening", changes);
        out.put("points_read", log.of(round, "tich-diem", "POINT").size());
        out.put("points_distinct", distinct(round, "tich-diem", "POINT"));
        done(round, out);
        check(out.get("evening_cooked").equals(480) && out.get("evening_distinct").equals(480L), round + ": bếp nấu đủ 480 đơn buổi tối, mỗi đơn một lần");
        check(changes == 0, round + ": trong buổi tối bếp không phải chia lại partition");
        if (replay) check(out.get("points_distinct").equals(3480L), round + ": nhóm mới đọc đủ cả đơn cũ lẫn đơn mới");
    }

    // ---- b) Ứng dụng tích điểm chép nguyên cấu hình của bếp, kể cả tên nhóm.

    private void sameName() throws Exception {
        String round = "trung-ten", kitchen = "bep-" + round;
        topic(round, Map.of());
        var cooks = kitchens(round, kitchen, 2);
        settle(round, kitchen, cooks);
        new App(round, "khach-trua", "customers", null, Map.of("FIRST", 1, "LAST", 240, "GAP_MS", 40)).finish();
        until("bếp nấu xong buổi trưa", () -> log.of(round, "bep-", "COOKED").size() >= 240);

        var wrong = new App(round, "tich-diem-trung-ten", "points", kitchen, Map.of("WORK_MS", 0));
        settle(round, kitchen, List.of(cooks.get(0), cooks.get(1), wrong));
        new App(round, "khach-toi", "customers", null, Map.of("FIRST", 241, "LAST", 480, "GAP_MS", 40)).finish();
        until("đơn buổi tối có người đọc hết", () -> log.of(round, "bep-", "COOKED").size() + wrong.count("POINT") >= 480);
        quiet();
        wrong.stop();
        settle(round, kitchen, cooks);
        new App(round, "khach-khuya", "customers", null, Map.of("FIRST", 481, "LAST", 510, "GAP_MS", 40)).finish();
        until("bếp nấu xong đơn khuya", () -> log.of(round, "bep-", "COOKED").size() + wrong.count("POINT") >= 510);
        Thread.sleep(5000);  // Cho bếp cơ hội quay lại nấu các đơn bị lấy mất.

        var right = new App(round, "tich-diem-ten-rieng", "points", "tich-diem-" + round, Map.of("WORK_MS", 0));
        until("tên riêng đọc hết", () -> right.count("POINT") >= 510);
        quiet();
        stopAll(round);
        var out = new LinkedHashMap<String, Object>();
        var cooked = log.of(round, "bep-", "COOKED").stream().map(e -> e.get("order")).distinct().toList();
        var taken = log.of(round, "tich-diem-trung-ten", "POINT").stream().map(e -> e.get("order")).distinct().toList();
        out.put("orders", 510);
        out.put("cooked", cooked.size());
        out.put("same_name_points_read", taken.size());
        out.put("same_name_points_read_from_noon", taken.stream().filter(o -> o.toString().compareTo("DT-0240") <= 0).count());
        out.put("read_by_both", taken.stream().filter(cooked::contains).count());
        out.put("never_cooked", 510 - cooked.size());
        out.put("own_name_points_read", distinct(round, "tich-diem-ten-rieng", "POINT"));
        done(round, out);
        check(out.get("read_by_both").equals(0L) && cooked.size() + taken.size() == 510, "trùng tên: mỗi đơn chỉ một trong hai ứng dụng nhận được");
        check(!taken.isEmpty() && out.get("same_name_points_read_from_noon").equals(0L), "trùng tên: tích điểm không thấy đơn nào của buổi trưa");
        check(out.get("own_name_points_read").equals(510L), "tên riêng: tích điểm đọc đủ 510 đơn");
    }

    // ---- b2) Kéo dải đánh dấu của chính bếp về đầu sổ: lúc bếp đang mở, rồi lúc bếp đã tắt.

    private void pullKitchenBack() throws Exception {
        String round = "keo-dai-cua-bep", group = "bep-" + round;
        topic(round, Map.of());
        var cooks = kitchens(round, group, 2);
        settle(round, group, cooks);
        new App(round, "khach", "customers", null, Map.of("FIRST", 1, "LAST", 240, "GAP_MS", 40)).finish();
        until("bếp nấu xong", () -> log.of(round, "bep-", "COOKED").size() >= 240);
        quiet();
        var start = offsets(round, OffsetSpec.earliest());
        reset(round, group, start, 0);
        Thread.sleep(3000);
        int whileOpen = log.of(round, "bep-", "COOKED").size() - 240;
        for (var cook : cooks) cook.stop();
        reset(round, group, start, 0);
        var again = List.of(new App(round, "bep-1b", "kitchen", group, Map.of()), new App(round, "bep-2b", "kitchen", group, Map.of()));
        until("bếp nấu lại", () -> log.of(round, "bep-", "COOKED").size() >= 480);
        quiet();
        stopAll(round);
        var out = new LinkedHashMap<String, Object>();
        out.put("orders", 240);
        out.put("reset_refused_while_open", log.of(round, "demo", "RESET_REFUSED").size());
        out.put("cooked_again_while_open", whileOpen);
        out.put("reset_accepted_when_closed", log.of(round, "demo", "RESET").size());
        out.put("cooked_again_after_reopen", again.stream().mapToInt(a -> a.count("COOKED")).sum());
        out.put("cooked_distinct", distinct(round, "bep-", "COOKED"));
        done(round, out);
        check(out.get("reset_refused_while_open").equals(1) && whileOpen == 0, "bếp đang mở: Kafka không cho dời dải đánh dấu");
        check(out.get("cooked_again_after_reopen").equals(240), "bếp tắt rồi dời, mở lại: nấu lại đủ 240 đơn");
    }

    // ---- d) Bản lỗi quên cộng điểm cho bún chả. Sửa bằng cách tính lại từ một mốc giờ.

    private void redoPoints() throws Exception {
        String round = "tinh-lai", group = "tich-diem-" + round;
        topic(round, Map.of());
        var good = new App(round, "ban-dung", "points", group, Map.of("WORK_MS", 0, "SMS", true));
        settle(round, group, List.of(good));
        var customers = new App(round, "khach", "customers", null, Map.of("FIRST", 1, "LAST", 600, "GAP_MS", 40));
        until("bản đúng chạy được một lúc", () -> good.count("POINT") >= 240);
        long swapped = System.currentTimeMillis();
        good.stop();
        var bad = new App(round, "ban-loi", "points", group, Map.of("WORK_MS", 0, "SMS", true, "VERSION", "loi"));
        until("bản lỗi cầm partition", () -> bad.count("ASSIGNED") > 0);
        long up = log.of(round, "ban-loi", "ASSIGNED").getFirst().at();
        log.add(round, "demo", "MARKS", "stop_old_at", swapped, "new_up_at", up);
        customers.finish();
        until("sổ điểm đủ 600 dòng", () -> good.count("POINT") + bad.count("POINT") >= 600);
        quiet();
        long from = swapped - 1000;
        var target = offsetsAt(round, from);
        reset(round, group, target, from);  // Bản lỗi còn đang chạy.
        bad.stop();

        // Tính riêng: tên khác, sổ điểm khác, không nhắn tin.
        side(round, "tinh-rieng", from);
        side(round, "tinh-rieng-moc-muon", up);
        side(round, "tinh-rieng-tu-dau", -1);

        // Tua ngay tại chỗ: đúng tên nhóm, đúng sổ điểm, tin nhắn vẫn bật.
        reset(round, group, target, from);
        var again = new App(round, "tua-tai-cho", "points", group, Map.of("WORK_MS", 0, "SMS", true));
        long expect = lines(round) - target.values().stream().mapToLong(Long::longValue).sum();
        until("tua tại chỗ đọc hết", () -> again.count("POINT") >= expect);
        quiet();
        stopAll(round);

        var truth = new ArrayList<Row>();
        for (int n = 1; n <= 600; n++) truth.add(new Row(Orders.id(n), Orders.order(n).customer(), 1));
        var right = Ledger.totals(truth);
        var main = rows(round, "ban-dung");
        main.addAll(rows(round, "ban-loi"));
        var piled = new ArrayList<>(main);
        piled.addAll(rows(round, "tua-tai-cho"));
        var out = new LinkedHashMap<String, Object>();
        out.put("orders", 600);
        out.put("customers", right.size());
        out.put("read_by_good", good.count("POINT"));
        out.put("read_by_bad", bad.count("POINT"));
        out.put("orders_without_point", main.stream().filter(r -> r.points() == 0).count());
        out.put("customers_wrong_before", Ledger.wrong(right, Ledger.totals(main)));
        out.put("sms_before", log.of(round, "ban-", "SMS").size());
        for (var name : List.of("tinh-rieng", "tinh-rieng-moc-muon", "tinh-rieng-tu-dau")) {
            var redone = rows(round, name);
            out.put(name + "_read", redone.size());
            out.put(name + "_customers_wrong", Ledger.wrong(right, Ledger.totals(Ledger.swap(main, redone))));
            out.put(name + "_sms", log.of(round, name, "SMS").stream().filter(e -> e.who().equals(name)).count());
        }
        out.put("in_place_read", again.count("POINT"));
        out.put("in_place_customers_wrong", Ledger.wrong(right, Ledger.totals(piled)));
        out.put("in_place_points_total", piled.stream().mapToLong(Row::points).sum());
        out.put("in_place_sms", again.count("SMS"));
        var told = log.of(round, "ban-", "SMS").stream().map(e -> e.get("order")).toList();
        out.put("in_place_sms_second_time", log.of(round, "tua-tai-cho", "SMS").stream().filter(e -> told.contains(e.get("order"))).count());
        out.put("reset_refused_while_running", log.of(round, "demo", "RESET_REFUSED").size());
        done(round, out);
        check(out.get("tinh-rieng_customers_wrong").equals(0L) && out.get("tinh-rieng-tu-dau_customers_wrong").equals(0L), "tính riêng rồi thay: khách nào cũng đúng điểm");
        check(out.get("tinh-rieng_sms").equals(0L), "tính riêng: không gửi tin nhắn nào");
        check((long) out.get("in_place_customers_wrong") > 0, "tua tại chỗ: có khách bị sai điểm");
    }

    private void side(String round, String who, long from) throws Exception {
        var app = new App(round, who, "points", "tich-diem-" + who, Map.of("WORK_MS", 0, "LEDGER", "nhap", "FROM_MS", from));
        long expect = lines(round) - (from < 0 ? 0 : offsetsAt(round, from).values().stream().mapToLong(Long::longValue).sum());
        until(who + " đọc hết", () -> app.count("POINT") >= expect);
        quiet();
        app.stop();
    }

    private List<Row> rows(String round, String who) {
        return new ArrayList<>(log.of(round, who, "POINT").stream().filter(e -> e.who().equals(who))
            .map(e -> new Row((String) e.get("order"), (String) e.get("customer"), e.num("points"))).toList());
    }

    /** Dời dải đánh dấu của cả nhóm, như kafka-consumer-groups --reset-offsets --to-datetime. */
    private void reset(String round, String group, Map<TopicPartition, Long> target, long from) throws Exception {
        var to = new HashMap<TopicPartition, OffsetAndMetadata>();
        target.forEach((p, offset) -> to.put(p, new OffsetAndMetadata(offset)));
        var named = new TreeMap<String, Object>();
        target.forEach((p, offset) -> named.put("" + p.partition(), offset));
        try {
            admin.alterConsumerGroupOffsets(group, to).all().get(20, TimeUnit.SECONDS);
            if (from > 0) log.add(round, "demo", "RESET", "group", group, "from_at", from, "offsets", named);
            else log.add(round, "demo", "RESET", "group", group, "offsets", named);
        } catch (ExecutionException refused) {
            log.add(round, "demo", "RESET_REFUSED", "group", group, "error", refused.getCause().getClass().getSimpleName(), "message", refused.getCause().getMessage());
        }
    }

    // ---- c) Một tới bốn bếp lần lượt vào nhóm, rồi một bếp đang có việc nghỉ.

    private void joining(String round, String... args) throws Exception {
        String group = "bep-" + round;
        topic(round, Map.of());
        var cooks = new ArrayList<App>();
        App customers = null;
        for (int i = 1; i <= 4; i++) {
            cooks.add(new App(round, "bep-" + i, "kitchen", group, Map.of(), args));
            settle(round, group, cooks);
            if (i == 1) customers = new App(round, "khach", "customers", null, Map.of("FIRST", 1, "LAST", 500, "GAP_MS", 70));
        }
        var leaver = cooks.stream().filter(c -> !holding(c).isEmpty()).findFirst().orElseThrow();
        leaver.stop();
        cooks.remove(leaver);
        settle(round, group, cooks);
        customers.finish();
        until("bếp nấu hết", () -> distinct(round, "bep-", "COOKED") >= 500);
        quiet();
        stopAll(round);
        var out = new LinkedHashMap<String, Object>();
        out.put("steps", log.of(round, "demo", "SNAPSHOT").stream().map(e -> e.get("holding")).toList());
        out.put("assignor", log.of(round, "demo", "SNAPSHOT").stream().map(e -> e.get("assignor")).distinct().toList());
        out.put("group_type", log.of(round, "demo", "SNAPSHOT").stream().map(e -> e.get("type")).distinct().toList());
        out.put("left", leaver.who);
        out.put("cooked", log.of(round, "bep-", "COOKED").size());
        out.put("cooked_distinct", distinct(round, "bep-", "COOKED"));
        done(round, out);
        check(out.get("cooked_distinct").equals(500L), round + ": không sót đơn nào");
    }

    // ---- e) Sổ một tháng (giờ ghi giả) nhưng Kafka chỉ giữ bảy ngày.

    private void month() throws Exception {
        String round = "mot-thang";
        topic(round, Map.of("segment.ms", "" + TimeUnit.HOURS.toMillis(12)));
        var resource = new ConfigResource(ConfigResource.Type.TOPIC, round);
        var config = admin.describeConfigs(List.of(resource)).all().get().get(resource);
        for (var name : List.of("retention.ms", "segment.ms"))
            log.add(round, "demo", "TOPIC_CONFIG", "name", name, "value", config.get(name).value(), "source", config.get(name).source().toString());
        new App(round, "khach", "customers", null, Map.of("FIRST", 1, "LAST", 600, "DAYS", 30)).finish();
        long[] seen = {0, System.nanoTime()};
        until("Kafka dọn sổ cũ", () -> {
            long first = offsets(round, OffsetSpec.earliest()).values().stream().mapToLong(Long::longValue).sum();
            if (first != seen[0]) { seen[0] = first; seen[1] = System.nanoTime(); }
            return first > 0 && System.nanoTime() - seen[1] > TimeUnit.SECONDS.toNanos(8);
        });
        var named = new TreeMap<String, Object>();
        offsets(round, OffsetSpec.earliest()).forEach((p, o) -> named.put("" + p.partition(), o));
        log.add(round, "demo", "CLEANED", "first_offsets", named, "removed", seen[0]);
        long left = lines(round) - seen[0];
        for (var who : List.of("doc-tu-dau", "doc-tu-30-ngay-truoc")) {
            long from = who.equals("doc-tu-dau") ? -1 : System.currentTimeMillis() - 30 * Customers.DAY;
            var app = new App(round, who, "points", who, Map.of("WORK_MS", 0, "LEDGER", "thang", "FROM_MS", from));
            until(who, () -> app.count("POINT") >= left);
            quiet();
            app.stop();
        }
        var out = new LinkedHashMap<String, Object>();
        out.put("written", 600);
        out.put("removed", seen[0]);
        for (var who : List.of("doc-tu-dau", "doc-tu-30-ngay-truoc")) {
            var ages = new TreeMap<Long, Integer>();
            var sent = new HashMap<Object, Long>();
            log.of(round, "khach", "SENT").forEach(e -> sent.put(e.get("order"), e.num("days_ago")));
            log.of(round, who, "POINT").forEach(e -> ages.merge(sent.get(e.get("order")), 1, Integer::sum));
            out.put(who + "_read", log.of(round, who, "POINT").size());
            out.put(who + "_by_days_ago", ages);
        }
        done(round, out);
        check(seen[0] > 0 && out.get("doc-tu-dau_read").equals((int) left), "sổ một tháng: nhóm mới chỉ đọc được phần còn giữ");
    }

    // ---- Việc chung

    private void topic(String name, Map<String, String> config) {
        kafkaAdmin.createOrModifyTopics(TopicBuilder.name(name).partitions(3).replicas(1).configs(config).build());
    }

    private List<App> kitchens(String round, String group, int count) throws IOException {
        var out = new ArrayList<App>();
        for (int i = 1; i <= count; i++) out.add(new App(round, "bep-" + i, "kitchen", group, Map.of()));
        return out;
    }

    private Map<TopicPartition, Long> offsets(String topic, OffsetSpec spec) throws Exception {
        var ask = new HashMap<TopicPartition, OffsetSpec>();
        for (int p = 0; p < 3; p++) ask.put(new TopicPartition(topic, p), spec);
        var out = new HashMap<TopicPartition, Long>();
        for (var e : admin.listOffsets(ask).all().get(20, TimeUnit.SECONDS).entrySet()) out.put(e.getKey(), e.getValue().offset());
        return out;
    }

    /** Dòng đầu tiên có giờ ghi từ mốc trở đi, ở mỗi partition. Không có thì lấy cuối sổ. */
    private Map<TopicPartition, Long> offsetsAt(String topic, long time) throws Exception {
        var out = offsets(topic, OffsetSpec.forTimestamp(time));
        var ends = offsets(topic, OffsetSpec.latest());
        out.replaceAll((p, offset) -> offset < 0 ? ends.get(p) : offset);
        return out;
    }

    private long lines(String topic) throws Exception {
        return offsets(topic, OffsetSpec.latest()).values().stream().mapToLong(Long::longValue).sum();
    }

    /** Partition mà tiến trình tự báo là đang cầm. */
    private List<Long> holding(App app) {
        var changes = last(app);
        return changes == null ? List.of() : changes.list("holding");
    }

    private EventLog.Event last(App app) {
        EventLog.Event out = null;
        for (var type : List.of("ASSIGNED", "REVOKED", "LOST"))
            for (var e : log.of(app.round, app.who, type)) if (e.who().equals(app.who) && (out == null || e.at() >= out.at())) out = e;
        return out;
    }

    /** Đợi nhóm có đúng các thành viên này, chia xong, và yên hai giây. Rồi hỏi broker và ghi lại ai cầm gì. */
    private void settle(String round, String group, List<App> members) throws Exception {
        long[] calm = {System.nanoTime()};
        String[] before = {""};
        ConsumerGroupDescription[] now = {null};
        until("chia partition cho " + group, () -> {
            try {
                now[0] = admin.describeConsumerGroups(List.of(group)).all().get(20, TimeUnit.SECONDS).get(group);
            } catch (ExecutionException notYet) {
                return false;
            }
            var seen = members.stream().map(this::holding).toList();
            String state = now[0].groupState() + " " + now[0].members() + seen;
            if (!state.equals(before[0])) { before[0] = state; calm[0] = System.nanoTime(); }
            return now[0].groupState() == GroupState.STABLE && now[0].members().size() == members.size()
                && seen.stream().mapToInt(List::size).sum() == 3 && System.nanoTime() - calm[0] > TimeUnit.SECONDS.toNanos(2);
        });
        var holding = new LinkedHashMap<String, Object>();
        members.forEach(m -> holding.put(m.who, holding(m)));
        var broker = now[0].members().stream().map(m -> m.assignment().topicPartitions().stream().map(p -> (long) p.partition()).sorted().toList())
            .map(Object::toString).sorted().toList();
        check(broker.equals(holding.values().stream().map(Object::toString).sorted().toList()), round + ": bếp và broker nói giống nhau, " + holding);
        log.add(round, "demo", "SNAPSHOT", "members", members.size(), "holding", holding, "type", now[0].type().toString(), "assignor", now[0].partitionAssignor());
    }

    private void quiet() throws InterruptedException {
        Thread.sleep(1500);
    }

    private void stopAll(String round) throws Exception {
        for (var app : apps) if (app.round.equals(round) && app.process.isAlive()) app.stop();
    }

    private long distinct(String round, String who, String type) {
        return log.of(round, who, type).stream().map(e -> e.get("order")).distinct().count();
    }

    private void done(String round, Map<String, Object> summary) {
        rounds.put(round, summary);
        System.out.println(round + " " + EventLog.json(summary));
    }

    private static void until(String what, Check done) throws Exception {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(150);
        while (!done.ok()) {
            if (System.nanoTime() > deadline) throw new IllegalStateException("Quá lâu: " + what);
            Thread.sleep(50);
        }
    }

    private static void check(boolean ok, String what) {
        System.out.println((ok ? "PASS " : "FAIL ") + what);
        if (!ok) throw new IllegalStateException(what);
    }
}
