package vn.backendlab.kafka;

import ch.qos.logback.classic.Level;
import ch.qos.logback.classic.LoggerContext;
import ch.qos.logback.classic.spi.ILoggingEvent;
import ch.qos.logback.core.AppenderBase;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * Nghe log của chính ứng dụng đang chạy. Khi tạo ra, mỗi Kafka client in toàn bộ giá trị nó dùng ("ConsumerConfig values:"),
 * nên đây là giá trị có hiệu lực, không phải giá trị trong tệp.
 */
@Component
class LogTap extends AppenderBase<ILoggingEvent> {
    static final List<String> SHOWN = List.of("client.id", "group.id", "bootstrap.servers", "max.poll.records", "enable.auto.commit", "auto.offset.reset",
        "group.protocol", "heartbeat.interval.ms", "max.poll.interval.ms", "max.partition.fetch.bytes", "fetch.max.bytes", "max.request.size", "acks",
        "request.timeout.ms", "delivery.timeout.ms", "compression.type");
    private static final Pattern LINE = Pattern.compile("(?m)^\\s*([a-z][a-z0-9._]*) = (.*)$");
    private final EventLog log;
    private final String round;

    LogTap(EventLog log, @Value("${lab.round:chung}") String round) {
        this.log = log;
        this.round = round;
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

    @Override
    protected void append(ILoggingEvent event) {
        String message = event.getFormattedMessage();
        String logger = event.getLoggerName().substring(event.getLoggerName().lastIndexOf('.') + 1);
        if (message.startsWith("ConsumerConfig values") || message.startsWith("ProducerConfig values")) {
            var all = parse(message);
            var shown = new LinkedHashMap<String, String>();
            for (var key : SHOWN) if (all.containsKey(key)) shown.put(key, all.get(key));
            boolean full = round.equals("khong-ghi") || round.equals("nhu-cu") || round.equals("chung");
            log.add(event.getTimeStamp(), round, all.get("client.id"), "CONFIG", "client", message.substring(0, message.indexOf(' ')), "level", event.getLevel().toString(), "printed", all.size(),
                "values", full ? all : shown);
        } else if (message.contains("were supplied but are not used")) {
            log.add(event.getTimeStamp(), round, "log", "UNUSED", "client", logger, "level", event.getLevel().toString(), "message", message);
        } else if (event.getLevel().isGreaterOrEqual(Level.WARN)) {
            var cause = event.getThrowableProxy();
            log.add(event.getTimeStamp(), round, "log", "LOG", "level", event.getLevel().toString(), "logger", logger,
                "message", message.length() > 300 ? message.substring(0, 300) : message, "cause", cause == null ? null : cause.getMessage());
        }
    }
}
