package vn.backendlab.kafka;

import static org.assertj.core.api.Assertions.assertThat;

import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.core.env.StandardEnvironment;
import org.springframework.core.env.SystemEnvironmentPropertySource;
import org.springframework.core.env.MapPropertySource;

class SettingsTest {
    @Test
    void onlyThreeOrdersCarryAPhotoAboveOneMegabyte() {
        for (int n = 1; n <= 20; n++) {
            assertThat(OrderApp.value(n).length() > 1_048_588).isEqualTo(OrderApp.WITH_PHOTO.contains(n));
            assertThat(OrderApp.value(n).length()).isLessThan(3_145_728);
        }
    }

    @Test
    void readsTheValuesAKafkaClientPrints() {
        var values = LogTap.parse("ConsumerConfig values: \n\tmax.poll.records = 500\n\tgroup.id = bep\n\tsasl.jaas.config = null\n");
        assertThat(values).containsEntry("max.poll.records", "500").containsEntry("group.id", "bep").hasSize(3);
    }

    @Test
    void environmentVariableIsListedBeforeTheFile() {
        var env = new StandardEnvironment();
        env.getPropertySources().addFirst(new MapPropertySource("tep", Map.of("spring.kafka.consumer.max-poll-records", 10)));
        env.getPropertySources().addFirst(new SystemEnvironmentPropertySource("x-systemEnvironment", Map.of("SPRING_KAFKA_CONSUMER_MAXPOLLRECORDS", "500")));
        org.springframework.boot.context.properties.source.ConfigurationPropertySources.attach(env);
        assertThat(KitchenApp.sources(env, "spring.kafka.consumer.max-poll-records").values().stream().map(Object::toString)).startsWith("500").contains("10");
    }

    @Test
    void eventsSurviveTheTripBetweenProcesses(@TempDir Path dir) throws Exception {
        var child = new EventLog();
        child.add(5, "thu", "bep-1", "ASSIGNED", "partitions", List.of(0, 1));
        child.save(dir.resolve("x"));
        var parent = new EventLog();
        parent.load(dir.resolve("x"));
        assertThat(parent.of("thu", "ASSIGNED").getFirst().get("partitions")).isEqualTo(List.of(0, 1));
        assertThat(parent.json()).isEqualTo(child.json());
    }
}
