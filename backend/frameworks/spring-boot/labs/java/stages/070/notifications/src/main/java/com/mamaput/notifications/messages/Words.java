package com.mamaput.notifications.messages;

import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** One version of a text. Only emails have a subject. */
public record Words(int version, String subject, String body) {

    private static final Pattern BLANK = Pattern.compile("\\{\\{(.*?)}}");

    boolean needs(String blank) {
        return BLANK.matcher(subject + body).results().anyMatch(found -> found.group(1).trim().equals(blank));
    }

    /** Puts the values into the blanks. A blank without a value is an error, not an empty space. */
    public Words fill(Map<String, String> values) {
        return new Words(version, subject == null ? null : fill(subject, values), fill(body, values));
    }

    private static String fill(String text, Map<String, String> values) {
        return BLANK.matcher(text).replaceAll(found -> {
            String value = values.get(found.group(1).trim());
            if (value == null) {
                throw new IllegalArgumentException("nothing to put into " + found.group());
            }
            return Matcher.quoteReplacement(value);   // or a $ in the value would mean something
        });
    }
}
