package com.mamaput.mamaput.kitchen;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.OffsetDateTime;
import java.util.Comparator;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgBoard implements Board {

    private final JdbcTemplate jdbc;

    public PgBoard(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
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

    private static Card toCard(ResultSet rs) throws SQLException {
        return card(rs, Place.valueOf(rs.getString("place")));
    }

    private static Card fromHistory(ResultSet rs) throws SQLException {
        return card(rs, Place.of(rs.getString("status")));
    }

    private static Card card(ResultSet rs, Place place) throws SQLException {
        return new Card(rs.getLong("order_id"), rs.getString("dish"), rs.getInt("quantity"), rs.getString("status"),
                rs.getObject("paid_at", OffsetDateTime.class), place, rs.getBoolean("delivery"), rs.getLong("number"));
    }
}
