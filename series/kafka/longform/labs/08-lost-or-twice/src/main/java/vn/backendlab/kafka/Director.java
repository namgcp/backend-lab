package vn.backendlab.kafka;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.TreeMap;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.BooleanSupplier;
import java.util.stream.IntStream;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.SpringBootVersion;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.support.SendResult;
import org.springframework.stereotype.Component;

/**
 * Mỗi buổi một bộ sổ, một tên nhóm, một mặt bàn riêng, nên vài buổi chạy cùng lúc mà không dính nhau.
 * Mỗi bếp là một tiến trình Spring Boot thật; "cúp điện" là SIGKILL, "tắt đàng hoàng" là SIGTERM.
 */
@Component
@Profile("!bep")
class Director {
    /** Đơn bị cúp điện ở mọi buổi thử điểm chết. */
    private static final int DOOMED = 16;
    /** Đống đơn ở các buổi thêm người: 150 đơn, mỗi đơn 0,2 giây, tức 30 giây việc. */
    private static final int PILE = 150, PILE_MS = 200;
    /** Khách tới đều đều, mỗi đơn nấu chừng này. */
    private static final int STEADY_MS = 150;
    /** Máy chỉ chịu nổi chừng này bếp mở cùng lúc. */
    private final Semaphore stoves = new Semaphore(7, true);

    private boolean passed;
    /** Chỉ chạy một buổi, để trống là chạy hết. */
    private final String only;
    /** Tệp sự kiện của các bếp, mặt bàn, sổ "đã bưng": để trong container, không qua thư mục chia sẻ với máy. */
    private Path live;
    private final EventLog log;
    private final KafkaAdmin admin;
    private final KafkaTemplate<String, String> kafka;
    private final Groups groups;
    private final Map<String, Map<String, Object>> summaries = new TreeMap<>();

    Director(EventLog log, KafkaAdmin admin, KafkaTemplate<String, String> kafka, Groups groups, @Value("${lab.only:}") String only) {
        this.log = log;
        this.admin = admin;
        this.kafka = kafka;
        this.groups = groups;
        this.only = only;
    }

    interface Script { void play(Round round) throws Exception; }

    void run() throws Exception {
        long began = System.nanoTime();
        live = Files.createTempDirectory("bep");
        Files.createDirectories(Path.of("artifacts/logs"));
        try (var pool = Executors.newVirtualThreadPerTaskExecutor()) {
            var all = new LinkedHashMap<String, Future<?>>();
            // Buổi dài đi trước.
            start(pool, all, "tat-roi-mo", 1, 1, this::outage);
            start(pool, all, "khach-don-hon-tay", 3, 3, this::overflow);
            start(pool, all, "tram-voi-ba", 2, 2, this::hundredAgainstThree);
            // Bản đồ điểm chết. "sau-": bưng xong mới báo. "truoc-": báo rồi mới nấu.
            for (var point : List.of("cam-don", "dang-nau", "bung-roi", "bao-roi")) start(pool, all, "sau-" + point, 1, 1, r -> crash(r, "bao-sau", "", point));
            for (var point : List.of("cam-don", "bao-roi-chua-nau", "dang-nau", "bung-roi")) start(pool, all, "truoc-" + point, 1, 1, r -> crash(r, "bao-truoc", "", point));
            // Khử lặp theo mã đơn, trên bếp mặc định (báo sau mỗi mẻ).
            start(pool, all, "so-khong", 1, 1, r -> crash(r, "mac-dinh-6-giay", "", "bung-roi"));
            start(pool, all, "so-co", 1, 1, r -> crash(r, "mac-dinh-6-giay", "bung-truoc", "bung-roi"));
            start(pool, all, "so-bung-truoc", 1, 1, r -> crash(r, "mac-dinh-6-giay", "bung-truoc", "giua-hai-viec"));
            start(pool, all, "so-ghi-truoc", 1, 1, r -> crash(r, "mac-dinh-6-giay", "ghi-truoc", "giua-hai-viec"));
            start(pool, all, "ke-truoc-khi-dat", 1, 1, r -> crash(r, "mac-dinh-6-giay", "mot-viec", "nau-xong"));
            start(pool, all, "ke-dat-roi", 1, 1, r -> crash(r, "mac-dinh-6-giay", "mot-viec", "bung-roi"));
            // Đống đơn và số người.
            for (int people : List.of(1, 2, 3, 4)) start(pool, all, "don-deu-" + people, 3, people, r -> pile(r, people, false, false));
            for (int people : List.of(1, 3)) start(pool, all, "mot-khach-" + people, 3, people, r -> pile(r, people, true, false));
            for (int people : List.of(1, 3)) start(pool, all, "chung-lo-" + people, 3, people, r -> pile(r, people, false, true));
            start(pool, all, "cung-lag", 2, 2, this::sameLag);
            var failed = new ArrayList<String>();
            for (var e : all.entrySet()) try { e.getValue().get(); } catch (Exception error) { error.printStackTrace(); failed.add(e.getKey()); }
            check(failed.isEmpty(), "buổi hỏng: " + failed);
            if (only.isEmpty()) expectations();
            passed = true;
        } finally {
            write(began);
        }
        System.out.println("ĐẠT, bằng chứng: artifacts/crash.json, " + (System.nanoTime() - began) / 1_000_000_000 + " giây");
    }

