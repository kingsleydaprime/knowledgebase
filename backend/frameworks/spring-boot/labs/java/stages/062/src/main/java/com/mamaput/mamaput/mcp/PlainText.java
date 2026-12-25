package com.mamaput.mamaput.mcp;

import java.util.regex.Pattern;

/** Text that somebody else wrote, such as a dish's name. What a person can't see, the AI doesn't get either. */
final class PlainText {

    private static final Pattern UNSEEN = Pattern.compile("[\\p{Cf}\\x{FE00}-\\x{FE0F}\\x{E0100}-\\x{E01EF}]");
    private static final Pattern GAPS = Pattern.compile("[\\p{Cc}\\p{Z}]+");   // new lines, tabs, all kinds of spaces

    private PlainText() {
    }

    static String of(String text) {
        return GAPS.matcher(UNSEEN.matcher(text).replaceAll("")).replaceAll(" ").strip();
    }
}
