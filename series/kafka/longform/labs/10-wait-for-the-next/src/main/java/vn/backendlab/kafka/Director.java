package vn.backendlab.kafka;

import java.lang.management.ManagementFactory;
import java.net.InetSocketAddress;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.TreeMap;
import java.util.concurrent.Callable;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.locks.LockSupport;
import java.util.function.IntFunction;
import java.util.stream.IntStream;
import org.apache.kafka.clients.admin.Admin;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.clients.admin.OffsetSpec;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.common.TopicPartition;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.SpringBootVersion;
import org.springframework.boot.WebApplicationType;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

/**
 * Mỗi buổi là một ứng dụng Spring Boot với một producer và một tệp settings/. Mỗi lượt đo của buổi ghi vào một topic mới.
 * Các buổi đông khách chạy lần lượt, thứ tự đổi sau mỗi lượt đo; các buổi vắng khách chạy song song vì chúng gần như không làm gì.
 */
@Component
@Profile("!quan")
class Director {
    /** Đường dài giả lập: mỗi chiều giữ thêm 20 ms, đi về 40 ms. */
    static final double ONE_WAY_MS = 20;
    private final EventLog log = new EventLog();
    private final LogTap tap = new LogTap(log);
    private final KafkaAdmin admin;
    private final String only;
    private final List<Map<String, Object>> laps = Collections.synchronizedList(new ArrayList<>());
    private Road far, near;
    private boolean passed;

    Director(KafkaAdmin admin, @Value("${lab.only:}") String only) {
        this.admin = admin;
        this.only = only;
    }

    void run() throws Exception {
        long began = System.nanoTime();
        far = new Road(20000, ONE_WAY_MS, new InetSocketAddress("kafka", 19000));
        near = new Road(20001, 0, new InetSocketAddress("kafka", 19001));
        try {
            stage("khoi-dong", this::rehearse);
            stage("vang", this::quietNight);
            stage("nhap", this::allAtOnce);
            stage("dong", this::rush);
            stage("ngay", this::wholeDay);
            stage("quyen", this::manyBooks);
            stage("nen", this::compression);
            stage("mo-cua", this::coldStart);
            if (only.isEmpty()) expectations();
            passed = true;
        } finally {
            write(began);
            far.close();
            near.close();
        }
        System.out.println("ĐẠT, bằng chứng: artifacts/trips.json, " + (System.nanoTime() - began) / 1_000_000_000 + " giây");
    }

    interface Stage { void play() throws Exception; }

    private void stage(String name, Stage stage) throws Exception {
        if (!only.isEmpty() && !name.equals("khoi-dong") && !Arrays.asList(only.split(",")).contains(name)) return;
        long began = System.nanoTime();
        stage.play();
        System.out.println("== " + name + " " + (System.nanoTime() - began) / 1_000_000 + " ms");
    }

    // ---------------------------------------------------------------- các buổi

    /** Cho máy ảo Java nóng lên. Không tính số nào ở đây. */
    private void rehearse() throws Exception {
        try (var app = new App("tap-duot", "mac-dinh", near, 1, 3)) {
            for (int lap = 1; lap <= 3; lap++) app.paced(lap, 3000, 200, Orders::order, false);
        }
        laps.clear();
        log.clear();
        log.add("chung", "dao-dien", "ROAD", "far_one_way_ms", ONE_WAY_MS, "near_one_way_ms", 0);
    }

    /**
     * Khuya: hai mươi khách, cứ một phần tư giây một người, ba lượt đo.
     * Chạy song song, bằng ứng dụng khác: hai trăm đơn đặt trước, một người nhập, gửi một đơn, đợi trả lời, rồi mới gửi đơn kế.
     */
    private void quietNight() throws Exception {
        try (var apps = new Apps()) {
            apps.open("vang-0", "doi-0", far, 1, 3);
            apps.open("vang-5", "mac-dinh", far, 1, 3);
            apps.open("vang-100", "doi-100", far, 1, 3);
            apps.open("gan-vang-0", "doi-0", near, 1, 3);
            apps.open("gan-vang-5", "mac-dinh", near, 1, 3);
            try (var desk = new Apps(); var hand = Executors.newSingleThreadExecutor()) {
                desk.open("nhap-0", "doi-0", far, 1, 1);
                desk.open("nhap-5", "mac-dinh", far, 1, 1);
                desk.open("nhap-100", "doi-100", far, 1, 1);
                var typing = hand.submit((Callable<Void>) () -> { desk.together(1, (app, n) -> app.waitEach(n, 200)); return null; });
                for (int lap = 1; lap <= 3; lap++) apps.together(lap, (app, n) -> app.paced(n, 20, 250_000, Orders::order, false));
                typing.get();
            }
        }
    }

