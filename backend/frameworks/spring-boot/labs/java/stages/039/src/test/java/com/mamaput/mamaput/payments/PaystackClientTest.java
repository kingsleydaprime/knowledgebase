package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.content;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withResourceNotFound;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withServerError;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

class PaystackClientTest {

    private final RestClient.Builder builder = RestClient.builder().baseUrl("https://paystack.test");
    private final MockRestServiceServer paystack = MockRestServiceServer.bindTo(builder).build();
    private final PaystackClient client = new PaystackClient(builder.build(), "https://mamaput.example");

    private String start() {
        return client.startCheckout("ada@example.com", 300_000, "mp-42-x");
    }

    @Test
    void sendsTheAmountAndReturnsTheLink() {
        paystack.expect(requestTo("https://paystack.test/transaction/initialize"))
                .andExpect(content().json("""
                        {"email": "ada@example.com", "amount": 300000, "reference": "mp-42-x"}"""))
                .andRespond(withSuccess("""
                        {"status": true, "data": {"authorization_url": "https://pay.test/abc"}}""",
                        MediaType.APPLICATION_JSON));
        assertEquals("https://pay.test/abc", start());
    }

    @ParameterizedTest
    @ValueSource(strings = {"{}", "{\"data\": {}}", "not JSON", ""})
    void aStrangeAnswerIsOurOwnError(String answer) {
        paystack.expect(requestTo("https://paystack.test/transaction/initialize"))
                .andRespond(withSuccess(answer, MediaType.APPLICATION_JSON));
        assertThrows(PaymentCompanyException.class, this::start);
    }

    @Test
    void saysWhatHappenedToAPayment() {
        paystack.expect(requestTo("https://paystack.test/transaction/verify/mp-42-x")).andRespond(withSuccess("""
                {"status": true, "data": {"status": "ongoing", "amount": 300000, "currency": "NGN"}}""",
                MediaType.APPLICATION_JSON));
        assertEquals(new SeenPayment("ongoing", 300_000, "NGN"), client.verify("mp-42-x"));
    }

    @Test
    void aPaymentTheyDoNotKnowIsNoError() {
        paystack.expect(requestTo("https://paystack.test/transaction/verify/mp-42-x")).andRespond(withResourceNotFound());
        assertEquals("unknown", client.verify("mp-42-x").status());
    }

    @Test
    void theirErrorIsOurOwnError() {
        paystack.expect(requestTo("https://paystack.test/transaction/initialize")).andRespond(withServerError());
        assertThrows(PaymentCompanyException.class, this::start);
    }
}