    private void start(ExecutorService pool, Map<String, Future<?>> all, String name, int books, int size, Script script) {
        if (!only.isEmpty() && !only.equals(name)) return;
        all.put(name, pool.submit(() -> {
            stoves.acquire(size);
            try (var round = new Round(name, books)) {
                script.play(round);
            } finally {
                stoves.release(size);
            }
            return null;
        }));
    }

    // ---------------------------------------------------------------- các buổi

    /** Mười sáu đơn chờ sẵn. Bếp chết ở đúng một điểm của đơn 16. Bốn đơn nữa tới trong lúc tắt. Mở lại, rồi đếm phần ăn trên bàn. */
    private void crash(Round r, String setting, String dedupe, String point) throws Exception {
        r.sendAll(0, IntStream.range(0, DOOMED).map(i -> 100).toArray());
        var khoa = r.open("khoa", setting, "--lab.dedupe=" + dedupe, "--lab.trap-order=" + DOOMED, "--lab.trap-point=" + point);
        if (point.equals("bao-roi")) r.until("đã báo xong đơn 16", () -> groups.committed(r.name).getOrDefault(0, 0L) == DOOMED);
        else r.until("tới điểm chết", () -> khoa.has("POINT"));
        long saved = groups.committed(r.name).getOrDefault(0, 0L);
        int onTable = r.outside.received().size();
        khoa.stop("cup-dien", true);
        r.sendAll(0, 100, 100, 100, 100);
        var again = r.open("khoa-lai", setting, "--lab.dedupe=" + dedupe);
        r.until("dải tới cuối quyển", () -> groups.committed(r.name).getOrDefault(0, 0L) == DOOMED + 4);
        r.finish(false);
        r.put("setting", setting);
        r.put("dedupe", dedupe);
        r.put("killed_at", point);
        r.put("saved_when_killed", saved);
        r.put("portions_when_killed", onTable);
        var handled = again.seen().stream().filter(e -> e.type().equals("START") || e.type().equals("SKIP")).toList();
        r.put("came_again", handled.stream().map(EventLog.Event::order).filter(o -> o <= DOOMED).toList());
        r.put("skipped", handled.stream().filter(e -> e.type().equals("SKIP")).map(EventLog.Event::order).toList());
    }

