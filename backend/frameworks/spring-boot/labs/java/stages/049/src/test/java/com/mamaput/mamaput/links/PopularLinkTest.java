package com.mamaput.mamaput.links;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.FakeClock;
import java.time.Duration;
import java.util.Optional;
import java.util.Set;
import java.util.SortedMap;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

class PopularLinkTest {

    private final FakeClock clock = new FakeClock();
    private final AtomicInteger looks = new AtomicInteger();
    private boolean databaseIsDown;

    private final LinksRepository links = new InMemoryLinksRepository() {
        @Override
        public Optional<Link> find(String code) {
            looks.incrementAndGet();
            return super.find(code);
        }

        @Override
        public void addClicks(SortedMap<String, Long> clicks) {
            if (databaseIsDown) {
                throw new IllegalStateException("no database");
            }
            super.addClicks(clicks);
        }
    };
    private final LinkCopies copies = new LinkCopies(clock);
    private final ClickCounter counter = new ClickCounter(links);
    private final LinksService service = new LinksService(links, copies, counter, Set.of("mamaput.example"));
    private final String code = service.create(new NewLink("https://mamaput.example/menu", null), 1).code();

    private long clicks() {
        return links.newest(1).getFirst().clicks();
    }

    @Test
    void aHundredClicksAreOneLook() {
        for (int i = 0; i < 100; i++) {
            assertTrue(service.click(code).isPresent());
            assertTrue(service.click("zzzz").isEmpty());   // somebody tries codes
        }
        assertEquals(2, looks.get());
        clock.forward(Duration.ofSeconds(10));
        service.click(code);
        assertEquals(3, looks.get());
    }

    @Test
    void switchedOffIsOffAtOnce() {
        service.click(code);
        service.disable(code);
        assertTrue(service.click(code).orElseThrow().hasEnded(clock.instant()));
    }

    @Test
    void thePopularOneStaysWhenThereIsNoMoreRoom() {
        service.click(code);
        for (int i = 0; i < 3 * LinkCopies.MOST; i++) {
            service.click("%05d".formatted(i));   // somebody tries thousands of codes
            service.click(code);
        }
        assertEquals(LinkCopies.MOST, copies.size());
        assertEquals(1 + 3 * LinkCopies.MOST, looks.get());   // one look for each of them, and one for ours
    }

    @Test
    void noClickIsLostWhileWeWrite() throws Exception {
        try (var threads = Executors.newFixedThreadPool(9)) {
            for (int thread = 0; thread < 8; thread++) {
                threads.submit(() -> {
                    for (int i = 0; i < 100_000; i++) {
                        counter.count(code);
                    }
                });
            }
            threads.submit(() -> {
                for (int i = 0; i < 2_000; i++) {
                    counter.writeDown();
                }
            });
            threads.shutdown();
            assertTrue(threads.awaitTermination(30, TimeUnit.SECONDS));
        }
        counter.writeDown();
        assertEquals(800_000, clicks());
    }

    @Test
    void clicksWaitForTheDatabase() {
        counter.count(code);
        databaseIsDown = true;
        counter.writeDown();
        counter.count(code);
        assertEquals(0, clicks());
        databaseIsDown = false;
        counter.writeDown();
        counter.writeDown();
        assertEquals(2, clicks());
    }
}
