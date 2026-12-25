package com.mamaput.mamaput.chat;

import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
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
    public void save(long orderId, long senderId, String clientId, String text) {
        jdbc.update("""
                INSERT INTO chat_messages (order_id, number, sender_id, client_id, text)
                SELECT :orderId, coalesce(max(number), 0) + 1, :senderId, :clientId, :text
                FROM chat_messages WHERE order_id = :orderId
                ON CONFLICT (order_id, sender_id, client_id) DO NOTHING""",
                Map.of("orderId", orderId, "senderId", senderId, "clientId", clientId, "text", text));
    }

    @Override
    public List<ChatMessage> after(long orderId, int number, int limit) {
        return jdbc.query("""
                SELECT order_id, number, sender_id, client_id, text, sent_at FROM chat_messages
                WHERE order_id = :orderId AND number > :number ORDER BY number LIMIT :limit""",
                Map.of("orderId", orderId, "number", number, "limit", limit),
                (rs, rowNum) -> new ChatMessage(rs.getLong("order_id"), rs.getInt("number"), rs.getLong("sender_id"),
                        rs.getString("client_id"), rs.getString("text"), rs.getObject("sent_at", OffsetDateTime.class)));
    }
}
