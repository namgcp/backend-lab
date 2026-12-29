package vn.backendlab.kafka;

import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.TimeUnit;

/** Chạy ba tình huống thật bằng Docker Compose của riêng lab và lưu bằng chứng. */
public final class EvidenceRunner {
    private final Path artifacts = Path.of("artifacts");
    private final String runId = "spring-long01-" + Instant.now().toString().replace(":", "-");
    private final List<Event> observations = new ArrayList<>();
    private final List<String> commands = new ArrayList<>();
    private int commandIndex;
    private String runtime;

    record Result(int exit, String output) { }
    record Event(long epochMs, String event, String orderId, String value) {
        String json() {
            return "{\"epoch_ms\":" + epochMs + ",\"event\":" + q(event)
                + ",\"orderId\":" + q(orderId) + ",\"value\":" + q(value) + "}";
        }
    }

    public static void main(String[] args) throws Exception {
        new EvidenceRunner().execute();
    }

    private Result run(String... args) throws Exception {
        commands.add(Arrays.toString(args));
        System.out.println("RUN " + String.join(" ", args));
        Path log = artifacts.resolve(String.format("%02d-command.log", ++commandIndex));
        var process = new ProcessBuilder(args).redirectErrorStream(true).redirectOutput(log.toFile()).start();
        if (!process.waitFor(90, TimeUnit.SECONDS)) {
            process.destroyForcibly();
            throw new IllegalStateException("Command timeout: " + Arrays.toString(args));
        }
        return new Result(process.exitValue(), Files.readString(log));
    }

    private String ok(String... args) throws Exception {
        var result = run(args);
        check(result.exit == 0, "Lệnh thất bại: " + Arrays.toString(args) + "\n" + result.output);
        return result.output;
    }

    private static void check(boolean ok, String message) {
        if (!ok) throw new IllegalStateException(message);
    }

    private static List<Event> events(String output) {
        var found = new ArrayList<Event>();
        for (var line : output.split("\\R")) {
            int start = line.indexOf("LAB|");
            if (start < 0) continue;
            String[] cells = line.substring(start).split("\\|", 5);
            if (cells.length == 5) found.add(new Event(Long.parseLong(cells[1]), cells[2], cells[3], cells[4]));
        }
        return found;
    }

    private void send(String id, boolean success) throws Exception {
        var result = run("make", "order", "ORDER_ID=" + id);
        check(success ? result.exit == 0 : result.exit != 0, "Kết quả gửi khác dự kiến: " + id);
        var found = events(result.output);
        runtime = found.stream().filter(e -> e.event.equals("RUNTIME")).findFirst().orElseThrow().value;
        var event = found.stream().filter(e -> e.orderId.equals(id)).findFirst().orElseThrow();
        check(event.event.equals(success ? "SENT" : "SEND_FAILED"), "Log gửi không khớp: " + id);
        observations.add(event);
    }

    private void received(String id) throws Exception {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(55);
        while (System.nanoTime() < deadline) {
            var output = ok("docker", "compose", "logs", "--no-color", "consumer");
            var found = events(output).stream().filter(e -> e.event.equals("RECEIVED") && e.orderId.equals(id)).findFirst();
            if (found.isPresent()) {
                observations.add(found.get());
                return;
            }
            Thread.sleep(500);
        }
        throw new IllegalStateException("Consumer chưa nhận " + id);
    }

    private void waitCommitted() throws Exception {
        for (int attempt = 0; attempt < 12; attempt++) {
            String output = ok("make", "group");
            for (String line : output.split("\\R")) {
                String[] cells = line.strip().split("\\s+");
                if (cells.length >= 4 && cells[0].equals("kitchen-long01") && cells[1].equals("don-hang")
                        && cells[2].equals("0") && cells[3].matches("[1-9][0-9]*")) return;
            }
            Thread.sleep(500);
        }
        throw new IllegalStateException("Chưa xác minh commit đơn đầu trước khi dừng consumer");
    }

    private void stopped(String service, String event) throws Exception {
        ok("docker", "compose", "stop", service);
        String running = ok("docker", "compose", "ps", "--status", "running", "--services");
        check(running.lines().noneMatch(service::equals), service + " vẫn chạy");
        mark(event, "docker compose xác nhận service đã dừng");
    }

    private void mark(String event, String value) {
        observations.add(new Event(System.currentTimeMillis(), event, "-", value));
    }

    private void execute() throws Exception {
        Files.createDirectories(artifacts);
        Files.deleteIfExists(artifacts.resolve("evidence.json"));
        String brokerVersion;
        String brokerDigest;
        String mavenDigest;
        try {
            ok("make", "down");
            ok("make", "up");
            brokerVersion = ok("docker", "compose", "exec", "-T", "kafka", "/opt/kafka/bin/kafka-topics.sh", "--version").strip();
            brokerDigest = ok("docker", "image", "inspect", "apache/kafka:4.4.0", "--format", "{{json .RepoDigests}}").strip();
            mavenDigest = ok("docker", "image", "inspect", "maven:3.9.12-eclipse-temurin-21", "--format", "{{json .RepoDigests}}").strip();
            ok("make", "consumer");
            send("DH-001", true);
            received("DH-001");
            waitCommitted();
            stopped("consumer", "CONSUMER_STOPPED");
            send("DH-002", true);
            String pausedLogs = ok("docker", "compose", "logs", "--no-color", "consumer");
            check(events(pausedLogs).stream().noneMatch(e -> e.orderId.equals("DH-002")), "Consumer đã nhận khi phải đang dừng");
            ok("make", "consumer");
            mark("CONSUMER_STARTED", "docker compose khởi động lại consumer");
            received("DH-002");
            stopped("kafka", "BROKER_STOPPED");
            send("DH-003", false);
            ok("make", "kafka-start");
            mark("BROKER_STARTED", "healthcheck Kafka đạt sau khởi động lại");
            send("DH-004", true);
            received("DH-004");
            ok("docker", "compose", "logs", "--no-color", "kafka", "consumer");
        } finally {
            run("docker", "compose", "logs", "--no-color");
            ok("make", "down");
        }
        var hashes = new TreeMap<String, String>();
        try (var paths = Files.walk(Path.of("src"))) {
            for (var path : paths.filter(Files::isRegularFile).toList()) hashes.put(path.toString(), sha(path));
        }
        for (String name : List.of("pom.xml", "compose.yaml", "Makefile")) hashes.put(name, sha(Path.of(name)));
        String sourceHashes = String.join(",", hashes.entrySet().stream().map(e -> q(e.getKey()) + ":" + q(e.getValue())).toList());
        String evidence = "{\"run\":" + q(runId) + ",\"passed\":true,\"cleanup\":\"make down completed\","
            + "\"runtime\":" + q(runtime) + ",\"broker_version\":" + q(brokerVersion)
            + ",\"broker_image\":" + q(brokerDigest) + ",\"maven_image\":" + q(mavenDigest)
            + ",\"observations\":[" + String.join(",", observations.stream().map(Event::json).toList()) + "]"
            + ",\"commands\":[" + String.join(",", commands.stream().map(EvidenceRunner::q).toList()) + "]"
            + ",\"source_sha256\":{" + sourceHashes + "}}\n";
        Files.writeString(artifacts.resolve("evidence.json"), evidence, StandardCharsets.UTF_8);
        System.out.println("ĐẠT " + runId + ": " + observations.size() + " quan sát; đã make down");
    }

    private static String sha(Path path) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(path)));
    }

    private static String q(String text) {
        return "\"" + text.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t") + "\"";
    }
}
