package vn.backendlab.kafka;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.channels.FileChannel;
import java.nio.file.FileAlreadyExistsException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.List;

/**
 * Những thứ nằm ngoài bếp và ngoài Kafka, bếp chết thì vẫn còn: mặt bàn của khách (đầu ra), cuốn sổ "đã bưng", kệ có ô đánh số theo đơn, cái lò dùng chung.
 * Đều là tệp. Đủ để sống sót khi tiến trình bị giết; không thử mất điện cả máy.
 */
record Outside(Path table, Path ledger, Path shelf, Path oven) {
    static Outside of(Path dir, String round) {
        return new Outside(dir.resolve(round + ".ban"), dir.resolve(round + ".so"), dir.resolve(round + ".ke"), dir.resolve(round + ".lo"));
    }

    /** Đặt một phần ra bàn. Bàn không biết từ chối: bưng hai lần là hai phần. */
    void serve(int order) { append(table, order); }

    /** Ghi vào sổ "đã bưng". Là một việc khác với việc bưng. */
    void note(int order) { append(ledger, order); }

    boolean noted(int order) { return lines(ledger).contains(order); }

    /** Đặt phần ăn vào ô mang số đơn. Ô có rồi thì không đặt được nữa. Đặt và đánh dấu là cùng một việc. */
    boolean place(int order, String who) {
        try {
            Files.createDirectories(shelf);
            var ready = Files.writeString(shelf.resolveSibling(shelf.getFileName() + "-" + who + "-" + order), who);
            try {
                Files.createLink(shelf.resolve(String.valueOf(order)), ready);
                return true;
            } catch (FileAlreadyExistsException taken) {
                return false;
            } finally {
                Files.delete(ready);
            }
        } catch (IOException failure) {
            throw new UncheckedIOException(failure);
        }
    }

    boolean placed(int order) { return Files.exists(shelf.resolve(String.valueOf(order))); }

    /** Khách đã nhận những phần nào, theo thứ tự trên bàn. Trên kệ thì xếp theo số đơn. */
    List<Integer> received() {
        if (!Files.exists(shelf)) return lines(table);
        try (var slots = Files.list(shelf)) {
            return slots.map(p -> Integer.valueOf(p.getFileName().toString())).sorted().toList();
        } catch (IOException failure) {
            throw new UncheckedIOException(failure);
        }
    }

    List<Integer> notes() { return lines(ledger); }

    /** Cái lò duy nhất: cả quán, tiến trình nào cũng phải đợi tới lượt. */
    void bake(long ms) throws InterruptedException {
        try (var channel = FileChannel.open(oven, StandardOpenOption.CREATE, StandardOpenOption.WRITE); var turn = channel.lock()) {
            Thread.sleep(ms);
        } catch (IOException failure) {
            throw new UncheckedIOException(failure);
        }
    }

    private static void append(Path file, int order) {
        try {
            Files.writeString(file, order + "\n", StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException failure) {
            throw new UncheckedIOException(failure);
        }
    }

    private static List<Integer> lines(Path file) {
        try {
            return Files.exists(file) ? Files.readAllLines(file).stream().map(Integer::valueOf).toList() : List.of();
        } catch (IOException failure) {
            throw new UncheckedIOException(failure);
        }
    }
}
