package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class PaystackWebhookTest {

    private static final String PAID = """
            {"event": "charge.success", "data": {"reference": "mp-1-x", "status": "success",
             "amount": 300000, "currency": "NGN", "fees": 14500, "paid_with": "a field we don't know"}}""";

    @Autowired
    MockMvc mockMvc;

    @MockitoBean
    PaymentsService payments;

    @MockitoBean
    RefundsService refunds;

    @Value("${mama.put.paystack-secret}")
    String secret;

    private int send(String body, String signature) throws Exception {
        var request = post("/webhooks/paystack").contentType(MediaType.APPLICATION_JSON).content(body);
        if (signature != null) {
            request.header("x-paystack-signature", signature);
        }
        return mockMvc.perform(request).andReturn().getResponse().getStatus();
    }

    private String sign(String body) {
        return Signatures.sign("HmacSHA512", secret, body.getBytes(StandardCharsets.UTF_8));
    }

    @Test
    void signedNewsIsCounted() throws Exception {
        assertEquals(200, send(PAID, sign(PAID)));
        verify(payments).settle("mp-1-x", new SeenPayment("success", 300_000, "NGN", 14_500));
    }

    @Test
    void withoutTheRightSignatureNothingHappens() throws Exception {
        assertEquals(401, send(PAID, null));
        assertEquals(401, send(PAID, "not a signature"));
        assertEquals(401, send(PAID.replace("300000", "300001"), sign(PAID)));   // changed after signing
        assertEquals(401, send(PAID.replace(": ", ":"), sign(PAID)));   // the same meaning, but other bytes
        verify(payments, never()).settle(any(), any());
    }

    @Test
    void otherNewsIsThankedAndNonsenseIsNot() throws Exception {
        String other = """
                {"event": "transfer.success", "data": {"amount": "a different shape"}}""";
        assertEquals(200, send(other, sign(other)));
        String broken = """
                {"event": "charge.success", "data": {}}""";
        assertEquals(400, send(broken, sign(broken)));
        assertEquals(400, send("not JSON", sign("not JSON")));
        verify(payments, never()).settle(any(), any());
    }

    @Test
    void newsAboutARefundIsAHintToAsk() throws Exception {
        String refund = """
                {"event": "refund.processed", "data": {"status": "processed", "transaction_reference": "mp-1-x",
                 "refund_reference": "132013318360", "amount": "50000", "currency": "NGN"}}""";
        assertEquals(401, send(refund, "not a signature"));
        verify(refunds, never()).check(any());
        assertEquals(200, send(refund, sign(refund)));
        verify(refunds).check("mp-1-x");
    }
}
