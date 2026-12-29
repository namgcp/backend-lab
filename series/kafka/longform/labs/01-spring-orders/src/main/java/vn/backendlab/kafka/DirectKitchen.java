package vn.backendlab.kafka;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.web.bind.annotation.*;

/** Bếp nhận đơn bằng lời gọi HTTP trực tiếp. */
@RestController
@ConditionalOnProperty(name = "lab.role", havingValue = "kitchen-direct")
public class DirectKitchen {
    @PostMapping("/orders/{id}")
    public void order(@PathVariable String id, @RequestBody String dish) throws InterruptedException {
        Thread.sleep(LunchKitchen.WORK_MS);
        EventLog.emit("KITCHEN", id, dish);
    }
}
