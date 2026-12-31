package vn.backendlab.kafka;

import java.util.Collection;
import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.regex.Pattern;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.common.TopicPartition;
import org.springframework.kafka.config.ConcurrentKafkaListenerContainerFactory;
import org.springframework.kafka.listener.ConcurrentMessageListenerContainer;
import org.springframework.kafka.listener.ConsumerAwareRebalanceListener;
import org.springframework.kafka.listener.MessageListener;

/** Các bếp cùng một consumer group. Mỗi bếp là một consumer trên một luồng riêng của listener container; mỗi dòng làm mất 50 ms. */
final class Kitchens implements AutoCloseable {
    static final long WORK_MS = 50;
    private static final Pattern ORDER = Pattern.compile("\"don\":\"([^\"]+)\",\"viec\":\"([^\"]+)\"");

    final Board board = new Board();
    final AtomicInteger done = new AtomicInteger();
    private final EventLog log;
    private final String round;
    private final ConcurrentMessageListenerContainer<String, String> container;

    Kitchens(EventLog log, String round, int count, ConcurrentKafkaListenerContainerFactory<String, String> factory, Map<String, Object> consumer) {
        this.log = log;
        this.round = round;
        container = factory.createContainer(round);
        container.setBeanName("bep");
        container.setConcurrency(count);
        var props = container.getContainerProperties();
        props.setGroupId("bep-" + round);
        consumer.forEach((k, v) -> props.getKafkaConsumerProperties().put(k, v.toString()));
        props.setMessageListener((MessageListener<String, String>) this::cook);
        props.setConsumerRebalanceListener(new ConsumerAwareRebalanceListener() {
            @Override
            public void onPartitionsAssigned(org.apache.kafka.clients.consumer.Consumer<?, ?> c, Collection<TopicPartition> given) {
                log.add(System.currentTimeMillis(), round, me(), "ASSIGNED", "partitions", given.stream().map(TopicPartition::partition).sorted().toList());
            }
        });
        container.start();
    }

    /** Luồng của bếp thứ i có tên bep-i-C-…, đếm từ 0. */
    private static String me() {
        return "bep-" + (Integer.parseInt(Thread.currentThread().getName().split("-")[1]) + 1);
    }

    int assigned() {
        var now = container.getAssignedPartitions();
        return now == null ? 0 : now.size();
    }

    private void cook(ConsumerRecord<String, String> record) {
        long start = System.currentTimeMillis();
        try {
            Thread.sleep(WORK_MS);
        } catch (InterruptedException stop) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException(stop);
        }
        var line = ORDER.matcher(record.value());
        if (!line.find()) throw new IllegalStateException(record.value());
        var result = board.apply(line.group(1), line.group(2));
        log.add(System.currentTimeMillis(), round, me(), "COOKED", "order", line.group(1), "action", line.group(2), "partition", record.partition(),
            "offset", record.offset(), "start_ago", System.currentTimeMillis() - start, "seq", result.sequence(), "outcome", result.outcome());
        done.incrementAndGet();
    }

    @Override
    public void close() {
        container.stop();
    }
}
