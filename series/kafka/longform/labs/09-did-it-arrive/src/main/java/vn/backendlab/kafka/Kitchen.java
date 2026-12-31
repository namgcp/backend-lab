package vn.backendlab.kafka;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/** Bếp có cái kệ đánh số của bài 08: mỗi mã đơn một ô, ô có tô rồi thì thôi. Kệ ở đây nằm trong bộ nhớ, bếp không chết lần nào. */
@Component
@Profile("quan")
@ConditionalOnProperty("lab.kitchen")
class Kitchen {
    private final Set<String> shelf = ConcurrentHashMap.newKeySet();
    private final EventLog log;
    private final String round;

    Kitchen(EventLog log, @Value("${lab.round}") String round) {
        this.log = log;
        this.round = round;
    }

    @KafkaListener(topics = "${lab.round}", groupId = "bep-${lab.round}")
    void cook(ConsumerRecord<String, String> line) {
        String code = Book.field(line.value(), "ma");
        log.add(round, "bep", shelf.add(code) ? "SERVED" : "SKIP", "code", code, "offset", line.offset());
    }
}
