package vn.backendlab.kafka;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.common.TopicPartition;
import org.apache.kafka.common.serialization.StringDeserializer;

/** Mở quyển ra đếm: đọc từ dòng đầu tới dòng cuối, đi thẳng vào Kafka, không qua sợi dây. */
final class Book {
    /** written_at: giờ Kafka đóng dấu lúc ghi (message.timestamp.type=LogAppendTime). */
    record Line(long offset, String code, String guest, int press, long writtenAt) { }

    private Book() { }

    static List<Line> read(String bootstrap, String topic) {
        var book = new TopicPartition(topic, 0);
        try (var reader = new KafkaConsumer<>(Map.<String, Object>of("bootstrap.servers", bootstrap, "client.id", "dem-" + topic), new StringDeserializer(), new StringDeserializer())) {
            reader.assign(List.of(book));
            reader.seekToBeginning(List.of(book));
            long end = reader.endOffsets(List.of(book)).get(book);
            var lines = new ArrayList<Line>();
            while (reader.position(book) < end)
                for (var r : reader.poll(Duration.ofMillis(200))) lines.add(new Line(r.offset(), field(r.value(), "ma"), field(r.value(), "khach"), Integer.parseInt(field(r.value(), "lan")), r.timestamp()));
            return lines;
        }
    }

    static String field(String json, String name) {
        int at = json.indexOf("\"" + name + "\":") + name.length() + 3;
        int end = at;
        while (json.charAt(end) != ',' && json.charAt(end) != '}') end++;
        return json.substring(at, end).replace("\"", "");
    }
}
