package com.mamaput.mamaput.payments;

import com.fasterxml.jackson.annotation.JsonProperty;
import com.mamaput.mamaput.shared.Breaker;
import java.time.Instant;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.Semaphore;
import java.util.function.Supplier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.HttpClientErrorException;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

@Component
public class PaystackClient implements PaymentProvider {

    static final int MOST_AT_ONCE = 20;

    private static final Logger LOG = LoggerFactory.getLogger(PaystackClient.class);

    private final RestClient paystack;
    private final String website;
    private final Breaker breaker;
    private final Semaphore seats = new Semaphore(MOST_AT_ONCE);

    public PaystackClient(RestClient paystackRestClient, @Value("${mama.put.website}") String website, Breaker paystackBreaker) {
        this.breaker = paystackBreaker;
        this.paystack = paystackRestClient;
        this.website = website;
    }

    // Paystack puts every answer into the same envelope: {"status": true, "message": "…", "data": {…}}
    record StartAnswer(StartData data) {
    }

    record StartData(@JsonProperty("authorization_url") String authorizationUrl) {
    }

    record VerifyAnswer(VerifyData data) {
    }

    record VerifyData(String status, int amount, String currency, Integer fees) {
    }

    record ListAnswer(List<ListData> data, ListMeta meta) {
    }

    record ListData(String reference, String status, int amount, String currency, Integer fees,
                    @JsonProperty("paid_at") Instant paidAt) {
    }

    record ListMeta(int pageCount) {
    }

    record RefundAnswer(RefundData data) {
    }

    record RefundsAnswer(List<RefundData> data) {
    }

    record RefundData(long id, int amount, String status) {
    }

    @Override
    public String startCheckout(String email, int amountKobo, String reference) {
        StartAnswer answer = ask(() -> paystack.post()
                .uri("/transaction/initialize")
                .contentType(MediaType.APPLICATION_JSON)
                .body(Map.of("email", email, "amount", amountKobo, "currency", "NGN",
                        "reference", reference, "callback_url", website + "/payment-done"))
                .retrieve()
                .body(StartAnswer.class));
        if (answer == null || answer.data() == null || answer.data().authorizationUrl() == null) {
            LOG.warn("Paystack started {} without a link", reference);
            throw new PaymentCompanyException();
        }
        return answer.data().authorizationUrl();
    }

    @Override
    public SeenPayment verify(String reference) {
        VerifyAnswer answer = ask(() -> {
            try {
                return paystack.get()
                        .uri("/transaction/verify/{reference}", reference)
                        .retrieve()
                        .body(VerifyAnswer.class);
            } catch (HttpClientErrorException.NotFound | HttpClientErrorException.BadRequest ex) {
                return new VerifyAnswer(new VerifyData("unknown", 0, "NGN", null));   // our call never reached them
            }
        });
        if (answer == null || answer.data() == null) {
            LOG.warn("Paystack said nothing about {}", reference);
            throw new PaymentCompanyException();
        }
        return new SeenPayment(answer.data().status(), answer.data().amount(), answer.data().currency(),
                answer.data().fees());
    }

    @Override
    public String refund(String reference, int amountKobo) {
        RefundAnswer answer = ask(() -> {
            try {
                return paystack.post()
                        .uri("/refund")
                        .contentType(MediaType.APPLICATION_JSON)
                        .body(Map.of("transaction", reference, "amount", amountKobo))
                        .retrieve()
                        .body(RefundAnswer.class);
            } catch (HttpClientErrorException ex) {   // any 4xx: they understood us, and said no
                throw new RefundRefusedException("status " + ex.getStatusCode().value());
            }
        });
        if (answer == null || answer.data() == null) {
            LOG.warn("Paystack gave no number for a refund of {}", reference);
            throw new PaymentCompanyException();
        }
        return String.valueOf(answer.data().id());
    }

    @Override
    public List<SeenRefund> refundsOf(String reference) {
        RefundsAnswer answer = ask(() -> paystack.get()
                .uri("/refund?reference={reference}", reference)
                .retrieve()
                .body(RefundsAnswer.class));
        if (answer == null || answer.data() == null) {
            LOG.warn("Paystack said nothing about the refunds of {}", reference);
            throw new PaymentCompanyException();
        }
        return answer.data().stream()
                .map(refund -> new SeenRefund(String.valueOf(refund.id()), refund.amount(), refund.status())).toList();
    }

    @Override
    public List<SeenTransaction> paidBetween(LocalDate from, LocalDate to) {
        List<SeenTransaction> all = new ArrayList<>();
        int pages = 1;
        for (int page = 1; page <= pages; page++) {
            int wanted = page;
            ListAnswer answer = ask(() -> paystack.get()
                    .uri("/transaction?from={from}&to={to}&perPage=100&page={page}", from, to, wanted)
                    .retrieve()
                    .body(ListAnswer.class));
            if (answer == null || answer.data() == null || answer.meta() == null) {
                LOG.warn("Paystack's list has no page {}", page);
                throw new PaymentCompanyException();   // half a list would look like missing money
            }
            for (ListData one : answer.data()) {
                if (one.paidAt() != null && !"failed".equals(one.status())) {
                    all.add(new SeenTransaction(one.reference(), one.status(), one.amount(), one.currency(),
                            one.fees(), one.paidAt()));
                }
            }
            pages = answer.meta().pageCount();
        }
        return all;
    }

    /** Too slow, not there, an error, or not JSON: for our customer it's all the same problem. */
    private <T> T ask(Supplier<T> question) {
        if (!seats.tryAcquire()) {   // 20 are waiting already. One more would only wait, too
            LOG.warn("too many calls to Paystack at once");
            throw new PaymentCompanyException();
        }
        try {
            return breaker.ask(question);
        } catch (RestClientException | Breaker.OpenException ex) {
            LOG.warn("Paystack call failed: {}", ex.getClass().getSimpleName());   // not their text, and never the key
            throw new PaymentCompanyException();
        } finally {
            seats.release();
        }
    }

    /** For the breaker. A 4xx is our mistake, or simply a no: they're there, and they understood us. */
    static boolean isIll(RuntimeException ex) {
        return ex instanceof RestClientException && !(ex instanceof HttpClientErrorException);
    }
}
