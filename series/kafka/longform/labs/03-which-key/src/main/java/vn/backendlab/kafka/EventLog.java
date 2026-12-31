package vn.backendlab.kafka;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.stream.Collectors;

/** Mọi sự kiện của cả chín buổi, một đồng hồ chung (một JVM). */
final class EventLog {
    record Event(long at, String round, String who, String type, Map<String, Object> data) {
        Object get(String name) { return data.get(name); }
        int num(String name) { return ((Number) data.get(name)).intValue(); }
    }

    private final List<Event> events = new CopyOnWriteArrayList<>();

    void add(long at, String round, String who, String type, Object... pairs) {
        var data = new LinkedHashMap<String, Object>();
        for (int i = 0; i < pairs.length; i += 2) data.put((String) pairs[i], pairs[i + 1]);
        events.add(new Event(at, round, who, type, data));
    }

    List<Event> of(String round, String type) {
        return events.stream().filter(e -> e.round.equals(round) && e.type.equals(type)).toList();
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
            default -> '"' + value.toString().replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", " ") + '"';
        };
    }
}
