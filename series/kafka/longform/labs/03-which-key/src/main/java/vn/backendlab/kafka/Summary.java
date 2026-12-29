package vn.backendlab.kafka;

import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.stream.Collectors;
import org.apache.kafka.clients.producer.internals.BuiltInPartitioner;
import vn.backendlab.kafka.EventLog.Event;

/** Đếm lại từ sự kiện đã ghi. Thứ tự xử lý lấy theo số thứ tự trên bảng đơn, không so mili giây. */
final class Summary {
    private static final List<String> STEPS = List.of("dat", "them", "huy");

    private Summary() { }

    static int partition(String key, int partitions) {
        return BuiltInPartitioner.partitionForKey(key.getBytes(StandardCharsets.UTF_8), partitions);
    }

    /** Có bước sau được làm trước bước trước nó không. sequences theo thứ tự đặt, thêm, hủy. */
    static boolean wrong(List<Integer> sequences) {
        for (int i = 1; i < sequences.size(); i++) if (sequences.get(i) < sequences.get(i - 1)) return true;
        return false;
    }

    static Map<String, Object> of(EventLog log, String round) {
        var sent = new ArrayList<>(log.of(round, "SENT"));
        var cooked = new ArrayList<>(log.of(round, "COOKED"));
        cooked.sort(Comparator.comparingInt(e -> e.num("seq")));
        var sentAt = sent.stream().collect(Collectors.toMap(Summary::line, e -> e));
        var cookedAt = cooked.stream().collect(Collectors.toMap(Summary::line, e -> e, (a, b) -> a));
        long first = sent.stream().mapToLong(Event::at).min().orElseThrow();
        long last = cooked.stream().mapToLong(Event::at).max().orElseThrow();
        var out = new LinkedHashMap<String, Object>();
        out.put("lines", sent.size());
        out.put("finished_ms", last - first);
        out.put("per_partition", count(cooked, e -> "" + e.get("partition")));
        out.put("per_kitchen", count(cooked, Event::who));
        out.put("longest_wait_ms", cooked.stream().mapToLong(e -> e.at() - sentAt.get(line(e)).at()).max().orElseThrow());
        out.put("longest_queue", queue(sent, cooked));

        var orders = new TreeMap<String, List<Event>>();
        for (var e : sent) orders.computeIfAbsent((String) e.get("order"), k -> new ArrayList<>()).add(e);
        int split = 0, wrong = 0, cancelFirst = 0, addFirst = 0, logWrong = 0;
        for (var lines : orders.values()) {
            lines.sort(Comparator.comparingInt(e -> STEPS.indexOf(e.get("action"))));
            var seq = lines.stream().map(e -> cookedAt.get(line(e)).num("seq")).toList();
            if (lines.stream().map(e -> e.num("partition")).distinct().count() > 1) split++;
            if (wrong(seq)) wrong++;
            if (seq.size() == 3 && seq.get(2) < seq.get(0)) cancelFirst++;
            if (seq.size() == 3 && seq.get(1) < seq.get(0)) addFirst++;
            for (int i = 1; i < lines.size(); i++)
                if (lines.get(i).get("partition").equals(lines.get(i - 1).get("partition")) && lines.get(i).num("offset") < lines.get(i - 1).num("offset")) logWrong++;
        }
        out.put("orders", orders.size());
        out.put("orders_split", split);
        out.put("orders_wrong", wrong);
        out.put("cancel_before_place", cancelFirst);
        out.put("add_before_place", addFirst);
        out.put("dishes_after_cancel", log.of(round, "STILL_OPEN").size() * (orders.firstEntry().getValue().size() == 3 ? 1 : 0));
        out.put("log_out_of_order", logWrong);

        if (sent.stream().anyMatch(e -> e.num("floor") > 0)) company(out, sent, cooked, sentAt);
        if (!log.of(round, "GROWN").isEmpty()) grown(out, log.of(round, "GROWN").getFirst().at(), sent, orders);
        return out;
    }

