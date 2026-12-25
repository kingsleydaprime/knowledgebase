package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.Transactions;
import java.time.Duration;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgDiary implements Diary {

    private final NamedParameterJdbcTemplate jdbc;
    private final Transactions transactions;

    public PgDiary(NamedParameterJdbcTemplate jdbc, Transactions transactions) {
        this.jdbc = jdbc;
        this.transactions = transactions;
    }

    @Override
    public boolean hasRoom(long userId, int naira) {
        return hasRoomBeside("", userId, naira);
    }

    @Override
    public boolean keepRoom(Assistant assistant, Quote quote) {
        return transactions.inTransaction(() -> {
            // Two quotes at the same moment: the second one waits here until the first one is counted.
            jdbc.queryForList("SELECT id FROM users WHERE id = :userId FOR NO KEY UPDATE",
                    Map.of("userId", assistant.userId()));
            if (!hasRoomBeside(quote.id(), assistant.userId(), quote.totalNaira())) {
                return false;
            }
            jdbc.update("""
                    INSERT INTO assistant_orders (quote_id, user_id, app, total_naira)
                    VALUES (:quoteId, :userId, :app, :naira)
                    ON CONFLICT (quote_id) DO UPDATE SET at = now()""",
                    Map.of("quoteId", quote.id(), "userId", assistant.userId(), "app", assistant.app(),
                            "naira", quote.totalNaira()));
            return true;
        });
    }

    /** Without an order, a row counts for one minute only: then we know that nothing came of it. */
    private boolean hasRoomBeside(String quoteId, long userId, int naira) {
        return jdbc.queryForObject("""
                SELECT count(*) < :mostOrders AND coalesce(sum(a.total_naira), 0) + :naira <= :mostNaira
                FROM assistant_orders a
                LEFT JOIN orders o ON o.customer_id = a.user_id AND o.idempotency_key = 'quote-' || a.quote_id
                WHERE a.user_id = :userId AND a.quote_id <> :quoteId
                  AND a.at >= date_trunc('day', now() AT TIME ZONE 'Africa/Lagos') AT TIME ZONE 'Africa/Lagos'
                  AND (o.id IS NOT NULL OR a.at > now() - interval '1 minute')""",
                Map.of("mostOrders", MOST_ORDERS, "mostNaira", MOST_NAIRA, "naira", naira,
                        "userId", userId, "quoteId", quoteId), Boolean.class);
    }

    @Override
    public void write(Assistant assistant, String tool, String result, Long orderId) {
        jdbc.update("""
                INSERT INTO assistant_calls (user_id, app, tool, result, order_id)
                VALUES (:userId, :app, :tool, :result, :orderId)""",
                new MapSqlParameterSource("userId", assistant.userId()).addValue("app", assistant.app())
                        .addValue("tool", tool).addValue("result", result).addValue("orderId", orderId));
    }

    @Override
    public List<DiaryEntry> newest(long userId, int most) {
        return jdbc.query("""
                SELECT at, app, tool, result, order_id FROM assistant_calls
                WHERE user_id = :userId ORDER BY id DESC LIMIT :most""",
                Map.of("userId", userId, "most", most),
                (rs, rowNum) -> new DiaryEntry(rs.getObject("at", OffsetDateTime.class), rs.getString("app"),
                        rs.getString("tool"), rs.getString("result"), rs.getObject("order_id", Long.class)));
    }

    @Override
    public int forgetCalls(Duration olderThan) {
        return jdbc.update("DELETE FROM assistant_calls WHERE at < now() - :seconds * interval '1 second'",
                Map.of("seconds", olderThan.toSeconds()));
    }
}
