package com.mamaput.mamaput.events;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.events.EventData.OrderCancelled;
import com.mamaput.mamaput.events.EventData.OrderCollected;
import com.mamaput.mamaput.events.EventData.OrderPaid;
import com.mamaput.mamaput.events.EventData.OrderReady;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.json.JsonMapper;

/** Notifications has a test that reads the same files. A new field may go into the file. For any other change, write a version 2. */
class ContractsTest {

    private final JsonMapper json = new JsonMapper();

    @Test
    void weSayWhatWePromised() throws IOException {
        for (EventData data : List.of(new OrderPaid(42, 7L, 1, 2, 3_000),
                new OrderReady(42, 7L, 1), new OrderCollected(42, 7L), new OrderCancelled(42, 7L, "no-rider"))) {
            Event event = new Event(UUID.fromString("0b0f6d0e-5c1e-4c86-9d43-6f0a4f0c2b11"),
                    data.type(), data.version(), Instant.parse("2026-12-25T11:40:03Z"), "9f1c-42", data);
            Path example = Path.of("contracts", data.type() + ".v" + data.version() + ".json");
            assertEquals(json.readTree(Files.readString(example)), json.readTree(json.writeValueAsString(event)));
        }
    }
}
