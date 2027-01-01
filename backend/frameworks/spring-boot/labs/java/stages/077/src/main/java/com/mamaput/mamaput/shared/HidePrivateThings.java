package com.mamaput.mamaput.shared;

import java.util.Map;
import java.util.regex.Pattern;
import org.springframework.boot.json.JsonWriter.Members;
import org.springframework.boot.json.JsonWriter.ValueProcessor;
import org.springframework.boot.logging.structured.StructuredLoggingJsonMembersCustomizer;

/** The safety net. Nobody should log these things. But one day somebody does, and logs are kept for a long time. */
public class HidePrivateThings implements StructuredLoggingJsonMembersCustomizer<Object> {

    private static final Map<Pattern, String> PRIVATE = Map.of(
            Pattern.compile("eyJ[\\w-]+\\.[\\w-]+\\.[\\w-]*"), "[token]",
            Pattern.compile("(?i)bearer\\s+[^\\s\"]+"), "[token]",
            Pattern.compile("[\\w.+-]+@[\\w-]+\\.[\\w.-]*\\w"), "[email]",
            Pattern.compile("\\+\\d{9,15}\\b"), "[phone]",
            Pattern.compile("(?i)(password|secret|refreshToken|accessToken)(\"?\\s*[=:]\\s*\"?)[^\\s\",}\\]]+"), "$1$2[hidden]");

    @Override
    public void customize(Members<Object> members) {
        members.applyingValueProcessor(ValueProcessor.of(String.class, HidePrivateThings::hide));   // each text in the line
    }

    static String hide(String text) {
        String safe = text;
        for (var rule : PRIVATE.entrySet()) {
            safe = rule.getKey().matcher(safe).replaceAll(rule.getValue());
        }
        return safe;
    }
}