    /** Một quyển, mỗi giây bốn khách. Bếp cúp điện, mở lại liền, cấu hình mặc định. Đơn dồn bao nhiêu, dọn bao lâu, ai phải đợi? */
    private void outage(Round r) throws Exception {
        var khoa = r.open("khoa", "mac-dinh");
        r.settled(1);
        r.watchLag();
        r.customers(250, STEADY_MS, 0);
        r.pause(8);
        khoa.stop("cup-dien", true);
        var again = r.open("khoa-lai", "mac-dinh");
        r.until("có sổ lại", () -> again.has("ASSIGNED"));
        r.mark("co-so-lai");
        r.until("hết dồn", () -> r.timeline().caughtUp(0, r.timeline().mark("co-so-lai")) != null);
        r.pause(3);
        r.finish(true);
        var t = r.timeline();
        long cut = t.mark("cup-dien"), back = t.mark("co-so-lai");
        r.put("nobody_held_ms", back - cut);
        r.put("cleared_after_ms", t.caughtUp(0, back) - back);
        r.put("longest_wait_ms", t.longestWait(0));
        r.put("top_lag", r.topLag);
    }

    /** Ba quyển, mỗi giây mười hai khách, một người chỉ nấu nổi chưa tới bảy. Nhìn 20 giây rồi gọi thêm hai người. */
    private void overflow(Round r) throws Exception {
        r.open("bep-1", "mac-dinh");
        r.settled(1);
        r.watchLag();
        r.mark("mo-cua");
        r.customers(250, STEADY_MS, 0, 1, 2);
        r.pause(20);
        r.put("lag_after_20s_alone", total(groups.lag(r.name, 3)));
        r.open("bep-2", "mac-dinh");
        r.open("bep-3", "mac-dinh");
        r.settled(3);
        r.mark("du-ba-nguoi");
        long three = r.timeline().mark("du-ba-nguoi");
        r.until("hết dồn cả ba quyển", () -> IntStream.range(0, 3).allMatch(b -> r.timeline().caughtUp(b, three) != null));
        r.pause(3);
        r.finish(true);
        var t = r.timeline();
        r.put("cleared_after_ms", IntStream.range(0, 3).mapToLong(b -> t.caughtUp(b, three) - three).max().orElseThrow());
        r.put("top_lag", r.topLag);
    }

    /** Hai quyển, mỗi quyển một người. Quyển này một trăm đơn nhanh, quyển kia ba đơn mà đơn đầu nấu 20 giây. */
    private void hundredAgainstThree(Round r) throws Exception {
        twoBooks(r, IntStream.range(0, 100).map(i -> 80).toArray(), new int[] {20_000, 80, 80});
    }

    /** Hai quyển cùng tồn hai mươi đơn: một bên mỗi đơn 0,1 giây, một bên mỗi đơn 1 giây. */
    private void sameLag(Round r) throws Exception {
        twoBooks(r, IntStream.range(0, 20).map(i -> 100).toArray(), IntStream.range(0, 20).map(i -> 1000).toArray());
    }

    private void twoBooks(Round r, int[] first, int[] second) throws Exception {
        r.open("bep-1", "mac-dinh");
        r.open("bep-2", "mac-dinh");
        r.settled(2);
        r.watchLag();
        r.mark("don-toi");
        r.sendAll(0, first);
        r.sendAll(1, second);
        r.finish(true);
        var t = r.timeline();
        r.put("orders", List.of(first.length, second.length));
        r.put("longest_wait_ms", List.of(t.longestWait(0), t.longestWait(1)));
    }

    /** Đủ người đứng sẵn, rồi 150 đơn tới cùng lúc. oneGuest: mọi đơn cùng một key. oven: mọi bếp chung một lò. */
    private void pile(Round r, int people, boolean oneGuest, boolean oven) throws Exception {
        for (int i = 1; i <= people; i++) r.open("bep-" + i, "mac-dinh", "--lab.oven=" + oven);
        r.settled(people);
        r.watchLag();
        r.mark("don-toi");
        r.pile(oneGuest);
        r.finish(true);
        var t = r.timeline();
        long from = t.of("SENT").stream().mapToLong(EventLog.Event::at).min().orElseThrow();
        r.put("people", people);
        r.put("holding", r.holding);
        r.put("cleared_ms", t.of("SERVED").getLast().at() - from);
        var each = new TreeMap<String, Integer>();
        for (var who : r.cooks.keySet()) each.put(who, 0);
        for (var e : t.of("SERVED")) each.merge(e.who(), 1, Integer::sum);
        r.put("served_by", each);
        var began = new TreeMap<Integer, Long>();
        for (var e : t.of("START")) began.putIfAbsent(e.order(), e.at());
        r.put("one_order_ms", Math.round(t.of("SERVED").stream().mapToLong(e -> e.at() - began.get(e.order())).average().orElseThrow()));
    }

