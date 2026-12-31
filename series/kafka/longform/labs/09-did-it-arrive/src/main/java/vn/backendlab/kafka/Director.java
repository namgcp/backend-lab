package vn.backendlab.kafka;

import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.TreeMap;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.Callable;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.ReentrantLock;
import java.util.function.BooleanSupplier;
import java.util.stream.Collectors;
import java.util.stream.IntStream;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.SpringBootVersion;
import org.springframework.boot.WebApplicationType;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.context.ConfigurableApplicationContext;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

/** Mỗi buổi: một topic, một ứng dụng nhận đơn, một producer, một sợi dây riêng. Vài buổi chạy cùng lúc mà không dính nhau. */
@Component
@Profile("!quan")
class Director {
    private static final int WIRES = 10;
    private final EventLog log = new EventLog();
    private final LogTap tap = new LogTap(log);
    private final KafkaAdmin admin;
    private final String bootstrap;
    private final String only;
    private final Map<String, Map<String, Object>> summaries = new TreeMap<>();
    private final BlockingQueue<Integer> wires = new ArrayBlockingQueue<>(WIRES, true);
    /** Mở ứng dụng lần lượt, đừng mở một lượt mười cái. */
    private final ReentrantLock opening = new ReentrantLock(true);
    private boolean passed;

    Director(KafkaAdmin admin, @Value("${spring.kafka.bootstrap-servers}") String bootstrap, @Value("${lab.only:}") String only) {
        this.admin = admin;
        this.bootstrap = bootstrap;
        this.only = only;
        for (int i = 0; i < WIRES; i++) wires.add(i);
    }

    interface Script { void play(Round round) throws Exception; }

    void run() throws Exception {
        long began = System.nanoTime();
        try (var pool = Executors.newFixedThreadPool(WIRES)) {
            var all = new LinkedHashMap<String, Future<?>>();
            // Buổi dài đi trước.
            start(pool, all, "rot-hai-phut", "mac-dinh", this::twoMinutes);
            start(pool, all, "web-moi-mo", "web-bon-luong", this::webFreshStart);
            start(pool, all, "rot-dai", "doi-6-giay", this::longOutage);
            start(pool, all, "rot-ngan", "mac-dinh", this::shortOutage);
            start(pool, all, "rot-dai-nho-dia-chi", "doi-6-giay,nho-dia-chi", this::longOutage);
            start(pool, all, "web-dang-chay", "web-bon-luong", this::webRunning);
            start(pool, all, "web-dung-mot-giay", "web-bon-luong,dung-mot-giay", this::webRunning);
            start(pool, all, "sot-ruot-ma-moi", "mac-dinh", r -> impatient(r, false));
            start(pool, all, "sot-ruot-cung-ma", "mac-dinh", r -> impatient(r, true));
            start(pool, all, "chua-toi", "doi-6-giay", r -> pressAgain(r, false, false));
            start(pool, all, "toi-roi-mat-dap", "doi-6-giay", r -> pressAgain(r, true, false));
            start(pool, all, "toi-roi-cung-ma", "doi-6-giay", r -> pressAgain(r, true, true));
            start(pool, all, "mat-mai-acks-1", "doi-6-giay,acks-1", this::repliesNeverCome);
            start(pool, all, "mot-lan-mac-dinh", "mac-dinh", this::oneReplyLost);
            start(pool, all, "mot-lan-acks-1", "acks-1", this::oneReplyLost);
            start(pool, all, "mot-lan-tat-chong-trung", "tat-chong-trung", this::oneReplyLost);
            start(pool, all, "im-acks-0", "acks-0", this::silence);
            start(pool, all, "im-acks-all", "mac-dinh", this::silence);
            start(pool, all, "bo-dem-day", "bo-dem-nho", this::fullBuffer);
            start(pool, all, "don-qua-to", "mac-dinh", this::tooLarge);
            var failed = new ArrayList<String>();
            for (var e : all.entrySet()) try { e.getValue().get(); } catch (Exception error) { error.printStackTrace(); failed.add(e.getKey()); }
            check(failed.isEmpty(), "buổi hỏng: " + failed);
            if (only.isEmpty()) expectations();
            passed = true;
        } finally {
            write(began);
        }
        System.out.println("ĐẠT, bằng chứng: artifacts/send.json, " + (System.nanoTime() - began) / 1_000_000_000 + " giây");
    }

