package vn.backendlab.kafka;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/** Màn hình theo dõi viết ẩu: lấy offset làm mã đơn. Đếm song song cách đúng: partition cùng offset. */
@Component
@ConditionalOnProperty(name = "lab.role", havingValue = "board")
public class Board {
    private final Map<Long, String> byOffset = new HashMap<>();
    private final Set<String> byPlace = new HashSet<>();
    private int read;

    @KafkaListener(topics = "${lab.topic}", groupId = "${lab.group}")
    public void order(ConsumerRecord<String, String> record) {
        read++;
        String lost = byOffset.put(record.offset(), record.key());
        byPlace.add(record.partition() + "/" + record.offset());
        EventLog.emit("BOARD", record.key(), "read=" + read + " by_offset=" + byOffset.size() + " by_place=" + byPlace.size()
            + " partition=" + record.partition() + " offset=" + record.offset() + " overwrote=" + lost);
    }
}
