package vn.backendlab.kafka;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Một tệp jar, hai vai. Không có profile: người điều khiển, chạy lần lượt các buổi rồi thoát.
 * Profile "bep": ứng dụng bếp, mỗi lần mở cửa là một tiến trình mới, chạy cho tới khi bị tắt hoặc bị giết.
 */
@SpringBootApplication
public class LabApplication {
    public static void main(String[] args) {
        var context = SpringApplication.run(LabApplication.class, args);
        var director = context.getBeanProvider(Director.class).getIfAvailable();
        if (director == null) return;  // Bếp: luồng nghe của Spring giữ tiến trình sống.
        int code = 0;
        try {
            director.run();
        } catch (Throwable error) {
            error.printStackTrace();
            code = 1;
        }
        context.close();
        System.exit(code);
    }
}
