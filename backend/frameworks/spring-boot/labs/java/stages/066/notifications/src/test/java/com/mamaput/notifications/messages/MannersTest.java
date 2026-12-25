package com.mamaput.notifications.messages;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;

/** Not at night, and not too often. */
class MannersTest extends Office {

    private int special(String day) {
        inLagos(day);
        messages.tellAllWhoWantAdverts(Kind.SPECIAL, day, Map.of("dish", "Suya", "price", "₦2,000"));
        return sendNow().size();
    }

    @Test
    void atNightAQuestionWaitsAndFoodDoesNot() {
        inLagos("2026-12-07T21:30");
        orders.hear(news("order.collected"));
        assertEquals(List.of(), later(Duration.ofHours(1)));
        assertEquals("waiting quiet-hours", state(Kind.REVIEW));
        messages.tell(7, Kind.READY, "50", Map.of("order", "50"), Duration.ZERO);
        assertEquals(1, sendNow().size());
        inLagos("2026-12-08T06:59");
        assertEquals(List.of(), sendNow());
        assertEquals(1, later(Duration.ofMinutes(1)).size());
    }

    @Test
    void bayosWeek() {
        prefer(true, Channel.SMS);
        assertEquals(1, special("2026-12-07T12:00"));   // Monday
        assertEquals(0, special("2026-12-07T18:00"));   // one a day
        assertEquals("refused advert-limit", state(Kind.SPECIAL));
        assertEquals(1, special("2026-12-09T12:00"));
        assertEquals(1, special("2026-12-10T08:00"));   // less than 24 hours later, but a new day
        assertEquals(0, special("2026-12-11T12:00"));   // three in seven days
        assertEquals(1, special("2026-12-15T12:00"));   // Monday is too long ago to count
    }

    @Test
    void onlyWhoWantsThem() {
        assertEquals(0, special("2026-12-07T12:00"));
        prefer(false, Channel.SMS);
        assertEquals(0, special("2026-12-07T13:00"));
        assertEquals(0, rows("messages"));
        prefer(true, Channel.SMS);
        inLagos("2026-12-07T22:00");
        messages.tellAllWhoWantAdverts(Kind.SPECIAL, "suya", Map.of("dish", "Suya", "price", "₦2,000"));
        assertEquals(List.of(), sendNow());
        prefer(false, Channel.SMS);   // changes their mind at night
        assertEquals(List.of(), later(Duration.ofHours(10)));
        assertEquals("refused adverts-off", state(Kind.SPECIAL));
    }

    @Test
    void theSameSpecialTwiceIsOne() {
        prefer(true, Channel.SMS);
        assertEquals(1, special("2026-12-07T12:00"));
        assertEquals(0, special("2026-12-07T12:00"));
        assertEquals(1, rows("messages"));
    }

    /** Two copies, and each of them has another advert for the same person in its hand. */
    @Test
    void twoCopiesCountTogether() throws Exception {
        prefer(true, Channel.SMS);
        for (String id : List.of("suya", "asun", "beans", "moi moi")) {
            messages.tellAllWhoWantAdverts(Kind.SPECIAL, id, Map.of("dish", id, "price", "₦2,000"));
        }
        whileSending = () -> {
            try {
                Thread.sleep(300);
            } catch (InterruptedException ex) {
                throw new IllegalStateException(ex);
            }
        };
        try (ExecutorService pool = Executors.newFixedThreadPool(4)) {
            for (int i = 0; i < 4; i++) {
                pool.submit(sender::sendAll);
            }
            pool.shutdown();
            pool.awaitTermination(10, TimeUnit.SECONDS);
        }
        assertEquals(1, OUT.size());
    }
}
