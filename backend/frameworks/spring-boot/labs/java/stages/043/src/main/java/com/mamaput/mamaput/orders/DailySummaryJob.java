package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.shared.Mailer;
import java.time.LocalDate;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class DailySummaryJob implements JobHandler {

    private final OrdersRepository orders;
    private final DailySummaries summaries;
    private final Mailer mailer;
    private final String mamasEmail;

    public DailySummaryJob(OrdersRepository orders, DailySummaries summaries, Mailer mailer,
                           @Value("${mama.put.summary-email}") String mamasEmail) {
        this.orders = orders;
        this.summaries = summaries;
        this.mailer = mailer;
        this.mamasEmail = mamasEmail;
    }

    @Override
    public JobKind kind() {
        return JobKind.DAILY_SUMMARY;
    }

    /** The day comes from the job, and never from the clock. */
    @Override
    public void run(String about) {
        LocalDate day = LocalDate.parse(about);
        DailySummary summary = summaries.keep(day, orders.totalOn(day));
        if (summary.sent()) {
            return;
        }
        mailer.send(mamasEmail, "Mama Put on " + day,
                "Paid orders: %d. Money: ₦%,d".formatted(summary.paidOrders(), summary.totalNaira()));
        summaries.markSent(day);
    }
}