    /** Giờ đông: một nghìn khách trong một giây. */
    private void rush() throws Exception {
        try (var apps = new Apps()) {
            apps.open("dong-0", "doi-0", far, 1, 4);
            apps.open("dong-5", "mac-dinh", far, 1, 4);
            apps.open("dong-100", "doi-100", far, 1, 4);
            apps.open("gan-dong-0", "doi-0", near, 1, 4);
            apps.open("gan-dong-5", "mac-dinh", near, 1, 4);
            for (int lap = 1; lap <= 4; lap++) apps.inTurn(lap, (app, n) -> app.paced(n, 1000, 1000, Orders::order, false));
        }
        try (var app = new App("dong-khong-gom", "khong-gom", far, 1, 2)) {
            for (int lap = 1; lap <= 2; lap++) app.paced(lap, 1000, 1000, Orders::order, false);
        }
    }

    /** Trọn một ngày thu nhỏ: một nghìn khách buổi trưa, rồi mười khách khuya, cách nhau sáu phần mười giây. */
    private void wholeDay() throws Exception {
        try (var apps = new Apps()) {
            apps.open("ngay-5", "mac-dinh", far, 1, 3);
            apps.open("ngay-500", "doi-500", far, 1, 3);
            for (int lap = 1; lap <= 3; lap++) apps.staggered(lap, 1600, (app, n) -> app.day(n, 1000, 10, 600_000));
        }
    }

    /** Cũng hai trăm đơn đó, nhưng gửi hết rồi mới đợi. */
    private void allAtOnce() throws Exception {
        try (var app = new App("nhap-mot-luot", "mac-dinh", far, 1, 3)) {
            for (int lap = 1; lap <= 3; lap++) app.burst(lap, 200, Orders::order);
        }
    }

    /** Giờ đông, đợi 100 ms, nén zstd; một quyển, mười hai quyển không key, mười hai quyển theo key khách. */
    private void manyBooks() throws Exception {
        try (var apps = new Apps()) {
            apps.open("quyen-1", "doi-100,nen-zstd", far, 1, 3);
            apps.open("quyen-12-khong-key", "doi-100,nen-zstd", far, 12, 3);
            apps.open("quyen-12-theo-khach", "doi-100,nen-zstd", far, 12, 3);
            for (int lap = 1; lap <= 3; lap++) apps.inTurn(lap, (app, n) -> app.paced(n, 1000, 1000, Orders::order, app.name.endsWith("theo-khach")));
        }
    }

    /** Hai mươi nghìn đơn đổ một lượt; đơn lẻ từng cái; ảnh JPEG. */
    private void compression() throws Exception {
        var styles = new LinkedHashMap<String, String>();
        styles.put("khong-nen", "mac-dinh");
        styles.put("gzip", "nen-gzip");
        styles.put("lz4", "nen-lz4");
        styles.put("zstd", "nen-zstd");
        try (var apps = new Apps()) {
            for (var style : styles.entrySet()) apps.open("so-" + style.getKey(), style.getValue(), far, 1, 3);
            apps.open("so-tui-128", "tui-128", far, 1, 3);
            apps.open("so-ca-hai", "tui-128,nen-zstd", far, 1, 3);
            for (int lap = 1; lap <= 3; lap++) apps.inTurn(lap, (app, n) -> app.burst(n, 20_000, Orders::order));
        }
        try (var apps = new Apps()) {
            for (var style : styles.entrySet()) {
                apps.open("le-" + style.getKey(), style.getValue(), near, 1, 1);
                apps.open("ngan-" + style.getKey(), style.getValue(), near, 1, 1);
            }
            apps.together(1, (app, n) -> app.waitEach(n, 50, app.name.startsWith("le-") ? Orders::order : Orders::brief));
        }
        var photos = IntStream.range(0, 100).parallel().mapToObj(Orders::photo).toList();
        try (var apps = new Apps()) {
            for (var style : styles.entrySet()) apps.open("anh-" + style.getKey(), style.getValue(), far, 1, 3);
            for (int lap = 1; lap <= 3; lap++) apps.inTurn(lap, (app, n) -> app.burst(n, 100, photos::get));
        }
    }

