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

/** Nghe log của mọi producer: cấu hình có hiệu lực mà client tự in ra, và mọi dòng WARN trở lên. */
class LogTap extends AppenderBase<ILoggingEvent> {
    static final List<String> SHOWN = List.of("linger.ms", "batch.size", "compression.type", "compression.gzip.level", "compression.lz4.level", "compression.zstd.level", "acks", "enable.idempotence",
        "max.in.flight.requests.per.connection", "buffer.memory", "max.request.size", "partitioner.class", "partitioner.adaptive.partitioning.enable", "partitioner.ignore.keys");
    private static final Pattern LINE = Pattern.compile("(?m)^\\s*([a-z][a-z0-9._]*) = (.*)$");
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

    /** Spring thêm "-1" vào sau client.id. */
    static String round(String clientId) { return clientId.replaceAll("-\\d+$", ""); }

    @Override
    protected void append(ILoggingEvent event) {
        String message = event.getFormattedMessage();
        if (message.startsWith("ProducerConfig values")) {
            var all = parse(message);
            var shown = new LinkedHashMap<String, String>();
            for (var key : SHOWN) if (all.containsKey(key)) shown.put(key, all.get(key));
            log.add(round(all.get("client.id")), "ung-dung", "CONFIG", "values", shown);
        } else if (event.getLevel().isGreaterOrEqual(Level.WARN)) {
            log.add("chung", "log", "LOG", "level", event.getLevel().toString(), "logger", event.getLoggerName(), "message", message.length() > 420 ? message.substring(0, 420) : message);
        }
    }
}
