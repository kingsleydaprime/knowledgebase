package com.mamaput.mamaput.delivery;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.events.EventData.OrderCollected;
import com.mamaput.mamaput.events.Outbox;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.jobs.JobsStore;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderAlreadyPaidException;
import com.mamaput.mamaput.orders.OrderCancelledException;
import com.mamaput.mamaput.orders.OrderChanged;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import com.mamaput.mamaput.orders.OrdersRepository;
import com.mamaput.mamaput.shared.Transactions;
import java.time.Duration;
import java.util.Optional;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;

/** Brings food to people. The only place that changes a delivery. */
@Service
public class DeliveriesService {

    private static final Logger LOG = LoggerFactory.getLogger(DeliveriesService.class);

    private final DeliveriesRepository deliveries;
    private final OrdersRepository orders;
    private final JobsStore jobs;
    private final Outbox outbox;
    private final Transactions transactions;
    private final Policy policy;
    private final ApplicationEventPublisher news;

    public DeliveriesService(DeliveriesRepository deliveries, OrdersRepository orders, JobsStore jobs, Outbox outbox,
                             Transactions transactions, Policy policy, ApplicationEventPublisher news) {
        this.deliveries = deliveries;
        this.orders = orders;
        this.jobs = jobs;
        this.outbox = outbox;
        this.transactions = transactions;
        this.policy = policy;
        this.news = news;
    }

    /** "Please bring it to me." Only before paying, because after that we're already looking for a rider. */
    public Delivery want(AuthUser actor, long orderId, String address) {
        return transactions.inTransaction(() -> {
            Order order = mine(actor, orderId, orders.findByIdForUpdate(orderId));
            if (order.status().equals("cancelled")) {
                throw new OrderCancelledException();
            }
            if (order.paidAt() != null) {
                throw new OrderAlreadyPaidException();
            }
            deliveries.want(orderId, address);
            return deliveries.find(orderId).orElseThrow();
        });
    }

    public Delivery get(AuthUser actor, long orderId) {
        mine(actor, orderId, orders.findById(orderId));
        return deliveries.find(orderId).orElseThrow(() -> new NoDeliveryException(orderId));
    }

    private Order mine(AuthUser actor, long orderId, Optional<Order> found) {
        return found.filter(order -> policy.can(actor, Action.ORDER_READ, order.customerId()))
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    /** Something happened. An order that nobody wants at home isn't our business. */
    public void hear(long orderId, News what) {
        transactions.inTransaction(() -> {
            Order order = orders.findByIdForUpdate(orderId).orElseThrow();   // one after the other, for each order
            Delivery now = deliveries.find(orderId).orElse(null);
            if (now == null) {
                return null;
            }
            Decision decision = Plan.decide(now, what);
            deliveries.writeDown(orderId, what, now.state(), decision.state());
            deliveries.save(orderId, decision);
            decision.steps().forEach(step -> take(step, order));
            LOG.info("delivery {}: {}, so {} -> {}", orderId, what, now.state(), decision.state());
            return null;
        });
    }

    /** All of this is in the same transaction. What somebody else has to do is only written down here. */
    private void take(Step step, Order order) {
        switch (step) {
            case Step.SetOrder(String status) -> {
                orders.updateStatus(order.id(), status);
                if (status.equals("collected")) {
                    outbox.say(new OrderCollected(order.id(), order.customerId()));
                }
                news.publishEvent(new OrderChanged(order.id()));
            }
            case Step.BookRider(int attempt) ->
                    jobs.add(JobKind.BOOK_RIDER, Delivery.reference(order.id(), attempt), Duration.ZERO);
        }
    }
}