    private void start(ExecutorService pool, Map<String, Future<?>> all, String name, String settings, Script script) {
        if (!only.isEmpty() && !Arrays.asList(only.split(",")).contains(name)) return;
        all.put(name, pool.submit((Callable<Void>) () -> {
            int wire = wires.take();
            try (var round = new Round(name, settings, wire)) {
                script.play(round);
                round.finish();
            } finally {
                wires.add(wire);
            }
            return null;
        }));
    }

    // ---------------------------------------------------------------- các buổi

    /** Mọi thứ mặc định. Khách đều đều, mạng đứt 8 giây ở giữa. */
    private void shortOutage(Round r) throws Exception {
        r.warmUp();
        r.customers(16, 750, 5, r.wire::cut, 8000, r.wire::restore);
    }

    /** Hạn 6 giây, mạng đứt 10,5 giây. Khách tới mỗi giây. */
    private void longOutage(Round r) throws Exception {
        r.warmUp();
        r.customers(18, 1000, 4, r.wire::cut, 10_500, r.wire::restore);
    }

    /** Mọi thứ mặc định. Mạng đứt hơn hai phút, một khách. Báo lỗi thì khách bấm lại. */
    private void twoMinutes(Round r) throws Exception {
        r.warmUp();
        r.wire.cut();
        var back = r.later(130_000, r.wire::restore);
        r.press("T-1", "chu-thinh", 1).get(150, TimeUnit.SECONDS);
        r.press("T-2", "chu-thinh", 2).get(60, TimeUnit.SECONDS);
        back.get();
    }

    /** Mọi thứ mặc định, mạng đứt 8 giây. Khách nhìn vòng xoay, sốt ruột, bấm ba lần cách nhau 2,5 giây, cả ba lần đều lúc mạng còn đứt. */
    private void impatient(Round r, boolean sameCode) throws Exception {
        r.warmUp();
        r.wire.cut();
        var back = r.later(8000, r.wire::restore);
        var answers = new ArrayList<CompletableFuture<Boolean>>();
        for (int press = 1; press <= 3; press++) {
            int times = press;
            // Mỗi lần bấm là một lời gọi riêng, lần sau không phải đợi lần trước.
            answers.add(CompletableFuture.supplyAsync(() -> r.press(sameCode ? "T-1" : "T-" + times, "chu-thinh", times).join(), task -> Thread.ofVirtual().start(task)));
            Thread.sleep(2500);
        }
        for (var a : answers) a.get(60, TimeUnit.SECONDS);
        back.get();
    }

    /**
     * Hạn 6 giây. Bấm một lần, bị báo lỗi, mạng về, bấm lại.
     * arrived=false: mạng đứt, đơn chưa rời ứng dụng. arrived=true: đơn tới Kafka, lời đáp bị chặn trên đường về.
     */
    private void pressAgain(Round r, boolean arrived, boolean sameCode) throws Exception {
        r.warmUp();
        if (arrived) r.wire.cutReplies(n -> true); else r.wire.cut();
        r.press("T-1", "chu-thinh", 1).get(60, TimeUnit.SECONDS);
        r.put("book_when_told", r.look().size());
        if (arrived) r.wire.letRepliesThrough(); else r.wire.restore();
        Thread.sleep(2000);
        r.press(sameCode ? "T-1" : "T-2", "chu-thinh", 2).get(60, TimeUnit.SECONDS);
    }

    /** Lời đáp nào cũng mất cho tới hết hạn. Khách chỉ bấm một lần. */
    private void repliesNeverCome(Round r) throws Exception {
        r.warmUp();
        r.wire.cutReplies(n -> true);
        r.press("T-1", "chu-thinh", 1).get(60, TimeUnit.SECONDS);
        r.wire.letRepliesThrough();
        Thread.sleep(3000);
    }

    /** Tám khách, mỗi người bấm một lần. Đúng một lời đáp bị mất, của đơn thứ năm. */
    private void oneReplyLost(Round r) throws Exception {
        r.warmUp();
        r.wire.cutReplies(n -> n == 5);
        r.customers(8, 700, 0, () -> { }, 0, () -> { });
    }

    /** Mạng câm: kết nối còn đó mà gói nào cũng biến mất, ba giây sau thì kết nối bị cắt và nối lại được. */
    private void silence(Round r) throws Exception {
        r.warmUp();
        r.customers(12, 500, 6, r.wire::silence, 2750, r.wire::restore);
    }

