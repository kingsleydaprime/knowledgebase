package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.shared.Mailer;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** Puts our books for one day next to Paystack's. */
@Component
public class ReconcileJob implements JobHandler {

    private static final Logger LOG = LoggerFactory.getLogger(ReconcileJob.class);

    private final PaymentProvider provider;
    private final PaymentsRepository payments;
    private final PaymentsService service;
    private final Ledger ledger;
    private final RefundsRepository refunds;
    private final ReconciliationReports reports;
    private final Mailer mailer;
    private final String mamasEmail;

    public ReconcileJob(PaymentProvider provider, PaymentsRepository payments, PaymentsService service, Ledger ledger,
                        RefundsRepository refunds, ReconciliationReports reports, Mailer mailer,
                        @Value("${mama.put.summary-email}") String mamasEmail) {
        this.provider = provider;
        this.payments = payments;
        this.service = service;
        this.ledger = ledger;
        this.refunds = refunds;
        this.reports = reports;
        this.mailer = mailer;
        this.mamasEmail = mamasEmail;
    }

    @Override
    public JobKind kind() {
        return JobKind.RECONCILE;
    }

    @Override
    public void run(String about) {
        LocalDate day = LocalDate.parse(about);
        Map<String, SeenTransaction> theirs = new LinkedHashMap<>();   // by reference, so nothing counts twice
        provider.paidBetween(day.minusDays(1), day.plusDays(1)).forEach(seen -> theirs.put(seen.reference(), seen));
        Map<String, Payment> ours = payments.toCompare(day, theirs.keySet()).stream()
                .collect(Collectors.toMap(Payment::reference, payment -> payment));
        Comparison comparison = Comparison.of(day, theirs, ours, ledger.fees(ours.keySet()));

        int settled = 0;
        List<Problem> problems = new ArrayList<>(comparison.problems());
        for (SeenTransaction seen : comparison.toSettle()) {
            Outcome outcome = service.settle(seen.reference(),
                    new SeenPayment(seen.status(), seen.amountKobo(), seen.currency(), seen.feesKobo()));
            LOG.info("we hadn't heard of {}: {}", seen.reference(), outcome);
            if (outcome == Outcome.PAID || outcome == Outcome.SENT_BACK) {
                settled++;
            } else if (outcome != Outcome.ALREADY_COUNTED) {
                problems.add(new Problem("not-settled", seen.reference(), "Paystack says " + seen.status()
                        + ", and we could only say " + outcome));
            }
        }
        for (Payment our : comparison.onlyHere()) {   // maybe their list is late, so we ask about this one
            SeenPayment seen = provider.verify(our.reference());
            if (!seen.moneyCame() || seen.amountKobo() != our.amountKobo()) {
                problems.add(new Problem("only-here", our.reference(), "we counted " + our.amountKobo()
                        + " kobo, and Paystack says " + seen.status()));
            }
        }
        ledger.unbalanced().forEach(reference -> problems.add(
                new Problem("unbalanced", reference, "the entries don't add up to zero")));
        refunds.stuck().forEach(refund -> problems.add(new Problem("refund-stuck", "refund:" + refund.id(),
                "sent more than an hour ago, and Paystack doesn't know it")));

        reports.save(new ReconciliationReport(day, comparison.matched(), settled, problems));
        if (!problems.isEmpty()) {
            mailer.send(mamasEmail, problems.size() + " payment problems on " + day, problems.stream()
                    .map(problem -> problem.kind() + " " + problem.reference() + ": " + problem.detail())
                    .collect(Collectors.joining("; ")));
        }
    }
}
