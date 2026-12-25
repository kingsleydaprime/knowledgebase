package com.mamaput.mamaput.kitchen;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.io.IOException;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.stream.Collectors;
import org.junit.jupiter.api.Test;
import org.springframework.web.servlet.mvc.method.annotation.ResponseBodyEmitter.DataWithMediaType;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

class ScreenTest {

    private final List<String> sent = new CopyOnWriteArrayList<>();
    private Screen screen;

    /** Writes down what would go to the screen, and closes it after so many messages. */
    private Screen screenThatStopsAfter(int messages, Duration ping) {
        SseEmitter emitter = new SseEmitter() {
            @Override
            public void send(SseEventBuilder event) throws IOException {
                sent.add(event.build().stream().map(DataWithMediaType::getData).map(String::valueOf)
                        .collect(Collectors.joining()).replace("\n", " ").trim());
                if (sent.size() == messages) {
                    screen.close();
                }
            }

            @Override
            public void complete() {
                sent.add("the end");
            }
        };
        screen = new Screen(1, orderId -> orderId != 13, emitter, ping, () -> "[all]", orderId -> "order " + orderId);
        return screen;
    }

    @Test
    void firstEverythingAndThenTheNews() {
        screenThatStopsAfter(3, Duration.ofSeconds(9));
        screen.tell(41);
        screen.tell(42);
        screen.run();
        assertEquals(List.of("event:all-orders retry:3000 data: [all]", "event:order data: order 41",
                "event:order data: order 42", "the end"), sent);
    }

    @Test
    void aScreenThatIsFarBehindGetsTheWholeListAgain() {
        screenThatStopsAfter(2, Duration.ofSeconds(9));
        for (int orderId = 1; orderId <= 101; orderId++) {   // it doesn't want 13, so that's one more than there's room for
            screen.tell(orderId);
        }
        screen.tell(102);
        screen.run();
        assertEquals(List.of("event:all-orders retry:3000 data: [all]", "event:order data: order 102", "the end"), sent);
    }

    @Test
    void aQuietScreenGetsPings() {
        screenThatStopsAfter(3, Duration.ofMillis(10));
        screen.run();
        assertEquals(List.of("event:ping data: still here", "event:ping data: still here", "the end"), sent.subList(1, 4));
    }

    @Test
    void closingDoesNotWaitForTheNextPing() {
        screenThatStopsAfter(1, Duration.ofMinutes(5));
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> screen.run());
        assertEquals("the end", sent.getLast());
    }
}
