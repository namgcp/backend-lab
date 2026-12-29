package vn.backendlab.kafka;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/** Một JAR, chọn vai trò bằng LAB_ROLE. Vai trò nghe Kafka chạy tới khi bị tắt; các vai trò khác làm xong thì thoát. */
@SpringBootApplication
public class LabApplication {
    public static void main(String[] args) throws Exception {
        var context = SpringApplication.run(LabApplication.class, args);
        var client = new java.util.Properties();
        try (var stream = org.apache.kafka.clients.producer.KafkaProducer.class.getResourceAsStream("/kafka/kafka-version.properties")) {
            client.load(stream);
        }
        EventLog.emit("RUNTIME", "-", "java=" + Runtime.version().feature()
            + " boot=" + org.springframework.boot.SpringBootVersion.getVersion()
            + " spring-kafka=" + org.springframework.kafka.core.KafkaTemplate.class.getPackage().getImplementationVersion()
            + " kafka-clients=" + client.getProperty("version"));
        var job = context.getBeanProvider(Job.class).getIfAvailable();
        if (job != null) {
            job.run();
            System.exit(SpringApplication.exit(context));
        }
    }

    /** Việc làm một lần rồi thoát. */
    interface Job {
        void run() throws Exception;
    }
}
