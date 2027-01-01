package com.mamaput.notifications.events;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.json.JsonMapper;

/** The app that sends these events has a test for the same files. */
class ContractsTest {

    private final EventReader events = new EventReader(new JsonMapper());

    private static String example(String name) throws IOException {
        return Files.readString(Path.of("..", "contracts", name + ".v1.json"));
    }

    @Test
    void weUnderstandWhatWeNeed() throws IOException {
        Event paid = events.read(example("order.paid"));
        assertTrue(paid.is("order.paid", 1));
        assertFalse(paid.is("order.paid", 2));
        assertEquals(new OrderPaid(42, 7L, 3_000), events.dataOf(paid, OrderPaid.class));
        for (String type : new String[] {"order.ready", "order.collected"}) {
            Event event = events.read(example(type));
            assertTrue(event.is(type, 1));
            assertEquals(new OrderNews(42, 7L), events.dataOf(event, OrderNews.class));
        }
        assertEquals(new OrderCancelled(42, 7L, "no-rider"), events.dataOf(events.read(example("order.cancelled")), OrderCancelled.class));
    }

    @Test
    void aNewFieldDoesNotDisturbUs() throws IOException {
        String more = example("order.paid").replace("\"plates\"", "\"tipNaira\": 200, \"plates\"")
                .replace("\"version\"", "\"sentBy\": \"app\", \"version\"");
        assertEquals(new OrderPaid(42, 7L, 3_000), events.dataOf(events.read(more), OrderPaid.class));
    }

    /** Yesterday's events have no requestId. They're still in the stream when we start the new version. */
    @Test
    void onlyTheRequestIdMayBeMissing() throws IOException {
        Event paid = events.read(example("order.paid"));
        assertEquals("9f1c-42", paid.requestId());
        assertNull(events.read(example("order.paid").replace("requestId", "somethingElse")).requestId());
        for (String field : new String[] {"id", "type", "version", "occurredAt", "data"}) {
            String broken = example("order.paid").replace("\"" + field + "\"", "\"somethingElse\"");
            assertThrows(JacksonException.class, () -> events.read(broken), field);
        }
    }

    /** Otherwise customerId would be null, as for an old order without a customer. Then nobody gets a receipt. */
    @Test
    void aFieldThatIsGoneIsAnError() throws IOException {
        for (String field : new String[] {"totalNaira", "customerId"}) {
            Event renamed = events.read(example("order.paid").replace(field, "somethingElse"));
            assertThrows(JacksonException.class, () -> events.dataOf(renamed, OrderPaid.class), field);
        }
    }
}
