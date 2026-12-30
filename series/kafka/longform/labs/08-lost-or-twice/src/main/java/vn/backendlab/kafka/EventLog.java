package vn.backendlab.kafka;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.io.RandomAccessFile;
import java.io.Serializable;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.Base64;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.stream.Collectors;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * Mọi sự kiện có thật. Bếp có thể bị giết bất cứ lúc nào, nên mỗi sự kiện được ghi ra tệp ngay (mỗi dòng một sự kiện),
 * không đợi tới lúc tắt. Cùng một đồng hồ máy cho mọi tiến trình.
 */
@Component
class EventLog {
    record Event(long at, String round, String who, String type, LinkedHashMap<String, Object> data) implements Serializable {
        Object get(String name) { return data.get(name); }
        int order() { return ((Number) data.get("order")).intValue(); }
    }

    private final List<Event> events = new CopyOnWriteArrayList<>();
    private final Path out;

    EventLog(@Value("${lab.out:}") String out) {
        this.out = out.isEmpty() ? null : Path.of(out);
    }

    synchronized void add(String round, String who, String type, Object... pairs) {
        var data = new LinkedHashMap<String, Object>();
        for (int i = 0; i < pairs.length; i += 2) data.put((String) pairs[i], pairs[i + 1]);
        var event = new Event(System.currentTimeMillis(), round, who, type, data);
        events.add(event);
        if (out != null) append(event);
    }

    private void append(Event event) {
        try {
            var bytes = new ByteArrayOutputStream();
            try (var stream = new ObjectOutputStream(bytes)) { stream.writeObject(event); }
            Files.writeString(out, Base64.getEncoder().encodeToString(bytes.toByteArray()) + "\n", StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException failure) {
            throw new UncheckedIOException(failure);
        }
    }

    /** Đọc dần tệp sự kiện của một bếp đang chạy. Dòng cuối dở dang thì để lần sau, bếp bị giết thì dòng đó bị bỏ. */
    static final class Tail {
        private final Path file;
        private final List<Event> found = new ArrayList<>();
        private long offset;

        Tail(Path file) { this.file = file; }

        synchronized List<Event> read() {
            if (!Files.exists(file)) return List.of();
            try (var in = new RandomAccessFile(file.toFile(), "r")) {
                in.seek(offset);
                var fresh = new ByteArrayOutputStream();
                var part = new byte[65_536];
                for (int n; (n = in.read(part)) > 0; ) fresh.write(part, 0, n);
                String text = fresh.toString(StandardCharsets.US_ASCII);
                int end = text.lastIndexOf('\n') + 1;
                offset += end;
                for (var line : text.substring(0, end).split("\n")) {
                    if (line.isEmpty()) continue;
                    try (var object = new ObjectInputStream(new ByteArrayInputStream(Base64.getDecoder().decode(line)))) { found.add((Event) object.readObject()); }
                }
                return List.copyOf(found);
            } catch (Exception failure) {
                throw new IllegalStateException(failure);
            }
        }
    }

    void addAll(List<Event> more) { events.addAll(more); }

    List<Event> ofRound(String round) { return events.stream().filter(e -> e.round.equals(round)).toList(); }

    String json() {
        var sorted = new ArrayList<>(events);
        sorted.sort(Comparator.comparingLong(Event::at));
        long zero = sorted.getFirst().at;
        return sorted.stream().map(e -> {
            var row = new LinkedHashMap<String, Object>();
            row.put("ms", e.at - zero);
            row.put("round", e.round);
            row.put("who", e.who);
            row.put("event", e.type);
            row.putAll(e.data);
            return json(row);
        }).collect(Collectors.joining(",\n", "[", "]"));
    }

    static String json(Object value) {
        return switch (value) {
            case null -> "null";
            case Number n -> n.toString();
            case Boolean b -> b.toString();
            case Map<?, ?> m -> m.entrySet().stream().map(e -> json(e.getKey().toString()) + ":" + json(e.getValue())).collect(Collectors.joining(",", "{", "}"));
            case List<?> l -> l.stream().map(EventLog::json).collect(Collectors.joining(",", "[", "]"));
            default -> '"' + value.toString().replace("\\", "\\\\").replace("\"", "\\\"").replaceAll("\\s+", " ") + '"';
        };
    }
}
