package com.mamaput.mamaput.links;

/** Writes numbers with 62 digits instead of 10, so they get shorter. */
public final class Base62 {

    private static final String DIGITS =
            "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";

    private Base62() {
    }

    /** For numbers from 0 up. */
    public static String of(long number) {
        StringBuilder code = new StringBuilder();
        long rest = number;
        do {
            code.append(DIGITS.charAt((int) (rest % 62)));   // the last digit comes first
            rest /= 62;
        } while (rest > 0);
        return code.reverse().toString();
    }
}
