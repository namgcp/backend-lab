package vn.backendlab.kafka;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;
import org.apache.kafka.clients.admin.DescribeConfigsOptions;
import org.apache.kafka.clients.admin.RecordsToDelete;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.common.TopicPartition;
import org.apache.kafka.common.config.ConfigResource;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.springframework.boot.SpringBootVersion;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.support.SendResult;
import org.springframework.stereotype.Component;

/** Chạy lần lượt các buổi. Mỗi buổi một quyển sổ mới, một tên nhóm mới; ca-1 mở, bị tắt hoặc bị giết, rồi ca-2 mở lại. */
@Component
@Profile("!bep")
class Director {
    private static final long WORK = 100;

    private final EventLog log;
    private final KafkaAdmin admin;
    private final KafkaTemplate<String, String> kafka;
    private final Books books;
    private final Map<String, Integer> sent = new LinkedHashMap<>();
    private final Map<String, Object> summaries = new LinkedHashMap<>();

    @SuppressWarnings("unchecked")
    Director(EventLog log, KafkaAdmin admin, KafkaTemplate<?, ?> kafka, Books books) {
        this.log = log;
        this.admin = admin;
        this.kafka = (KafkaTemplate<String, String>) kafka;
        this.books = books;
    }

    /** Một lần mở cửa bếp. */
    private final class Shift {
        final String round, who;
        final Path file;
        final Process process;

        Shift(String round, String who, String setting, long work, String... extra) throws Exception {
            this.round = round;
            this.who = who;
            file = Path.of("artifacts", round + "-" + who + ".events");
            Files.deleteIfExists(file);
            var jar = System.getProperty("java.class.path").split(File.pathSeparator)[0];
            var command = new java.util.ArrayList<>(List.of("java", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8", "-jar", jar, "--spring.profiles.active=bep",
                "--spring.config.additional-location=file:settings/" + setting + ".yml", "--lab.round=" + round, "--lab.shift=" + who, "--lab.work-ms=" + work, "--lab.out=" + file));
            command.addAll(List.of(extra));
            Files.createDirectories(Path.of("artifacts/logs"));
            log.add(round, who, "OPENED", "setting", setting, "committed", books.committed("bep-" + round, round));
            process = new ProcessBuilder(command).redirectErrorStream(true).redirectOutput(Path.of("artifacts/logs", round + "-" + who + ".log").toFile()).start();
        }

        List<EventLog.Event> seen() { return EventLog.read(file); }

        boolean has(String type) { return seen().stream().anyMatch(e -> e.type().equals(type)); }

        /** Đã được giao sổ (hoặc đã bỏ cuộc) và một giây không có gì mới. */
        void settle() throws Exception {
            until(round + " " + who + " được giao sổ", () -> !process.isAlive() || has("ASSIGNED") || has("CONSUMER_STOPPED"));
            quiet();
        }

        void quiet() throws Exception {
            int before = -1;
            for (long deadline = System.nanoTime() + 60_000_000_000L; ; ) {
                int now = seen().size();
                if (now == before) return;
                if (System.nanoTime() > deadline) throw new IllegalStateException(round + " " + who + " không chịu yên");
                before = now;
                Thread.sleep(1000);
            }
        }

        /** Đợi bếp bắt tay vào đơn này rồi gửi tín hiệu. kill: SIGKILL, mất điện. Không thì SIGTERM, tắt đàng hoàng. */
        void stopDuring(int order, boolean kill) throws Exception {
            until(round + " đơn " + order, () -> !process.isAlive() || seen().stream().anyMatch(e -> e.type().equals("START") && e.order() == order));
            stop(kill);
        }

        void stop(boolean kill) throws Exception {
            boolean alive = process.isAlive();
            check(alive || has("CONSUMER_STOPPED"), round + " " + who + ": bếp còn chạy tới lúc bị tắt");
            var signal = System.currentTimeMillis();
            if (kill) process.destroyForcibly(); else process.destroy();
            try {
                check(process.waitFor(60, TimeUnit.SECONDS), round + " " + who + ": tiến trình đã dừng");
            } finally {
                process.destroyForcibly();
            }
            log.addAll(seen());
            Files.delete(file);
            log.add(round, who, "CLOSED", "signal", !alive ? "tự thoát" : kill ? "SIGKILL" : "SIGTERM", "exit", process.exitValue(), "took_ms", System.currentTimeMillis() - signal,
                "committed", books.committed("bep-" + round, round));
        }
    }

