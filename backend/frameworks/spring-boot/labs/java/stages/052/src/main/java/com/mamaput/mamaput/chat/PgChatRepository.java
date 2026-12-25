package com.mamaput.mamaput.chat;

import java.sql.Types;
import java.time.OffsetDateTime;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgChatRepository implements ChatRepository {

    private final NamedParameterJdbcTemplate jdbc;

    public PgChatRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public void save(long orderId, long senderId, Long riderId, String clientId, String text) {
        jdbc.update("""
                INSERT INTO chat_messages (order_id, number, sender_id, rider_id, client_id, text)
                SELECT :orderId, coalesce(max(number), 0) + 1, :senderId, :riderId, :clientId, :text
                FROM chat_messages WHERE order_id = :orderId
                ON CONFLICT (order_id, sender_id, client_id) DO NOTHING""",
                new MapSqlParameterSource("orderId", orderId).addValue("senderId", senderId)
                        .addValue("riderId", riderId, Types.BIGINT)   // may be null, and Map.of can't have that
                        .addValue("clientId", clientId).addValue("text", text));
    }

    @Override
    public List<ChatMessage> after(long orderId, int number, int limit, Long riderId) {
        return jdbc.query("""
                SELECT order_id, number, sender_id, client_id, text, sent_at FROM chat_messages
                WHERE order_id = :orderId AND number > :number
                AND (:riderId IS NULL OR rider_id IS NULL OR rider_id = :riderId)
                ORDER BY number LIMIT :limit""",
                new MapSqlParameterSource("orderId", orderId).addValue("number", number).addValue("limit", limit)
                        .addValue("riderId", riderId, Types.BIGINT),
                (rs, rowNum) -> new ChatMessage(rs.getLong("order_id"), rs.getInt("number"), rs.getLong("sender_id"),
                        rs.getString("client_id"), rs.getString("text"), rs.getObject("sent_at", OffsetDateTime.class)));
    }
}
