package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.orders.OrderChanged;
import com.mamaput.mamaput.orders.OrdersRepository;
import java.time.Duration;
import java.time.Instant;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;
import org.springframework.context.annotation.Profile;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;

/** Without PostgreSQL, the board is in memory, like the orders. */
@Component
@Profile("!postgres")
public class LocalBoard implements Board {

    private final Map<Long, Card> cards = new ConcurrentHashMap<>();
    private final AtomicLong numbers = new AtomicLong();
    private final OrdersRepository orders;
    private final MenuService menu;

    public LocalBoard(OrdersRepository orders, MenuService menu) {
        this.orders = orders;
        this.menu = menu;
    }

    @EventListener
    public void remember(OrderChanged change) {
        orders.findById(change.orderId()).filter(order -> order.paidAt() != null).ifPresent(order ->
                cards.put(order.id(), new Card(order.id(), menu.show(order.dishId()).name(), order.quantity(), order.status(),
                        order.paidAt(), Place.of(order.status(), false), false, numbers.incrementAndGet())));
    }

    @Override
    public List<Card> open() {
        return cards.values().stream().filter(card -> card.place() != Place.GONE)
                .sorted(Comparator.comparing(Card::paidAt).thenComparing(Card::id)).toList();
    }

    @Override
    public List<Card> paidSince(Instant moment) {
        return cards.values().stream().filter(card -> !card.paidAt().toInstant().isBefore(moment)).toList();
    }

    @Override
    public int forget(Duration age) {
        return 0;   // all of it is gone when the app stops
    }

    @Override
    public Card card(long orderId) {
        return cards.get(orderId);
    }
}
