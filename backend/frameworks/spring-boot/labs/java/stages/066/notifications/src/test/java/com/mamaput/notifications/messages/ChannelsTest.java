package com.mamaput.notifications.messages;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.Mockito.when;

import java.time.Duration;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;

/** Which way a message goes, and what happens if it doesn't arrive. */
class ChannelsTest extends Office {

    @Autowired
    DeliveryReceipts receipts;

    private String sendReady() {
        orders.hear(news("order.ready"));
        return channelOf(sendNow());
    }

    private static String channelOf(List<String> out) {
        return out.isEmpty() ? "nothing" : out.getFirst().split(" ")[0];
    }

    private String idOf(Channel channel) {
        return jdbc.queryForObject("SELECT company_id FROM deliveries WHERE channel = ?", String.class, channel.name());
    }

    @Test
    void theFirstOneThatWorks() {
        prefer(false, Channel.WHATSAPP, Channel.SMS);
        assertEquals("WHATSAPP", sendReady());
        orders.hear(paid());   // there's no receipt for a phone
        assertEquals("nothing", channelOf(sendNow()));
        assertEquals("refused no-channel-left", state(Kind.RECEIPT));
    }

    @Test
    void withoutAPhoneItIsAnEmail() {
        when(customers.find(7)).thenReturn(Optional.of(new Contact("Bayo", "bayo@test.example", "")));
        assertEquals("EMAIL", sendReady());
    }

    @Test
    void noChannelsNoMessages() {
        prefer(false);
        assertEquals("nothing", sendReady());
        assertEquals("refused no-channel-left", state(Kind.READY));
    }

    @Test
    void arrived() {
        sendReady();
        assertTrue(receipts.hear(Channel.SMS, idOf(Channel.SMS), true));
        assertEquals("delivered null", state(Kind.READY));
        assertTrue(receipts.hear(Channel.SMS, idOf(Channel.SMS), false));   // too late, it did arrive
        assertEquals("delivered null", state(Kind.READY));
        assertEquals("nothing", channelOf(sendNow()));
    }

    @Test
    void notArrivedSoAnotherWay() {
        prefer(false, Channel.WHATSAPP, Channel.SMS);
        sendReady();
        receipts.hear(Channel.WHATSAPP, idOf(Channel.WHATSAPP), false);
        assertEquals("SMS", channelOf(sendNow()));
        receipts.hear(Channel.WHATSAPP, idOf(Channel.WHATSAPP), false);   // they say it twice
        assertEquals("nothing", channelOf(sendNow()));
        assertEquals(2, rows("deliveries"));
        receipts.hear(Channel.SMS, idOf(Channel.SMS), false);
        assertEquals("nothing", channelOf(sendNow()));
        assertEquals("failed no-channel-left", state(Kind.READY));
    }

    @Test
    void anHourLaterNobodyNeedsIt() {
        sendReady();
        now = now.plus(Duration.ofMinutes(31));
        receipts.hear(Channel.SMS, idOf(Channel.SMS), false);
        assertEquals("nothing", channelOf(sendNow()));
        assertEquals("failed not-delivered", state(Kind.READY));
    }

    @Test
    void aQuestionIsNotWorthASecondTry() {
        orders.hear(news("order.collected"));
        later(Duration.ofHours(1));
        receipts.hear(Channel.EMAIL, idOf(Channel.EMAIL), false);
        assertEquals("failed not-delivered", state(Kind.REVIEW));
    }

    @Test
    void neverHeardOfIt() {
        sendReady();
        assertFalse(receipts.hear(Channel.SMS, "somebody else's", true));
        assertFalse(receipts.hear(Channel.EMAIL, idOf(Channel.SMS), true));
        assertEquals("sent null", state(Kind.READY));
    }
}
