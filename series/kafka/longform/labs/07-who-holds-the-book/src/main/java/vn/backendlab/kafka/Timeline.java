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

    /** Một quyển bị bỏ không: lần cuối có người bắt đầu một đơn, tới lần kế tiếp có người bắt đầu một đơn. */
    record Gap(int book, long ms, String before, String after) {}

    private List<EventLog.Event> of(String type) { return events.stream().filter(e -> e.type().equals(type)).toList(); }

    long mark(String what) {
        return of("MARK").stream().filter(e -> e.get("what").equals(what)).findFirst().orElseThrow(() -> new IllegalStateException("thiếu mốc " + what)).at();
    }

    /** Khoảng trống dài nhất của một quyển, chỉ xét những khoảng kết thúc sau mốc và bắt đầu trước hạn. */
    Gap longestGap(int book, long from, long until) {
        var starts = of("START").stream().filter(e -> e.get("book").equals(book)).toList();
        var longest = new Gap(book, 0, null, null);
        for (int i = 1; i < starts.size(); i++) {
            var a = starts.get(i - 1);
            var b = starts.get(i);
            if (b.at() < from || a.at() > until || b.at() - a.at() <= longest.ms) continue;
            longest = new Gap(book, b.at() - a.at(), a.who(), b.who());
        }
        return longest;
    }

    /** Từ mốc tới lúc người này được giao một trong các quyển ấy; null là không bao giờ. */
    Long handedOver(String who, int book, long from) {
        return of("ASSIGNED").stream().filter(e -> e.at() >= from && e.who().equals(who) && ((List<?>) e.get("books")).contains(book)).findFirst().map(e -> e.at() - from).orElse(null);
    }

    /** Đơn nào nấu xong mấy lần. */
    Map<Integer, Integer> cooked() {
        var times = new TreeMap<Integer, Integer>();
        for (var e : of("SENT")) times.put(e.order(), 0);
        for (var e : of("DONE")) times.merge(e.order(), 1, Integer::sum);
        return times;
    }

    /** Số đơn được nấu cùng một lúc, lúc đông nhất, của một bếp. */
    int busiest(String who) {
        int now = 0, most = 0;
        for (var e : events) {
            if (!e.who().equals(who)) continue;
            if (e.type().equals("START")) most = Math.max(most, ++now);
            if (e.type().equals("DONE")) now--;
        }
        return most;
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
