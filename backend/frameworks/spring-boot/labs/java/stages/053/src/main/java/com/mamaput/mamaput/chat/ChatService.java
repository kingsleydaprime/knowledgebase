package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import com.mamaput.mamaput.orders.OrdersRepository;
import com.mamaput.mamaput.shared.Transactions;
import java.util.List;
import java.util.Optional;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;

@Service
public class ChatService {

    static final int PAGE = 50;

    private final ChatRepository messages;
    private final OrdersRepository orders;
    private final Transactions transactions;
    private final ApplicationEventPublisher news;

    public ChatService(ChatRepository messages, OrdersRepository orders, Transactions transactions,
                       ApplicationEventPublisher news) {
        this.messages = messages;
        this.orders = orders;
        this.transactions = transactions;
        this.news = news;
    }

    /** Only the customer and the rider of this order. Not even Mama: what they write is between those two. */
    public void check(AuthUser actor, long orderId) {
        check(actor, orderId, orders.findById(orderId));
    }

    private static Order check(AuthUser actor, long orderId, Optional<Order> order) {
        return order.filter(found -> isIt(actor, found.customerId()) || isIt(actor, found.riderId()))
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    /** One of those two, and the order isn't collected yet. */
    private static Order checkOpen(AuthUser actor, long orderId, Optional<Order> order) {
        Order found = check(actor, orderId, order);
        if (found.status().equals("collected")) {
            throw new ChatOverException(orderId);
        }
        return found;
    }

    private static boolean isIt(AuthUser actor, Long userId) {
        return userId != null && userId == actor.id();
    }

    public void send(AuthUser actor, long orderId, String clientId, String text) {
        transactions.inTransaction(() -> {
            Order order = checkOpen(actor, orderId, orders.findByIdForUpdate(orderId));   // locked: one after the other
            messages.save(orderId, actor.id(), order.riderId(), clientId, text);
            news.publishEvent(new ChatChanged(orderId));   // it's told after the commit
            return null;
        });
    }

    public void typing(AuthUser actor, long orderId) {
        checkOpen(actor, orderId, orders.findById(orderId));
        news.publishEvent(new Typing(orderId, actor.id()));
    }

    /** At most 50. Whoever gets 50 asks again. */
    public List<ChatMessage> after(AuthUser actor, long orderId, int number) {
        Order order = checkOpen(actor, orderId, orders.findById(orderId));   // each time, because things change
        boolean customer = isIt(actor, order.customerId());
        return messages.after(orderId, number, PAGE, customer ? null : actor.id());
    }
}