    /** Đo sai: cùng một bài đo mười khách, làm ngay lúc ứng dụng mới mở rồi làm lại lần nữa, cho hai cấu hình. */
    private void coldStart() throws Exception {
        try (var pool = Executors.newFixedThreadPool(4)) {
            for (int time = 1; time <= 3; time++) {
                int nth = time;
                var all = new ArrayList<Future<?>>();
                for (var setting : List.of("doi-0", "doi-10")) {
                    var app = new App("mo-cua-" + setting.substring(4) + "-lan" + nth, setting, far, 1, 2, false);
                    all.add(pool.submit((Callable<Void>) () -> {
                        try (app) {
                            app.paced(1, 10, 100_000, Orders::order, false);
                            app.kafka.partitionsFor(app.topic(2));
                            app.paced(2, 10, 100_000, Orders::order, false);
                        }
                        return null;
                    }));
                }
                for (var one : all) one.get();
            }
        }
    }

    // ---------------------------------------------------------------- kiểm

    private void expectations() {
        for (var lap : laps) {
            String name = lap.get("round") + " lượt " + lap.get("lap");
            check(((Number) lap.get("orders")).longValue() == (long) lap.get("orders_on_road"), name + ": số đơn đếm trên đường khác số đơn đã gửi");
            check(((Number) lap.get("orders")).longValue() == ((Number) lap.get("lines_in_book")).longValue(), name + ": số dòng trong quyển");
        }
        each("vang-", lap -> lap.get("trips").equals(20), "khuya: mỗi khách một chuyến");
        each("nhap-0", lap -> lap.get("trips").equals(200), "đợi từng đơn: mỗi đơn một chuyến");
        each("nhap-100", lap -> lap.get("trips").equals(200), "đợi từng đơn: mỗi đơn một chuyến");
        each("dong-khong-gom", lap -> lap.get("trips").equals(1000), "tắt gom: mỗi đơn một chuyến");
        each("dong-100", lap -> (int) lap.get("trips") < 30, "đông, đợi 100 ms: chuyến đầy");
    }

    interface Rule { boolean holds(Map<String, Object> lap); }

    private void each(String prefix, Rule rule, String what) {
        var found = laps.stream().filter(l -> l.get("round").toString().startsWith(prefix)).toList();
        check(!found.isEmpty() && found.stream().allMatch(rule::holds), what);
    }

    private static void check(boolean ok, String what) {
        if (!ok) throw new IllegalStateException(what);
    }

    // ---------------------------------------------------------------- một buổi

    interface Play { void on(App app, int lap) throws Exception; }

    private final class Apps implements AutoCloseable {
        private final List<App> all = new ArrayList<>();

        void open(String name, String settings, Road road, int books, int laps) throws Exception { all.add(new App(name, settings, road, books, laps)); }

        /** Lần lượt; lượt đo sau bắt đầu từ ứng dụng kế để không ai luôn đi đầu. */
        void inTurn(int lap, Play play) throws Exception {
            for (int i = 0; i < all.size(); i++) {
                play.on(all.get((i + lap - 1) % all.size()), lap);
                Thread.sleep(150);
            }
        }

        void together(int lap, Play play) throws Exception { staggered(lap, 13, play); }

        void staggered(int lap, int apartMs, Play play) throws Exception {
            try (var pool = Executors.newFixedThreadPool(all.size())) {
                var running = new ArrayList<Future<?>>();
                for (int i = 0; i < all.size(); i++) {
                    var app = all.get((i + lap - 1) % all.size());
                    running.add(pool.submit((Callable<Void>) () -> { play.on(app, lap); return null; }));
                    Thread.sleep(apartMs);
                }
                for (var one : running) one.get();
            }
        }

        @Override
        public void close() { all.forEach(App::close); }
    }

    private final class App implements AutoCloseable {
        final String name;
        private final Road road;
        private final int books;
        private final ConfigurableApplicationContext context;
        private final KafkaTemplate<String, byte[]> kafka;

        App(String name, String settings, Road road, int books, int laps) throws Exception { this(name, settings, road, books, laps, true); }

