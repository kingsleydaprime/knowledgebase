package com.mamaput.mamaput.kitchen;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Duration;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Transactional;

@Repository
@Profile("postgres")
public class PgBoard implements Board {

    private final JdbcTemplate jdbc;
    private final JdbcTemplate newestLines;

    public PgBoard(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
        this.newestLines = new JdbcTemplate(jdbc.getDataSource());
        this.newestLines.setFetchSize(1000);   // PostgreSQL sends 1,000 lines at a time
    }

    @Override
    public List<Card> open() {
        return jdbc.query("SELECT * FROM kitchen_board WHERE place <> 'GONE' ORDER BY paid_at, order_id",
                (rs, rowNum) -> toCard(rs));
    }

    @Override
    public Card card(long orderId) {
        return jdbc.queryForObject("SELECT * FROM kitchen_board WHERE order_id = ?", (rs, rowNum) -> toCard(rs), orderId);
    }

    /** One more line in the history. The order was changed in this same transaction, so its row is locked:
        nobody else can write about it now, and a later change always gets a higher number. */
    void remember(long orderId) {
        jdbc.update("""
                INSERT INTO order_history (order_id, dish, quantity, status, delivery, paid_at)
                SELECT orders.id, dishes.name, orders.quantity, orders.status, deliveries.order_id IS NOT NULL, orders.paid_at
                FROM orders JOIN dishes ON dishes.id = orders.dish_id LEFT JOIN deliveries ON deliveries.order_id = orders.id
                WHERE orders.id = ? AND orders.paid_at IS NOT NULL""", orderId);
    }

    /** Lines that aren't on the board yet. Another projector doesn't get the same ones. */
    List<Card> news(int most) {
        List<Card> news = jdbc.query("SELECT * FROM order_history WHERE on_board_at IS NULL ORDER BY number LIMIT ? "
                + "FOR UPDATE SKIP LOCKED", (rs, rowNum) -> fromHistory(rs), most);
        // Two projectors that write the same cards in a different order would wait for each other forever.
        return news.stream().sorted(Comparator.comparingLong(Card::id).thenComparingLong(Card::number)).toList();
    }

    /** Newer news wins, in whatever order it comes. Twice is the same as once. */
    void put(List<Card> cards) {
        jdbc.batchUpdate("""
                INSERT INTO kitchen_board (order_id, number, place, dish, quantity, status, delivery, paid_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT (order_id) DO UPDATE SET number = excluded.number, place = excluded.place, dish = excluded.dish,
                    quantity = excluded.quantity, status = excluded.status, delivery = excluded.delivery, paid_at = excluded.paid_at
                WHERE excluded.number >= kitchen_board.number""", cards.stream().map(card -> new Object[] {card.id(),
                card.number(), card.place().name(), card.dish(), card.quantity(), card.status(), card.delivery(), card.paidAt()}).toList());
    }

    void done(List<Card> news) {
        jdbc.batchUpdate("UPDATE order_history SET on_board_at = now() WHERE number = ?",
                news.stream().map(card -> new Object[] {card.number()}).toList());
    }

    /** Whoever looks at the board isn't stopped by this lock. Only the projectors wait, until our transaction ends. */
    int buildAgain() {
        jdbc.execute("LOCK TABLE kitchen_board IN EXCLUSIVE MODE");
        jdbc.update("DELETE FROM kitchen_board");
        List<Card> some = new ArrayList<>();
        int[] count = {0};
        newestLines.query("SELECT DISTINCT ON (order_id) * FROM order_history ORDER BY order_id, number DESC", rs -> {
            some.add(fromHistory(rs));
            count[0]++;
            if (some.size() == 1000) {   // never all of them in our memory
                put(some);
                some.clear();
            }
        });
        put(some);
        return count[0];
    }

    /** What the order says, and what the board says. Null means that there's no card. */
    record Compared(long orderId, String status, boolean delivery, int quantity, String place, Integer onCard) {

        boolean isWrong() {
            return !Place.of(status, delivery).name().equals(place) || !Integer.valueOf(quantity).equals(onCard);
        }

        @Override
        public String toString() {
            return "order " + orderId + " belongs to " + Place.of(status, delivery) + " with " + quantity + " plates, but the board says "
                    + (place == null ? "nothing" : place + " with " + onCard);
        }
    }

    /** All orders of the last day, and all that are still open. What changed in this last minute may still be on its way. */
    List<Compared> compareWithOrders() {
        return jdbc.query("""
                SELECT orders.id, orders.status, deliveries.order_id IS NOT NULL AS delivery, orders.quantity,
                       kitchen_board.place, kitchen_board.quantity AS on_card
                FROM orders LEFT JOIN deliveries ON deliveries.order_id = orders.id
                LEFT JOIN kitchen_board ON kitchen_board.order_id = orders.id
                WHERE (orders.paid_at > now() - interval '1 day'
                       OR orders.paid_at IS NOT NULL AND orders.status IN ('awaiting_rider', 'pending', 'ready'))
                  AND NOT EXISTS (SELECT 1 FROM order_history WHERE order_history.order_id = orders.id
                                  AND happened_at > now() - interval '1 minute')
                ORDER BY orders.id""", (rs, rowNum) -> new Compared(rs.getLong("id"), rs.getString("status"),
                rs.getBoolean("delivery"), rs.getInt("quantity"), rs.getString("place"), rs.getObject("on_card", Integer.class)));
    }

    @Override
    public List<Card> paidSince(Instant moment) {
        return jdbc.query("SELECT * FROM kitchen_board WHERE paid_at >= ?", (rs, rowNum) -> toCard(rs), moment.atOffset(ZoneOffset.UTC));
    }

    @Override
    @Transactional
    public int forget(Duration age) {
        int cards = jdbc.update("DELETE FROM kitchen_board WHERE place = 'GONE' AND paid_at < now() - ? * interval '1 second'", age.toSeconds());
        jdbc.update("DELETE FROM order_history WHERE on_board_at IS NOT NULL "
                + "AND NOT EXISTS (SELECT 1 FROM kitchen_board WHERE kitchen_board.order_id = order_history.order_id)");
        return cards;
    }

    private static Card toCard(ResultSet rs) throws SQLException {
        return card(rs, Place.valueOf(rs.getString("place")));
    }

    private static Card fromHistory(ResultSet rs) throws SQLException {
        return card(rs, Place.of(rs.getString("status"), rs.getBoolean("delivery")));
    }

    private static Card card(ResultSet rs, Place place) throws SQLException {
        return new Card(rs.getLong("order_id"), rs.getString("dish"), rs.getInt("quantity"), rs.getString("status"),
                rs.getObject("paid_at", OffsetDateTime.class), place, rs.getBoolean("delivery"), rs.getLong("number"));
    }
}
