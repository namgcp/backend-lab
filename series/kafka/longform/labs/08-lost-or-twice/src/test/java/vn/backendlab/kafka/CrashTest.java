package vn.backendlab.kafka;

import static org.assertj.core.api.Assertions.assertThat;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.LinkedHashMap;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class CrashTest {
    private static EventLog.Event at(long ms, String who, String type, Object... pairs) {
        var data = new LinkedHashMap<String, Object>();
        for (int i = 0; i < pairs.length; i += 2) data.put((String) pairs[i], pairs[i + 1]);
        return new EventLog.Event(ms, "thu", who, type, data);
    }

    private final Timeline line = new Timeline(List.of(
        at(0, "khoa", "ASSIGNED", "books", List.of(1)), at(0, "khoa", "ASSIGNED", "books", List.of(2)), at(5, "khach", "SENT", "order", 1, "book", 1), at(6, "khach", "SENT", "order", 2, "book", 1),
        at(20, "dao-dien", "MARK", "what", "cup-dien"), at(1500, "khoa", "SERVED", "order", 1, "book", 1), at(1600, "khoa", "SERVED", "order", 1, "book", 1),
        at(2000, "khach", "SENT", "order", 3, "book", 1), at(2100, "khoa", "SERVED", "order", 3, "book", 1), at(2200, "khoa", "REVOKED", "books", List.of(1))));

    @Test
    void readsWaitsFromTheFirstPortion() {
        assertThat(line.waits()).containsEntry(1, 1495L).containsEntry(3, 100L).doesNotContainKey(2);
        assertThat(line.longestWait(1)).isEqualTo(Long.MAX_VALUE);
        assertThat(line.caughtUp(1, line.mark("cup-dien"))).isEqualTo(2000);
        assertThat(line.caughtUp(1, 2050)).isNull();
        assertThat(line.holds("khoa")).containsExactly(2);
    }

    /** Bàn không từ chối, sổ là việc riêng, còn ô đánh số thì chỉ nhận một phần. */
    @Test
    void onlyTheNumberedSlotRefusesASecondPortion(@TempDir Path dir) {
        var table = Outside.of(dir, "ban");
        table.serve(16);
        assertThat(table.noted(16)).isFalse();
        table.serve(16);
        table.note(16);
        assertThat(table.noted(16)).isTrue();
        assertThat(table.noted(1)).isFalse();
        assertThat(Timeline.portions(17, table.received())).containsEntry(16, 2).containsEntry(17, 0);

        var shelf = Outside.of(dir, "ke");
        assertThat(shelf.placed(16)).isFalse();
        assertThat(shelf.place(16, "khoa")).isTrue();
        assertThat(shelf.place(16, "son")).isFalse();
        assertThat(shelf.placed(16)).isTrue();
        assertThat(shelf.received()).containsExactly(16);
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
        child.add("thu", "khoa", "SERVED", "order", 16);
        Files.writeString(file, "rO0AB", StandardOpenOption.APPEND);
        assertThat(tail.read()).hasSize(2);
        assertThat(tail.read().getLast().order()).isEqualTo(16);
    }

    @Test
    void readsTheSettingsTheClientPrints() {
        assertThat(LogTap.parse("ConsumerConfig values: \n\tgroup.protocol = classic\n\tgroup.id = bep\n")).containsEntry("group.protocol", "classic").hasSize(2);
    }
}
