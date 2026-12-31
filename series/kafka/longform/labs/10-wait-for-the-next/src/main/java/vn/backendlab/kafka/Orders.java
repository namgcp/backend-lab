package vn.backendlab.kafka;

import java.awt.Color;
import java.awt.GradientPaint;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Random;
import javax.imageio.ImageIO;

/** Dữ liệu gửi đi. Cùng số thứ tự thì ra đúng cùng một đơn, nên hai lượt chạy gửi y hệt nhau. */
final class Orders {
    private static final List<String> DISHES = List.of("Hủ tiếu Nam Vang", "Bún bò Huế", "Phở tái nạm", "Cơm tấm sườn bì", "Bánh mì thịt nướng", "Bò kho bánh mì", "Mì xào hải sản", "Gỏi cuốn tôm thịt");
    private static final List<String> NOTES = List.of("", "ít hành", "nhiều rau", "không cay", "thêm chén nước lèo", "giao trước 12 giờ");
    private static final List<String> STREETS = List.of("Lê Lợi", "Trần Hưng Đạo", "Nguyễn Trãi", "Hai Bà Trưng", "Lý Thường Kiệt");

    private Orders() { }

    static String guest(int i) { return "khach-" + (1000 + new Random(i * 31L + 7).nextInt(9000)); }

    /** Đơn thường, chừng hai trăm mấy chục byte. */
    static byte[] order(int i) {
        var dice = new Random(i * 7919L + 11);
        return ("{\"ma\":\"D-" + String.format("%06d", i) + "\",\"khach\":\"" + guest(i) + "\",\"mon\":\"" + pick(dice, DISHES) + "\",\"soluong\":" + (1 + dice.nextInt(3)) + ",\"gia\":" + (30 + dice.nextInt(12) * 5) * 1000
            + ",\"diachi\":\"" + (1 + dice.nextInt(300)) + " " + pick(dice, STREETS) + "\",\"ghichu\":\"" + pick(dice, NOTES) + "\",\"dat_luc\":" + (1_790_000_000_000L + i * 1000L + dice.nextInt(1000))
            + ",\"thanhtoan\":\"tien-mat\",\"trangthai\":\"moi\"}").getBytes(StandardCharsets.UTF_8);
    }

    /** Lời nhắn ngắn tới bếp, chỉ mã đơn và trạng thái. */
    static byte[] brief(int i) { return ("{\"ma\":\"D-" + String.format("%06d", i) + "\",\"xong\":true}").getBytes(StandardCharsets.UTF_8); }

    /** Ảnh món ăn: một tệp JPEG thật do Java vẽ ra, có hạt nhiễu như ảnh chụp. JPEG tự nó đã nén rồi. */
    static byte[] photo(int i) {
        var dice = new Random(i + 1L);
        var image = new BufferedImage(320, 240, BufferedImage.TYPE_INT_RGB);
        var pen = image.createGraphics();
        pen.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        pen.setPaint(new GradientPaint(0, 0, new Color(120 + dice.nextInt(80), 80, 50), 320, 240, new Color(60, 40, 30)));
        pen.fillRect(0, 0, 320, 240);
        for (int k = 0; k < 60; k++) {
            pen.setColor(new Color(dice.nextInt(256), dice.nextInt(200), dice.nextInt(120)));
            pen.fillOval(40 + dice.nextInt(200), 20 + dice.nextInt(160), 10 + dice.nextInt(50), 10 + dice.nextInt(40));
        }
        pen.dispose();
        for (int y = 0; y < 240; y++)
            for (int x = 0; x < 320; x++) {
                int rgb = image.getRGB(x, y), grain = dice.nextInt(25) - 12, out = 0;
                for (int shift = 0; shift <= 16; shift += 8) out |= Math.clamp(((rgb >> shift) & 255) + grain, 0, 255) << shift;
                image.setRGB(x, y, out);
            }
        try (var bytes = new ByteArrayOutputStream()) {
            ImageIO.setUseCache(false);
            ImageIO.write(image, "jpg", bytes);
            return bytes.toByteArray();
        } catch (IOException impossible) {
            throw new UncheckedIOException(impossible);
        }
    }

    private static String pick(Random dice, List<String> from) { return from.get(dice.nextInt(from.size())); }
}
