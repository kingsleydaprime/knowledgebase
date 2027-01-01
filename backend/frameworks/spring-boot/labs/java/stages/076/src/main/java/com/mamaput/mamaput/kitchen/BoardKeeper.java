package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.shared.Transactions;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.context.annotation.Profile;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** Is the board still right? And if it isn't, or if it gets new columns: make it new. */
@Component
@Profile("postgres")
public class BoardKeeper {

    private static final Logger LOG = LoggerFactory.getLogger(BoardKeeper.class);

    private final PgBoard board;
    private final Transactions transactions;
    private final ApplicationEventPublisher news;

    public BoardKeeper(PgBoard board, Transactions transactions, ApplicationEventPublisher news) {
        this.board = board;
        this.transactions = transactions;
        this.news = news;
    }

    /** All in one transaction. Until the end of it, everybody still sees the old board. */
    public int rebuild() {
        long began = System.nanoTime();
        int cards = transactions.inTransaction(() -> {
            int count = board.buildAgain();
            news.publishEvent(new BoardRebuilt());
            return count;
        });
        LOG.info("a new board with {} cards in {} ms", cards, (System.nanoTime() - began) / 1_000_000);
        return cards;
    }

    /** It only looks. A person decides, because there's a bug somewhere, and a new board alone doesn't fix that. */
    public List<String> mistakes() {
        return board.compareWithOrders().stream().filter(PgBoard.Compared::isWrong).map(PgBoard.Compared::toString).toList();
    }

    @Component
    @Profile("worker")
    static class Clock {

        private final BoardKeeper keeper;

        Clock(BoardKeeper keeper) {
            this.keeper = keeper;
        }

        @Scheduled(initialDelayString = "${mama.put.board-check}", fixedDelayString = "${mama.put.board-check}")
        void look() {
            List<String> mistakes = keeper.mistakes();
            if (!mistakes.isEmpty()) {
                LOG.error("THE BOARD IS WRONG about {} orders: {}", mistakes.size(), mistakes.stream().limit(10).toList());
            }
        }
    }
}
