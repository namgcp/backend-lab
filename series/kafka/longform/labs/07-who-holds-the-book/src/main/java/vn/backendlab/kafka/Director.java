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
 * Mỗi buổi một bộ sổ, một tên nhóm riêng, nên vài buổi chạy cùng lúc mà không dính nhau.
 * Mỗi bếp là một tiến trình Spring Boot thật; "cúp điện" là SIGKILL, "tắt đàng hoàng" là SIGTERM, "đứng hình" là SIGSTOP rồi SIGCONT.
 */
@Component
@Profile("!bep")
class Director {
    /** Đơn bình thường nấu 100 ms. */
    private static final int QUICK = 100;
    /** Máy chỉ chịu nổi chừng này bếp mở cùng lúc. */
    private final Semaphore stoves = new Semaphore(7, true);

    private boolean passed;
    /** Chỉ chạy một buổi, để trống là chạy hết. */
    private final String only;
    /** Tệp sự kiện của các bếp đang chạy: để trong container, không qua thư mục chia sẻ với máy. */
    private Path live;
    private final EventLog log;
    private final KafkaAdmin admin;
    private final KafkaTemplate<String, String> kafka;
    private final Groups groups;
    private final Map<String, Object> summaries = java.util.Collections.synchronizedMap(new TreeMap<>());

    @SuppressWarnings("unchecked")
    Director(EventLog log, KafkaAdmin admin, KafkaTemplate<?, ?> kafka, Groups groups, @Value("${lab.only:}") String only) {
        this.only = only;
        this.log = log;
        this.admin = admin;
        this.kafka = (KafkaTemplate<String, String>) kafka;
        this.groups = groups;
    }

    interface Script { void play(Round round) throws Exception; }

    void run() throws Exception {
        long began = System.nanoTime();
        live = Files.createTempDirectory("bep");
        Files.createDirectories(Path.of("artifacts/logs"));
        try (var pool = Executors.newVirtualThreadPerTaskExecutor()) {
            var all = new LinkedHashMap<String, Future<?>>();
            // Buổi dài đi trước.
            start(pool, all, "don-lau", 2, 2, r -> slowOrder(r, "muoi-giay", 75));
            start(pool, all, "chet-roi-mo-lai", 2, 2, r -> powerCut(r, "mac-dinh", true));
            start(pool, all, "chet-roi-mo-lai-hop-tac", 2, 2, r -> powerCut(r, "hop-tac", true));
            start(pool, all, "mo-lai-mot-minh", 1, 1, r -> aloneAgain(r, 0));
            start(pool, all, "mo-lai-sau-20-giay", 1, 1, r -> aloneAgain(r, 20));
            start(pool, all, "chet-khong-mo-lai", 2, 2, r -> powerCut(r, "mac-dinh", false));
            start(pool, all, "bang-ten-nghi", 2, 2, r -> goodbye(r, "bang-ten"));
            start(pool, all, "me-muoi", 2, 2, r -> bigBatch(r, "muoi-giay", 45));
            start(pool, all, "me-muoi-record", 2, 2, r -> bigBatch(r, "me-muoi-record", 45));
            start(pool, all, "them-nguoi", 3, 3, r -> newcomer(r, "mac-dinh"));
            start(pool, all, "them-nguoi-hop-tac", 3, 3, r -> newcomer(r, "hop-tac"));
            start(pool, all, "bang-ten-mo-lai", 2, 2, r -> powerCut(r, "bang-ten", true));
            start(pool, all, "chet-sau-giay", 2, 2, r -> powerCut(r, "sau-giay", false));
            start(pool, all, "tat-dang-hoang", 2, 2, r -> goodbye(r, "mac-dinh"));
            start(pool, all, "dung-hinh-6", 2, 2, r -> frozen(r, "sau-giay"));
            start(pool, all, "dung-hinh-45", 2, 2, r -> frozen(r, "mac-dinh"));
            start(pool, all, "don-lau-noi-gio", 2, 2, r -> slowOrder(r, "ba-muoi-giay", 0));
            start(pool, all, "me-ba", 2, 2, r -> bigBatch(r, "me-ba", 0));
            start(pool, all, "them-tay", 3, 1, this::moreHands);
            var failed = new ArrayList<String>();
            for (var e : all.entrySet()) try { e.getValue().get(); } catch (Exception error) { error.printStackTrace(); failed.add(e.getKey()); }
            check(failed.isEmpty(), "buổi hỏng: " + failed);
            if (only.isEmpty()) expectations();
            passed = true;
        } finally {
            write(began);
        }
        System.out.println("ĐẠT, bằng chứng: artifacts/rebalance.json, " + (System.nanoTime() - began) / 1_000_000_000 + " giây");
    }