        /** Mỗi lượt đo một topic mới. warm: gửi thử vài đơn vào topic riêng và hỏi đường tới mọi quyển trước khi đo. */
        @SuppressWarnings("unchecked")
        App(String name, String settings, Road road, int books, int laps, boolean warm) throws Exception {
            this.name = name;
            this.road = road;
            this.books = books;
            var topics = new ArrayList<NewTopic>();
            for (int lap = 0; lap <= laps; lap++) topics.add(new NewTopic(topic(lap), books, (short) 1));
            admin.createOrModifyTopics(topics.toArray(NewTopic[]::new));
            var files = Arrays.stream(settings.split(",")).map(s -> "file:settings/" + s + ".yml").toList();
            log.add(name, "dao-dien", "OPEN", "settings", Arrays.asList(settings.split(",")), "road", road == far ? "xa" : "gan", "books", books, "warm", warm);
            context = new SpringApplicationBuilder(LabApplication.class).web(WebApplicationType.NONE).profiles("quan").registerShutdownHook(false)
                .run("--spring.config.additional-location=" + String.join(",", files), "--spring.kafka.bootstrap-servers=127.0.0.1:" + road.port(), "--spring.kafka.producer.client-id=" + name);
            kafka = context.getBean(KafkaTemplate.class);
            if (!warm) return;
            for (int lap = 0; lap <= laps; lap++) kafka.partitionsFor(topic(lap));
            for (int i = 0; i < 10; i++) kafka.send(topic(0), Orders.order(i)).get(30, TimeUnit.SECONDS);
        }

        private String topic(int lap) { return name + "-" + lap; }

        /** Khách tới đều, không đợi khách trước xong. Đợi tính từ giờ khách BẤM theo lịch, kể cả khi vòng gửi bị trễ. */
        void paced(int lap, int guests, long gapMicros, IntFunction<byte[]> make, boolean keyed) throws Exception {
            var offsets = IntStream.range(0, guests).mapToLong(i -> i * gapMicros).toArray();
            schedule(lap, "deu", offsets, make, keyed);
        }

        void day(int lap, int rush, int late, long lateGapMicros) throws Exception {
            // Khách khuya đầu tiên tới 0,8 giây sau khách trưa cuối cùng, để chuyến chót của buổi trưa đã đi rồi.
            var offsets = IntStream.range(0, rush + late).mapToLong(i -> i < rush ? i * 1000L : rush * 1000L + 800_000 + (i - rush) * lateGapMicros).toArray();
            schedule(lap, "ngay", offsets, Orders::order, false);
        }

        private void schedule(int lap, String how, long[] atMicros, IntFunction<byte[]> make, boolean keyed) throws Exception {
            var values = IntStream.range(0, atMicros.length).mapToObj(make).toList();
            measure(lap, how, atMicros.length, (start, pressed, done) -> {
                for (int i = 0; i < atMicros.length; i++) {
                    pressed[i] = start + atMicros[i] * 1000;
                    long left;
                    while ((left = pressed[i] - System.nanoTime()) > 0) LockSupport.parkNanos(left);
                    send(lap, i, keyed ? Orders.guest(i) : null, values.get(i), done);
                }
            });
        }

        void waitEach(int lap, int orders) throws Exception { waitEach(lap, orders, Orders::order); }

        void waitEach(int lap, int orders, IntFunction<byte[]> make) throws Exception {
            measure(lap, "doi-tung-don", orders, (start, pressed, done) -> {
                for (int i = 0; i < orders; i++) {
                    pressed[i] = System.nanoTime();
                    kafka.send(topic(lap), make.apply(i)).get(30, TimeUnit.SECONDS);
                    done.at(i);
                }
            });
        }

        void burst(int lap, int orders, IntFunction<byte[]> make) throws Exception {
            var values = IntStream.range(0, orders).mapToObj(make).toList();
            measure(lap, "mot-luot", orders, (start, pressed, done) -> {
                for (int i = 0; i < orders; i++) {
                    pressed[i] = start;
                    send(lap, i, null, values.get(i), done);
                }
            });
        }

        private void send(int lap, int i, String key, byte[] value, Done done) {
            kafka.send(topic(lap), key, value).whenComplete((sent, failed) -> {
                if (failed == null) done.at(i); else done.failed(failed);
            });
        }

        interface Done { void at(int i); default void failed(Throwable error) { } }
        interface Work { void go(long start, long[] pressed, Done done) throws Exception; }

