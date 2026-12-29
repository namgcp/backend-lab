package vn.backendlab.kafka;

public final class EventLog {
    private EventLog() { }

    public static void emit(String event, String orderId, String value) {
        System.out.println("LAB|" + System.currentTimeMillis() + "|" + event + "|" + orderId + "|" + value);
        System.out.flush();
    }
}
