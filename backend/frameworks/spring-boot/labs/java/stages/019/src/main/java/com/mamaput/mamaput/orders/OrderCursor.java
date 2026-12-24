package com.mamaput.mamaput.orders;

import java.nio.charset.StandardCharsets;
import java.time.OffsetDateTime;
import java.util.Base64;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public record OrderCursor(OffsetDateTime t, long id) {

    private static final Pattern SHAPE =
            Pattern.compile("^\\{\"t\":\"(\\d{4}-[^\"]+)\",\"id\":(\\d+)\\}$");

    public String encode() {
        String json = "{\"t\":\"" + t.toString() + "\",\"id\":" + id + "}";
        return Base64.getUrlEncoder().withoutPadding()
                .encodeToString(json.getBytes(StandardCharsets.UTF_8));
    }

    public static OrderCursor decode(String text) {
        try {
            String json = new String(Base64.getUrlDecoder().decode(text),
                    StandardCharsets.UTF_8);
            Matcher match = SHAPE.matcher(json);
            if (!match.matches()) {
                throw new BadCursorException();
            }
            long id = Long.parseLong(match.group(2));
            if (id <= 0) {
                throw new BadCursorException();
            }
            return new OrderCursor(OffsetDateTime.parse(match.group(1)), id);
        } catch (BadCursorException e) {
            throw e;
        } catch (RuntimeException e) {
            throw new BadCursorException();
        }
    }
}