        private void measure(int lap, String how, int orders, Work work) throws Exception {
            var pressed = new long[orders];
            var finished = new long[orders];
            var left = new CountDownLatch(orders);
            var problem = new AtomicReference<Throwable>();
            var done = new Done() {
                public void at(int i) { finished[i] = System.nanoTime(); left.countDown(); }
                public void failed(Throwable error) { problem.set(error); left.countDown(); }
            };
            var count = road.count(name, lap);
            log.add(name, "dao-dien", "LAP_START", "lap", lap, "how", how, "orders", orders);
            long cpu = cpu(), start = System.nanoTime();
            work.go(start, pressed, done);
            long sent = System.nanoTime();
            check(left.await(60, TimeUnit.SECONDS), name + ": quá lâu");
            if (problem.get() != null) throw new IllegalStateException(name, problem.get());
            long end = Arrays.stream(finished).max().orElseThrow();
            cpu = cpu() - cpu;
            road.stop(name);
            count.write(log, start);
            var waits = IntStream.range(0, orders).mapToDouble(i -> (finished[i] - pressed[i]) / 1e6).toArray();
            long lines = lines(topic(lap));
            log.add(name, "dao-dien", "LAP_END", "lap", lap, "took_ms", Waits.round((end - start) / 1e6), "lines_in_book", lines, "producer_cpu_ms", Waits.round(cpu / 1e6),
                "waits_ms", how.equals("mot-luot") ? List.of() : Waits.list(waits));
            var row = new LinkedHashMap<String, Object>();
            row.put("round", name);
            row.put("lap", lap);
            row.put("orders", orders);
            row.put("trips", count.trips());
            row.put("bags", count.sum(1));
            row.put("orders_on_road", count.sum(2));
            row.put("bytes", count.sum(3));
            row.put("lines_in_book", lines);
            row.put("took_ms", Waits.round((end - start) / 1e6));
            row.put("send_loop_ms", Waits.round((sent - start) / 1e6));
            row.put("producer_cpu_ms", Waits.round(cpu / 1e6));
            if (!how.equals("mot-luot")) {
                row.put("mean_ms", Waits.mean(waits));
                row.put("p50_ms", Waits.percentile(waits, 50));
                row.put("p99_ms", Waits.percentile(waits, 99));
                row.put("max_ms", Waits.percentile(waits, 100));
                row.put("first_ms", Waits.round(waits[0]));
            }
            laps.add(row);
            System.out.println(EventLog.json(row));
        }

        /** CPU của luồng gọi send cộng luồng gửi của producer này. Nén xảy ra ở cả hai. Không gồm proxy và Kafka. */
        private long cpu() {
            var threads = ManagementFactory.getThreadMXBean();
            long sum = threads.getCurrentThreadCpuTime();
            for (var info : threads.getThreadInfo(threads.getAllThreadIds()))
                if (info != null && info.getThreadName().equals("kafka-producer-network-thread | " + name + "-1")) sum += Math.max(0, threads.getThreadCpuTime(info.getThreadId()));
            return sum;
        }

        private long lines(String topic) throws Exception {
            try (var direct = Admin.create(admin.getConfigurationProperties())) {
                var ask = new TreeMap<TopicPartition, OffsetSpec>(java.util.Comparator.comparingInt(TopicPartition::partition));
                for (int book = 0; book < books; book++) ask.put(new TopicPartition(topic, book), OffsetSpec.latest());
                return direct.listOffsets(ask).all().get().values().stream().mapToLong(r -> r.offset()).sum();
            }
        }

        @Override
        public void close() { context.close(); }
    }

    private void write(long began) throws Exception {
        var client = new Properties();
        try (var stream = KafkaProducer.class.getResourceAsStream("/kafka/kafka-version.properties")) { client.load(stream); }
        String runtime = "java=" + Runtime.version().feature() + " boot=" + SpringBootVersion.getVersion() + " spring-kafka="
            + KafkaTemplate.class.getPackage().getImplementationVersion() + " kafka-clients=" + client.getProperty("version");
        Files.createDirectories(Path.of("artifacts"));
        var rows = new ArrayList<String>();
        for (var lap : laps) rows.add(EventLog.json(lap));
        Files.writeString(Path.of("artifacts/trips.json"), "{\"run\":\"spring-long10-trips-" + Instant.now() + "\",\"passed\":" + passed + ",\"runtime\":\"" + runtime
            + "\",\"took_s\":" + (System.nanoTime() - began) / 1_000_000_000 + ",\n\"laps\":[" + String.join(",\n", rows) + "],\n\"events\":" + log.json() + "}\n");
    }
}
