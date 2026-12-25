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

    private static void check(AuthUser actor, long orderId, Optional<Order> order) {
        order.filter(found -> isIt(actor, found.customerId()) || isIt(actor, found.riderId()))
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    private static boolean isIt(AuthUser actor, Long userId) {
        return userId != null && userId == actor.id();
    }

    public void send(AuthUser actor, long orderId, String clientId, String text) {
        transactions.inTransaction(() -> {
            check(actor, orderId, orders.findByIdForUpdate(orderId));   // locked, so one message after the other
            messages.save(orderId, actor.id(), clientId, text);
            news.publishEvent(new ChatChanged(orderId));   // it's told after the commit
            return null;
        });
    }

    public void typing(AuthUser actor, long orderId) {
        check(actor, orderId);
        news.publishEvent(new Typing(orderId, actor.id()));
    }

    /** At most 50. Whoever gets 50 asks again. */
    public List<ChatMessage> after(AuthUser actor, long orderId, int number) {
        check(actor, orderId);   // each time, because Mama may have sent another rider since
        return messages.after(orderId, number, PAGE);
    }
}
