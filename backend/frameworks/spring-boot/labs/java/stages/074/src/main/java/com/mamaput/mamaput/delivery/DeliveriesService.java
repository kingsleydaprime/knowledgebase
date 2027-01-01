package com.mamaput.mamaput.delivery;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.events.EventData.OrderCancelled;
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
import com.mamaput.mamaput.payments.RefundsService;
import com.mamaput.mamaput.shared.Transactions;
import java.time.Duration;
import java.util.List;
import java.util.Optional;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;

/** Brings food to people. The only place that changes a delivery. */
@Service
public class DeliveriesService {

    static final Duration PATIENCE = Duration.ofMinutes(10);   // for each attempt

    private static final Logger LOG = LoggerFactory.getLogger(DeliveriesService.class);

    private final DeliveriesRepository deliveries;
    private final OrdersRepository orders;
    private final JobsStore jobs;
    private final Outbox outbox;
    private final RefundsService refunds;
    private final Transactions transactions;
    private final Policy policy;
    private final ApplicationEventPublisher news;

    public DeliveriesService(DeliveriesRepository deliveries, OrdersRepository orders, JobsStore jobs, Outbox outbox,
                             RefundsService refunds, Transactions transactions, Policy policy, ApplicationEventPublisher news) {
        this.deliveries = deliveries;
        this.orders = orders;
        this.jobs = jobs;
        this.outbox = outbox;
        this.refunds = refunds;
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

    /** "I've changed my mind." Only as long as nobody cooks for it. */
    public Delivery cancel(AuthUser actor, long orderId) {
        mine(actor, orderId, orders.findById(orderId));
        hear(orderId, new News.NotWanted());
        return deliveries.find(orderId).filter(now -> now.state() == State.CANCELLED)
                .orElseThrow(TooLateToCancelException::new);
    }

    public List<String> diary(long orderId) {
        return deliveries.diary(orderId);
    }

    /** Does this order go to the customer, instead of the customer to the order? */
    public boolean brings(long orderId) {
        return deliveries.find(orderId).isPresent();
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
            case Step.GiveBack(String reason) -> {
                orders.updateStatus(order.id(), "cancelled");
                orders.adjustPortions(order.dishId(), -order.quantity());
                refunds.giveAllBack(order.id(), reason);   // our own note, and a job that tells Paystack
                outbox.say(new OrderCancelled(order.id(), order.customerId(), reason));
                news.publishEvent(new OrderChanged(order.id()));
            }
            case Step.BookRider(int attempt) -> {
                String reference = Delivery.reference(order.id(), attempt);
                jobs.add(JobKind.BOOK_RIDER, reference, Duration.ZERO);
                jobs.add(JobKind.STOP_WAITING, reference, PATIENCE);
            }
            case Step.CancelBooking(String bookingId) -> jobs.add(JobKind.CANCEL_BOOKING, bookingId, Duration.ZERO);
        }
    }
}
