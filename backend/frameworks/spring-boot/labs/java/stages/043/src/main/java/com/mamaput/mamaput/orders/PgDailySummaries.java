package com.mamaput.mamaput.orders;

import java.time.LocalDate;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgDailySummaries implements DailySummaries {

    private final NamedParameterJdbcTemplate jdbc;

    public PgDailySummaries(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public DailySummary keep(LocalDate day, DayTotal total) {
        jdbc.update("INSERT INTO daily_summaries (day, paid_orders, total_naira) "
                        + "VALUES (:day, :paidOrders, :totalNaira) ON CONFLICT (day) DO NOTHING",
                Map.of("day", day, "paidOrders", total.paidOrders(), "totalNaira", total.totalNaira()));
        return jdbc.queryForObject(
                "SELECT paid_orders, total_naira, sent_at IS NOT NULL AS sent FROM daily_summaries WHERE day = :day",
                Map.of("day", day),
                (rs, rowNum) -> new DailySummary(day, rs.getInt("paid_orders"), rs.getLong("total_naira"),
                        rs.getBoolean("sent")));
    }

    @Override
    public void markSent(LocalDate day) {
        jdbc.update("UPDATE daily_summaries SET sent_at = now() WHERE day = :day", Map.of("day", day));
    }
}
