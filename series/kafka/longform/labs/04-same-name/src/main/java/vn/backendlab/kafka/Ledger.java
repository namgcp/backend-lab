package vn.backendlab.kafka;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.stream.Collectors;

/** Cộng điểm từ các dòng trong sổ điểm. */
final class Ledger {
    record Row(String order, String customer, long points) { }

    private Ledger() { }

    static Map<String, Long> totals(List<Row> rows) {
        return rows.stream().collect(Collectors.groupingBy(Row::customer, TreeMap::new, Collectors.summingLong(Row::points)));
    }

    /** Thay các dòng của những đơn có trong bản tính riêng, giữ nguyên các dòng khác. */
    static List<Row> swap(List<Row> main, List<Row> side) {
        var redone = side.stream().map(Row::order).collect(Collectors.toSet());
        var out = new ArrayList<>(main.stream().filter(r -> !redone.contains(r.order)).toList());
        out.addAll(side);
        return out;
    }

    /** Số khách có tổng điểm khác bảng đúng. */
    static long wrong(Map<String, Long> truth, Map<String, Long> got) {
        return truth.entrySet().stream().filter(e -> !e.getValue().equals(got.getOrDefault(e.getKey(), 0L))).count();
    }
}
