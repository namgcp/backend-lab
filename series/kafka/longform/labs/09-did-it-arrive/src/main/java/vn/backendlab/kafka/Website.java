package vn.backendlab.kafka;

import java.util.concurrent.CompletableFuture;
import org.springframework.boot.autoconfigure.condition.ConditionalOnWebApplication;
import org.springframework.context.annotation.Profile;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/** Trang web của quán: đặt món, và xem thực đơn (không dính gì tới Kafka). */
@RestController
@Profile("quan")
@ConditionalOnWebApplication
class Website {
    private final OrderDesk desk;

    Website(OrderDesk desk) { this.desk = desk; }

    /** Trả future cho Spring MVC: luồng web chỉ bị giữ trong lúc gọi send, không bị giữ trong lúc đợi Kafka trả lời. */
    @PostMapping("/dat")
    CompletableFuture<Boolean> order(@RequestParam String ma, @RequestParam String khach) {
        return desk.place(ma, khach, 1, 0);
    }

    @GetMapping("/thuc-don")
    String menu() { return "pho, bun bo, com tam"; }
}
