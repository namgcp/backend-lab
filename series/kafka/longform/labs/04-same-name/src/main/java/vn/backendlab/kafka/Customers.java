package vn.backendlab.kafka;

import java.util.ArrayList;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

/** Khách đặt đơn first..last, cách nhau gapMs. days > 0 thì giả giờ ghi: rải đều các đơn trong từng ấy ngày trước, giữa trưa mỗi ngày. */
@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "customers")
class Customers implements LabApplication.Job {
    static final long DAY = TimeUnit.DAYS.toMillis(1);

    @Value("${lab.topic}") String topic;
    @Value("${lab.first}") int first;
    @Value("${lab.last}") int last;
    @Value("${lab.gap-ms}") long gap;
    @Value("${lab.days}") int days;
    private final KafkaTemplate<String, String> kafka;

    Customers(KafkaTemplate<String, String> kafka) {
        this.kafka = kafka;
    }

    /** Đơn thứ index (từ 0) trong total đơn rải đều days ngày, ngày cũ trước. Trả về "mấy ngày trước": days..1. */
    static int daysAgo(int index, int total, int days) {
        return days - index * days / total;
    }

    @Override
    public void run() throws Exception {
        kafka.partitionsFor(topic);  // Kết nối trước, để đơn đầu không tính thời gian khởi động.
        long now = System.currentTimeMillis();
        long start = System.nanoTime();
        var pending = new ArrayList<CompletableFuture<?>>();
        for (int n = first; n <= last; n++) {
            long wait = start + TimeUnit.MILLISECONDS.toNanos((n - first) * gap) - System.nanoTime();
            if (wait > 0) TimeUnit.NANOSECONDS.sleep(wait);
            String order = Orders.id(n);
            int ago = days == 0 ? 0 : daysAgo(n - first, last - first + 1, days);
            Long time = days == 0 ? null : now - ago * DAY + DAY / 2 + n;
            pending.add(kafka.send(new ProducerRecord<>(topic, null, time, order, Orders.value(n))).thenAccept(result -> {
                var meta = result.getRecordMetadata();
                if (days == 0) EventLog.emit(meta.timestamp(), "SENT", "order", order, "partition", meta.partition(), "offset", meta.offset());
                else EventLog.emit(System.currentTimeMillis(), "SENT", "order", order, "partition", meta.partition(), "offset", meta.offset(), "days_ago", ago);
            }));
            // Giờ giả: gửi từng dòng một, để một lô không gom đơn của nhiều ngày vào chung một segment.
            if (days > 0) pending.getLast().get(30, TimeUnit.SECONDS);
        }
        for (var one : pending) one.get(30, TimeUnit.SECONDS);
    }
}
