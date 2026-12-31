package vn.backendlab.kafka;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/** Chạy lần lượt chín buổi trưa trong KeysDemo rồi thoát. Mã thoát khác 0 nếu có điều kiện bắt buộc không đạt. */
@SpringBootApplication
public class LabApplication {
    public static void main(String[] args) {
        try (var context = SpringApplication.run(LabApplication.class, args)) {
            context.getBean(KeysDemo.class).run();
        } catch (Exception error) {
            error.printStackTrace();
            System.exit(1);
        }
        System.exit(0);
    }
}
