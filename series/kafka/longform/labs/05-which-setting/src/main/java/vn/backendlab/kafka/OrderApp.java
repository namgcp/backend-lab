package vn.backendlab.kafka;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.core.KafkaTemplate;

/** Ứng dụng đặt món. Khách bấm, ứng dụng gọi send rồi trả lời khách. Mặc định không đợi Kafka xác nhận; lab.wait-answer=true thì đợi. */
@Configuration
@Profile("dat-mon")
class OrderApp {
    /** Đơn có ảnh đính kèm: ảnh sơ đồ bàn tiệc, khoảng 1,5 triệu byte. */
    static final List<Integer> WITH_PHOTO = List.of(5, 11, 17);
    static final int PHOTO_BYTES = 1_500_000;

    static String id(int n) {
        return String.format("DT-%03d", n);
    }

    static String value(int n) {
        String photo = "";
        if (WITH_PHOTO.contains(n)) {
            var random = new Random(n);
            var chars = new StringBuilder(PHOTO_BYTES);
            for (int i = 0; i < PHOTO_BYTES; i++) chars.append((char) ('a' + random.nextInt(26)));
            photo = ",\"anh\":\"" + chars + "\"";
        }
        return "{\"don\":\"" + id(n) + "\"" + photo + "}";
    }

    @Bean
    LabApplication.Role customers(EventLog log, KafkaTemplate<String, String> kafka, @Value("${lab.round}") String round,
                                  @Value("${lab.orders}") int orders, @Value("${lab.wait-answer:false}") boolean wait) {
        return () -> {
            // Địa chỉ producer sẽ dùng để ghi: do broker trả lời, không phải địa chỉ khai trong tệp.
            var leader = kafka.partitionsFor(round).getFirst().leader();
            log.add(System.currentTimeMillis(), round, "app", "ADDRESS", "asked", String.valueOf(kafka.getProducerFactory().getConfigurationProperties().get("bootstrap.servers")),
                "told", leader.host() + ":" + leader.port());
            var pending = new ArrayList<CompletableFuture<?>>();
            for (int n = 1; n <= orders; n++) {
                String order = id(n);
                String value = value(n);
                long pressed = System.currentTimeMillis();
                String reply = "da-nhan";
                String error = null;
                try {
                    var sent = kafka.send(round, order, value);
                    pending.add(sent.handle((ok, failure) -> {
                        long now = System.currentTimeMillis();
                        if (failure == null) log.add(now, round, "app", "SENT_OK", "order", order, "offset", ok.getRecordMetadata().offset(), "after", now - pressed);
                        else log.add(now, round, "app", "SENT_FAILED", "order", order, "after", now - pressed, "error", root(failure));
                        return null;
                    }));
                    if (wait) sent.get(30, TimeUnit.SECONDS);
                } catch (Exception failure) {
                    reply = "bao-loi";
                    error = root(failure);
                }
                long now = System.currentTimeMillis();
                log.add(now, round, "app", "REPLIED", "order", order, "bytes", value.length(), "reply", reply, "after", now - pressed, "error", error);
                Thread.sleep(100);
            }
            for (var one : pending) one.get(60, TimeUnit.SECONDS);
        };
    }

    static String root(Throwable error) {
        while (error.getCause() != null) error = error.getCause();
        return error.getClass().getSimpleName() + ": " + error.getMessage();
    }
}
