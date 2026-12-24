package com.mamaput.mamaput.shared;

import java.time.Duration;
import java.util.function.Supplier;
import tools.jackson.core.type.TypeReference;

/** Keeps copies of answers for a short time. Use it for looking, never for deciding. */
public interface Cache {

    /** The copy, if there's one. Or else what load gives, and that is the copy from now on. */
    <T> T get(String group, String key, Duration keepFor, TypeReference<T> type, Supplier<T> load);

    /** Something in this group is different now, so nobody gets the old copies any more. */
    void changed(String group);
}