    private static long total(Map<Integer, Long> lag) { return lag.values().stream().mapToLong(Long::longValue).sum(); }

    // ---------------------------------------------------------------- điều phải đúng ở mọi lượt

    private void expectations() {
        verdict("sau-cam-don", List.of(16), List.of(), List.of());
        verdict("sau-dang-nau", List.of(16), List.of(), List.of());
        verdict("sau-bung-roi", List.of(16), List.of(16), List.of());
        verdict("sau-bao-roi", List.of(), List.of(), List.of());
        verdict("truoc-cam-don", List.of(16), List.of(), List.of());
        verdict("truoc-bao-roi-chua-nau", List.of(), List.of(), List.of(16));
        verdict("truoc-dang-nau", List.of(), List.of(), List.of(16));
        verdict("truoc-bung-roi", List.of(), List.of(), List.of());
        var batch = IntStream.rangeClosed(11, 16).boxed().toList();
        verdict("so-khong", batch, batch, List.of());
        verdict("so-co", batch, List.of(), List.of());
        verdict("so-bung-truoc", batch, List.of(16), List.of());
        verdict("so-ghi-truoc", batch, List.of(), List.of(16));
        verdict("ke-truoc-khi-dat", batch, List.of(), List.of());
        verdict("ke-dat-roi", batch, List.of(), List.of());
        long one = number("don-deu-1", "cleared_ms"), two = number("don-deu-2", "cleared_ms"), three = number("don-deu-3", "cleared_ms"), four = number("don-deu-4", "cleared_ms");
        expect("don-deu: hai người còn khoảng hai phần ba, ba người còn khoảng một phần ba, người thứ tư không giúp",
            near(two, one * 2 / 3) && near(three, one / 3) && near(four, three) && number("don-deu-4", "holding") == 3);
        expect("mot-khach: ba người không nhanh hơn một", near(number("mot-khach-3", "cleared_ms"), number("mot-khach-1", "cleared_ms")));
        expect("chung-lo: ba người không nhanh hơn một, mỗi đơn lâu hơn", number("chung-lo-3", "cleared_ms") > number("chung-lo-1", "cleared_ms") * 9 / 10
            && number("chung-lo-3", "one_order_ms") > 2 * number("chung-lo-1", "one_order_ms"));
        expect("cung-lag: cùng hai mươi đơn, khách đợi khác nhau", waits("cung-lag").get(1) > 5 * waits("cung-lag").get(0));
        expect("tram-voi-ba: quyển ba đơn đợi lâu hơn quyển trăm đơn", waits("tram-voi-ba").get(1) > 3 * waits("tram-voi-ba").get(0) / 2);
        expect("tat-roi-mo: hơn 40 giây không ai cầm sổ, có người rồi vẫn phải dọn lâu", number("tat-roi-mo", "nobody_held_ms") > 40_000 && number("tat-roi-mo", "cleared_after_ms") > 30_000);
        expect("khach-don-hon-tay: một mình thì đơn dồn, ba người thì dọn được", number("khach-don-hon-tay", "lag_after_20s_alone") > 60);
    }

    private void verdict(String round, List<Integer> again, List<Integer> twice, List<Integer> never) {
        var s = summaries.get(round);
        expect(round + ": tới lại " + again + ", hai phần " + twice + ", không có gì " + never, s.get("came_again").equals(again) && s.get("got_two").equals(twice) && s.get("got_none").equals(never)
            && s.get("got_more").equals(List.of()));
    }

