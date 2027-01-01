package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import java.time.Duration;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.LongFunction;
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
    private final Board board;
    private final Duration ping;
    private final Duration life;
    private final int most;

    public Screens(OrdersService orders, MenuService menu, Board board,
                          @Value("${mama.put.screen-ping}") Duration ping,
                          @Value("${mama.put.screen-life}") Duration life,
                          @Value("${mama.put.most-screens}") int most) {
        this.orders = orders;
        this.menu = menu;
        this.board = board;
        this.ping = ping;
        this.life = life;
        this.most = most;
    }

    /** For the wall in the kitchen: the whole board. */
    public SseEmitter openKitchen(AuthUser actor) {
        return open(actor, most, 0, board::open, board::card);
    }

    /** For the phone of the customer: this one order. A tenth of the places always stays free for the kitchen. */
    public SseEmitter openOrder(AuthUser actor, long orderId) {
        orders.get(actor, orderId);   // 404 if it's somebody else's
        return open(actor, most * 9 / 10, orderId,
                () -> List.of(view(orders.get(actor, orderId))), changed -> view(orders.get(actor, changed)));
    }

    private SseEmitter open(AuthUser actor, int places, long onlyOrder, Supplier<Object> all, LongFunction<Object> one) {
        long theirs = screens.stream().filter(screen -> screen.ownerId() == actor.id()).count();
        if (screens.size() >= places || theirs >= MOST_PER_PERSON) {
            throw new TooManyScreensException();   // each one costs memory, and that's not endless
        }
        SseEmitter emitter = new SseEmitter(life.toMillis());
        Screen screen = new Screen(actor.id(), onlyOrder, emitter, ping, all, one);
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
        screens.stream().filter(screen -> screen.onlyOrder() == orderId).forEach(screen -> screen.tell(orderId));
    }

    /** The board changes a moment after the order. If we told the kitchen earlier, it would see the old card. */
    public void cardChanged(long orderId) {
        screens.stream().filter(Screen::isKitchen).forEach(screen -> screen.tell(orderId));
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
