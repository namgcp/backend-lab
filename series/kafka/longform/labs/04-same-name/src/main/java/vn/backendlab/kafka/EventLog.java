package vn.backendlab.kafka;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.stream.Collectors;

/** Mỗi vai in sự kiện ra stdout, demo gom lại thành JSON. Các vai chạy trong cùng một container nên chung một đồng hồ. */
final class EventLog {
    record Event(long at, String round, String who, String type, Map<String, Object> data) {
        Object get(String name) { return data.get(name); }
        long num(String name) { return ((Number) data.get(name)).longValue(); }
        @SuppressWarnings("unchecked") List<Long> list(String name) { return (List<Long>) data.get(name); }
    }

    private final List<Event> events = new CopyOnWriteArrayList<>();

    /** Dùng trong các vai. */
    static synchronized void emit(long at, String type, Object... pairs) {
        var line = new StringBuilder("LAB\t").append(at).append('\t').append(type);
        for (int i = 0; i < pairs.length; i += 2) line.append('\t').append(pairs[i]).append('=').append(pairs[i + 1]);
        System.out.println(line);
    }

    /** Dùng trong demo. Trả về false nếu dòng không phải sự kiện. */
    boolean read(String round, String who, String line) {
        String[] parts = line.split("\t");
        if (parts.length < 3 || !parts[0].equals("LAB")) return false;
        var data = new LinkedHashMap<String, Object>();
        for (int i = 3; i < parts.length; i++) {
            int eq = parts[i].indexOf('=');
            data.put(parts[i].substring(0, eq), value(parts[i].substring(eq + 1)));
        }
        events.add(new Event(Long.parseLong(parts[1]), round, who, parts[2], data));
        return true;
    }

    private static Object value(String text) {
        if (text.matches("-?\\d{1,18}")) return Long.parseLong(text);
        if (text.matches("\\[[\\d, ]*]")) {
            var out = new ArrayList<Long>();
            for (var one : text.substring(1, text.length() - 1).split(",")) if (!one.isBlank()) out.add(Long.parseLong(one.trim()));
            return out;
        }
        return text;
    }

    void add(String round, String who, String type, Object... pairs) {
        var data = new LinkedHashMap<String, Object>();
        for (int i = 0; i < pairs.length; i += 2) data.put((String) pairs[i], pairs[i + 1]);
        events.add(new Event(System.currentTimeMillis(), round, who, type, data));
    }

    /** who là tiền tố: "bep" lấy mọi bếp. */
    List<Event> of(String round, String who, String type) {
        return events.stream().filter(e -> e.round.equals(round) && e.who.startsWith(who) && e.type.equals(type)).toList();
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
            // Mốc giờ tuyệt đối đổi sang cùng gốc với ms.
            e.data.forEach((k, v) -> row.put(k, k.endsWith("_at") ? (Object) (((Number) v).longValue() - zero) : v));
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