    private static boolean near(long a, long b) { return Math.abs(a - b) < Math.max(a, b) / 5; }
    private long number(String round, String key) { return summaries.get(round).get(key) instanceof Number n ? n.longValue() : -1; }
    private List<Long> waits(String round) { return ((List<?>) summaries.get(round).get("longest_wait_ms")).stream().map(n -> (Long) n).toList(); }

    private static void expect(String what, boolean ok) {
        System.out.println((ok ? "PASS " : "FAIL ") + what);
        check(ok, what);
    }

    // ---------------------------------------------------------------- một buổi, một bếp

    private final class Round implements AutoCloseable {
        final String name;
        final int books;
        final Outside outside;
        final Map<String, Cook> cooks = new LinkedHashMap<>();
        volatile long topLag;
        volatile int holding;
        private final AtomicInteger next = new AtomicInteger();
        private final Map<String, Object> summary = new LinkedHashMap<>();
        private final Thread watcher;
        private volatile boolean open = true, serving;
        private Thread door, counter;

        Round(String name, int books) {
            this.name = name;
            this.books = books;
            outside = Outside.of(live, name);
            admin.createOrModifyTopics(TopicBuilder.name(name).partitions(books).replicas(1).build());
            watcher = Thread.ofVirtual().start(this::watch);
        }

        /** Hỏi danh sách nhóm mỗi 0,25 giây, chỉ ghi khi có gì đổi. */
        private void watch() {
            Groups.Seen last = null;
            while (open) {
                try {
                    var now = groups.look(name);
                    if (!now.equals(last)) log.add(name, "kafka", "GROUP", "state", now.state(), "assignor", now.assignor(), "members", now.members());
                    last = now;
                    Thread.sleep(250);
                } catch (Exception failure) {
                    log.add(name, "kafka", "WATCH_FAILED", "message", failure.toString());
                    return;
                }
            }
        }

        /** Đếm đơn tồn mỗi 0,25 giây, chỉ ghi khi đổi. */
        void watchLag() {
            counter = Thread.ofVirtual().start(() -> {
                Map<Integer, Long> last = null;
                while (open) {
                    try {
                        var now = groups.lag(name, books);
                        if (!now.equals(last)) log.add(name, "kafka", "LAG", "books", List.copyOf(now.values()), "total", total(now));
                        topLag = Math.max(topLag, total(now));
                        last = now;
                        Thread.sleep(250);
                    } catch (Exception failure) {
                        log.add(name, "kafka", "WATCH_FAILED", "message", failure.toString());
                        return;
                    }
                }
            });
        }

        Cook open(String who, String setting, String... extra) throws Exception {
            mark("mo " + who);
            var cook = new Cook(this, who, setting, extra);
            cooks.put(who, cook);
            return cook;
        }

        /** Nhóm ổn định, đúng chừng này người, sổ nào cũng có người, và giữ nguyên như vậy một giây. Người dư thì không có sổ. */
        void settled(int people) throws Exception {
            long[] since = {0};
            until("nhóm ổn định với " + people + " người", () -> {
                var g = groups.look(name);
                boolean ok = g.state().equals("Stable") && g.members().size() == people && g.holding() == Math.min(people, books) && g.books() == books
                    && cooks.values().stream().filter(c -> c.process.isAlive()).mapToInt(c -> timeline().holds(c.who).size()).sum() == books;
                holding = g.holding();
                if (!ok) since[0] = 0;
                else if (since[0] == 0) since[0] = System.nanoTime();
                return ok && System.nanoTime() - since[0] > 1_000_000_000L;
            });
        }

