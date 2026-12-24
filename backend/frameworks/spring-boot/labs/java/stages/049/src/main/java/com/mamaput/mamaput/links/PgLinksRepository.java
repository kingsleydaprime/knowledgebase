package com.mamaput.mamaput.links;

import java.time.OffsetDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.SortedMap;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.jdbc.core.namedparam.SqlParameterSource;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Transactional;

@Repository
@Profile("postgres")
public class PgLinksRepository implements LinksRepository {

    private static final RowMapper<Link> LINK = (rs, rowNum) -> new Link(
            rs.getString("code"), rs.getString("url"), rs.getObject("created_at", OffsetDateTime.class),
            rs.getObject("expires_at", OffsetDateTime.class), rs.getObject("disabled_at", OffsetDateTime.class),
            rs.getLong("clicks"));

    private final NamedParameterJdbcTemplate jdbc;

    public PgLinksRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public Link create(String url, long createdBy, OffsetDateTime expiresAt) {
        long number = jdbc.queryForObject("SELECT nextval('link_ids')", Map.of(), Long.class);
        Map<String, Object> params = new HashMap<>();   // Map.of doesn't allow null
        params.put("code", Base62.of(number));
        params.put("url", url);
        params.put("createdBy", createdBy);
        params.put("expiresAt", expiresAt);
        return jdbc.queryForObject("""
                INSERT INTO links (code, url, created_by, expires_at)
                VALUES (:code, :url, :createdBy, :expiresAt) RETURNING *""", params, LINK);
    }

    @Override
    public Optional<Link> find(String code) {
        return jdbc.query("SELECT * FROM links WHERE code = :code", Map.of("code", code), LINK).stream().findFirst();
    }

    @Override
    @Transactional
    public void addClicks(SortedMap<String, Long> clicks) {
        SqlParameterSource[] rows = clicks.entrySet().stream()
                .map(entry -> new MapSqlParameterSource(Map.of("code", entry.getKey(), "number", entry.getValue())))
                .toArray(SqlParameterSource[]::new);
        jdbc.batchUpdate("UPDATE links SET clicks = clicks + :number WHERE code = :code", rows);
    }

    @Override
    public Optional<Link> disable(String code) {
        return jdbc.query("""
                UPDATE links SET disabled_at = coalesce(disabled_at, now()) WHERE code = :code RETURNING *""",
                Map.of("code", code), LINK).stream().findFirst();
    }

    @Override
    public List<Link> newest(int limit) {
        return jdbc.query("SELECT * FROM links ORDER BY created_at DESC LIMIT :limit", Map.of("limit", limit), LINK);
    }
}
