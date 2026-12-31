package vn.backendlab.kafka;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/** Đọc dòng thời gian của một buổi từ các sự kiện của nó. */
record Timeline(List<EventLog.Event> events) {
    Timeline {
        events = events.stream().sorted(Comparator.comparingLong(EventLog.Event::at)).toList();
    }

    List<EventLog.Event> of(String type) { return events.stream().filter(e -> e.type().equals(type)).toList(); }

    long mark(String what) {
        return of("MARK").stream().filter(e -> e.get("what").equals(what)).findFirst().orElseThrow(() -> new IllegalStateException("thiếu mốc " + what)).at();
    }

    /** Mỗi khách nhận mấy phần, đếm theo thứ nằm trên bàn chứ không theo lời của bếp. */
    static Map<Integer, Integer> portions(int sent, List<Integer> received) {
        var times = new TreeMap<Integer, Integer>();
        for (int order = 1; order <= sent; order++) times.put(order, 0);
        for (int order : received) times.merge(order, 1, Integer::sum);
        return times;
    }

    /** Từ lúc đơn vào sổ tới lúc phần đầu tiên ra bàn. */
    Map<Integer, Long> waits() {
        var sent = new TreeMap<Integer, Long>();
        for (var e : of("SENT")) sent.put(e.order(), e.at());
        var waits = new TreeMap<Integer, Long>();
        for (var e : of("SERVED")) waits.putIfAbsent(e.order(), e.at() - sent.getOrDefault(e.order(), e.at()));
        return waits;
    }

    long longestWait(int book) {
        var waits = waits();
        return of("SENT").stream().filter(e -> e.get("book").equals(book)).mapToLong(e -> waits.getOrDefault(e.order(), Long.MAX_VALUE)).max().orElse(0);
    }

    /** Lúc một quyển hết dồn: đơn đầu tiên gửi sau mốc mà ra bàn trong vòng một giây. null là chưa hết. */
    Long caughtUp(int book, long after) {
        var waits = waits();
        return of("SENT").stream().filter(e -> e.get("book").equals(book) && e.at() > after && waits.getOrDefault(e.order(), Long.MAX_VALUE) < 1000).map(EventLog.Event::at).findFirst().orElse(null);
    }

    /** Ai cầm quyển nào, theo lời của chính các bếp: thêm khi ASSIGNED, bớt khi REVOKED hoặc LOST. */
    List<Integer> holds(String who) {
        var held = new ArrayList<Integer>();
        for (var e : events) {
            if (!e.who().equals(who)) continue;
            for (var book : e.get("books") instanceof List<?> l ? l : List.of()) {
                if (e.type().equals("ASSIGNED") && !held.contains(book)) held.add((Integer) book);
                if (e.type().equals("REVOKED") || e.type().equals("LOST")) held.remove(book);
            }
        }
        held.sort(null);
        return held;
    }
}
