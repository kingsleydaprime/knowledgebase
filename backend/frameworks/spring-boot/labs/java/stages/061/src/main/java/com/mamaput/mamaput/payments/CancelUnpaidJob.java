package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersRepository;
import com.mamaput.mamaput.orders.OrdersService;
import java.time.Clock;
import java.time.Duration;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/** Gives the plates back when nobody pays. */
@Component
public class CancelUnpaidJob implements JobHandler {

    static final Duration PATIENCE = Duration.ofMinutes(30);
    private static final Logger LOG = LoggerFactory.getLogger(CancelUnpaidJob.class);

    private final OrdersRepository orders;
    private final OrdersService ordersService;
    private final PaymentsRepository payments;
    private final PaymentsService service;
    private final PaymentProvider provider;
    private final Clock clock;

    public CancelUnpaidJob(OrdersRepository orders, OrdersService ordersService, PaymentsRepository payments,
                           PaymentsService service, PaymentProvider provider, Clock clock) {
        this.orders = orders;
        this.ordersService = ordersService;
        this.payments = payments;
        this.service = service;
        this.provider = provider;
        this.clock = clock;
    }

    @Override
    public JobKind kind() {
        return JobKind.CANCEL_UNPAID;
    }

    @Override
    public void run(String moment) {
        int cancelled = 0;
        int noAnswer = 0;
        for (Order order : orders.unpaidSince(clock.instant().minus(PATIENCE))) {
            try {
                for (Payment payment : payments.unfinishedFor(order.id())) {   // maybe the news about it got lost
                    service.settle(payment.reference(), provider.verify(payment.reference()));
                }
                if (ordersService.cancelUnpaid(order.id())) {
                    cancelled++;
                }
            } catch (PaymentCompanyException ex) {   // we don't know, so this order may wait a little longer
                if (++noAnswer == 5) {
                    throw ex;
                }
            }
        }
        LOG.info("cancelled {} orders that nobody paid", cancelled);
    }
}