    /** Bộ đệm 64 KB, mỗi đơn 10 KB, mạng câm nên không gói nào được trả lời. Khách trước xong lời gọi mới tới khách sau. */
    private void fullBuffer(Round r) throws Exception {
        r.warmUp();
        r.wire.silence();
        var answers = new ArrayList<CompletableFuture<Boolean>>();
        for (int i = 1; i <= 6; i++) {
            answers.add(r.desk().place("K-" + i, "khach-" + i, 1, 10_000));
            Thread.sleep(300);
        }
        r.wire.restore();
        for (var a : answers) a.get(60, TimeUnit.SECONDS);
    }

    /** Đơn hai triệu byte, mạng tốt. */
    private void tooLarge(Round r) throws Exception {
        r.warmUp();
        r.desk().place("K-1", "khach-1", 1, 2_000_000).get(60, TimeUnit.SECONDS);
        r.desk().place("K-2", "khach-2", 1, 0).get(60, TimeUnit.SECONDS);
    }

    /** Ứng dụng vừa mở, chưa gặp Kafka lần nào, mạng đang đứt. Bốn khách đặt món, hai giây sau một khách chỉ xem thực đơn. */
    private void webFreshStart(Round r) throws Exception {
        r.wire.cut();
        var orders = r.orders(1, 4);
        Thread.sleep(2000);
        r.menu("khach-xem").get(100, TimeUnit.SECONDS);
        for (var o : orders) o.get(100, TimeUnit.SECONDS);
        r.wire.restore();
        r.menu("khach-xem-2").get(60, TimeUnit.SECONDS);
    }

    /** Ứng dụng đang chạy ngon thì mạng đứt 15 giây. Một khách đặt, hai giây sau bốn khách nữa, hai giây sau một khách chỉ xem thực đơn. */
    private void webRunning(Round r) throws Exception {
        r.warmUp();
        r.menu("khach-xem-truoc").get(10, TimeUnit.SECONDS);
        r.wire.cut();
        var back = r.later(15_000, r.wire::restore);
        var orders = new ArrayList<>(r.orders(1, 1));
        Thread.sleep(2000);
        orders.addAll(r.orders(2, 5));
        Thread.sleep(500);
        r.menu("khach-xem").get(100, TimeUnit.SECONDS);
        for (var o : orders) o.get(100, TimeUnit.SECONDS);
        back.get();
    }

    // ---------------------------------------------------------------- điều phải đúng thì bài mới kể được