        /** Các đơn cùng một lần gửi đi chung một chuyến (linger.ms), nên bếp lấy về cả mẻ. Ghi SENT khi Kafka xác nhận. */
        void sendAll(int book, int... cookMs) throws Exception {
            var trip = new LinkedHashMap<Integer, CompletableFuture<SendResult<String, String>>>();
            for (int ms : cookMs) {
                int order = next.incrementAndGet();
                trip.put(order, kafka.send(name, book, "khach-" + order, order + ":" + ms));
            }
            confirm(trip);
        }

        /** 150 đơn một lượt. Đều: chia đều ba quyển. Một khách: cùng một key, để Kafka tự chọn quyển theo key. */
        void pile(boolean oneGuest) throws Exception {
            var trip = new LinkedHashMap<Integer, CompletableFuture<SendResult<String, String>>>();
            for (int i = 0; i < PILE; i++) {
                int order = next.incrementAndGet();
                String value = order + ":" + PILE_MS;
                trip.put(order, oneGuest ? kafka.send(name, "chu-thinh", value) : kafka.send(name, i % books, "khach-" + order, value));
            }
            confirm(trip);
        }

        private void confirm(Map<Integer, CompletableFuture<SendResult<String, String>>> trip) throws Exception {
            for (var e : trip.entrySet()) {
                var sent = e.getValue().get(20, TimeUnit.SECONDS);
                log.add(name, "khach", "SENT", "order", e.getKey(), "book", sent.getRecordMetadata().partition(), "offset", sent.getRecordMetadata().offset(), "cook_ms",
                    Integer.valueOf(sent.getProducerRecord().value().split(":")[1]));
            }
        }

        /** Khách tới đều đều: đúng mỗi nhịp một đơn cho mỗi quyển, bếp có mở hay không. */
        void customers(int everyMs, int cookMs, int... to) {
            serving = true;
            door = Thread.ofVirtual().start(() -> {
                try {
                    for (long at = System.currentTimeMillis(); serving; at += everyMs) {
                        var trip = new LinkedHashMap<Integer, CompletableFuture<SendResult<String, String>>>();
                        for (int book : to) {
                            int order = next.incrementAndGet();
                            trip.put(order, kafka.send(name, book, "khach-" + order, order + ":" + cookMs));
                        }
                        confirm(trip);
                        Thread.sleep(Math.max(0, at + everyMs - System.currentTimeMillis()));
                    }
                } catch (Exception failure) {
                    log.add(name, "khach", "CUSTOMERS_FAILED", "message", failure.toString());
                }
            });
        }

        void mark(String what) { log.add(name, "dao-dien", "MARK", "what", what); }

        void pause(int seconds) throws InterruptedException { Thread.sleep(seconds * 1000L); }

        void until(String what, BooleanSupplier done) throws InterruptedException { Director.until(name + ": " + what, done); }

        Timeline timeline() {
            var all = new ArrayList<>(log.ofRound(name));
            for (var c : cooks.values()) if (!c.closed) all.addAll(c.seen());
            return new Timeline(all);
        }

        void put(String key, Object value) { summary.put(key, value); }

        /** Khách ngưng gọi. everyone: đợi bàn nào cũng có phần rồi mới đóng cửa. Đếm phần ăn từ tệp nằm ngoài bếp. */
        void finish(boolean everyone) throws Exception {
            serving = false;
            if (door != null) door.join();
            if (everyone) {
                until("bàn nào cũng có phần", () -> Timeline.portions(next.get(), outside.received()).values().stream().allMatch(n -> n > 0));
                until("đã báo hết", () -> total(groups.lag(name, books)) == 0);
                pause(1);
            }
            for (var c : cooks.values()) if (!c.closed) c.stop("dong-cua " + c.who, false);
            open = false;
            watcher.join();
            if (counter != null) counter.join();
            var received = outside.received();
            log.add(name, "ban", "TABLE", "received", received, "notebook", outside.notes());
            var portions = Timeline.portions(next.get(), received);
            put("sent", portions.size());
            put("got_two", with(portions, 2, 2));
            put("got_more", with(portions, 3, Integer.MAX_VALUE));
            put("got_none", with(portions, 0, 0));
            summaries.put(name, summary);
        }

