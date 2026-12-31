package vn.backendlab.kafka;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/** Một file jar, nhiều vai: khách, bếp, tích điểm, và người điều khiển (demo). Mỗi vai là một tiến trình riêng. */
@SpringBootApplication
public class LabApplication {
    /** Vai có điểm dừng: chạy xong thì thoát. Bếp và tích điểm là listener, chạy tới khi bị tắt. */
    interface Job {
        void run() throws Exception;
    }

    public static void main(String[] args) {
        var context = SpringApplication.run(LabApplication.class, args);
        var jobs = context.getBeansOfType(Job.class).values();
        if (jobs.isEmpty()) return;
        int code = 0;
        try (context) {
            for (var job : jobs) job.run();
        } catch (Exception error) {
            error.printStackTrace();
            code = 1;
        }
        System.exit(code);
    }
}
