package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import org.junit.jupiter.api.Test;

class TrailTest {

    @Test
    void afterwardsEverythingIsAsBefore() {
        try (var outside = Trail.follow("one")) {
            try (var inside = Trail.follow("two")) {
                assertEquals("two", Trail.id());
            }
            assertEquals("one", Trail.id());
            try (var inside = Trail.follow(null)) {   // a job of the clock has none
                assertNull(Trail.id());
            }
            assertEquals("one", Trail.id());
        }
        assertNull(Trail.id());   // or the next customer on this thread would get it
    }

    @Test
    void nobodyWritesIntoOurLogs() {
        assertEquals("9f1c-42", Trail.checked("9f1c-42"));
        for (String bad : new String[] {null, "", "a b", "1\nERROR all money is gone", "x".repeat(65)}) {
            assertNull(Trail.checked(bad));
        }
    }
}
