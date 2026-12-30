package vn.backendlab.kafka;

import java.util.ArrayList;
import java.util.List;
import java.util.stream.IntStream;

/** Đếm hậu quả từ danh sách đơn đã nấu xong ở mỗi ca. */
record Tally(int sent, List<Integer> first, List<Integer> second) {
    List<Integer> twice() {
        return IntStream.rangeClosed(1, sent).filter(n -> times(n) > 1).boxed().toList();
    }

    List<Integer> never() {
        return IntStream.rangeClosed(1, sent).filter(n -> times(n) == 0).boxed().toList();
    }

    private long times(int order) {
        var all = new ArrayList<>(first);
        all.addAll(second);
        return all.stream().filter(n -> n == order).count();
    }

    /** 11, 12, 13, 21 thành "11-13, 21". */
    static String ranges(List<Integer> orders) {
        var out = new StringBuilder();
        for (int i = 0; i < orders.size(); i++) {
            int from = orders.get(i);
            while (i + 1 < orders.size() && orders.get(i + 1) == orders.get(i) + 1) i++;
            if (!out.isEmpty()) out.append(", ");
            out.append(from).append(orders.get(i) == from ? "" : "-" + orders.get(i));
        }
        return out.toString();
    }
}