    private void expectations() {
        expect("rot-ngan: khách nào cũng được nhận, mỗi đơn đúng một dòng", told("rot-ngan", false) == 0 && sorted("rot-ngan").equals(codes(1, 16).stream().sorted().toList()));
        expect("rot-ngan: đơn đầu tiên lúc đứt mạng thì send trả về liền, các đơn sau bị giữ ngay trong lời gọi", number("rot-ngan", "longest_call_ms") > 5000);
        expect("rot-dai-nho-dia-chi: không quên địa chỉ thì send luôn trả về liền", number("rot-dai-nho-dia-chi", "longest_call_ms") < 1000 && agree("rot-dai-nho-dia-chi"));
        expect("rot-dai: hạn 6 giây, có người bị báo lỗi, có người đợi hơn 6 giây mà vẫn được nhận; lời báo khớp quyển", told("rot-dai", false) > 0 && number("rot-dai", "longest_ok_ms") > 7000 && agree("rot-dai"));
        expect("rot-hai-phut: hai phút mới báo lỗi, bấm lại thì chỉ một dòng", number("rot-hai-phut", "longest_wait_ms") >= 119_000 && lines("rot-hai-phut").equals(List.of("T-2")));
        expect("sot-ruot-ma-moi: bấm ba lần, ba dòng, ba tô", sorted("sot-ruot-ma-moi").equals(List.of("T-1", "T-2", "T-3")) && number("sot-ruot-ma-moi", "served") == 3);
        expect("sot-ruot-cung-ma: ba dòng, một tô", lines("sot-ruot-cung-ma").equals(List.of("T-1", "T-1", "T-1")) && number("sot-ruot-cung-ma", "served") == 1);
        expect("chua-toi: báo lỗi, quyển trống; bấm lại, một dòng", number("chua-toi", "book_when_told") == 0 && lines("chua-toi").equals(List.of("T-2")));
        expect("toi-roi-mat-dap: báo lỗi mà quyển đã có đơn; bấm lại, hai dòng, hai tô",
            number("toi-roi-mat-dap", "book_when_told") == 1 && lines("toi-roi-mat-dap").equals(List.of("T-1", "T-2")) && number("toi-roi-mat-dap", "served") == 2);
        expect("toi-roi-cung-ma: hai dòng cùng mã, một tô", lines("toi-roi-cung-ma").equals(List.of("T-1", "T-1")) && number("toi-roi-cung-ma", "served") == 1);
        expect("mat-mai-acks-1: bấm một lần, bị báo lỗi, quyển có nhiều dòng", told("mat-mai-acks-1", false) == 1 && lines("mat-mai-acks-1").size() > 2);
        expect("mot-lan-mac-dinh: tám đơn, tám dòng", lines("mot-lan-mac-dinh").equals(codes(1, 8)));
        expect("mot-lan-acks-1: đơn 5 hai dòng dù ai cũng được nhận", told("mot-lan-acks-1", false) == 0 && twice("mot-lan-acks-1").equals(List.of("K-5")));
        expect("mot-lan-tat-chong-trung: như trên", told("mot-lan-tat-chong-trung", false) == 0 && twice("mot-lan-tat-chong-trung").equals(List.of("K-5")));
        expect("im-acks-0: ai cũng được nhận mà quyển thiếu đơn", told("im-acks-0", false) == 0 && lines("im-acks-0").size() < 12);
        expect("im-acks-all: ai cũng được nhận, quyển đủ, không trùng", told("im-acks-all", false) == 0 && sorted("im-acks-all").equals(codes(1, 12).stream().sorted().toList()));
        expect("web-moi-mo: khách xem thực đơn phải đợi gần một phút", menu("web-moi-mo") > 50_000);
        expect("web-dang-chay: trả future cho Spring MVC mà khách xem thực đơn vẫn đợi tới lúc mạng về", menu("web-dang-chay") > 10_000);
        expect("web-dung-mot-giay: khách xem thực đơn đợi không quá hai giây", menu("web-dung-mot-giay") < 2000);
        expect("bo-dem-day: mấy đơn đầu send trả về liền, rồi có lời gọi bị giữ lại", number("bo-dem-day", "longest_call_ms") > 2500);
        expect("don-qua-to: ném lỗi ngay tại lời gọi", !log.of("don-qua-to", "SEND_THREW").isEmpty());
    }

    private static List<String> codes(int from, int to) { return IntStream.rangeClosed(from, to).mapToObj(i -> "K-" + i).toList(); }
    private long told(String round, boolean accepted) { return log.of(round, "TOLD").stream().filter(e -> e.get("accepted").equals(accepted)).count(); }
    private List<String> lines(String round) { return log.of(round, "BOOK").stream().map(e -> (String) e.get("code")).toList(); }
    private List<String> sorted(String round) { return lines(round).stream().sorted().toList(); }
    private List<String> twice(String round) { return lines(round).stream().collect(Collectors.groupingBy(c -> c, TreeMap::new, Collectors.counting())).entrySet().stream().filter(e -> e.getValue() > 1).map(Map.Entry::getKey).toList(); }
    private boolean agree(String round) { return log.of(round, "TOLD").stream().allMatch(e -> e.get("accepted").equals(lines(round).contains(e.get("code")))); }
    private long menu(String round) { return log.of(round, "MENU_GOT").stream().filter(e -> e.who().equals("khach-xem")).findFirst().orElseThrow().number("waited_ms"); }
    private long number(String round, String key) { return summaries.get(round).get(key) instanceof Number n ? n.longValue() : -1; }

    private static void expect(String what, boolean ok) {
        System.out.println((ok ? "PASS " : "FAIL ") + what);
        check(ok, what);
    }

    // ---------------------------------------------------------------- một buổi

    interface Act { void run() throws Exception; }

    private final class Round implements AutoCloseable {
        final String name;
        final Wire wire;
        private final Map<String, Object> summary = new LinkedHashMap<>();
        private final ConfigurableApplicationContext app;
        private final HttpClient phone = HttpClient.newHttpClient();

