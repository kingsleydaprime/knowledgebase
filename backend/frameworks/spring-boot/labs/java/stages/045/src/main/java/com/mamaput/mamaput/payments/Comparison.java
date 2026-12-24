package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * Our books next to Paystack's list, for one day in Lagos.
 * toSettle: they have the money and we didn't know. onlyHere: we counted money that isn't on their list.
 */
public record Comparison(int matched, List<SeenTransaction> toSettle, List<Payment> onlyHere, List<Problem> problems) {

    private static final ZoneId LAGOS = ZoneId.of("Africa/Lagos");

    /** theirs, ours and fees all by reference. theirs is a day longer on both sides. fees is what our ledger says. */
    static Comparison of(LocalDate day, Map<String, SeenTransaction> theirs, Map<String, Payment> ours,
                         Map<String, Long> fees) {
        int matched = 0;
        List<SeenTransaction> toSettle = new ArrayList<>();
        List<Problem> problems = new ArrayList<>();
        for (SeenTransaction seen : theirs.values()) {
            if (!seen.reference().startsWith("mp-") || !seen.paidAt().atZone(LAGOS).toLocalDate().equals(day)) {
                continue;   // not from this app, or from another day
            }
            Payment our = ours.get(seen.reference());
            Long fee = fees.get(seen.reference());
            if (our == null) {
                problems.add(new Problem("unknown-here", seen.reference(), "Paystack has " + seen.amountKobo()
                        + " kobo, and we never started this payment"));
            } else if (seen.amountKobo() != our.amountKobo() || !"NGN".equals(seen.currency())) {
                problems.add(new Problem("wrong-amount", seen.reference(), "we asked for " + our.amountKobo()
                        + " kobo, and they took " + seen.amountKobo() + " " + seen.currency()));
            } else if (!our.status().equals("succeeded")) {
                toSettle.add(seen);
            } else if (fee == null) {
                problems.add(new Problem("not-in-the-books", seen.reference(), "it counts as paid, but the ledger has no line"));
            } else if (seen.feesKobo() == null || seen.feesKobo().longValue() != fee) {
                problems.add(new Problem("wrong-fee", seen.reference(), "our books say " + fee
                        + " kobo, and they kept " + seen.feesKobo()));
            } else {
                matched++;
            }
        }
        List<Payment> onlyHere = ours.values().stream()
                .filter(our -> our.status().equals("succeeded") && !theirs.containsKey(our.reference())).toList();
        return new Comparison(matched, toSettle, onlyHere, problems);
    }
}
