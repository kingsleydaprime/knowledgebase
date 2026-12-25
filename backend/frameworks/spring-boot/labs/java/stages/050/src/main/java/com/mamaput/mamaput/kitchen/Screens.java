package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderChanged;
import com.mamaput.mamaput.orders.OrdersService;
import java.time.Duration;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.event.ContextClosedEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/** All screens that are connected to this copy of the app. */
@Component
public class Screens {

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

    public SseEmitter open(AuthUser actor) {
        if (screens.size() >= most) {
            throw new TooManyScreensException();   // each one costs memory, and that's not endless
        }
        SseEmitter emitter = new SseEmitter(life.toMillis());
        Screen screen = new Screen(emitter, ping,
                () -> orders.toCook(actor).stream().map(this::view).toList(),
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

    /** Runs after the commit. If the transaction is rolled back, it doesn't run at all. */
    @TransactionalEventListener(fallbackExecution = true)
    public void orderChanged(OrderChanged change) {
        screens.forEach(screen -> screen.tell(change.orderId()));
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