    void run() throws Exception {
        long began = System.nanoTime();
        describe();

        // Mở trước cho hai buổi nghỉ dài: trong lúc chạy các buổi khác, Kafka tự xóa vị trí đã lưu.
        beforeHoliday("nghi-dai-earliest", "mac-dinh");
        beforeHoliday("nghi-dai-latest", "latest");

        // a) Mẻ mười đơn, đang nấu đơn thứ sáu của mẻ thứ hai (đơn 16) thì mất điện.
        powerCut("mat-dien-batch", "mac-dinh", 20, 16, true);
        powerCut("mat-dien-record", "record", 20, 16, true);
        powerCut("mat-dien-bao-sau", "bao-sau", 20, 16, true);
        powerCut("mat-dien-bao-truoc", "bao-truoc", 20, 16, true);
        powerCut("tat-dang-hoang", "mac-dinh", 20, 16, false);

        // b) 100 đơn, mất điện ở đơn 76. Ai lưu vị trí, và lưu lúc việc đã xong chưa?
        powerCut("tram-don-batch", "mac-dinh", 100, 76, true);
        powerCut("tram-don-auto", "auto", 100, 76, true);
        powerCut("tat-dang-hoang-auto", "auto", 100, 76, false);
        plainClose("client-tran-auto");
        powerCut("giao-viec-batch", "giao-viec", 100, 76, true);
        powerCut("giao-viec-auto", "giao-viec-auto", 100, 76, true);

        // c) Đơn 16 lần nào nấu cũng lỗi.
        failing("nem-loi", "mac-dinh");

        // d) auto.offset.reset: lúc nào mới có người ngó tới?
        closedBriefly("nghi-ngan-earliest", "mac-dinh");
        closedBriefly("nghi-ngan-latest", "latest");
        purged("don-so-earliest", "mac-dinh");
        purged("don-so-latest", "latest");
        purged("don-so-none", "none");
        newNameNone("ten-moi-none");
        firstDay("ngay-dau-spring", "latest");
        firstDay("ngay-dau-khong-ghi-cho", "latest-khong-ghi-cho");

        // a, lần nữa) Trả thời gian nhận ra bếp chết về mặc định 45 giây.
        powerCut("mat-dien-45-giay", "mac-dinh-45-giay", 20, 16, true);

        afterHoliday("nghi-dai-earliest", "mac-dinh");
        afterHoliday("nghi-dai-latest", "latest");

        expectations();
        var client = new Properties();
        try (var stream = KafkaProducer.class.getResourceAsStream("/kafka/kafka-version.properties")) { client.load(stream); }
        String runtime = "java=" + Runtime.version().feature() + " boot=" + SpringBootVersion.getVersion() + " spring-kafka="
            + KafkaTemplate.class.getPackage().getImplementationVersion() + " kafka-clients=" + client.getProperty("version");
        Files.writeString(Path.of("artifacts/resume.json"), "{\"run\":\"spring-long06-resume-" + Instant.now() + "\",\"passed\":true,\"runtime\":\"" + runtime
            + "\",\"work_ms\":" + WORK + ",\"took_s\":" + (System.nanoTime() - began) / 1_000_000_000 + ",\n\"rounds\":" + EventLog.json(summaries) + ",\n\"events\":" + log.json() + "}\n");
        System.out.println("ĐẠT, bằng chứng: artifacts/resume.json, " + (System.nanoTime() - began) / 1_000_000_000 + " giây");
    }

    private void powerCut(String round, String setting, int orders, int cutAt, boolean kill) throws Exception {
        book(round);
        send(round, orders);
        var first = new Shift(round, "ca-1", setting, WORK, "--lab.cut-at=" + cutAt, "--lab.cut-work-ms=" + (kill ? KitchenApp.UNFINISHED_MS : 500));
        first.stopDuring(cutAt, kill);
        send(round, 5);  // Khách vẫn đặt trong lúc bếp tắt.
        var second = new Shift(round, "ca-2", setting, 10);
        second.settle();
        second.stop(false);
        summary(round);
    }

    /** Kafka client trần, không qua Spring: tự lưu, đọc một mẻ rồi close() ngay, chưa tới 5 giây. */
    private void plainClose(String round) throws Exception {
        book(round);
        send(round, 10);
        var props = Map.<String, Object>of("bootstrap.servers", admin.getConfigurationProperties().get("bootstrap.servers"), "group.id", "bep-" + round, "auto.offset.reset", "earliest");
        int read = 0;
        try (var consumer = new KafkaConsumer<>(props, new StringDeserializer(), new StringDeserializer())) {
            consumer.subscribe(List.of(round));
            for (long deadline = System.nanoTime() + 20_000_000_000L; read < 10 && System.nanoTime() < deadline; ) read += consumer.poll(Duration.ofMillis(200)).count();
            log.add(round, "client-tran", "READ", "count", read, "committed", books.committed("bep-" + round, round));
        }
        log.add(round, "client-tran", "CLOSED", "signal", "close()", "committed", books.committed("bep-" + round, round));
        var out = new LinkedHashMap<String, Object>();
        out.put("read", read);
        out.put("committed_before_close", log.of(round, "READ").getFirst().get("committed"));
        out.put("committed_after_close", log.of(round, "CLOSED").getFirst().get("committed"));
        summaries.put(round, out);
        System.out.println(round + " " + EventLog.json(out));
    }

