package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.orders.OrderChanged;
import com.mamaput.mamaput.shared.Transactions;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.context.annotation.Profile;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;

/** Writes what happened into the history, and later from the history onto the kitchen's board. */
@Component
@Profile("postgres")
public class Projector {

    private static final Logger LOG = LoggerFactory.getLogger(Projector.class);
    private static final int AT_ONCE = 100;

    private final PgBoard board;
    private final Transactions transactions;
    private final ApplicationEventPublisher news;
    private final AtomicInteger knocks = new AtomicInteger();

    public Projector(PgBoard board, Transactions transactions, ApplicationEventPublisher news) {
        this.board = board;
        this.transactions = transactions;
        this.news = news;
    }

    /** At once, inside of the transaction that changes the order. So there's never a change without its line. */
    @EventListener
    public void remember(OrderChanged change) {
        board.remember(change.orderId());
    }

    /** After the commit. Nobody waits for the board: neither the customer, nor Paystack. */
    @TransactionalEventListener(fallbackExecution = true)
    public void knock(OrderChanged change) {
        if (knocks.getAndIncrement() == 0) {   // otherwise somebody is at it, and will look once more
            Thread.startVirtualThread(this::workUntilQuiet);
        }
    }

    private void workUntilQuiet() {
        int heard;
        do {
            heard = knocks.get();
            catchUp();
        } while (!knocks.compareAndSet(heard, 0));
    }

    /** Also runs every second in the worker, for whatever was left lying. */
    public void catchUp() {
        try {
            while (projectSome() == AT_ONCE) { }
        } catch (RuntimeException ex) {
            LOG.warn("the kitchen's board is behind: {}. We try again soon.", ex.toString());
        }
    }

    int projectSome() {
        return transactions.inTransaction(() -> {
            List<Card> cards = board.news(AT_ONCE);
            if (!cards.isEmpty()) {
                board.put(cards);
                board.done(cards);
                cards.stream().map(Card::id).distinct().forEach(id -> news.publishEvent(new CardChanged(id)));
            }
            return cards.size();
        });
    }
}
