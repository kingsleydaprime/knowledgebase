package com.mamaput.notifications.office;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyBoolean;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.mamaput.notifications.messages.Channel;
import com.mamaput.notifications.messages.DeliveryReceipts;
import com.mamaput.notifications.messages.Messages;
import com.mamaput.notifications.messages.Preferences;
import com.mamaput.notifications.messages.Texts;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

/** Only the doors. Behind them, everything is played by Mockito. */
@WebMvcTest({OfficeController.class, ReceiptsController.class})
class OfficeControllerTest {

    private static final String BODY = "{\"id\": \"sms-1\", \"status\": \"failed\", \"network\": \"new\"}";
    // printf '%s' "$BODY" | openssl dgst -sha256 -hmac only-for-the-tests
    private static final String SIGNATURE = "1fc4e4e0bfa0c4c87a67d374f1aebe0460eb6930c5f2c05203420ea7a57e703b";

    @Autowired
    MockMvc mvc;

    @MockitoBean
    Texts texts;

    @MockitoBean
    Preferences preferences;

    @MockitoBean
    Messages messages;

    @MockitoBean
    JdbcTemplate jdbc;

    @MockitoBean
    DeliveryReceipts receipts;

    private int receipt(String body, String signature) throws Exception {
        return mvc.perform(post("/receipts/SMS").contentType(MediaType.APPLICATION_JSON).content(body)
                .header("X-Signature", signature)).andReturn().getResponse().getStatus();
    }

    @Test
    void onlyWithTheRightSignature() throws Exception {
        assertEquals(401, receipt(BODY, "00"));
        assertEquals(401, receipt(BODY.replace("failed", "delivered"), SIGNATURE));
        verify(receipts, never()).hear(any(), any(), anyBoolean());
        assertEquals(404, receipt(BODY, SIGNATURE));   // so that they come again
        when(receipts.hear(Channel.SMS, "sms-1", false)).thenReturn(true);
        assertEquals(200, receipt(BODY, SIGNATURE));
    }

    @Test
    void whatIsWrongGetsA400() throws Exception {
        when(texts.save(any(), any(), any(), any())).thenThrow(new IllegalArgumentException("nothing to put into {{x}}"));
        String[][] calls = {{"/texts/READY/SMS", "{\"body\": \"{{x}}\"}"}, {"/texts/READY/PIGEON", "{\"body\": \"Hi\"}"},
            {"/specials", "{\"dish\": \"Suya\", \"priceNaira\": 2000}"}};
        for (String[] call : calls) {
            mvc.perform(post(call[0]).contentType(MediaType.APPLICATION_JSON).content(call[1])).andExpect(status().isBadRequest());
        }
        for (String body : new String[] {"{\"adverts\": true}", "{\"channels\": [null], \"adverts\": true}", "{\"channels\": [\"PIGEON\"], \"adverts\": true}"}) {
            mvc.perform(put("/customers/7/preferences").contentType(MediaType.APPLICATION_JSON).content(body))
                    .andExpect(status().isBadRequest());
        }
        verify(preferences, never()).save(anyLong(), any());
    }
}
