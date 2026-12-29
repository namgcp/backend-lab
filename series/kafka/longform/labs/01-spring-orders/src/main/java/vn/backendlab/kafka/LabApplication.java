package vn.backendlab.kafka;

import java.util.Properties;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.SpringBootVersion;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.kafka.core.KafkaTemplate;

@SpringBootApplication
public class LabApplication {
    public static void main(String[] args) throws Exception {
        var context = SpringApplication.run(LabApplication.class, args);
        var clientVersion = new Properties();
        try (var stream = KafkaProducer.class.getResourceAsStream("/kafka/kafka-version.properties")) {
            clientVersion.load(stream);
        }
        EventLog.emit("RUNTIME", "-", "Java=" + System.getProperty("java.version")
            + " SpringBoot=" + SpringBootVersion.getVersion()
            + " SpringKafka=" + KafkaTemplate.class.getPackage().getImplementationVersion()
            + " KafkaClient=" + clientVersion.getProperty("version"));
        String role = context.getEnvironment().getProperty("lab.role", "producer");
        if (role.startsWith("rush-")) {
            int result = context.getBean(LunchRush.class).run();
            System.exit(SpringApplication.exit(context, () -> result));
        }
        if (role.equals("producer")) {
            int result = context.getBean(OrderProducer.class).send();
            System.exit(SpringApplication.exit(context, () -> result));
        }
    }
}
