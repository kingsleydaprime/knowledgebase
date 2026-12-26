package com.mamaput.notifications.messages;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.time.Duration;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class TextsTest extends Office {

    @Test
    void aNewVersionAndBackAgain() {
        int two = texts.save(Kind.READY, Channel.SMS, null, "Oya {{ name }}! Order {{order}}!");
        assertEquals(2, two);
        orders.hear(news("order.ready"));
        assertEquals("SMS +2348031234567 Hello Bayo, order 42 is ready. Come while it is hot!", sendNow().getFirst());
        texts.use(Kind.READY, Channel.SMS, two);
        messages.tell(7, Kind.READY, "43", Map.of("order", "43"), Duration.ZERO);
        assertEquals("SMS +2348031234567 Oya Bayo! Order 43!", sendNow().getFirst());
        texts.use(Kind.READY, Channel.SMS, 1);
        assertEquals(1, texts.inUse(Kind.READY, Channel.SMS).orElseThrow().version());
        assertEquals(List.of(1, 2), jdbc.queryForList("SELECT text_version FROM deliveries ORDER BY text_version", Integer.class));
    }

    @Test
    void theNameOfTheDish() {
        when(dishes.nameOf(1)).thenReturn("Jollof rice");
        texts.use(Kind.READY, Channel.SMS, texts.save(Kind.READY, Channel.SMS, null, "{{name}}, {{dish}} is ready. Order {{order}}"));
        orders.hear(ready(1));
        assertEquals("SMS +2348031234567 Bayo, Jollof rice is ready. Order 42", sendNow().getFirst());
        messages.tell(7, Kind.READY, "43", Map.of("order", "43"), Duration.ZERO);   // from before the event had a dish
        assertEquals("SMS +2348031234567 Bayo, your food is ready. Order 43", sendNow().getFirst());
    }

    @Test
    void nobodyAsksForANameThatIsNotNeeded() {
        orders.hear(ready(1));
        assertEquals(1, sendNow().size());
        verify(dishes, never()).nameOf(anyLong());
    }

    @Test
    void mistakesAreFoundWhenYouSave() {
        String[][] wrong = {{null, "Hello {{nmae}}"}, {null, "You paid {{total}}"}, {null, " "}, {null, null}, {"A subject", "Hello"}};
        for (String[] text : wrong) {
            assertThrows(IllegalArgumentException.class, () -> texts.save(Kind.READY, Channel.SMS, text[0], text[1]), text[1]);
        }
        assertThrows(IllegalArgumentException.class, () -> texts.save(Kind.RECEIPT, Channel.EMAIL, null, "no subject"));
        assertThrows(IllegalArgumentException.class, () -> texts.save(Kind.RECEIPT, Channel.EMAIL, "Hi {{x}}", "Hello"));
        assertEquals(0, jdbc.queryForObject("SELECT count(*) FROM texts WHERE version > 1", Integer.class));
    }

    @Test
    void aWrongVersionChangesNothing() {
        assertThrows(IllegalArgumentException.class, () -> texts.use(Kind.READY, Channel.SMS, 9));
        assertEquals(1, texts.inUse(Kind.READY, Channel.SMS).orElseThrow().version());
    }

    @Test
    void theValuesAreOnlyText() {
        Words words = new Words(1, null, "{{dish}} for {{price}}");
        assertEquals("$1 \\ {{price}} for ₦500", words.fill(Map.of("dish", "$1 \\ {{price}}", "price", "₦500")).body());
    }
}
