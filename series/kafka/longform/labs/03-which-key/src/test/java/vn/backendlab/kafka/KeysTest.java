package vn.backendlab.kafka;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class KeysTest {
    @Test
    void everyOrderHasPlaceAddCancelInThatOrder() {
        for (double gap : new double[] {25, 12.5}) {
            var lines = Plan.threeLines(gap, 3);
            assertThat(lines).hasSize(720);
            for (int n = 1; n <= Plan.ORDERS; n++) {
                String id = Plan.id(n);
                assertThat(lines.stream().filter(l -> l.order().equals(id)).map(Plan.Line::action)).containsExactly("dat", "them", "huy");
            }
            assertThat(lines.stream().map(Plan.Line::atMs).distinct().count()).isEqualTo(720);
        }
    }

    @Test
    void companyPlacesOneHundredOfTwoHundredForty() {
        var lines = Plan.companyNoon();
        assertThat(lines).hasSize(240);
        assertThat(lines.stream().filter(l -> l.floor() > 0)).hasSize(Plan.COMPANY);
        var company = lines.stream().filter(l -> l.floor() > 0).toList();
        assertThat(company.stream().map(Plan.KeyRule.MA_CONG_TY::key).distinct()).containsExactly("CTY-SEN");
        assertThat(company.stream().map(Plan.KeyRule.CONG_TY_VA_TANG::key).distinct()).hasSize(Plan.FLOORS);
        assertThat(Plan.KeyRule.TRONG.key(company.getFirst())).isNull();
    }

    @Test
    void cancelSeenBeforePlaceLeavesTheOrderOpen() {
        var wrong = new Board();
        assertThat(wrong.apply("DT-001", "huy").outcome()).isEqualTo("khong-thay-don");
        wrong.apply("DT-001", "dat");
        assertThat(wrong.stillOpen()).containsExactly("DT-001");
        var right = new Board();
        for (var action : List.of("dat", "them", "huy")) right.apply("DT-001", action);
        assertThat(right.stillOpen()).isEmpty();
        assertThat(Summary.wrong(List.of(1, 2, 3))).isFalse();
        assertThat(Summary.wrong(List.of(2, 3, 1))).isTrue();
    }

    @Test
    void sameKeySamePartitionUntilTheCountChanges() {
        assertThat(IntStream.rangeClosed(1, 240).allMatch(n -> Summary.partition(Plan.id(n), 3) == Summary.partition(Plan.id(n), 3))).isTrue();
        assertThat(IntStream.rangeClosed(1, 240).filter(n -> Summary.partition(Plan.id(n), 3) != Summary.partition(Plan.id(n), 4)).count()).isGreaterThan(120);
    }
}