        Round(String name, String settings, int slot) throws Exception {
            this.name = name;
            admin.createOrModifyTopics(TopicBuilder.name(name).partitions(1).replicas(1).config("message.timestamp.type", "LogAppendTime").build());
            var kafka = bootstrap.split(":");
            wire = new Wire(log, name, 20_000 + slot, new InetSocketAddress(kafka[0], 19_000 + slot));
            boolean web = settings.startsWith("web"), kitchen = name.startsWith("sot-ruot") || name.startsWith("toi-roi") || name.equals("chua-toi");
            opening.lock();
            try {
                app = new SpringApplicationBuilder(LabApplication.class).profiles("quan").web(web ? WebApplicationType.SERVLET : WebApplicationType.NONE)
                    .initializers(c -> c.getBeanFactory().registerSingleton("events", log))
                    .run(Arrays.stream(new String[] {
                        "--spring.config.additional-location=" + Arrays.stream(settings.split(",")).map(s -> "file:settings/" + s + ".yml").collect(Collectors.joining(",")),
                        "--spring.kafka.bootstrap-servers=127.0.0.1:" + wire.port(), "--spring.kafka.consumer.bootstrap-servers=" + bootstrap, "--spring.kafka.producer.client-id=" + name,
                        "--lab.round=" + name, "--server.port=0", "--spring.main.web-application-type=" + (web ? "servlet" : "none"),
                        kitchen ? "--lab.kitchen=true" : ""}).filter(a -> !a.isEmpty()).toArray(String[]::new));
            } finally {
                opening.unlock();
            }
            put("settings", settings);
            log.add(name, "dao-dien", "OPENED", "settings", settings);
        }

        OrderDesk desk() { return app.getBean(OrderDesk.class); }

        @SuppressWarnings("unchecked")
        KafkaTemplate<String, String> kafka() { return app.getBean(KafkaTemplate.class); }

        /** Ứng dụng đã chạy được một lúc: producer mở rồi, biết quyển nằm ở đâu rồi. Không gửi đơn nào. */
        void warmUp() throws Exception {
            LogTap.OPENING.set(name);
            kafka().partitionsFor(name);
            LogTap.OPENING.remove();
            Thread.sleep(1500);
        }

        CompletableFuture<Boolean> press(String code, String guest, int press) {
            log.add(name, guest, "PRESSED", "code", code, "press", press);
            return desk().place(code, guest, press, 0);
        }

        Future<Void> later(long ms, Act act) {
            var done = new CompletableFuture<Void>();
            Thread.ofVirtual().start(() -> {
                try { Thread.sleep(ms); act.run(); done.complete(null); } catch (Exception failure) { done.completeExceptionally(failure); }
            });
            return done;
        }

        /** Khách tới đều đều, mỗi người một luồng. Sự cố xảy ra ngay trước khi khách thứ breakAt bấm, và hết sau healMs. */
        void customers(int count, int everyMs, int breakAt, Act trouble, long healMs, Act heal) throws Exception {
            log.add(name, "dao-dien", "MARK", "what", "khach-dau-tien");
            Future<Void> healed = CompletableFuture.completedFuture(null);
            var answers = new ArrayList<CompletableFuture<Boolean>>();
            long at = System.currentTimeMillis();
            for (int i = 1; i <= count; i++, at += everyMs) {
                Thread.sleep(Math.max(0, at - System.currentTimeMillis()));
                int guest = i;
                if (i == breakAt) {
                    trouble.run();
                    healed = later(healMs, heal);
                }
                answers.add(CompletableFuture.supplyAsync(() -> press("K-" + guest, "khach-" + guest, 1).join(), task -> Thread.ofVirtual().start(task)));
            }
            healed.get();
            for (var a : answers) a.get(150, TimeUnit.SECONDS);
        }

        CompletableFuture<HttpResponse<String>> order(String code, String guest) {
            log.add(name, guest, "PRESSED", "code", code, "press", 1);
            return http(HttpRequest.newBuilder(url("/dat?ma=" + code + "&khach=" + guest)).POST(HttpRequest.BodyPublishers.noBody()).build());
        }

        List<CompletableFuture<HttpResponse<String>>> orders(int from, int to) { return IntStream.rangeClosed(from, to).mapToObj(i -> order("K-" + i, "khach-" + i)).toList(); }

        CompletableFuture<Void> menu(String guest) {
            long began = System.currentTimeMillis();
            log.add(name, guest, "MENU_ASKED");
            return http(HttpRequest.newBuilder(url("/thuc-don")).build())
                .thenAccept(answer -> log.add(name, guest, "MENU_GOT", "status", answer.statusCode(), "waited_ms", System.currentTimeMillis() - began));
        }

