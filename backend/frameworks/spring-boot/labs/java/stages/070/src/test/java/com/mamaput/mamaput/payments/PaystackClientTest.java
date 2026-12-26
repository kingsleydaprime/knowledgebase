package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.content;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withBadRequest;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withResourceNotFound;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withServerError;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import com.mamaput.mamaput.shared.Breaker;
import java.time.Clock;
import java.time.Duration;
import java.time.LocalDate;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;
import org.springframework.test.web.client.ExpectedCount;

class PaystackClientTest {

    private final RestClient.Builder builder = RestClient.builder().baseUrl("https://paystack.test");
    private final MockRestServiceServer paystack = MockRestServiceServer.bindTo(builder).build();
    private final PaystackClient client = new PaystackClient(builder.build(), "https://mamaput.example",
            new Breaker("Paystack", Duration.ofSeconds(15), Clock.systemUTC(), PaystackClient::isIll));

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
    void afterFiveErrorsInARowWeDoNotAskAnyMore() {
        paystack.expect(ExpectedCount.times(5), requestTo("https://paystack.test/transaction/initialize")).andRespond(withServerError());
        for (int i = 0; i < 8; i++) {   // a sixth call would be an AssertionError
            assertThrows(PaymentCompanyException.class, this::start);
        }
        paystack.verify();
    }

    /** 30 calls, and only 20 seats. So each one gave its seat back, too. */
    @Test
    void aNoDoesNotOpenTheBreaker() {
        paystack.expect(ExpectedCount.times(15), requestTo("https://paystack.test/refund")).andRespond(withBadRequest());
        paystack.expect(ExpectedCount.times(15), requestTo("https://paystack.test/transaction/initialize")).andRespond(withBadRequest());
        for (int i = 0; i < 15; i++) {
            assertThrows(RefundRefusedException.class, () -> client.refund("mp-42-x", 50_000));
        }
        for (int i = 0; i < 15; i++) {
            assertThrows(PaymentCompanyException.class, this::start);
        }
        paystack.verify();
    }

    /** Paystack is slow, and 60 customers want to pay at the same moment. */
    @Test
    void notMoreThanTwentyWaitForPaystack() throws Exception {
        CountDownLatch goOn = new CountDownLatch(1);
        AtomicInteger asked = new AtomicInteger();
        RestClient slow = RestClient.builder().baseUrl("https://paystack.test").requestInterceptor((request, body, next) -> {
            asked.incrementAndGet();
            try {
                goOn.await(20, TimeUnit.SECONDS);
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
            throw new java.io.IOException("too slow");
        }).build();
        PaystackClient busy = new PaystackClient(slow, "https://mamaput.example",
                new Breaker("Paystack", Duration.ofSeconds(15), Clock.systemUTC(), PaystackClient::isIll));
        try (ExecutorService pool = Executors.newVirtualThreadPerTaskExecutor()) {
            List<Future<?>> all = IntStream.range(0, 60).<Future<?>>mapToObj(i -> pool.submit(() -> assertThrows(
                    PaymentCompanyException.class, () -> busy.startCheckout("a@b.example", 100, "mp-" + i)))).toList();
            for (int i = 0; i < 200 && all.stream().filter(Future::isDone).count() < 40; i++) {
                Thread.sleep(20);
            }
            assertEquals(40, all.stream().filter(Future::isDone).count());   // they have their answer already
            assertEquals(20, asked.get());
            goOn.countDown();
            for (Future<?> one : all) {
                one.get(20, TimeUnit.SECONDS);
            }
        }
        for (int i = 0; i < 30; i++) {   // all seats are free again, and the breaker is open
            assertThrows(PaymentCompanyException.class, () -> busy.startCheckout("a@b.example", 100, "mp"));
        }
        assertEquals(20, asked.get());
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
