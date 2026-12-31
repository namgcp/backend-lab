package vn.backendlab.kafka;

import ch.qos.logback.classic.Level;
import ch.qos.logback.classic.LoggerContext;
import ch.qos.logback.classic.spi.ILoggingEvent;
import ch.qos.logback.core.AppenderBase;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Pattern;
import org.slf4j.LoggerFactory;

/** Nghe log của mọi producer: cấu hình có hiệu lực, dòng WARN trở lên, và vài dòng INFO nói ai cắt, ai gửi lại. */
class LogTap extends AppenderBase<ILoggingEvent> {
    static final List<String> SHOWN = List.of("client.id", "acks", "enable.idempotence", "retries", "delivery.timeout.ms", "request.timeout.ms", "linger.ms", "max.block.ms", "batch.size", "buffer.memory",
        "max.in.flight.requests.per.connection", "max.request.size", "retry.backoff.ms", "retry.backoff.max.ms", "reconnect.backoff.ms", "reconnect.backoff.max.ms", "compression.type",
        "metadata.recovery.strategy");
    private static final Pattern LINE = Pattern.compile("(?m)^\\s*([a-z][a-z0-9._]*) = (.*)$");
    private static final Pattern CLIENT = Pattern.compile("clientId=(\\S+?)-\\d+[\\],]");
    private static final Pattern INFO = Pattern.compile("Idempotence will be|Cancelled in-flight|disconnected|ProducerId set|topicId changed|expired", Pattern.CASE_INSENSITIVE);
    /** Buổi đang mở producer trên luồng này; dùng cho vài dòng log không ghi tên client. */
    static final ThreadLocal<String> OPENING = new ThreadLocal<>();
    private final Map<String, Integer> seen = new ConcurrentHashMap<>();
    private final EventLog log;

    LogTap(EventLog log) {
        this.log = log;
        var context = (LoggerContext) LoggerFactory.getILoggerFactory();
        setContext(context);
        start();
        context.getLogger("ROOT").addAppender(this);
    }

    static Map<String, String> parse(String message) {
        var values = new LinkedHashMap<String, String>();
        var line = LINE.matcher(message);
        while (line.find()) values.put(line.group(1), line.group(2).strip());
        return values;
    }

    static String round(String message) {
        var client = CLIENT.matcher(message);
        return client.find() ? client.group(1) : OPENING.get();
    }

    @Override
    protected void append(ILoggingEvent event) {
        String message = event.getFormattedMessage();
        String logger = event.getLoggerName().substring(event.getLoggerName().lastIndexOf('.') + 1);
        if (message.startsWith("ProducerConfig values")) {
            var all = parse(message);
            var shown = new LinkedHashMap<String, String>();
            for (var key : SHOWN) if (all.containsKey(key)) shown.put(key, all.get(key));
            log.add(all.get("client.id").replaceAll("-\\d+$", ""), "ung-dung", "CONFIG", "values", shown);
            return;
        }
        if (!event.getLevel().isGreaterOrEqual(Level.WARN) && !INFO.matcher(message).find()) return;
        String round = round(message);
        if (round == null) round = "chung";
        // Cùng một loại dòng thì giữ năm dòng đầu.
        if (seen.merge(round + logger + message.replaceAll("\\d+", "#"), 1, Integer::sum) > 5) return;
        log.add(round, "log", "LOG", "level", event.getLevel().toString(), "logger", logger, "thread", event.getThreadName(), "message", message.length() > 420 ? message.substring(0, 420) : message);
    }
}
