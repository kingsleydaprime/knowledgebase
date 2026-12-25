package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import java.time.Duration;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.LongPredicate;
import java.util.function.Supplier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.event.ContextClosedEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/** All screens that are connected to this copy of the app. */
@Component
public class Screens {

    private static final int MOST_PER_PERSON = 10;

    private final Set<Screen> screens = ConcurrentHashMap.newKeySet();
    private final OrdersService orders;
    private final MenuService menu;
    private final Duration ping;
    private final Duration life;
    private final int most;

    public Screens(OrdersService orders, MenuService menu,
                          @Value("${mama.put.screen-ping}") Duration ping,
                          @Value("${mama.put.screen-life}") Duration life,
                          @Value("${mama.put.most-screens}") int most) {
        this.orders = orders;
        this.menu = menu;
        this.ping = ping;
        this.life = life;
        this.most = most;
    }

    /** For the wall in the kitchen: all orders to cook. */
    public SseEmitter openKitchen(AuthUser actor) {
        return open(actor, most, orderId -> true, () -> orders.toCook(actor));
    }

    /** For the phone of the customer: this one order. A tenth of the places always stays free for the kitchen. */
    public SseEmitter openOrder(AuthUser actor, long orderId) {
        orders.get(actor, orderId);   // 404 if it's somebody else's
        return open(actor, most * 9 / 10, changed -> changed == orderId, () -> List.of(orders.get(actor, orderId)));
    }

    private SseEmitter open(AuthUser actor, int places, LongPredicate wanted, Supplier<List<Order>> allOrders) {
        long theirs = screens.stream().filter(screen -> screen.ownerId() == actor.id()).count();
        if (screens.size() >= places || theirs >= MOST_PER_PERSON) {
            throw new TooManyScreensException();   // each one costs memory, and that's not endless
        }
        SseEmitter emitter = new SseEmitter(life.toMillis());
        Screen screen = new Screen(actor.id(), wanted, emitter, ping,
                () -> allOrders.get().stream().map(this::view).toList(),
                orderId -> view(orders.get(actor, orderId)));
        emitter.onTimeout(emitter::complete);
        emitter.onCompletion(screen::close);
        screens.add(screen);   // first we listen, and only then the thread looks into the database
        Thread.startVirtualThread(() -> {
            try {
                screen.run();
            } finally {
                screens.remove(screen);
            }
        });
        return emitter;
    }

    public void orderChanged(long orderId) {
        screens.forEach(screen -> screen.tell(orderId));
    }

    /** We may have missed something, so every screen gets its whole list again. */
    public void startOver() {
        screens.forEach(Screen::startOver);
    }

    /** The app wants to stop, and Tomcat waits for open requests. These would never end. */
    @EventListener(ContextClosedEvent.class)
    public void closeAll() {
        screens.forEach(Screen::close);
    }

    public int count() {
        return screens.size();
    }

    private KitchenOrder view(Order order) {
        return new KitchenOrder(order.id(), menu.show(order.dishId()).name(), order.quantity(),
                order.status(), order.paidAt());
    }
}
