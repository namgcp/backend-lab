package vn.backendlab.kafka;

import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/**
 * Ứng dụng tích điểm: mỗi đơn thêm một dòng điểm vào sổ điểm (ledger), rồi nhắn tin cho khách nếu sms bật.
 * Viết ngây thơ: không kiểm tra đơn đã được cộng hay chưa. Sổ điểm và tin nhắn chỉ là sự kiện in ra, không có database hay tổng đài thật.
 */
@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "points")
class Points {
    @Value("${lab.version}") String version;
    @Value("${lab.ledger}") String ledger;
    @Value("${lab.sms}") boolean sms;
    @Value("${lab.work-ms}") long work;

    @KafkaListener(topics = "${lab.topic}")
    void add(ConsumerRecord<String, String> record) throws InterruptedException {
        if (work > 0) Thread.sleep(work);
        var order = Orders.read(record.value());
        int points = Orders.points(version, order);
        long now = System.currentTimeMillis();
        EventLog.emit(now, "POINT", "order", record.key(), "customer", order.customer(), "dish", order.dish(), "points", points, "ledger", ledger,
            "partition", record.partition(), "offset", record.offset(), "sent_at", record.timestamp());
        if (sms && points > 0) EventLog.emit(now, "SMS", "order", record.key(), "customer", order.customer());
    }
}
