package com.mamaput.mamaput.delivery;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import org.springframework.stereotype.Component;

/** "42:1" means: order 42, first attempt. */
@Component
public class BookRiderJob implements JobHandler {

    private final DeliveriesRepository deliveries;
    private final DeliveriesService service;
    private final OkadaClient okada;

    public BookRiderJob(DeliveriesRepository deliveries, DeliveriesService service, OkadaClient okada) {
        this.deliveries = deliveries;
        this.service = service;
        this.okada = okada;
    }

    @Override
    public JobKind kind() {
        return JobKind.BOOK_RIDER;
    }

    @Override
    public void run(String reference) {
        long orderId = Long.parseLong(reference.split(":")[0]);
        int attempt = Integer.parseInt(reference.split(":")[1]);
        Delivery now = deliveries.find(orderId).orElseThrow();
        if (now.state() != State.LOOKING || now.attempt() != attempt) {
            return;   // this was so slow that nobody needs it any more
        }
        String bookingId = okada.book(reference, now.address());
        service.hear(orderId, new News.Accepted(attempt, bookingId));
    }
}
