package com.mamaput.mamaput.kitchen;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doCallRealMethod;
import static org.mockito.Mockito.doThrow;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.shared.Transactions;
import java.time.Duration;
import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Random;
import java.util.UUID;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

@SpringBootTest
@ActiveProfiles("postgres")
class BoardTest {

    private static final OffsetDateTime NOON = OffsetDateTime.parse("2026-12-31T12:00:00Z");

    @MockitoSpyBean
    PgBoard board;

    @Autowired
    Projector projector;

    @Autowired
    BoardKeeper keeper;

    @Autowired
    OrdersService orders;

    @Autowired
    Transactions transactions;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    AuthUser ada;
    AuthUser cook;
    long dishId;
    long order;

    @BeforeEach
    void adaOrders() {
        jdbc.update("DELETE FROM order_history");
        jdbc.update("DELETE FROM kitchen_board");
        ada = testUsers.add(Role.CUSTOMER);
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Board test rice', 1000, 10) RETURNING id", Long.class);
        Order placed = orders.place(ada, new PlaceOrder(dishId, 2), UUID.randomUUID().toString());
        order = placed.id();
    }

    @AfterEach
    void cleanUp() {
        settle();
        jdbc.update("DELETE FROM order_history");
        jdbc.update("DELETE FROM kitchen_board");
        jdbc.update("DELETE FROM jobs WHERE about = ?", "" + order);
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private int waiting() {
        return jdbc.queryForObject("SELECT count(*) FROM order_history WHERE on_board_at IS NULL", Integer.class);
    }

    /** Until nothing is waiting any more. */
    private void settle() {
        long end = System.nanoTime() + Duration.ofSeconds(10).toNanos();
        while (waiting() > 0 && System.nanoTime() < end) {
            projector.catchUp();
        }
        assertEquals(0, waiting());
    }

    private List<String> cards() {
        settle();
        return board.open().stream().map(card -> card.place() + " " + card.quantity() + " " + card.dish()).toList();
    }

    @Test
    void aCardMovesAcrossTheBoard() {
        assertEquals(List.of(), cards());   // she hasn't paid
        orders.markPaid(order, 2_000);
        assertEquals(List.of("TO_COOK 2 Board test rice"), cards());
        orders.changeStatus(cook, order, "ready");
        assertEquals(List.of("READY 2 Board test rice"), cards());
        orders.changeStatus(cook, order, "collected");
        assertEquals(List.of(), cards());
        assertEquals(3, jdbc.queryForObject("SELECT count(*) FROM order_history WHERE order_id = ?", Integer.class, order));
    }

    @Test
    void whatIsRolledBackNeverHappened() {
        assertThrows(IllegalStateException.class, () -> transactions.inTransaction(() -> {
            orders.markPaid(order, 2_000);
            throw new IllegalStateException("the rest went wrong");
        }));
        assertEquals(0, jdbc.queryForObject("SELECT count(*) FROM order_history", Integer.class));
    }

    /** The board is broken, but Mama still gets her money. That's why it isn't in the same transaction. */
    @Test
    void aBrokenBoardStopsNoPayment() {
        doThrow(new IllegalStateException("a bug")).when(board).put(any());
        assertTrue(orders.markPaid(order, 2_000));
        projector.catchUp();
        assertEquals(1, waiting());
        doCallRealMethod().when(board).put(any());
        assertEquals(List.of("TO_COOK 2 Board test rice"), cards());
    }

    /** The same five lines, in any order, and some of them twice. The card is always the same in the end. */
    @Test
    void theOrderOfTheNewsDoesNotMatter() {
        List<Card> story = new ArrayList<>();
        for (String status : List.of("awaiting_rider", "pending", "ready", "collected")) {
            story.add(new Card(42, "Jollof", 2, status, NOON, Place.of(status, true), true, story.size() + 1));
        }
        for (int seed = 0; seed < 200; seed++) {
            Random dice = new Random(seed);
            List<Card> mixed = new ArrayList<>(story);
            mixed.add(story.get(dice.nextInt(4)));
            Collections.shuffle(mixed, dice);
            jdbc.update("DELETE FROM kitchen_board");
            mixed.forEach(card -> board.put(List.of(card)));
            assertEquals(Place.GONE, board.card(42).place(), "seed " + seed + ": " + mixed);
            assertEquals(4, board.card(42).number());
        }
    }

    /** After we've repaired a bug, we can read an old line once more, and it puts its card right. */
    @Test
    void theSameLineMayWriteItsCardAgain() {
        board.put(List.of(new Card(42, "Jollof", 2, "collected", NOON, Place.TO_COOK, false, 4)));
        board.put(List.of(new Card(42, "Jollof", 2, "collected", NOON, Place.GONE, false, 4)));
        assertEquals(Place.GONE, board.card(42).place());
    }

    /** There's never a change without its line. If the line can't be written, the change doesn't happen either. */
    @Test
    void theLineBelongsToTheChange() {
        doThrow(new IllegalStateException("the disk is full")).when(board).remember(order);
        assertThrows(IllegalStateException.class, () -> orders.markPaid(order, 2_000));
        assertEquals(0, jdbc.queryForObject("SELECT count(*) FROM orders WHERE id = ? AND paid_at IS NOT NULL", Integer.class, order));
        doCallRealMethod().when(board).remember(order);
    }

    /** One projector is slow with its line. The other one takes the next line, and doesn't wait. */
    @Test
    void aSlowProjectorStopsNobody() throws Exception {
        jdbc.update("""
                INSERT INTO order_history (order_id, dish, quantity, status, delivery, paid_at)
                VALUES (901, 'Jollof', 1, 'pending', false, now()), (902, 'Jollof', 1, 'pending', false, now())""");
        try (var threads = Executors.newFixedThreadPool(1)) {
            transactions.inTransaction(() -> {
                assertEquals(901, board.news(1).getFirst().id());
                try {
                    assertEquals(1, threads.submit(projector::projectSome).get(5, TimeUnit.SECONDS));
                } catch (Exception ex) {
                    throw new IllegalStateException(ex);
                }
                return null;
            });
        }
        assertEquals(902, board.open().getFirst().id());
    }

    /** Four projectors at the same time, and 1,000 lines about 50 orders. */
    @Test
    void manyProjectorsDoNotDisturbEachOther() throws Exception {
        jdbc.update("""
                INSERT INTO order_history (order_id, dish, quantity, status, delivery, paid_at)
                SELECT 900000 + n % 50, 'Jollof', 1, CASE WHEN n > 950 THEN 'ready' ELSE 'pending' END, false, now()
                FROM generate_series(1, 1000) AS n""");
        try (var threads = Executors.newFixedThreadPool(4)) {
            for (int i = 0; i < 4; i++) {
                threads.submit(projector::catchUp);
            }
        }
        settle();
        List<Card> open = board.open();
        assertEquals(50, open.size());
        assertTrue(open.stream().allMatch(card -> card.place() == Place.READY), open.toString());
    }

    private void aMinuteLater() {
        jdbc.update("UPDATE order_history SET happened_at = happened_at - interval '2 minutes'");
    }

    private List<String> mistakes() {
        return keeper.mistakes().stream().filter(mistake -> mistake.startsWith("order " + order + " ")).toList();
    }

    @Test
    void aWrongBoardIsFoundAndMadeNew() {
        orders.markPaid(order, 2_000);
        cards();
        orders.changeStatus(cook, order, "ready");
        cards();
        jdbc.update("UPDATE kitchen_board SET place = 'TO_COOK' WHERE order_id = ?", order);
        assertEquals(List.of(), mistakes());   // it's only a moment ago, so it may be on its way
        aMinuteLater();
        assertEquals(List.of("order " + order + " belongs to READY with 2 plates, but the board says TO_COOK with 2"), mistakes());
        jdbc.update("DELETE FROM kitchen_board");
        assertEquals(List.of("order " + order + " belongs to READY with 2 plates, but the board says nothing"), mistakes());

        assertEquals(1, keeper.rebuild());
        assertEquals(List.of(), mistakes());
        assertEquals(List.of("READY 2 Board test rice"), cards());
    }

    /** A new board in the middle of lunch: the kitchen sees the old one until the end, and no order gets lost. */
    @Test
    void everybodyWorksOnDuringARebuild() throws Exception {
        orders.markPaid(order, 2_000);
        cards();
        long second = orders.place(ada, new PlaceOrder(dishId, 1), UUID.randomUUID().toString()).id();
        try (var threads = Executors.newFixedThreadPool(1)) {
            transactions.inTransaction(() -> {
                board.buildAgain();
                try {
                    threads.submit(() -> {   // somebody else, with a connection of their own
                        assertEquals(1, board.open().size());
                        assertTrue(orders.markPaid(second, 1_000));
                        assertEquals(1, waiting());
                    }).get(5, TimeUnit.SECONDS);
                } catch (Exception ex) {
                    throw new IllegalStateException(ex);
                }
                return null;
            });
        }
        assertEquals(List.of("TO_COOK 2 Board test rice", "TO_COOK 1 Board test rice"), cards());
    }

    @Test
    void ifARebuildFailsTheOldBoardStays() {
        orders.markPaid(order, 2_000);
        cards();
        doThrow(new IllegalStateException("a bug")).when(board).put(any());
        assertThrows(IllegalStateException.class, keeper::rebuild);
        doCallRealMethod().when(board).put(any());
        assertEquals(List.of("TO_COOK 2 Board test rice"), cards());
    }

    @Test
    void thePlatesOfToday() {
        List<Card> cards = new ArrayList<>();
        for (String status : List.of("awaiting_rider", "pending", "ready", "collected", "cancelled")) {
            cards.add(new Card(900 + cards.size(), "Jollof", 2, status, NOON, Place.of(status, false), false, 1));
        }
        cards.add(new Card(950, "Amala", 1, "ready", NOON.minusSeconds(1), Place.READY, false, 1));
        board.put(cards);
        board.put(cards);   // twice, and still not 16 plates
        assertEquals(List.of(new DishPlates("Jollof", 8, 4)), board.platesSince(NOON.toInstant()));
        assertEquals(2, board.platesSince(NOON.minusHours(1).toInstant()).size());
    }

    @Test
    void oldCardsGoButOpenOnesStay() {
        jdbc.update("""
                INSERT INTO order_history (order_id, dish, quantity, status, delivery, paid_at)
                VALUES (901, 'Jollof', 1, 'pending', false, now() - interval '40 days'), (901, 'Jollof', 1, 'collected', false, now() - interval '40 days'),
                       (902, 'Jollof', 1, 'ready', false, now() - interval '40 days'), (903, 'Jollof', 1, 'collected', false, now())""");
        cards();
        assertEquals(1, board.forget(Duration.ofDays(30)));
        assertEquals(List.of(902L, 903L), jdbc.queryForList("SELECT order_id FROM order_history ORDER BY number", Long.class));
    }
}
