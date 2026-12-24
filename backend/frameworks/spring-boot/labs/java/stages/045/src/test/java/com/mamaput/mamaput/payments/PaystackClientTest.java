package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.content;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withBadRequest;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withResourceNotFound;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withServerError;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import java.time.LocalDate;
import java.util.List;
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
                {"status": true, "data": {"status": "ongoing", "amount": 300000, "currency": "NGN", "fees": null}}""",
                MediaType.APPLICATION_JSON));
        assertEquals(new SeenPayment("ongoing", 300_000, "NGN", null), client.verify("mp-42-x"));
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

    @Test
    void asksForARefundAndReadsTheirNumber() {
        paystack.expect(requestTo("https://paystack.test/refund"))
                .andExpect(content().json("""
                        {"transaction": "mp-42-x", "amount": 50000}"""))
                .andRespond(withSuccess("""
                        {"status": true, "data": {"id": 3018284, "amount": 50000, "status": "pending"}}""",
                        MediaType.APPLICATION_JSON));
        assertEquals("3018284", client.refund("mp-42-x", 50_000));
    }

    @Test
    void aNoIsNotTheSameAsNoAnswer() {
        paystack.expect(requestTo("https://paystack.test/refund")).andRespond(withBadRequest());
        assertThrows(RefundRefusedException.class, () -> client.refund("mp-42-x", 50_000));
        paystack.reset();
        paystack.expect(requestTo("https://paystack.test/refund")).andRespond(withServerError());
        assertThrows(PaymentCompanyException.class, () -> client.refund("mp-42-x", 50_000));
    }

    @Test
    void readsAllRefundsOfAPayment() {
        paystack.expect(requestTo("https://paystack.test/refund?reference=mp-42-x")).andRespond(withSuccess("""
                {"status": true, "data": [{"id": 7, "amount": 50000, "status": "processed"}]}""",
                MediaType.APPLICATION_JSON));
        assertEquals(List.of(new SeenRefund("7", 50_000, "processed")), client.refundsOf("mp-42-x"));
    }

    @Test
    void readsEveryPageOfTheList() {
        String page = """
                {"status": true, "meta": {"page": %d, "pageCount": 2}, "data": [
                 {"reference": "mp-%d", "status": "%s", "amount": 100, "currency": "NGN", "fees": 2,
                  "paid_at": "2026-12-09T11:00:00.000Z"},
                 {"reference": "mp-9", "status": "abandoned", "amount": 100, "currency": "NGN", "fees": null, "paid_at": null}]}""";
        String url = "https://paystack.test/transaction?from=2026-12-08&to=2026-12-10&perPage=100&page=";
        paystack.expect(requestTo(url + 1)).andRespond(withSuccess(page.formatted(1, 1, "success"), MediaType.APPLICATION_JSON));
        paystack.expect(requestTo(url + 2)).andRespond(withSuccess(page.formatted(2, 2, "reversed"), MediaType.APPLICATION_JSON));
        assertEquals(List.of("mp-1", "mp-2"), client.paidBetween(LocalDate.of(2026, 12, 8), LocalDate.of(2026, 12, 10))
                .stream().map(SeenTransaction::reference).toList());
        paystack.verify();
    }

    @Test
    void halfAListIsNoList() {
        paystack.expect(requestTo("https://paystack.test/transaction?from=2026-12-08&to=2026-12-10&perPage=100&page=1"))
                .andRespond(withSuccess("""
                        {"status": true, "data": []}""", MediaType.APPLICATION_JSON));
        assertThrows(PaymentCompanyException.class,
                () -> client.paidBetween(LocalDate.of(2026, 12, 8), LocalDate.of(2026, 12, 10)));
    }
}