        private URI url(String path) { return URI.create("http://127.0.0.1:" + app.getEnvironment().getProperty("local.server.port") + path); }
        private CompletableFuture<HttpResponse<String>> http(HttpRequest ask) { return phone.sendAsync(ask, HttpResponse.BodyHandlers.ofString()); }

        List<Book.Line> look() {
            var lines = Book.read(bootstrap, name);
            log.add(name, "dem", "BOOK_COUNT", "lines", lines.size());
            return lines;
        }

        void put(String key, Object value) { summary.put(key, value); }

        void finish() throws Exception {
            Thread.sleep(1500);
            var lines = look();
            for (var line : lines) log.add(name, "dem", "BOOK", "offset", line.offset(), "code", line.code(), "guest", line.guest(), "press", line.press(), "written_at", line.writtenAt());
            if (app.getEnvironment().containsProperty("lab.kitchen")) {
                until(name + ": bếp xem hết quyển", () -> log.of(name, "SERVED").size() + log.of(name, "SKIP").size() == lines.size());
                put("served", log.of(name, "SERVED").size());
                put("skipped", log.of(name, "SKIP").size());
            }
            var meters = new TreeMap<String, Object>();
            kafka().metrics().forEach((id, metric) -> {
                if (id.group().equals("producer-metrics") && List.of("record-send-total", "record-retry-total", "record-error-total").contains(id.name())) meters.put(id.name(), ((Double) metric.metricValue()).longValue());
            });
            log.add(name, "ung-dung", "METRICS", "values", meters);
            var told = log.of(name, "TOLD");
            put("presses", log.of(name, "SEND_CALLED").size());
            put("told_ok", told.stream().filter(e -> e.get("accepted").equals(true)).count());
            put("told_error", told.stream().filter(e -> e.get("accepted").equals(false)).count());
            put("lines", lines.stream().map(Book.Line::code).toList());
            put("requests_reached_kafka", wire.requests.get());
            put("longest_wait_ms", told.stream().mapToLong(e -> e.number("waited_ms")).max().orElse(-1));
            put("longest_call_ms", java.util.stream.Stream.concat(log.of(name, "SEND_RETURNED").stream(), log.of(name, "SEND_THREW").stream()).mapToLong(e -> e.number("held_ms")).max().orElse(-1));
            put("client_retries", meters.get("record-retry-total"));
            put("longest_ok_ms", told.stream().filter(e -> e.get("accepted").equals(true)).mapToLong(e -> e.number("waited_ms")).max().orElse(-1));
            for (var menu : log.of(name, "MENU_GOT")) put("menu_ms " + menu.who(), menu.number("waited_ms"));
            synchronized (summaries) { summaries.put(name, summary); }
        }

        @Override
        public void close() {
            System.out.println(name + " " + EventLog.json(summary));
            log.add(name, "dao-dien", "CLOSED");
            app.close();
            wire.close();
            phone.shutdownNow();
        }
    }

    private void write(long began) throws Exception {
        var client = new Properties();
        try (var stream = KafkaProducer.class.getResourceAsStream("/kafka/kafka-version.properties")) { client.load(stream); }
        String runtime = "java=" + Runtime.version().feature() + " boot=" + SpringBootVersion.getVersion() + " spring-kafka="
            + KafkaTemplate.class.getPackage().getImplementationVersion() + " kafka-clients=" + client.getProperty("version");
        Files.createDirectories(Path.of("artifacts"));
        Files.writeString(Path.of("artifacts/send.json"), "{\"run\":\"spring-long09-send-" + Instant.now() + "\",\"passed\":" + passed + ",\"runtime\":\"" + runtime
            + "\",\"took_s\":" + (System.nanoTime() - began) / 1_000_000_000 + ",\n\"rounds\":" + EventLog.json(summaries) + ",\n\"events\":" + log.json() + "}\n");
    }

    private static void until(String what, BooleanSupplier done) throws InterruptedException {
        long deadline = System.nanoTime() + 60_000_000_000L;
        while (!done.getAsBoolean()) {
            if (System.nanoTime() > deadline) throw new IllegalStateException("Quá lâu: " + what);
            Thread.sleep(100);
        }
    }

    private static void check(boolean ok, String what) {
        if (!ok) throw new IllegalStateException(what);
    }
}
