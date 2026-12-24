package com.mamaput.mamaput.shared;

import java.time.Duration;
import java.util.function.Supplier;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;
import tools.jackson.core.type.TypeReference;

/** Without PostgreSQL the menu is in memory already, so a copy would save nothing. */
@Component
@Profile("!postgres")
public class NoCache implements Cache {

    @Override
    public <T> T get(String group, String key, Duration keepFor, TypeReference<T> type, Supplier<T> load) {
        return load.get();
    }

    @Override
    public void changed(String group) {
        // there are no copies
    }
}
