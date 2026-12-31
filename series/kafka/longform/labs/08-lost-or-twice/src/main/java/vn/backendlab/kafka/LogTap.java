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
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

/** Nghe log của chính ứng dụng bếp: cấu hình có hiệu lực, và mọi dòng WARN trở lên. */
@Component
@Profile("bep")
class LogTap extends AppenderBase<ILoggingEvent> {
    static final List<String> SHOWN = List.of("client.id", "group.id", "group.instance.id", "group.protocol", "partition.assignment.strategy", "max.poll.records", "max.poll.interval.ms",
        "session.timeout.ms", "heartbeat.interval.ms", "enable.auto.commit", "auto.offset.reset");
    private static final Pattern LINE = Pattern.compile("(?m)^\\s*([a-z][a-z0-9._]*) = (.*)$");
    private final Map<String, Integer> seen = new ConcurrentHashMap<>();
    private final EventLog log;
    private final String round;
    private final String who;

    LogTap(EventLog log, @Value("${lab.round}") String round, @Value("${lab.who}") String who) {
        this.log = log;
        this.round = round;
        this.who = who;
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
        if (message.startsWith("ConsumerConfig values")) {
            var all = parse(message);
            var shown = new LinkedHashMap<String, String>();
            for (var key : SHOWN) if (all.containsKey(key)) shown.put(key, all.get(key));
            log.add(round, who, "CONFIG", "values", shown);
            return;
        }
        if (!event.getLevel().isGreaterOrEqual(Level.WARN)) return;
        int times = seen.merge(logger + message, 1, Integer::sum);
        if (times > 20) return;
        var cause = event.getThrowableProxy();
        while (cause != null && cause.getCause() != null) cause = cause.getCause();
        log.add(round, who, "LOG", "level", event.getLevel().toString(), "logger", logger, "thread", event.getThreadName(), "message", cut(message),
            "cause", cause == null ? null : cut(cause.getClassName() + ": " + cause.getMessage()));
    }

    private static String cut(String text) { return text.length() > 420 ? text.substring(0, 420) : text; }
}
