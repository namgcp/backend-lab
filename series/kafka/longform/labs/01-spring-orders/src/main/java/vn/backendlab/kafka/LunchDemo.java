package vn.backendlab.kafka;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;

/** Chạy cùng một giờ trưa hai lần: gọi thẳng bếp, rồi đi qua Kafka. Bếp tắt sau đơn 15, được bật lại từ đơn 30. */
public final class LunchDemo {
    private static final int STOP_AFTER = 15;
    private static final int START_AFTER = 30;

    record Event(long at, String who, String event, String id, String value) { }

    private final List<Event> events = new CopyOnWriteArrayList<>();
    private final List<Process> running = new CopyOnWriteArrayList<>();
    private String runtime;

    public static void main(String[] args) throws Exception {
        new LunchDemo().execute();
    }

    private Process start(String who, String role) throws IOException {
        var builder = new ProcessBuilder("java", "-Dstdout.encoding=UTF-8", "-jar", "target/spring-orders-1.0.0.jar").redirectErrorStream(true);
        builder.environment().put("LAB_ROLE", role);
        if (role.equals("kitchen-direct")) builder.environment().put("SPRING_MAIN_WEB_APPLICATION_TYPE", "servlet");
        var process = builder.start();
        running.add(process);
        Thread.ofVirtual().start(() -> {
            try (var reader = new BufferedReader(new InputStreamReader(process.getInputStream(), StandardCharsets.UTF_8))) {
                for (String line; (line = reader.readLine()) != null; ) {
                    String[] c = line.split("\\|", 5);
                    if (c.length != 5 || !c[0].equals("LAB")) { System.err.println(who + ": " + line); continue; }
                    if (c[2].equals("RUNTIME")) runtime = c[4];
                    events.add(new Event(Long.parseLong(c[1]), who, c[2], c[3], c[4]));
                }
            } catch (IOException ignored) { }
        });
        return process;
    }

    private long count(String who, String event) {
        return events.stream().filter(e -> e.who.equals(who) && e.event.equals(event)).count();
    }

    private static void until(String what, BooleanSupplier done) throws InterruptedException {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(40);
        while (!done.getAsBoolean()) {
            if (System.nanoTime() > deadline) throw new IllegalStateException("Quá lâu: " + what);
            Thread.sleep(20);
        }
    }

    private void mark(String who, String event) {
        events.add(new Event(System.currentTimeMillis(), who, event, "-", "-"));
    }

    private void stop(Process process) throws InterruptedException {
        process.toHandle().destroy();  // Process.destroy() đóng luôn luồng log và nuốt dòng cuối của bếp.
        if (!process.waitFor(20, TimeUnit.SECONDS)) throw new IllegalStateException("Ứng dụng không dừng");
    }

    /** Trả về lúc bếp tắt hẳn và lúc bếp được bật lại. */
    private void lunch(String mode) throws Exception {
        String kitchen = "bep-" + mode, rush = "khach-" + mode;
        var first = start(kitchen, "kitchen-" + mode);
        until("bếp mở", () -> count(kitchen, "RUNTIME") == 1);
        if (mode.equals("kafka")) Thread.sleep(4000);  // Chờ nhóm đọc ổn định.
        var customers = start(rush, "rush-" + mode);
        until("đơn " + STOP_AFTER, () -> count(rush, "ORDER_OK") + count(rush, "ORDER_FAILED") >= STOP_AFTER);
        mark(kitchen, "KITCHEN_STOPPING");
        stop(first);
        mark(kitchen, "KITCHEN_STOPPED");
        until("đơn " + START_AFTER, () -> count(rush, "ORDER_OK") + count(rush, "ORDER_FAILED") >= START_AFTER);
        mark(kitchen, "KITCHEN_STARTING");
        var second = start(kitchen, "kitchen-" + mode);
        if (!customers.waitFor(60, TimeUnit.SECONDS)) throw new IllegalStateException("Giờ trưa không kết thúc");
        until("đủ sự kiện khách", () -> count(rush, "ORDER_OK") + count(rush, "ORDER_FAILED") == LunchRush.ORDERS);
        until("bếp làm hết", () -> distinct(kitchen, "KITCHEN") >= count(rush, "ORDER_OK"));
        Thread.sleep(1500);
        stop(second);
    }

    private long distinct(String who, String event) {
        return events.stream().filter(e -> e.who.equals(who) && e.event.equals(event)).map(Event::id).distinct().count();
    }

    private static void check(boolean ok, String what) {
        System.out.println((ok ? "PASS " : "FAIL ") + what);
        if (!ok) throw new IllegalStateException(what);
    }

    private void execute() throws Exception {
        try {
            // Hai giờ trưa không dùng chung gì ngoài CPU nên chạy cùng lúc.
            var direct = java.util.concurrent.CompletableFuture.runAsync(() -> {
                try { lunch("direct"); } catch (Exception e) { throw new IllegalStateException(e); }
            });
            lunch("kafka");
            direct.get(60, TimeUnit.SECONDS);
            start("thong-ke", "stats");
            until("thống kê đọc đủ", () -> distinct("thong-ke", "STATS") == LunchRush.ORDERS);
            Thread.sleep(1000);
        } catch (Exception error) {
            // Lần chạy lỗi vẫn để lại sự kiện để tìm nguyên nhân; không dùng file này làm bằng chứng.
            Files.write(Path.of("artifacts/lunch-failed.txt"), events.stream().map(Event::toString).toList());
            throw error;
        } finally {
            running.forEach(Process::destroy);
        }
        long failed = count("khach-direct", "ORDER_FAILED");
        check(failed > 0, "gọi thẳng: có đơn hỏng khi bếp tắt (" + failed + "/60)");
        check(count("khach-kafka", "ORDER_OK") == 60, "qua Kafka: gửi được đủ 60 đơn dù bếp tắt");
        check(distinct("bep-kafka", "KITCHEN") == 60, "qua Kafka: bếp làm đủ 60 đơn");
        var order = events.stream().filter(e -> e.who.equals("bep-kafka") && e.event.equals("KITCHEN")).map(Event::id).toList();
        check(order.size() == 60 && order.equals(order.stream().sorted().toList()), "bếp làm đúng thứ tự, không đơn nào lặp");
        check(count("thong-ke", "STATS") == 60, "ứng dụng thống kê ra đời sau vẫn đọc đủ 60 đơn");

        long zero = events.get(0).at;
        var json = new StringBuilder("{\"run\":\"spring-long01-lunch-" + Instant.now() + "\",\"passed\":true,\"runtime\":\"" + runtime
            + "\",\"orders\":60,\"gap_ms\":200,\"work_ms\":50,\"direct_failed\":" + failed + ",\"events\":[");
        for (var e : events) json.append(e == events.get(0) ? "" : ",").append("{\"ms\":").append(e.at - zero).append(",\"who\":\"").append(e.who)
            .append("\",\"event\":\"").append(e.event).append("\",\"id\":\"").append(e.id).append("\",\"value\":\"").append(e.value).append("\"}");
        Files.createDirectories(Path.of("artifacts"));
        Files.deleteIfExists(Path.of("artifacts/lunch-failed.txt"));
        Files.writeString(Path.of("artifacts/lunch.json"), json.append("]}\n"));
        System.out.println("ĐẠT, bằng chứng: artifacts/lunch.json");
        System.exit(0);
    }
}