    private void failing(String round, String setting) throws Exception {
        book(round);
        send(round, 20);
        var only = new Shift(round, "ca-1", setting, WORK, "--lab.fail-at=16");
        only.settle();
        only.stop(false);
        summary(round);
    }

    /** Mở bếp trước, rồi 10 khách đặt, nấu xong, tắt đàng hoàng. */
    private void normalDay(String round, String setting) throws Exception {
        book(round);
        var first = new Shift(round, "ca-1", setting, 10);
        first.settle();
        send(round, 10);
        until(round + ": lưu tới 10", () -> Long.valueOf(10).equals(books.committed("bep-" + round, round)));
        first.stop(false);
    }

    private void reopen(String round, String setting) throws Exception {
        var second = new Shift(round, "ca-2", setting, 10);
        second.settle();
        send(round, 5);  // Bếp đã mở, khách mới đặt tiếp.
        second.quiet();
        second.stop(false);
        summary(round);
    }

    private void closedBriefly(String round, String setting) throws Exception {
        normalDay(round, setting);
        send(round, 10);
        reopen(round, setting);
    }

    private void beforeHoliday(String round, String setting) throws Exception {
        normalDay(round, setting);
        send(round, 10);
    }

    private void afterHoliday(String round, String setting) throws Exception {
        long closed = log.of(round, "CLOSED").getFirst().at();
        until(round + ": Kafka xóa vị trí đã lưu", () -> books.committed("bep-" + round, round) == null);
        log.add(round, "kafka", "POSITION_GONE", "seen_after_ms", System.currentTimeMillis() - closed);
        reopen(round, setting);
    }

    private void purged(String round, String setting) throws Exception {
        if (setting.equals("none")) {  // Tên mới mà "none" thì không mở nổi, nên ngày đầu dùng earliest.
            normalDay(round, "mac-dinh");
        } else {
            normalDay(round, setting);
        }
        send(round, 20);
        var book = new TopicPartition(round, 0);
        long low = books.client.deleteRecords(Map.of(book, RecordsToDelete.beforeOffset(20))).lowWatermarks().get(book).get(20, TimeUnit.SECONDS).lowWatermark();
        log.add(round, "kafka", "PURGED", "first_offset_left", low);
        reopen(round, setting);
    }

    private void newNameNone(String round) throws Exception {
        book(round);
        send(round, 10);
        var only = new Shift(round, "ca-1", "none", 10);
        only.settle();
        only.stop(false);
        summary(round);
    }

    /** Tên mới, "latest", mất điện ngay trong mẻ đầu tiên của đời nó. */
    private void firstDay(String round, String setting) throws Exception {
        book(round);
        var first = new Shift(round, "ca-1", setting, WORK, "--lab.cut-at=6", "--lab.cut-work-ms=" + KitchenApp.UNFINISHED_MS);
        first.settle();
        send(round, 10);
        first.stopDuring(6, true);
        reopen(round, setting);
    }

    private void book(String round) {
        admin.createOrModifyTopics(TopicBuilder.name(round).partitions(1).replicas(1).build());
    }

    /** Các đơn gửi cùng lúc, đi chung một chuyến (linger.ms trong application.yml), nên bếp thấy cả cụm chứ không lắt nhắt. */
    private void send(String round, int count) throws Exception {
        var trip = new LinkedHashMap<Integer, CompletableFuture<SendResult<String, String>>>();
        for (int i = 0; i < count; i++) {
            int order = sent.merge(round, 1, Integer::sum);
            trip.put(order, kafka.send(round, String.valueOf(order), "{\"don\":" + order + "}"));
        }
        for (var e : trip.entrySet()) {
            log.add(round, "khach", "SENT", "order", e.getKey(), "offset", e.getValue().get(20, TimeUnit.SECONDS).getRecordMetadata().offset());
        }
    }

    private void describe() throws Exception {
        var broker = new ConfigResource(ConfigResource.Type.BROKER, "1");
        var all = books.client.describeConfigs(List.of(broker), new DescribeConfigsOptions().includeSynonyms(true)).all().get(20, TimeUnit.SECONDS).get(broker);
        for (var name : List.of("offsets.retention.minutes", "offsets.retention.check.interval.ms", "log.retention.hours")) {
            var e = all.get(name);
            log.add("chung", "kafka", "DESCRIBED", "name", name, "value", e.value(), "source", e.source().toString(),
                "chain", e.synonyms().stream().map(s -> s.name() + "=" + s.value() + " " + s.source()).toList());
        }
    }

