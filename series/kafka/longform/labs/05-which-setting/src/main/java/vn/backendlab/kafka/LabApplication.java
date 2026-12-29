package vn.backendlab.kafka;

import java.nio.file.Path;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Một tệp jar, bốn vai. Không có profile: người điều khiển, chạy lần lượt các buổi rồi thoát.
 * Profile "bep", "dat-mon", "tich-diem": ứng dụng bếp, đặt món, tích điểm, mỗi buổi một tiến trình mới với tệp cấu hình riêng.
 */
@SpringBootApplication
public class LabApplication {
    interface Role {
        void run() throws Exception;
    }

    public static void main(String[] args) {
        int code = 0;
        try (var context = SpringApplication.run(LabApplication.class, args)) {
            try {
                context.getBean(Role.class).run();
            } finally {
                String out = context.getEnvironment().getProperty("lab.out");
                if (out != null) context.getBean(EventLog.class).save(Path.of(out));
            }
        } catch (Throwable error) {
            error.printStackTrace();
            code = 1;
        }
        System.exit(code);
    }
}
