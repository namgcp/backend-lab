package vn.backendlab.kafka;

import java.util.Arrays;
import java.util.List;

/** Thời gian đợi của từng người. Trung bình là một chuyện, người xui là chuyện khác. */
final class Waits {
    private Waits() { }

    static double round(double ms) { return Math.round(ms * 10) / 10.0; }

    static double mean(double[] all) { return round(Arrays.stream(all).average().orElseThrow()); }

    /** Cách "hạng gần nhất": 100 người thì p99 là người thứ 99 kể từ người đợi ít nhất. */
    static double percentile(double[] all, double p) {
        var sorted = all.clone();
        Arrays.sort(sorted);
        return round(sorted[(int) Math.ceil(p / 100 * sorted.length) - 1]);
    }

    static List<Double> list(double[] all) { return Arrays.stream(all).map(Waits::round).boxed().toList(); }
}
