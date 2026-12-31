package vn.backendlab.kafka;

import static org.assertj.core.api.Assertions.assertThat;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class ResumeTest {
    @Test
    void countsTwiceAndNever() {
        var t = new Tally(6, List.of(1, 2, 3), List.of(3, 5, 6));
        assertThat(t.twice()).containsExactly(3);
        assertThat(t.never()).containsExactly(4);
        assertThat(Tally.ranges(List.of(11, 12, 13, 21))).isEqualTo("11-13, 21");
        assertThat(Tally.ranges(List.of())).isEmpty();
    }

    /** Bếp bị giết giữa lúc ghi: các dòng trọn vẹn vẫn đọc được, dòng cụt bị bỏ. */
    @Test
    void eventsSurviveAKilledKitchen(@TempDir Path dir) throws Exception {
        var file = dir.resolve("x");
        var child = new EventLog(file.toString());
        child.add("thu", "ca-1", "START", "order", 16, "committed", null);
        Files.writeString(file, "rO0AB", StandardOpenOption.APPEND);
        var read = EventLog.read(file);
        assertThat(read).hasSize(1);
        assertThat(read.getFirst().order()).isEqualTo(16);
        assertThat(read.getFirst().get("committed")).isNull();
    }

    @Test
    void readsTheValuesAKafkaClientPrints() {
        assertThat(LogTap.parse("ConsumerConfig values: \n\tenable.auto.commit = false\n\tgroup.id = bep\n")).containsEntry("enable.auto.commit", "false").hasSize(2);
    }

    @Test
    void repeatedLogLinesAreKeptAtPowersOfTen() {
        assertThat(List.of(1, 2, 9, 10, 11, 100, 200).stream().filter(LogTap::worthKeeping)).containsExactly(1, 10, 100);
    }
}
