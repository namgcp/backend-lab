package vn.backendlab.kafka;

import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/** Bảng đơn đặt trước, các bếp dùng chung. Tới giờ, đơn nào còn mở thì nấu. Viết ngây thơ: hủy một đơn chưa thấy thì bỏ qua. */
final class Board {
    private enum State { MO, HUY }

    private final Map<String, State> orders = new TreeMap<>();
    private int sequence;

    record Result(int sequence, String outcome) { }

    synchronized Result apply(String order, String action) {
        State state = orders.get(order);
        String outcome = switch (action) {
            case "dat" -> { orders.put(order, State.MO); yield "mo-don"; }
            case "them" -> state == null ? "khong-thay-don" : state == State.HUY ? "don-da-huy" : "da-them";
            case "huy" -> {
                if (state == null) yield "khong-thay-don";
                orders.put(order, State.HUY);
                yield "da-huy";
            }
            default -> throw new IllegalArgumentException(action);
        };
        return new Result(++sequence, outcome);
    }

    synchronized List<String> stillOpen() {
        return orders.entrySet().stream().filter(e -> e.getValue() == State.MO).map(Map.Entry::getKey).toList();
    }
}
