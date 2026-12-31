package vn.backendlab.kafka;

import java.io.IOException;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.io.Serializable;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.stream.Collectors;
import org.springframework.stereotype.Component;

/** Mọi sự kiện có thật. Mỗi ứng dụng con là một tiến trình riêng, ghi sự kiện ra tệp để chương trình chính gộp lại (cùng một đồng hồ máy). */
@Component
class EventLog {
    record Event(long at, String round, String who, String type, LinkedHashMap<String, Object> data) implements Serializable {
        Object get(String name) { return data.get(name); }
        long num(String name) { return ((Number) data.get(name)).longValue(); }
    }

    private final List<Event> events = new CopyOnWriteArrayList<>();

    void add(long at, String round, String who, String type, Object... pairs) {
        var data = new LinkedHashMap<String, Object>();
        for (int i = 0; i < pairs.length; i += 2) data.put((String) pairs[i], pairs[i + 1]);
        events.add(new Event(at, round, who, type, data));
    }

    List<Event> of(String round, String type) {
        return events.stream().filter(e -> e.round.equals(round) && e.type.equals(type)).sorted(Comparator.comparingLong(Event::at)).toList();
    }

    void save(Path file) throws IOException {
        try (var out = new ObjectOutputStream(Files.newOutputStream(file))) {
            out.writeObject(new ArrayList<>(events));
        }
    }

    @SuppressWarnings("unchecked")
    void load(Path file) throws Exception {
        try (var in = new ObjectInputStream(Files.newInputStream(file))) {
            events.addAll((List<Event>) in.readObject());
        }
    }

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
