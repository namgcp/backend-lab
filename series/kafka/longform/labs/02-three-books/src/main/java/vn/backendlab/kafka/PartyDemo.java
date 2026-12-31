package vn.backendlab.kafka;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;

/** Ba buổi trưa đông như nhau: một bếp một quyển, ba bếp một quyển, ba bếp ba quyển. Sau đó bật màn hình và tra cứu. */
public final class PartyDemo {
    record Event(long at, String who, String event, String id, String value) { }

    private final List<Event> events = new CopyOnWriteArrayList<>();
    private final List<Process> running = new CopyOnWriteArrayList<>();
    private volatile String runtime;

    public static void main(String[] args) throws Exception {
        new PartyDemo().execute();
    }

    private Process start(String who, String role, String topic) throws IOException {
        var builder = new ProcessBuilder("java", "-Dstdout.encoding=UTF-8", "-jar", "target/three-books-1.0.0.jar").redirectErrorStream(true);
        builder.environment().put("LAB_ROLE", role);
        builder.environment().put("LAB_TOPIC", topic);
        builder.environment().put("LAB_GROUP", role.equals("kitchen") ? topic : who);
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

    private List<Event> of(String who, String event) {
        return events.stream().filter(e -> e.who.startsWith(who) && e.event.equals(event)).toList();
    }

    private static void until(String what, BooleanSupplier done) throws InterruptedException {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(60);
        while (!done.getAsBoolean()) {
            if (System.nanoTime() > deadline) throw new IllegalStateException("Quá lâu: " + what);
            Thread.sleep(20);
        }
    }

    private static void finish(Process process) throws InterruptedException {
        if (!process.waitFor(60, TimeUnit.SECONDS) || process.exitValue() != 0) throw new IllegalStateException("Một vai trò không hoàn tất");
    }

    private void noon(String topic) throws Exception {
        var customers = start("khach/" + topic, "party", topic);
        finish(customers);
        until("bếp làm hết " + topic, () -> of("bep/" + topic + "/", "COOKED").size() >= Party.ORDERS);
    }

    private static void check(boolean ok, String what) {
        System.out.println((ok ? "PASS " : "FAIL ") + what);
        if (!ok) throw new IllegalStateException(what);
    }

    private void execute() throws Exception {
        var kitchens = Map.of("mot-bep", 1, "ba-bep-mot-quyen", 3, "ba-bep-ba-quyen", 3);
        var order = List.of("mot-bep", "ba-bep-mot-quyen", "ba-bep-ba-quyen");
        try {
            finish(start("chu-quan", "topics", "-"));
            for (var topic : order) for (int i = 1; i <= kitchens.get(topic); i++) start("bep/" + topic + "/" + i, "kitchen", topic);
            until("các bếp mở", () -> of("bep/", "RUNTIME").size() == 7);
            Thread.sleep(6000);  // Chờ các nhóm đọc chia xong partition.
            for (var topic : order) noon(topic);
            finish(start("tra-cuu", "finder", "-"));
            start("man-hinh-mot-quyen", "board", "ba-bep-mot-quyen");
            start("man-hinh-ba-quyen", "board", "ba-bep-ba-quyen");
            until("màn hình đọc hết", () -> of("man-hinh-mot-quyen", "BOARD").size() >= Party.ORDERS && of("man-hinh-ba-quyen", "BOARD").size() >= Party.ORDERS);
            Thread.sleep(500);
        } catch (Exception error) {
            Files.write(Path.of("artifacts/party-failed.txt"), events.stream().map(Event::toString).toList());
            throw error;
        } finally {
            running.forEach(p -> p.toHandle().destroy());
        }
        for (var topic : order) {
            var cooked = of("bep/" + topic + "/", "COOKED");
            long first = of("khach/" + topic, "SENT").getFirst().at;
            long last = cooked.stream().mapToLong(Event::at).max().orElseThrow();
            var share = new TreeMap<String, Integer>();
            cooked.forEach(e -> share.merge(e.who, 1, Integer::sum));
            System.out.printf("%s: xong sau %.2f giây, %s%n", topic, (last - first) / 1000.0, share);
            check(cooked.size() == 240 && cooked.stream().map(Event::id).distinct().count() == 240, topic + ": đủ 240 đơn, không đơn nào nấu hai lần");
        }
        check(of("bep/ba-bep-mot-quyen/", "COOKED").stream().map(Event::who).distinct().count() == 1, "một quyển: chỉ một trong ba bếp có việc");
        check(of("bep/ba-bep-ba-quyen/", "COOKED").stream().map(Event::who).distinct().count() == 3, "ba quyển: cả ba bếp có việc");
        System.out.println("màn hình một quyển: " + of("man-hinh-mot-quyen", "BOARD").getLast().value);
        System.out.println("màn hình ba quyển: " + of("man-hinh-ba-quyen", "BOARD").getLast().value);
        of("tra-cuu", "FOUND").forEach(e -> System.out.println("dòng 15: " + e.id + " " + e.value));
        of("tra-cuu", "END").forEach(e -> System.out.println("số dòng: " + e.id + " " + e.value));

        long zero = events.getFirst().at;
        var json = new StringBuilder("{\"run\":\"spring-long02-party-" + Instant.now() + "\",\"passed\":true,\"runtime\":\"" + runtime
            + "\",\"orders\":240,\"gap_ms\":25,\"work_ms\":50,\"events\":[");
        for (var e : events) json.append(e == events.getFirst() ? "" : ",").append("{\"ms\":").append(e.at - zero).append(",\"who\":\"").append(e.who)
            .append("\",\"event\":\"").append(e.event).append("\",\"id\":\"").append(e.id).append("\",\"value\":\"").append(e.value.replace("\"", "'")).append("\"}");
        Files.deleteIfExists(Path.of("artifacts/party-failed.txt"));
        Files.writeString(Path.of("artifacts/party.json"), json.append("]}\n"));
        System.out.println("ĐẠT, bằng chứng: artifacts/party.json");
        System.exit(0);
    }
}
