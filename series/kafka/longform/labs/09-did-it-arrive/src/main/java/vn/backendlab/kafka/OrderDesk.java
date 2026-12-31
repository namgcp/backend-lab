package vn.backendlab.kafka;

import java.util.concurrent.CompletableFuture;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.support.SendResult;
import org.springframework.stereotype.Component;

/**
 * Chỗ nhận đơn của quán. Đợi future có kết quả rồi mới nói với khách (cách sửa của bài 05).
 * Ghi riêng ba thời điểm: gọi send, send trả về (hoặc ném lỗi), future xong.
 */
@Component
@Profile("quan")
class OrderDesk {
    private final KafkaTemplate<String, String> kafka;
    private final EventLog log;
    private final String round;

    OrderDesk(KafkaTemplate<String, String> kafka, EventLog log, @Value("${lab.round}") String round) {
        this.kafka = kafka;
        this.log = log;
        this.round = round;
    }

    /** true: khách được báo "quán đã nhận đơn". false: khách được báo "lỗi, mời đặt lại". */
    CompletableFuture<Boolean> place(String code, String guest, int press, int noteBytes) {
        String order = "{\"ma\":\"" + code + "\",\"khach\":\"" + guest + "\",\"lan\":" + press + ",\"ghichu\":\"" + "x".repeat(noteBytes) + "\"}";
        long began = System.currentTimeMillis();
        log.add(round, "ung-dung", "SEND_CALLED", "code", code, "press", press);
        CompletableFuture<SendResult<String, String>> future;
        try {
            future = kafka.send(round, 0, guest, order);
        } catch (RuntimeException thrown) {
            var root = root(thrown);
            log.add(round, "ung-dung", "SEND_THREW", "code", code, "press", press, "held_ms", System.currentTimeMillis() - began, "error", thrown.getClass().getName(), "cause", root.getClass().getName(),
                "message", root.getMessage(), "thread", Thread.currentThread().getName());
            return CompletableFuture.completedFuture(told(code, guest, press, began, false));
        }
        log.add(round, "ung-dung", "SEND_RETURNED", "code", code, "press", press, "held_ms", System.currentTimeMillis() - began, "done", future.isDone());
        return future.handle((sent, failed) -> {
            long took = System.currentTimeMillis() - began;
            if (failed == null) {
                log.add(round, "ung-dung", "FUTURE_OK", "code", code, "press", press, "after_ms", took, "offset", sent.getRecordMetadata().offset(), "thread", Thread.currentThread().getName());
            } else {
                var root = root(failed);
                log.add(round, "ung-dung", "FUTURE_FAILED", "code", code, "press", press, "after_ms", took, "error", failed.getClass().getName(), "cause", root.getClass().getName(), "message", root.getMessage(),
                    "thread", Thread.currentThread().getName());
            }
            return told(code, guest, press, began, failed == null);
        });
    }

    private boolean told(String code, String guest, int press, long began, boolean accepted) {
        log.add(round, guest, "TOLD", "code", code, "press", press, "accepted", accepted, "waited_ms", System.currentTimeMillis() - began);
        return accepted;
    }

    private static Throwable root(Throwable error) {
        while (error.getCause() != null && error.getCause() != error) error = error.getCause();
        return error;
    }
}