    private List<Integer> orders(String round, String who, String type) {
        return log.of(round, type).stream().filter(e -> e.who().equals(who)).map(EventLog.Event::order).toList();
    }

    private Tally tally(String round) {
        return new Tally(sent.get(round), orders(round, "ca-1", "DONE"), orders(round, "ca-2", "DONE"));
    }

    private void summary(String round) {
        var t = tally(round);
        var out = new LinkedHashMap<String, Object>();
        var closed = log.of(round, "CLOSED");
        out.put("sent", t.sent());
        out.put("first_shift_done", Tally.ranges(t.first()));
        out.put("committed_when_closed", closed.getFirst().get("committed"));
        out.put("committed_when_reopened", log.of(round, "OPENED").getLast().get("committed"));
        out.put("second_shift_first_order", orders(round, "ca-2", "START").stream().findFirst().orElse(null));
        out.put("second_shift_done", Tally.ranges(t.second()));
        out.put("cooked_twice", t.twice());
        out.put("never_cooked", t.never());
        out.put("committed_at_end", closed.getLast().get("committed"));
        var second = log.of(round, "ASSIGNED").stream().filter(e -> e.who().equals("ca-2")).findFirst();
        second.ifPresent(e -> out.put("second_shift_waited_ms", e.at() - log.of(round, "OPENED").getLast().at()));
        if (round.equals("nem-loi")) out.put("order_16_attempts", orders(round, "ca-1", "START").stream().filter(n -> n == 16).count());
        out.put("warn_or_error_lines", log.of(round, "LOG").size());
        summaries.put(round, out);
        System.out.println(round + " " + EventLog.json(out));
    }

    /** Những điều phải đúng ở mọi lượt. Vị trí auto commit lưu tới đâu thì tùy giờ, nên chỉ kiểm chiều hướng. */
    private void expectations() {
        expect("mat-dien-batch", 11, range(11, 15), List.of());
        expect("mat-dien-45-giay", 11, range(11, 15), List.of());
        expect("mat-dien-record", 16, List.of(), List.of());
        expect("mat-dien-bao-sau", 16, List.of(), List.of());
        expect("mat-dien-bao-truoc", 17, List.of(), List.of(16));
        expect("tat-dang-hoang", 21, List.of(), List.of());
        expect("tram-don-batch", 71, range(71, 75), List.of());
        check(tally("tram-don-auto").twice().size() > 5 && tally("tram-don-auto").never().isEmpty(), "auto: nấu lại nhiều hơn BATCH, không sót đơn nào");
        check(!tally("tat-dang-hoang-auto").twice().isEmpty(), "auto qua Spring: tắt đàng hoàng vẫn nấu lại");
        expect("giao-viec-batch", 101, List.of(), range(76, 100));
        expect("giao-viec-auto", 101, List.of(), range(76, 100));
        expect("nem-loi", null, List.of(), List.of(16));
        expect("nghi-ngan-earliest", 11, List.of(), List.of());
        expect("nghi-ngan-latest", 11, List.of(), List.of());
        expect("nghi-dai-earliest", 1, range(1, 10), List.of());
        expect("nghi-dai-latest", 21, List.of(), range(11, 20));
        expect("don-so-earliest", 21, List.of(), range(11, 20));
        expect("don-so-latest", 31, List.of(), range(11, 30));
        expect("don-so-none", null, List.of(), range(11, 35));
        expect("ten-moi-none", null, List.of(), range(1, 10));
        expect("ngay-dau-spring", 1, range(1, 5), List.of());
        expect("ngay-dau-khong-ghi-cho", 11, List.of(), range(6, 10));
    }

    private void expect(String round, Integer resumed, List<Integer> twice, List<Integer> never) {
        var t = tally(round);
        var first = orders(round, "ca-2", "START").stream().findFirst().orElse(null);
        boolean ok = java.util.Objects.equals(first, resumed) && t.twice().equals(twice) && t.never().equals(never);
        System.out.println((ok ? "PASS " : "FAIL ") + round + ": đọc tiếp từ đơn " + first + ", nấu hai lần [" + Tally.ranges(t.twice()) + "], không nấu [" + Tally.ranges(t.never()) + "]");
        check(ok, round);
    }

    private static List<Integer> range(int from, int to) { return java.util.stream.IntStream.rangeClosed(from, to).boxed().toList(); }

    private static void until(String what, BooleanSupplier done) throws InterruptedException {
        long deadline = System.nanoTime() + 120_000_000_000L;
        while (!done.getAsBoolean()) {
            if (System.nanoTime() > deadline) throw new IllegalStateException("Quá lâu: " + what);
            Thread.sleep(20);
        }
    }

    private static void check(boolean ok, String what) {
        if (!ok) throw new IllegalStateException(what);
    }
}
