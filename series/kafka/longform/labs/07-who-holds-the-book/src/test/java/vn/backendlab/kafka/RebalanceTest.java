package vn.backendlab.kafka;

import static org.assertj.core.api.Assertions.assertThat;

import ch.qos.logback.classic.Level;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.LinkedHashMap;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class RebalanceTest {
    private static EventLog.Event at(long ms, String who, String type, Object... pairs) {
        var data = new LinkedHashMap<String, Object>();
        for (int i = 0; i < pairs.length; i += 2) data.put((String) pairs[i], pairs[i + 1]);
        return new EventLog.Event(ms, "thu", who, type, data);
    }

    private final Timeline line = new Timeline(List.of(
        at(0, "khoa", "ASSIGNED", "books", List.of(1)), at(1, "son", "ASSIGNED", "books", List.of(0)), at(5, "khach", "SENT", "order", 1), at(5, "khach", "SENT", "order", 2),
        at(10, "khoa", "START", "order", 1, "book", 1), at(20, "khoa", "DONE", "order", 1, "book", 1), at(30, "dao-dien", "MARK", "what", "cup-dien"),
        at(80, "son", "ASSIGNED", "books", List.of(0, 1)), at(90, "son", "START", "order", 1, "book", 1), at(95, "son", "DONE", "order", 1, "book", 1), at(99, "son", "REVOKED", "books", List.of(0))));

    @Test
    void readsWhoHeldTheBookAndHowLongItLay() {
        assertThat(line.longestGap(1, line.mark("cup-dien"), 1000)).isEqualTo(new Timeline.Gap(1, 80, "khoa", "son"));
        assertThat(line.longestGap(1, 0, 5).ms()).isZero();
        assertThat(line.handedOver("son", 1, line.mark("cup-dien"))).isEqualTo(50);
        assertThat(line.handedOver("khoa", 1, line.mark("cup-dien"))).isNull();
        assertThat(line.holds("son")).containsExactly(1);
    }

    @Test
    void countsEveryTimeAnOrderIsCooked() {
        assertThat(line.cooked()).containsEntry(1, 2).containsEntry(2, 0);
        assertThat(line.busiest("son")).isEqualTo(1);
    }

    /** Bếp bị giết giữa lúc ghi: các dòng trọn vẹn vẫn đọc được, dòng cụt bị bỏ, đọc tiếp không lặp. */
    @Test
    void eventsSurviveAKilledKitchen(@TempDir Path dir) throws Exception {
        var file = dir.resolve("x");
        var child = new EventLog(file.toString());
        var tail = new EventLog.Tail(file);
        assertThat(tail.read()).isEmpty();
        child.add("thu", "khoa", "START", "order", 16);
        assertThat(tail.read()).hasSize(1);
        child.add("thu", "khoa", "DONE", "order", 16);
        Files.writeString(file, "rO0AB", StandardOpenOption.APPEND);
        assertThat(tail.read()).hasSize(2);
        assertThat(tail.read().getLast().order()).isEqualTo(16);
    }

    @Test
    void sortsWhatTheClientSays() {
        assertThat(LogTap.kind("[Consumer clientId=x] Received successful Heartbeat response", Level.DEBUG)).isEqualTo("HEARTBEAT");
        assertThat(LogTap.kind("[Consumer clientId=x] consumer poll timeout has expired. This means", Level.WARN)).isEqualTo("SAID");
        assertThat(LogTap.kind("lạ", Level.ERROR)).isEqualTo("LOG");
        assertThat(LogTap.kind("lạ", Level.INFO)).isNull();
        assertThat(LogTap.parse("ConsumerConfig values: \n\tgroup.protocol = classic\n\tgroup.id = bep\n")).containsEntry("group.protocol", "classic").hasSize(2);
    }
}
