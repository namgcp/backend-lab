package vn.backendlab.kafka;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Không có profile: người điều khiển. Profile "quan": ứng dụng nhận đơn của quán, mỗi buổi thí nghiệm mở một cái mới
 * (một Spring context riêng, một producer riêng) trong cùng tiến trình.
 */
@SpringBootApplication
public class LabApplication {
    public static void main(String[] args) {
        var context = SpringApplication.run(LabApplication.class, args);
        // Các context con dùng lại logback đang chạy, đừng dựng lại từ đầu kẻo mất LogTap.
        System.setProperty("org.springframework.boot.logging.LoggingSystem", "none");
        int code = 0;
        try {
            context.getBean(Director.class).run();
        } catch (Throwable error) {
            error.printStackTrace();
            code = 1;
        }
        context.close();
        System.exit(code);
    }
}
