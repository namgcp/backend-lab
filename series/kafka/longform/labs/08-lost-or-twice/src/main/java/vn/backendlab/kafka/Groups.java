package vn.backendlab.kafka;

import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.OffsetSpec;
import org.apache.kafka.common.TopicPartition;
import org.apache.kafka.common.errors.GroupIdNotFoundException;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.stereotype.Component;

/** Hỏi Kafka: trong nhóm đang có những ai, mỗi người cầm quyển nào, dải đánh dấu ở đâu, còn tồn bao nhiêu đơn. */
@Component
@Profile("!bep")
class Groups implements AutoCloseable {
    final AdminClient client;

    Groups(KafkaAdmin admin) { client = AdminClient.create(admin.getConfigurationProperties()); }

    /** member: tên client kèm mấy ký tự đầu của mã Kafka cấp, đủ phân biệt người cũ với người mới. */
    record Seen(String state, String assignor, List<Map<String, Object>> members) {
        int holding() { return (int) members.stream().filter(m -> !((List<?>) m.get("books")).isEmpty()).count(); }
        int books() { return members.stream().mapToInt(m -> ((List<?>) m.get("books")).size()).sum(); }
    }

    Seen look(String round) {
        try {
            var group = client.describeConsumerGroups(List.of("bep-" + round)).all().get(20, TimeUnit.SECONDS).get("bep-" + round);
            var members = group.members().stream().sorted(Comparator.comparing(m -> m.consumerId())).map(m -> {
                var row = new LinkedHashMap<String, Object>();
                row.put("client", m.clientId());
                row.put("member", m.consumerId().substring(0, Math.min(m.consumerId().length(), m.clientId().length() + 9)));
                row.put("badge", m.groupInstanceId().orElse(null));
                row.put("books", m.assignment().topicPartitions().stream().map(TopicPartition::partition).sorted().toList());
                return (Map<String, Object>) row;
            }).toList();
            return new Seen(group.groupState().toString(), group.partitionAssignor(), members);
        } catch (ExecutionException failure) {
            if (failure.getCause() instanceof GroupIdNotFoundException) return new Seen("không có nhóm", "", List.of());
            throw new IllegalStateException(failure);
        } catch (Exception failure) {
            throw new IllegalStateException(failure);
        }
    }

    Map<Integer, Long> committed(String round) {
        try {
            var out = new java.util.TreeMap<Integer, Long>();
            client.listConsumerGroupOffsets("bep-" + round).partitionsToOffsetAndMetadata().get(20, TimeUnit.SECONDS).forEach((book, saved) -> { if (saved != null) out.put(book.partition(), saved.offset()); });
            return out;
        } catch (ExecutionException failure) {
            if (failure.getCause() instanceof GroupIdNotFoundException) return Map.of();
            throw new IllegalStateException(failure);
        } catch (Exception failure) {
            throw new IllegalStateException(failure);
        }
    }

    /** Đơn tồn theo cách Kafka tính: cuối quyển trừ vị trí nhóm đã lưu. Quyển chưa lưu gì thì đếm từ đầu (earliest). */
    Map<Integer, Long> lag(String round, int books) {
        try {
            var saved = committed(round);
            var ask = new java.util.HashMap<TopicPartition, OffsetSpec>();
            for (int book = 0; book < books; book++) ask.put(new TopicPartition(round, book), OffsetSpec.latest());
            var out = new java.util.TreeMap<Integer, Long>();
            client.listOffsets(ask).all().get(20, TimeUnit.SECONDS).forEach((book, end) -> out.put(book.partition(), end.offset() - saved.getOrDefault(book.partition(), 0L)));
            return out;
        } catch (Exception failure) {
            throw new IllegalStateException(failure);
        }
    }

    @Override
    public void close() { client.close(); }
}
