package vn.backendlab.kafka;

import java.util.List;
import java.util.Random;
import java.util.regex.Pattern;

/** Nội dung đơn thứ n, cố định theo n: hai lượt chạy y hệt nhau ở phía khách. */
final class Orders {
    static final int CUSTOMERS = 60;
    static final String FORGOTTEN = "Bún chả";
    private static final List<String> MENU = List.of("Phở bò", "Bún chả", "Phở bò", "Cơm tấm", "Bún chả",
        "Phở bò", "Bánh mì", "Phở bò", "Bún chả", "Cơm tấm");
    private static final Pattern FIELDS = Pattern.compile("\"khach\":\"([^\"]+)\",\"mon\":\"([^\"]+)\"");

    record Order(String customer, String dish) { }

    private Orders() { }

    static String id(int n) {
        return String.format("DT-%04d", n);
    }

    static Order order(int n) {
        return new Order(String.format("KH-%02d", 1 + new Random(n * 7919L).nextInt(CUSTOMERS)), MENU.get((n - 1) % MENU.size()));
    }

    static String value(int n) {
        var order = order(n);
        return "{\"khach\":\"" + order.customer + "\",\"mon\":\"" + order.dish + "\"}";
    }

    static Order read(String value) {
        var m = FIELDS.matcher(value);
        if (!m.find()) throw new IllegalArgumentException(value);
        return new Order(m.group(1), m.group(2));
    }

    /** Mỗi đơn một điểm. Bản lỗi quên món bún chả. */
    static int points(String version, Order order) {
        return version.equals("loi") && order.dish.equals(FORGOTTEN) ? 0 : 1;
    }
}