    private static void company(Map<String, Object> out, List<Event> sent, List<Event> cooked, Map<String, Event> sentAt) {
        var company = cooked.stream().filter(e -> sentAt.get(line(e)).num("floor") > 0).toList();
        var hot = count(company, e -> "" + e.get("partition")).entrySet().stream().max(Map.Entry.comparingByValue()).orElseThrow().getKey();
        out.put("company_per_partition", count(company, e -> "" + e.get("partition")));
        out.put("company_longest_wait_ms", wait(company, sentAt));
        out.put("company_overtakes", overtakes(company));
        int inFloor = 0;
        var floorPartitions = new TreeMap<String, Object>();
        for (int f = 1; f <= Plan.FLOORS; f++) {
            int floor = f;
            var mine = company.stream().filter(e -> sentAt.get(line(e)).num("floor") == floor).toList();
            inFloor += overtakes(mine);
            floorPartitions.put("tang-" + f, count(mine, e -> "" + e.get("partition")));
        }
        out.put("company_overtakes_in_floor", inFloor);
        out.put("floors", floorPartitions);
        var walkIn = cooked.stream().filter(e -> sentAt.get(line(e)).num("floor") == 0).toList();
        out.put("busiest_company_partition", hot);
        out.put("walkin_same_book", walkIn.stream().filter(e -> hot.equals("" + e.get("partition"))).count());
        out.put("walkin_same_book_longest_wait_ms", wait(walkIn.stream().filter(e -> hot.equals("" + e.get("partition"))).toList(), sentAt));
        out.put("walkin_other_books_longest_wait_ms", wait(walkIn.stream().filter(e -> !hot.equals("" + e.get("partition"))).toList(), sentAt));
        out.put("walkin_waited_over_1s", walkIn.stream().filter(e -> e.at() - sentAt.get(line(e)).at() > 1000).count());
    }

    private static void grown(Map<String, Object> out, long at, List<Event> sent, Map<String, List<Event>> orders) {
        out.put("keys_moved_3_to_4", orders.keySet().stream().filter(k -> partition(k, 3) != partition(k, 4)).count());
        out.put("keys_moved_to_new_book", orders.keySet().stream().filter(k -> partition(k, 4) == 3).count());
        out.put("sent_not_matching_formula", sent.stream().filter(e -> e.num("partition") != partition((String) e.get("key"), e.num("known_partitions"))).count());
        var open = orders.values().stream().filter(l -> l.getFirst().at() < at && l.getLast().at() >= at).toList();
        out.put("orders_open_at_grow", open.size());
        out.put("sent_with_old_count_after_grow", sent.stream().filter(e -> e.at() >= at && e.num("known_partitions") == 3).count());
        out.put("last_old_count_ms_after_grow", sent.stream().filter(e -> e.num("known_partitions") == 3).mapToLong(e -> e.at() - at).max().orElse(0));
        out.put("first_new_count_ms_after_grow", sent.stream().filter(e -> e.num("known_partitions") == 4).mapToLong(e -> e.at() - at).min().orElse(-1));
    }

    /** Số suất ra bếp sau một suất được đặt muộn hơn nó, tức là bị ít nhất một suất vượt. */
    static int overtakes(List<Event> bySequence) {
        int late = 0;
        String max = "";
        for (var e : bySequence) {
            String order = (String) e.get("order");
            if (order.compareTo(max) < 0) late++;
            else max = order;
        }
        return late;
    }

    private static long wait(List<Event> cooked, Map<String, Event> sentAt) {
        return cooked.stream().mapToLong(e -> e.at() - sentAt.get(line(e)).at()).max().orElse(0);
    }

    private static String line(Event e) {
        return e.get("order") + "/" + e.get("action");
    }

    private static Map<String, Integer> count(List<Event> events, java.util.function.Function<Event, String> by) {
        var out = new TreeMap<String, Integer>();
        events.forEach(e -> out.merge(by.apply(e), 1, Integer::sum));
        return out;
    }

    /** Số dòng đã bấm gửi mà chưa làm xong, lúc nhiều nhất, theo từng partition. */
    private static Map<String, Integer> queue(List<Event> sent, List<Event> cooked) {
        var all = new ArrayList<Event>(sent);
        all.addAll(cooked);
        all.sort(Comparator.comparingLong(Event::at));
        var now = new TreeMap<String, Integer>();
        var most = new TreeMap<String, Integer>();
        for (var e : all) {
            String p = "" + e.get("partition");
            now.merge(p, e.type().equals("SENT") ? 1 : -1, Integer::sum);
            most.merge(p, now.get(p), Math::max);
        }
        return most;
    }
}
