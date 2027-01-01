package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.NotAllowedException;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.Transactions;
import com.mamaput.mamaput.webhooks.PartnerWebhooks;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.annotation.Isolation;
import com.mamaput.mamaput.delivery.DeliveriesService;
import com.mamaput.mamaput.delivery.News;
import com.mamaput.mamaput.events.EventData.OrderCollected;
import com.mamaput.mamaput.events.EventData.OrderPaid;
import com.mamaput.mamaput.events.EventData.OrderReady;
import com.mamaput.mamaput.events.Outbox;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import java.util.List;
import java.util.Optional;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;

@Service
public class OrdersService {

    private static final Logger LOG = LoggerFactory.getLogger(OrdersService.class);

    private final OrdersRepository ordersRepository;
    private final MenuService menuService;
    private final Transactions transactions;
    private final Policy policy;
    private final PartnerWebhooks partnerWebhooks;
    private final ApplicationEventPublisher news;
    private final Outbox outbox;
    private final DeliveriesService deliveries;

    public OrdersService(OrdersRepository ordersRepository, MenuService menuService,
                         Transactions transactions, Policy policy,
                         PartnerWebhooks partnerWebhooks,
                         ApplicationEventPublisher news, Outbox outbox, DeliveriesService deliveries) {
        this.ordersRepository = ordersRepository;
        this.menuService = menuService;
        this.transactions = transactions;
        this.policy = policy;
        this.partnerWebhooks = partnerWebhooks;
        this.news = news;
        this.outbox = outbox;
        this.deliveries = deliveries;
    }

    /** At today's price. */
    public Order place(AuthUser actor, PlaceOrder input, String key) {
        return placeFor(actor, input, key, null);
    }

    /** Only if it still costs what we told the customer. */
    public Order placeFor(AuthUser actor, PlaceOrder input, String key, Integer agreedNaira) {
        Optional<Order> already = ordersRepository.findByKey(actor.id(), key);
        if (already.isPresent()) {
            return already.get();   // before the rules: the dish may have sold out since
        }
        if (input.quantity() < 1 || input.quantity() > 20) {
            throw new BadQuantityException();
        }
        Dish dish = menuService.getOrThrow(input.dishId());
        if (!dish.available()) {
            throw new DishUnavailableException();
        }
        return ordersRepository.placeTakingPortions(input.dishId(), input.quantity(), actor.id(), key, agreedNaira)
                .orElseThrow(() -> whyNot(input, agreedNaira));
    }

    private ApiException whyNot(PlaceOrder input, Integer agreedNaira) {
        Dish now = menuService.getOrThrow(input.dishId());
        return agreedNaira != null && now.priceNaira() * input.quantity() != agreedNaira
                ? new PriceChangedException() : new NotEnoughPortionsException(now.name(), input.quantity());
    }

    /** The order that this person placed with this key, if there is one. */
    public Optional<Order> findByKey(AuthUser actor, String key) {
        return ordersRepository.findByKey(actor.id(), key);
    }

    /** Not for a route: nobody paid, so the plates go back into the pot. False if somebody was faster. */
    public boolean cancelUnpaid(long orderId) {
        return transactions.inTransaction(() -> {
            Order order = ordersRepository.findByIdForUpdate(orderId).orElseThrow();
            if (!order.status().equals("pending") || order.paidAt() != null) {
                return false;
            }
            ordersRepository.updateStatus(orderId, "cancelled");
            ordersRepository.adjustPortions(order.dishId(), -order.quantity());
            LOG.atInfo().addKeyValue("orderId", orderId).log("order {} is cancelled, nobody paid", orderId);
            news.publishEvent(new OrderChanged(orderId));
            return true;
        });
    }

