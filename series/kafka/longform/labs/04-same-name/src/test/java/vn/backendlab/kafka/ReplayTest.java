package vn.backendlab.kafka;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;
import vn.backendlab.kafka.Ledger.Row;

class ReplayTest {
    @Test
    void sameNumberAlwaysGivesTheSameOrder() {
        assertThat(IntStream.rangeClosed(1, 600).allMatch(n -> Orders.order(n).equals(Orders.read(Orders.value(n))))).isTrue();
        assertThat(IntStream.rangeClosed(1, 600).mapToObj(n -> Orders.order(n).customer()).distinct()).hasSize(Orders.CUSTOMERS);
    }

    @Test
    void theBrokenVersionForgetsOnlyOneDish() {
        for (int n = 1; n <= 20; n++) {
            var order = Orders.order(n);
            assertThat(Orders.points("dung", order)).isEqualTo(1);
            assertThat(Orders.points("loi", order)).isEqualTo(order.dish().equals("Bún chả") ? 0 : 1);
        }
    }

    @Test
    void addingAgainDoublesButSwappingDoesNot() {
        var truth = Ledger.totals(List.of(new Row("1", "A", 1), new Row("2", "B", 1), new Row("3", "A", 1)));
        var main = List.of(new Row("1", "A", 1), new Row("2", "B", 0), new Row("3", "A", 1));
        var redo = List.of(new Row("2", "B", 1), new Row("3", "A", 1));
        var piled = new java.util.ArrayList<>(main);
        piled.addAll(redo);
        assertThat(Ledger.wrong(truth, Ledger.totals(main))).isEqualTo(1);
        assertThat(Ledger.wrong(truth, Ledger.totals(piled))).isEqualTo(1);
        assertThat(Ledger.totals(piled)).containsEntry("A", 3L);
        assertThat(Ledger.wrong(truth, Ledger.totals(Ledger.swap(main, redo)))).isZero();
    }

    @Test
    void aMonthOfOrdersIsSpreadEvenlyOldestFirst() {
        assertThat(Customers.daysAgo(0, 600, 30)).isEqualTo(30);
        assertThat(Customers.daysAgo(599, 600, 30)).isEqualTo(1);
        assertThat(IntStream.range(0, 600).filter(i -> Customers.daysAgo(i, 600, 30) == 7)).hasSize(20);
    }

    @Test
    void eventLinesSurviveTheTripThroughStdout() {
        var log = new EventLog();
        assertThat(log.read("r", "bep-1", "LAB\t5\tASSIGNED\tpartitions=[0, 2]\tholding=[]\tmember=a-b")).isTrue();
        assertThat(log.read("r", "bep-1", "một dòng cảnh báo")).isFalse();
        var event = log.of("r", "bep", "ASSIGNED").getFirst();
        assertThat(event.list("partitions")).containsExactly(0L, 2L);
        assertThat(event.list("holding")).isEmpty();
        assertThat(log.json()).contains("\"member\":\"a-b\"");
    }
}
