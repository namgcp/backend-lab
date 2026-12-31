package vn.backendlab.kafka;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.stream.Collectors;

/** Mọi sự kiện có thật, một đồng hồ cho cả ứng dụng, proxy và người điều khiển. */
class EventLog {
    record Event(long at, String round, String who, String type, Map<String, Object> data) {
        Object get(String name) { return data.get(name); }
        long number(String name) { return ((Number) data.get(name)).longValue(); }
    }

    private final Queue<Event> events = new ConcurrentLinkedQueue<>();

    void add(String round, String who, String type, Object... pairs) {
        long now = System.currentTimeMillis();
        var data = new LinkedHashMap<String, Object>();
        for (int i = 0; i < pairs.length; i += 2) data.put((String) pairs[i], pairs[i + 1]);
        events.add(new Event(now, round, who, type, data));
    }

    void clear() { events.clear(); }

    List<Event> of(String round, String type) {
        return events.stream().filter(e -> e.round.equals(round) && e.type.equals(type)).sorted(Comparator.comparingLong(Event::at)).toList();
    }

    /** ms tính từ sự kiện đầu tiên. Trường nào tên kết thúc bằng _at cũng là mốc giờ, trừ cùng một gốc. */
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
            e.data.forEach((key, value) -> row.put(key, key.endsWith("_at") ? (Long) value - zero : value));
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
