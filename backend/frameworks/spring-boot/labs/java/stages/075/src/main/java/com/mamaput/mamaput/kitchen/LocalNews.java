package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.chat.ChatChanged;
import com.mamaput.mamaput.chat.ChatHandler;
import com.mamaput.mamaput.chat.Typing;
import com.mamaput.mamaput.orders.OrderChanged;
import org.springframework.context.annotation.Profile;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;

/** Without PostgreSQL the orders are in this one program's memory, so nobody else has to hear about them. */
@Component
@Profile("!postgres")
public class LocalNews {

    private final Screens screens;
    private final ChatHandler phones;

    public LocalNews(Screens screens, ChatHandler phones) {
        this.screens = screens;
        this.phones = phones;
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(OrderChanged change) {
        screens.orderChanged(change.orderId());
        screens.cardChanged(change.orderId());
        phones.chatChanged(change.orderId());   // when the order is collected, the chat is over
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(ChatChanged change) {
        phones.chatChanged(change.orderId());
    }

    @EventListener
    public void tell(Typing typing) {
        phones.typing(typing.orderId(), typing.userId());
    }
}
