package com.mamaput.mamaput.links;

import jakarta.annotation.PreDestroy;
import java.util.SortedMap;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** Counts in memory, and writes the numbers down once a second. */
@Component
@EnableScheduling   // until now, only the worker had something to do by the clock
public class ClickCounter {

    private static final Logger LOG = LoggerFactory.getLogger(ClickCounter.class);

    private final ConcurrentHashMap<String, Long> clicks = new ConcurrentHashMap<>();
    private final LinksRepository links;

    public ClickCounter(LinksRepository links) {
        this.links = links;
    }

    public void count(String code) {
        clicks.merge(code, 1L, Long::sum);
    }

    /** The last clicks are written when the app stops. */
    @PreDestroy
    @Scheduled(fixedDelay = 1000)
    public synchronized void writeDown() {
        SortedMap<String, Long> taken = new TreeMap<>();
        for (String code : clicks.keySet()) {
            taken.put(code, clicks.remove(code));   // a click after this starts a new number
        }
        if (taken.isEmpty()) {
            return;
        }
        try {
            links.addClicks(taken);
        } catch (RuntimeException ex) {
            taken.forEach((code, number) -> clicks.merge(code, number, Long::sum));
            LOG.warn("can't write down the clicks, trying again in a second: {}", ex.getClass().getSimpleName());
        }
    }
}
