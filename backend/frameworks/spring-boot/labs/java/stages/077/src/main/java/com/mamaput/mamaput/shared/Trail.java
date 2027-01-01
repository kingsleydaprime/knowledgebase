package com.mamaput.mamaput.shared;

import java.util.regex.Pattern;
import org.slf4j.MDC;

/** The number of the request that we're working on. Each log line of this thread gets it, without anybody passing it on. */
public final class Trail {

    public static final String KEY = "requestId";

    private static final Pattern GOOD = Pattern.compile("[A-Za-z0-9-]{1,64}");

    private Trail() {
    }

    /** Null if nobody asked for this work, for example if the clock started it. */
    public static String id() {
        return MDC.get(KEY);
    }

    /** From another program. What doesn't look like a number of ours doesn't get into our logs. */
    public static String checked(String theirs) {
        return theirs != null && GOOD.matcher(theirs).matches() ? theirs : null;
    }

    /** Always closed at the end. Threads are used again, and the next customer must not get this number. */
    public static Step follow(String id) {
        String before = MDC.get(KEY);
        set(id);
        return () -> set(before);
    }

    private static void set(String id) {
        if (id == null) {
            MDC.remove(KEY);
        } else {
            MDC.put(KEY, id);
        }
    }

    public interface Step extends AutoCloseable {

        @Override
        void close();
    }
}