        private List<Integer> with(Map<Integer, Integer> portions, int from, int to) {
            return portions.entrySet().stream().filter(e -> e.getValue() >= from && e.getValue() <= to).map(Map.Entry::getKey).toList();
        }

        @Override
        public void close() {
            serving = false;
            open = false;
            for (var c : cooks.values()) c.process.destroyForcibly();
            System.out.println(name + " " + EventLog.json(summary));
        }
    }

    private final class Cook {
        final String who;
        final Process process;
        private final Round round;
        private final EventLog.Tail tail;
        private final Path file;
        private volatile boolean closed;

        Cook(Round round, String who, String setting, String... extra) throws Exception {
            this.round = round;
            this.who = who;
            file = live.resolve(round.name + "-" + who + ".events");
            tail = new EventLog.Tail(file);
            var jar = System.getProperty("java.class.path").split(File.pathSeparator)[0];
            var command = new ArrayList<>(List.of("java", "-Xmx64m", "-XX:+UseSerialGC", "-XX:TieredStopAtLevel=1", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8", "-jar", jar,
                "--spring.profiles.active=bep", "--spring.config.additional-location=file:settings/" + setting + ".yml", "--spring.kafka.consumer.client-id=" + who,
                "--lab.round=" + round.name, "--lab.who=" + who, "--lab.out=" + file, "--lab.outside=" + live));
            command.addAll(List.of(extra));
            log.add(round.name, who, "OPENED", "setting", setting);
            process = new ProcessBuilder(command).redirectErrorStream(true).redirectOutput(Path.of("artifacts/logs", round.name + "-" + who + ".log").toFile()).start();
        }

        List<EventLog.Event> seen() {
            check(closed || process.isAlive() || Files.exists(file), round.name + " " + who + " chết lúc khởi động");
            return tail.read();
        }

        boolean has(String type) { return seen().stream().anyMatch(e -> e.type().equals(type)); }

        void stop(String mark, boolean kill) throws Exception {
            check(process.isAlive(), round.name + " " + who + ": còn chạy tới lúc bị tắt");
            round.mark(mark);
            long at = System.currentTimeMillis();
            if (kill) process.destroyForcibly(); else process.destroy();
            check(process.waitFor(60, TimeUnit.SECONDS), round.name + " " + who + ": tiến trình đã dừng");
            log.addAll(tail.read());
            closed = true;
            log.add(round.name, who, "CLOSED", "signal", kill ? "SIGKILL" : "SIGTERM", "exit", process.exitValue(), "took_ms", System.currentTimeMillis() - at);
        }
    }

    private void write(long began) throws Exception {
        var client = new Properties();
        try (var stream = KafkaProducer.class.getResourceAsStream("/kafka/kafka-version.properties")) { client.load(stream); }
        String runtime = "java=" + Runtime.version().feature() + " boot=" + SpringBootVersion.getVersion() + " spring-kafka="
            + KafkaTemplate.class.getPackage().getImplementationVersion() + " kafka-clients=" + client.getProperty("version");
        Files.writeString(Path.of("artifacts/crash.json"), "{\"run\":\"spring-long08-crash-" + Instant.now() + "\",\"passed\":" + passed + ",\"runtime\":\"" + runtime
            + "\",\"took_s\":" + (System.nanoTime() - began) / 1_000_000_000 + ",\n\"rounds\":" + EventLog.json(summaries) + ",\n\"events\":" + log.json() + "}\n");
    }

    private static void until(String what, BooleanSupplier done) throws InterruptedException {
        long deadline = System.nanoTime() + 240_000_000_000L;
        while (!done.getAsBoolean()) {
            if (System.nanoTime() > deadline) throw new IllegalStateException("Quá lâu: " + what);
            Thread.sleep(100);
        }
    }

    private static void check(boolean ok, String what) {
        if (!ok) throw new IllegalStateException(what);
    }
}
