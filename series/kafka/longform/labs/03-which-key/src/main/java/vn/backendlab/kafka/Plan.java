package vn.backendlab.kafka;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Random;

/** Kịch bản khách bấm: ai, việc gì, lúc nào, qua máy chủ nào. Tạo sẵn với seed cố định nên hai lượt chạy y hệt nhau ở phía khách. */
final class Plan {
    static final int ORDERS = 240;
    static final int COMPANY = 100;
    static final int FLOORS = 5;
    private static final List<String> MENU = List.of("Phở bò", "Bún chả", "Phở bò", "Cơm tấm", "Bún chả",
        "Phở bò", "Bánh mì", "Phở bò", "Bún chả", "Cơm tấm");

    /** Một dòng ghi vào sổ. floor = 0 là khách lẻ. */
    record Line(double atMs, String order, int number, String action, int floor, int server) {
        String value() {
            String who = floor == 0 ? "" : ",\"cong_ty\":\"CTY-SEN\",\"tang\":" + floor;
            return "{\"don\":\"" + order + "\",\"viec\":\"" + action + "\",\"mon\":\"" + MENU.get((number - 1) % MENU.size())
                + "\",\"ban\":" + (number * 7 % 30 + 1) + who + "}";
        }
    }

    enum KeyRule {
        TRONG, MA_DON, MA_CONG_TY, CONG_TY_VA_TANG;

        String key(Line line) {
            return switch (this) {
                case TRONG -> null;
                case MA_DON -> line.order;
                case MA_CONG_TY -> line.floor == 0 ? line.order : "CTY-SEN";
                case CONG_TY_VA_TANG -> line.floor == 0 ? line.order : "CTY-SEN/T" + line.floor;
            };
        }
    }

    private Plan() { }

    static String id(int n) {
        return String.format("DT-%03d", n);
    }

    /**
     * 240 đơn, mỗi đơn ba dòng: đặt, thêm, hủy. Cứ gapMs có một dòng. Dòng "thêm" cách dòng "đặt" khoảng 0,4 giây, "hủy" khoảng 1 giây.
     * Mỗi dòng đi qua một trong các máy chủ của ứng dụng, chọn ngẫu nhiên như bộ cân tải.
     */
    static List<Line> threeLines(double gapMs, int servers) {
        int add = (int) Math.round(375 / (3 * gapMs));
        int cancel = (int) Math.round(975 / (3 * gapMs));
        var balancer = new Random(3);
        var lines = new ArrayList<Line>();
        for (int n = 1; n <= ORDERS; n++) {
            int slot = 3 * (n - 1);
            lines.add(new Line(slot * gapMs, id(n), n, "dat", 0, balancer.nextInt(servers)));
            lines.add(new Line((slot + 3 * add + 1) * gapMs, id(n), n, "them", 0, balancer.nextInt(servers)));
            lines.add(new Line((slot + 3 * cancel + 2) * gapMs, id(n), n, "huy", 0, balancer.nextInt(servers)));
        }
        lines.sort(Comparator.comparingDouble(Line::atMs));
        return lines;
    }

    /** 240 suất, 25 ms một suất. Từ suất 41 tới 165, cứ năm suất thì bốn của công ty (100 suất, năm tầng). Còn lại khách lẻ. */
    static List<Line> companyNoon() {
        var floors = new Random(5);
        var lines = new ArrayList<Line>();
        for (int n = 1; n <= ORDERS; n++) {
            boolean company = n > 40 && n <= 165 && n % 5 != 0;
            lines.add(new Line((n - 1) * 25.0, id(n), n, "dat", company ? 1 + floors.nextInt(FLOORS) : 0, 0));
        }
        return lines;
    }
}
