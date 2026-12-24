package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class BackoffTest {

    @Test
    void theWaitDoublesUpToSixHours() {
        assertEquals("[30, 60, 120, 240, 480, 960, 1920, 3840, 7680, 15360, 21600, 21600]",
                IntStream.rangeClosed(1, 12).mapToObj(n -> Backoff.pause(n, 0).toSeconds()).toList().toString());
        assertEquals(66, Backoff.pause(2, 0.5).toSeconds());   // 60, and half of a fifth on top
    }
}
