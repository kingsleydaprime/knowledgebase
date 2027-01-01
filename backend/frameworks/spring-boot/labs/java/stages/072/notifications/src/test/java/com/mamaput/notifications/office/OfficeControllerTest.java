package com.mamaput.notifications.office;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyBoolean;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.mamaput.notifications.HealthController;
import com.mamaput.notifications.messages.Channel;
import com.mamaput.notifications.messages.DeliveryReceipts;
import com.mamaput.notifications.messages.Messages;
import com.mamaput.notifications.messages.Preferences;
import com.mamaput.notifications.messages.Texts;
import java.util.List;
import java.util.function.Supplier;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.oauth2.jwt.BadJwtException;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtException;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

/** Only the doors. Behind them, everything is played by Mockito. */
@WebMvcTest({OfficeController.class, ReceiptsController.class, PreferencesController.class, HealthController.class})
@Import(LoginConfig.class)
class OfficeControllerTest {

    private static final String BODY = "{\"id\": \"sms-1\", \"status\": \"failed\", \"network\": \"new\"}";
    // printf '%s' "$BODY" | openssl dgst -sha256 -hmac only-for-the-tests
    private static final String SIGNATURE = "1fc4e4e0bfa0c4c87a67d374f1aebe0460eb6930c5f2c05203420ea7a57e703b";

    @Autowired
    MockMvc mvc;

    @MockitoBean
    JwtDecoder tokens;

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

    @BeforeEach
    void people() {
        for (String role : new String[] {"customer", "staff", "admin"}) {
            when(tokens.decode(role)).thenReturn(Jwt.withTokenValue(role).header("alg", "ES256").subject("7").claim("role", role).build());
        }
        when(tokens.decode("bad")).thenThrow(new BadJwtException("no"));
        when(tokens.decode("no-keys")).thenThrow(new JwtException("the app is away"));
    }

    private int as(String who, MockHttpServletRequestBuilder request) throws Exception {
        if (who != null) {
            request.header("Authorization", "Bearer " + who);
        }
        return mvc.perform(request.contentType(MediaType.APPLICATION_JSON).content("{\"channels\": [\"SMS\"], \"adverts\": true}"))
                .andReturn().getResponse().getStatus();
    }

    @Test
    void theOfficeIsOnlyForStaff() throws Exception {
        for (Supplier<MockHttpServletRequestBuilder> door : List.<Supplier<MockHttpServletRequestBuilder>>of(() -> get("/messages?customerId=7"),
                () -> put("/customers/8/preferences"), () -> post("/texts/READY/SMS/1/use"), () -> post("/specials"), () -> get("/preferences/"))) {
            assertEquals(401, as(null, door.get()));
            assertEquals(401, as("bad", door.get()));
            assertEquals(403, as("customer", door.get()));
            assertEquals(503, as("no-keys", door.get()));
        }
        verify(preferences, never()).save(anyLong(), any());
        assertEquals(204, as("staff", put("/customers/8/preferences")));
        assertEquals(204, as("admin", put("/customers/8/preferences")));
        assertEquals(200, as(null, get("/health")));
    }

    /** The number comes from the token, so nobody can change somebody else's. */
    @Test
    void customersChangeTheirOwn() throws Exception {
        assertEquals(401, as(null, put("/preferences")));
        assertEquals(204, as("customer", put("/preferences?customerId=8")));
        verify(preferences).save(7, new Preferences.Preference(List.of(Channel.SMS), true));
        assertEquals(200, as("customer", get("/preferences")));
        verify(preferences).of(7);
    }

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
            mvc.perform(post(call[0]).header("Authorization", "Bearer staff").contentType(MediaType.APPLICATION_JSON).content(call[1])).andExpect(status().isBadRequest());
        }
    }
}
