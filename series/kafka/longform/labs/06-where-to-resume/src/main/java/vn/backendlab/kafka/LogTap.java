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

/** Nghe log của chính ứng dụng bếp: giá trị client thật sự dùng, câu nó nói khi chọn chỗ đọc, và mọi dòng WARN trở lên. */
@Component
@Profile("bep")
class LogTap extends AppenderBase<ILoggingEvent> {
    static final List<String> SHOWN = List.of("client.id", "group.id", "max.poll.records", "enable.auto.commit", "auto.commit.interval.ms", "auto.offset.reset",
        "group.protocol", "session.timeout.ms", "heartbeat.interval.ms", "max.poll.interval.ms", "partition.assignment.strategy");
    private static final List<String> POSITION = List.of("Found no committed offset", "Setting offset for partition", "Resetting offset for partition", "out of range");
    private static final Pattern LINE = Pattern.compile("(?m)^\\s*([a-z][a-z0-9._]*) = (.*)$");
    private final Map<String, Integer> seen = new ConcurrentHashMap<>();
    private final EventLog log;
    private final String round;
    private final String who;

    LogTap(EventLog log, @Value("${lab.round}") String round, @Value("${lab.shift}") String who) {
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

    /** Một câu lặp mãi thì ghi lần 1, 10, 100, 1000... kèm số lần, để khỏi ngập. */
    static boolean worthKeeping(int times) {
        while (times % 10 == 0) times /= 10;
        return times == 1;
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
        boolean position = POSITION.stream().anyMatch(message::contains);
        if (!position && !event.getLevel().isGreaterOrEqual(Level.WARN)) return;
        int times = seen.merge(logger + message, 1, Integer::sum);
        if (!worthKeeping(times)) return;
        var cause = event.getThrowableProxy();
        while (cause != null && cause.getCause() != null) cause = cause.getCause();
        log.add(round, who, position ? "SAID" : "LOG", "level", event.getLevel().toString(), "logger", logger,
            "message", message.length() > 400 ? message.substring(0, 400) : message, "cause", cause == null ? null : cause.getClassName() + ": " + cause.getMessage(), "times", times);
    }
}