    private void start(java.util.concurrent.ExecutorService pool, Map<String, Future<?>> all, String name, int books, int size, Script script) {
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

    /** Quán chỉ có một bếp. Cúp điện, tối chừng này giây rồi mở lại, đơn đang chờ sẵn. Trong nhóm lúc đó có những ai? */
    private void aloneAgain(Round r, int darkSeconds) throws Exception {
        var khoa = r.open("2-khoa", "mac-dinh");
        r.settled(1);
        r.customers(1000, 0);
        r.pause(4);
        khoa.stop("cup-dien", true);
        r.pause(darkSeconds);
        var again = r.open("2-khoa-lai", "mac-dinh");
        r.until("mở lại được giao sổ", () -> again.has("ASSIGNED"));
        r.finish();
        var t = r.timeline();
        Long waited = t.handedOver("2-khoa-lai", 0, t.mark("mo 2-khoa-lai"));
        r.put("reopened_after_cut_ms", t.mark("mo 2-khoa-lai") - t.mark("cup-dien"));
        r.put("waited_since_open_ms", waited);
        r.put("waited_since_cut_ms", t.handedOver("2-khoa-lai", 0, t.mark("cup-dien")));
    }

    /** Hai bếp, mỗi người một quyển. Khoa cúp điện. Mở lại hoặc không. Anh Sơn có bị ảnh hưởng không? */
    private void powerCut(Round r, String setting, boolean reopen) throws Exception {
        r.pair(setting);
        var khoa = r.cooks.get("2-khoa");
        int book = r.timeline().holds("2-khoa").getFirst();
        r.customers(1000, 0, 1);
        r.pause(4);
        khoa.stop("cup-dien", true);
        if (reopen) r.open("2-khoa-lai", setting, "--lab.badge=2-khoa");
        long cut = r.timeline().mark("cup-dien");
        r.until("quyển của Khoa có người nấu lại", () -> r.timeline().events().stream()
            .anyMatch(e -> e.at() > cut && e.type().equals("START") && e.get("book").equals(book) && !e.who().equals("2-khoa")));
        r.pause(4);
        r.finish();
        var t = r.timeline();
        r.put("khoa_book_idle", gap(t.longestGap(book, cut, Long.MAX_VALUE)));
        r.put("son_book_idle", gap(t.longestGap(1 - book, cut, Long.MAX_VALUE)));
        r.put("son_got_khoa_book_after_ms", t.handedOver("1-son", book, cut));
        if (reopen) r.put("reopened_waited_ms", t.handedOver("2-khoa-lai", book, t.mark("mo 2-khoa-lai")));
    }

    /** Khoa tắt đàng hoàng, không quay lại. */
    private void goodbye(Round r, String setting) throws Exception {
        r.pair(setting);
        int book = r.timeline().holds("2-khoa").getFirst();
        r.customers(1000, 0, 1);
        r.pause(4);
        r.cooks.get("2-khoa").stop("tat-dang-hoang", false);
        long off = r.timeline().mark("tat-dang-hoang");
        r.until("anh Sơn được giao thêm quyển", () -> r.timeline().handedOver("1-son", book, off) != null);
        r.pause(4);
        r.finish();
        var t = r.timeline();
        r.put("khoa_book_idle", gap(t.longestGap(book, off, Long.MAX_VALUE)));
        r.put("son_book_idle", gap(t.longestGap(1 - book, off, Long.MAX_VALUE)));
        r.put("son_got_khoa_book_after_ms", t.handedOver("1-son", book, off));
    }

    /** Máy của Khoa đứng hình 12 giây giữa một đơn 2 giây, rồi chạy tiếp như không có gì. */
    private void frozen(Round r, String setting) throws Exception {
        r.pair(setting);
        var khoa = r.cooks.get("2-khoa");
        int book = r.timeline().holds("2-khoa").getFirst();
        r.customers(1000, 1 - book);
        int order = r.send(book, 2000);
        khoa.started(order);
        khoa.signal("STOP");
        r.mark("dung-hinh");
        r.pause(12);
        r.mark("tinh-lai");
        khoa.signal("CONT");
        r.until("đơn dở đã xong", () -> khoa.seen().stream().anyMatch(e -> e.type().equals("DONE") && e.order() == order));
        r.pause(8);
        r.finish();
        var t = r.timeline();
        r.put("frozen_order", order);
        r.put("frozen_order_cooked", t.cooked().get(order));
        r.put("son_got_khoa_book_after_ms", t.handedOver("1-son", book, t.mark("dung-hinh")));
    }

    /** Một mẻ năm đơn vào quyển của Khoa, đơn giữa mẻ nấu 15 giây. watch = 0: đợi xong hẳn; khác 0: nhìn chừng đó giây rồi ngưng. */
    private void slowOrder(Round r, String setting, int watch) throws Exception {
        r.pair(setting);
        int book = r.timeline().holds("2-khoa").getFirst();
        r.customers(1000, 1 - book);
        var batch = r.sendAll(book, QUICK, QUICK, 15_000, QUICK, QUICK);
        observe(r, "don-lau", book, batch, batch.get(2), watch);
    }

    /** Mười đơn, đơn nào cũng 1,5 giây, tới cùng lúc vào quyển của Khoa. Không đơn nào lâu, nhưng cả mẻ là 15 giây. */
    private void bigBatch(Round r, String setting, int watch) throws Exception {
        r.pair(setting);
        int book = r.timeline().holds("2-khoa").getFirst();
        var batch = r.sendAll(book, IntStream.range(0, 10).map(i -> 1500).toArray());
        observe(r, "nhan-me", book, batch, batch.getFirst(), watch);
    }

    private void observe(Round r, String mark, int book, List<Integer> batch, int focus, int watch) throws Exception {
        r.cooks.get("2-khoa").started(focus);
        r.mark(mark);
        if (watch > 0) {
            r.pause(watch);
            r.mark("ngung-nhin");
            r.put("committed_when_stopped_watching", groups.committed(r.name));
            r.put("watched_s", watch);
        } else {
            r.until("dải qua hết mẻ", () -> groups.committed(r.name).getOrDefault(book, 0L) >= batch.size());
            r.pause(4);
        }
        r.finish(watch > 0);
        var t = r.timeline();
        var cooked = t.cooked();
        var times = new LinkedHashMap<Integer, Integer>();
        for (int order : batch) times.put(order, cooked.get(order));
        r.put("focus_order", focus);
        r.put("batch_cooked_times", times);
        long expired = t.events().stream().filter(e -> e.who().equals("2-khoa") && e.type().equals("SAID") && e.get("message").toString().contains("poll timeout has expired"))
            .mapToLong(EventLog.Event::at).findFirst().orElse(0);
        r.put("khoa_heartbeats_before_leaving", expired == 0 ? null : t.events().stream().filter(e -> e.who().equals("2-khoa") && e.type().equals("HEARTBEAT") && e.at() > t.mark(mark) && e.at() < expired).count());
        r.put("left_by_poll_timeout", t.events().stream().filter(e -> e.type().equals("SAID") && e.get("message").toString().contains("poll timeout has expired")).count());
    }

    /** Ba quyển, hai bếp. Khoa đang dở một đơn 15 giây thì có người thứ ba vào; sau đó người thứ ba về. */
    private void newcomer(Round r, String setting) throws Exception {
        r.pair(setting);
        int slowBook = r.timeline().holds("2-khoa").getFirst();
        var sons = r.timeline().holds("1-son");
        r.customers(500, 0, 1, 2);
        r.pause(3);
        r.put("before", r.whoHolds());
        int order = r.send(slowBook, 15_000);
        r.cooks.get("2-khoa").started(order);
        r.mark("don-15-giay");
        var third = r.open("3-moi", setting);
        r.until("người mới có sổ", () -> !r.timeline().holds("3-moi").isEmpty());
        r.settled(3);
        r.pause(3);
        long opened = r.timeline().mark("mo 3-moi");
        r.put("after_join", r.whoHolds());
        r.put("newcomer_waited_ms", IntStream.range(0, 3).mapToObj(b -> r.timeline().handedOver("3-moi", b, opened)).filter(java.util.Objects::nonNull).min(Long::compare).orElse(null));
        r.mark("on-dinh");
        r.pause(3);
        third.stop("nguoi-moi-ve", false);
        r.settled(2);
        r.pause(4);
        r.put("after_leave", r.whoHolds());
        r.finish();
        var t = r.timeline();
        r.put("slow_order_book", slowBook);
        r.put("idle_when_joining", sons.stream().map(b -> gap(t.longestGap(b, opened, t.mark("on-dinh")))).toList());
        r.put("idle_when_leaving", IntStream.range(0, 3).mapToObj(b -> gap(t.longestGap(b, t.mark("nguoi-moi-ve"), Long.MAX_VALUE))).toList());
    }

    /** Một ứng dụng, đổi concurrency 1, 3, 4. Ba quyển, mỗi quyển ba đơn một giây. */
    private void moreHands(Round r) throws Exception {
        for (int hands : List.of(1, 3, 4)) {
            var cook = r.open("tay-" + hands, "tay-" + hands);
            r.until("đủ tay", () -> {
                var g = groups.look(r.name);
                return g.state().equals("Stable") && g.members().size() == hands && g.books() == 3;
            });
            var trip = new ArrayList<Integer>();
            for (int book = 0; book < 3; book++) trip.addAll(r.sendAll(book, 1000, 1000, 1000));
            r.until("nấu xong chín đơn", () -> cook.seen().stream().filter(e -> e.type().equals("DONE") && trip.contains(e.order())).count() == 9);
            var g = groups.look(r.name);
            var row = new LinkedHashMap<String, Object>();
            row.put("members", g.members().size());
            row.put("holding", g.holding());
            cook.stop("xong-tay-" + hands, false);
            row.put("most_orders_at_once", r.timeline().busiest(cook.who));
            r.put("concurrency_" + hands, row);
        }
        r.finish();
    }

    /** Những điều phải đúng ở mọi lượt. Số giây chính xác thì mỗi lượt mỗi khác, nên chỉ kiểm khoảng. */
    private void expectations() {
        expect("mo-lai-mot-minh: đợi người cũ hết hạn", number("mo-lai-mot-minh", "waited_since_open_ms") > 40_000);
        expect("mo-lai-sau-20-giay: hạn đếm từ tiếng báo cuối, nên lúc mở lại đợi ít hơn", number("mo-lai-sau-20-giay", "waited_since_open_ms") < 30_000
            && Math.abs(number("mo-lai-sau-20-giay", "waited_since_cut_ms") - number("mo-lai-mot-minh", "waited_since_cut_ms")) < 5_000);
        expect("chet-khong-mo-lai: quyển của Khoa nằm không hơn 40 giây", idle("chet-khong-mo-lai", "khoa_book_idle") > 40_000);
        expect("chet-roi-mo-lai: anh Sơn cũng đứng hơn 30 giây", idle("chet-roi-mo-lai", "son_book_idle") > 30_000);
        expect("chet-roi-mo-lai-hop-tac: anh Sơn không đứng, quyển của Khoa vẫn chờ", idle("chet-roi-mo-lai-hop-tac", "son_book_idle") < 5_000 && idle("chet-roi-mo-lai-hop-tac", "khoa_book_idle") > 30_000);
        expect("bang-ten-mo-lai: cả hai quyển gần như không nghỉ", idle("bang-ten-mo-lai", "son_book_idle") < 5_000 && idle("bang-ten-mo-lai", "khoa_book_idle") < 15_000);
        expect("bang-ten-nghi: tắt đàng hoàng mà vẫn phải đợi", idle("bang-ten-nghi", "khoa_book_idle") > 40_000);
        expect("tat-dang-hoang: giao lại nhanh", idle("tat-dang-hoang", "khoa_book_idle") < 8_000);
        expect("chet-sau-giay: nhận ra sớm", idle("chet-sau-giay", "khoa_book_idle") < 15_000);
        expect("dung-hinh-6: nấu hai lần", number("dung-hinh-6", "frozen_order_cooked") == 2);
        expect("dung-hinh-45: nấu một lần, không ai đổi sổ", number("dung-hinh-45", "frozen_order_cooked") == 1 && summary("dung-hinh-45").get("son_got_khoa_book_after_ms") == null);
        expect("don-lau: nấu đi nấu lại mà dải không qua", batch("don-lau").stream().allMatch(n -> n > 1) && ((Map<?, ?>) summary("don-lau").get("batch_cooked_times")).get(summary("don-lau").get("focus_order")) instanceof Integer pots && pots >= 3
            && saved("don-lau", 1) < 3);
        expect("don-lau: heartbeat vẫn đều", number("don-lau", "khoa_heartbeats_before_leaving") >= 2);
        expect("don-lau-noi-gio: mỗi đơn một lần", batch("don-lau-noi-gio").stream().allMatch(n -> n == 1));
        expect("me-muoi: cả mẻ nấu lại, dải không nhúc nhích", batch("me-muoi").stream().allMatch(n -> n > 1) && saved("me-muoi", 1) == 0);
        expect("me-muoi-record: có nấu lại nhưng đi tới", saved("me-muoi-record", 1) == 10 && number("me-muoi-record", "left_by_poll_timeout") > 0);
        expect("me-ba: mỗi đơn một lần", batch("me-ba").stream().allMatch(n -> n == 1) && number("me-ba", "left_by_poll_timeout") == 0);
        expect("them-nguoi: anh Sơn đứng đợi Khoa", joining("them-nguoi").stream().allMatch(ms -> ms > 8_000));
        expect("them-nguoi-hop-tac: quyển giữ lại thì không nghỉ", joining("them-nguoi-hop-tac").stream().anyMatch(ms -> ms < 2_000) && joining("them-nguoi-hop-tac").stream().allMatch(ms -> ms < 8_000));
        for (int hands : List.of(1, 3, 4)) {
            var row = (Map<?, ?>) summary("them-tay").get("concurrency_" + hands);
            expect("them-tay " + hands, row.get("members").equals(hands) && row.get("holding").equals(Math.min(hands, 3)) && row.get("most_orders_at_once").equals(Math.min(hands, 3)));
        }
    }

    private Map<?, ?> summary(String round) { return (Map<?, ?>) summaries.get(round); }
    private long number(String round, String key) { return summary(round).get(key) instanceof Number n ? n.longValue() : -1; }
    private long idle(String round, String key) { return ((Number) ((Map<?, ?>) summary(round).get(key)).get("ms")).longValue(); }
    private List<Integer> batch(String round) { return ((Map<?, ?>) summary(round).get("batch_cooked_times")).values().stream().map(n -> (Integer) n).toList(); }
    private long saved(String round, int book) { return ((Map<?, ?>) summary(round).get("committed_when_stopped_watching")).get(book) instanceof Long n ? n : 0; }
    private List<Long> joining(String round) { return ((List<?>) summary(round).get("idle_when_joining")).stream().map(g -> (Long) ((Map<?, ?>) g).get("ms")).toList(); }

    private static void expect(String what, boolean ok) {
        System.out.println((ok ? "PASS " : "FAIL ") + what);
        check(ok, what);
    }

    private static Map<String, Object> gap(Timeline.Gap g) {
        var out = new LinkedHashMap<String, Object>();
        out.put("book", g.book());
        out.put("ms", g.ms());
        out.put("before", g.before());
        out.put("after", g.after());
        return out;
    }

    // ---------------------------------------------------------------- một buổi, một bếp

    private final class Round implements AutoCloseable {
        final String name;
        final int books;
        final Map<String, Cook> cooks = new LinkedHashMap<>();
        private final AtomicInteger next = new AtomicInteger();
        private final Map<String, Object> summary = new LinkedHashMap<>();
        private final Thread watcher;
        private volatile boolean open = true, serving;
        private Thread door;

        Round(String name, int books) {
            this.name = name;
            this.books = books;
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

        Cook open(String who, String setting, String... extra) throws Exception {
            mark("mo " + who);
            var cook = new Cook(this, who, setting, extra);
            cooks.put(who, cook);
            return cook;
        }

        /** Mở anh Sơn trước, rồi Khoa; đợi tới khi mỗi người có sổ. */
        void pair(String setting) throws Exception {
            open("1-son", setting, "--lab.badge=1-son");
            settled(1);
            open("2-khoa", setting, "--lab.badge=2-khoa");
            settled(2);
        }

        /** Nhóm ổn định, đúng chừng này người, ai cũng có sổ, sổ nào cũng có người, và giữ nguyên như vậy một giây. */
        void settled(int people) throws Exception {
            long[] since = {0};
            until("nhóm ổn định với " + people + " người", () -> {
                var g = groups.look(name);
                boolean ok = g.state().equals("Stable") && g.members().size() == people && g.holding() == people && g.books() == books
                    && cooks.values().stream().filter(c -> c.process.isAlive()).mapToInt(c -> timeline().holds(c.who).size()).sum() == books;
                if (!ok) since[0] = 0;
                else if (since[0] == 0) since[0] = System.nanoTime();
                return ok && System.nanoTime() - since[0] > 1_000_000_000L;
            });
        }

        int send(int book, int cookMs) throws Exception { return sendAll(book, cookMs).getFirst(); }

        /** Các đơn cùng một lần gửi đi chung một chuyến (linger.ms), nên bếp lấy về cả mẻ. */
        List<Integer> sendAll(int book, int... cookMs) throws Exception {
            var trip = new LinkedHashMap<Integer, CompletableFuture<SendResult<String, String>>>();
            for (int ms : cookMs) {
                int order = next.incrementAndGet();
                trip.put(order, kafka.send(name, book, String.valueOf(order), String.valueOf(ms)));
            }
            int i = 0;
            for (var e : trip.entrySet()) {
                var where = e.getValue().get(20, TimeUnit.SECONDS).getRecordMetadata();
                log.add(name, "khach", "SENT", "order", e.getKey(), "book", where.partition(), "offset", where.offset(), "cook_ms", cookMs[i++]);
            }
            return List.copyOf(trip.keySet());
        }

        /** Khách gọi món đều đều: mỗi nhịp một đơn cho mỗi quyển, tới khi buổi kết thúc. */
        void customers(int everyMs, int... to) {
            serving = true;
            door = Thread.ofVirtual().start(() -> {
                try {
                    while (serving) {
                        for (int book : to) send(book, QUICK);
                        Thread.sleep(everyMs);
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

        Map<String, Object> whoHolds() {
            var out = new LinkedHashMap<String, Object>();
            for (var m : groups.look(name).members()) out.put(m.get("client").toString(), m.get("books"));
            return out;
        }

        void put(String key, Object value) { summary.put(key, value); }

        void finish() throws Exception { finish(false); }

        /** Khách ngưng gọi. Bình thường thì đợi nấu hết rồi tắt đàng hoàng; buổi luẩn quẩn thì tắt ngang vì không có lúc nào hết. */
        void finish(boolean cutShort) throws Exception {
            serving = false;
            if (door != null) door.join();
            if (!cutShort) until("nấu hết đơn", () -> timeline().cooked().values().stream().allMatch(n -> n > 0));
            for (var c : cooks.values()) if (!c.closed) c.stop("dong-cua " + c.who, cutShort);
            open = false;
            watcher.join();
            var cooked = timeline().cooked();
            var out = new LinkedHashMap<String, Object>();
            out.put("sent", cooked.size());
            out.put("cooked_more_than_once", cooked.entrySet().stream().filter(e -> e.getValue() > 1).collect(java.util.stream.Collectors.toMap(Map.Entry::getKey, Map.Entry::getValue, (a, b) -> a, LinkedHashMap::new)));
            out.put("never_cooked", cooked.entrySet().stream().filter(e -> e.getValue() == 0).map(Map.Entry::getKey).toList());
            out.putAll(summary);
            summary.clear();
            summary.putAll(out);
            summaries.put(name, summary);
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
        final Round round;
        final String who;
        final Process process;
        private final Path file;
        private final EventLog.Tail tail;
        private volatile boolean closed;

        Cook(Round round, String who, String setting, String... extra) throws Exception {
            this.round = round;
            this.who = who;
            file = live.resolve(round.name + "-" + who + ".events");
            tail = new EventLog.Tail(file);
            var jar = System.getProperty("java.class.path").split(File.pathSeparator)[0];
            var command = new ArrayList<>(List.of("java", "-Xmx64m", "-XX:+UseSerialGC", "-XX:TieredStopAtLevel=1", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8", "-jar", jar,
                "--spring.profiles.active=bep", "--spring.config.additional-location=file:settings/" + setting + ".yml", "--spring.kafka.consumer.client-id=" + who,
                "--lab.round=" + round.name, "--lab.who=" + who, "--lab.out=" + file));
            command.addAll(List.of(extra));
            log.add(round.name, who, "OPENED", "setting", setting);
            process = new ProcessBuilder(command).redirectErrorStream(true).redirectOutput(Path.of("artifacts/logs", round.name + "-" + who + ".log").toFile()).start();
        }

        List<EventLog.Event> seen() {
            check(closed || process.isAlive() || Files.exists(file), round.name + " " + who + " chết lúc khởi động");
            return tail.read();
        }

        boolean has(String type) { return seen().stream().anyMatch(e -> e.type().equals(type)); }

        void started(int order) throws Exception {
            round.until(who + " bắt tay vào đơn " + order, () -> seen().stream().anyMatch(e -> e.type().equals("START") && e.order() == order));
        }

        void signal(String name) throws Exception {
            check(new ProcessBuilder("bash", "-c", "kill -" + name + " " + process.pid()).inheritIO().start().waitFor() == 0, "gửi được tín hiệu " + name);
        }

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
        Files.writeString(Path.of("artifacts/rebalance.json"), "{\"run\":\"spring-long07-rebalance-" + Instant.now() + "\",\"passed\":" + passed + ",\"runtime\":\"" + runtime
            + "\",\"quick_ms\":" + QUICK + ",\"took_s\":" + (System.nanoTime() - began) / 1_000_000_000 + ",\n\"rounds\":" + EventLog.json(summaries) + ",\n\"events\":" + log.json() + "}\n");
    }

    private static void until(String what, BooleanSupplier done) throws InterruptedException {
        long deadline = System.nanoTime() + 120_000_000_000L;
        while (!done.getAsBoolean()) {
            if (System.nanoTime() > deadline) throw new IllegalStateException("Quá lâu: " + what);
            Thread.sleep(100);
        }
    }

    private static void check(boolean ok, String what) {
        if (!ok) throw new IllegalStateException(what);
    }
}