    public Order get(AuthUser actor, long orderId) {
        return ordersRepository.findById(orderId)
                .filter(order -> policy.can(actor, Action.ORDER_READ, order.customerId()))
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    public Order changeStatus(AuthUser actor, long orderId, String status) {
        if (!policy.can(actor, Action.ORDER_UPDATE_STATUS)) {
            throw new NotAllowedException();
        }
        return transactions.inTransaction(() -> {
            Order order = ordersRepository.findByIdForUpdate(orderId)
                    .orElseThrow(() -> new OrderNotFoundException(orderId));
            if (order.status().equals(status)) {
                return order;   // a second tap: nothing changes, and nobody hears it twice
            }
            if (order.status().equals("cancelled")) {
                throw new OrderCancelledException();   // its plates are back in the pot
            }
            if (order.status().equals("awaiting_rider")) {
                throw new WaitingForRiderException();   // only the delivery itself may end this
            }
            if (!"pending".equals(status) && order.paidAt() == null) {
                throw new OrderNotPaidException();   // no money, no food
            }
            if ("ready".equals(status)) {
                partnerWebhooks.orderReady(orderId, order.quantity());
                if (!deliveries.brings(orderId)) {   // "your food is ready, come!" would be wrong
                    outbox.say(new OrderReady(orderId, order.customerId(), order.dishId()));
                }
            }
            if ("collected".equals(status)) {
                outbox.say(new OrderCollected(orderId, order.customerId()));
            }
            LOG.atInfo().addKeyValue("orderId", orderId).addKeyValue("orderStatus", status).log("order {} is {}", orderId, status);
            Order changed = ordersRepository.updateStatus(orderId, status).orElseThrow();
            news.publishEvent(new OrderChanged(orderId));   // it's told after the commit
            return changed;
        });
    }

    public Order changeQuantity(AuthUser actor, long orderId, int quantity) {
        if (quantity < 1 || quantity > 20) {
            throw new BadQuantityException();
        }
        try {
            return transactions.inSerializable(() -> {
                Order order = ordersRepository.findByIdForUpdate(orderId)
                        .filter(found -> policy.can(actor, Action.ORDER_READ, found.customerId()))
                        .orElseThrow(() -> new OrderNotFoundException(orderId));
                if (!"pending".equals(order.status())) {
                    throw new OrderNotPendingException();
                }
                if (order.paidAt() != null) {
                    throw new OrderAlreadyPaidException();   // or she'd pay for one plate and get twenty
                }
                int delta = quantity - order.quantity();
                if (delta == 0) {
                    return order;
                }
                if (delta > 0 && ordersRepository.pendingPlates() + delta > OrdersRepository.KITCHEN_LIMIT) {
                    throw new KitchenFullException();
                }
                int priceNaira = ordersRepository.adjustPortions(order.dishId(), delta)
                        .orElseThrow(() -> new NotEnoughPortionsException(
                                menuService.getOrThrow(order.dishId()).name(), quantity));
                ordersRepository.setQuantity(orderId, quantity, priceNaira * quantity);
                return new Order(orderId, order.dishId(), quantity, priceNaira * quantity,
                        order.status(), order.createdAt(), order.customerId(), order.paidAt(), order.riderId());
            });
        } catch (RuntimeException ex) {
            if ("40001".equals(Transactions.sqlStateOf(ex))) {
                throw new BusyTryAgainException();
            }
            throw ex;
        }
    }

    /** Not for a route: only a payment that we checked may call this. */
    public boolean markPaid(long orderId, int paidNaira) {
        return transactions.inTransaction(() -> {
            if (!ordersRepository.markPaid(orderId, paidNaira)) {
                return false;
            }
            Order order = ordersRepository.findById(orderId).orElseThrow();
            outbox.say(new OrderPaid(orderId, order.customerId(), order.dishId(), order.quantity(), paidNaira));
            deliveries.hear(orderId, new News.Paid());   // in this same transaction: paid, and we're looking for a rider
            LOG.atInfo().addKeyValue("orderId", orderId).addKeyValue("naira", paidNaira).log("order {} is paid", orderId);
            news.publishEvent(new OrderChanged(orderId));
            return true;
        });
    }

    @Transactional(isolation = Isolation.REPEATABLE_READ, readOnly = true)
    public KitchenSummary summary(AuthUser actor) {
        if (!policy.can(actor, Action.ORDER_LIST_ALL)) {
            throw new NotAllowedException();
        }
        return ordersRepository.summary();
    }

    public CursorPage listOldestFirst(AuthUser actor, ListOrdersQuery query) {
        Long customerId = policy.can(actor, Action.ORDER_LIST_ALL) ? null : actor.id();
        return ordersRepository.listOldestFirst(query, customerId);
    }

    /** Always the actor's own orders, whatever their role is. */
    public List<Order> newestOf(AuthUser actor, int most) {
        return ordersRepository.newestOf(actor.id(), most);
    }
}
