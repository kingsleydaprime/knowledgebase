package com.mamaput.mamaput.payments;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.ObjectMapper;

@Repository
@Profile("postgres")
public class PgReconciliationReports implements ReconciliationReports {

    private static final TypeReference<List<Problem>> PROBLEMS = new TypeReference<>() { };

    private final NamedParameterJdbcTemplate jdbc;
    private final ObjectMapper objectMapper;

    public PgReconciliationReports(NamedParameterJdbcTemplate jdbc, ObjectMapper objectMapper) {
        this.jdbc = jdbc;
        this.objectMapper = objectMapper;
    }

    @Override
    public void save(ReconciliationReport report) {
        jdbc.update("""
                INSERT INTO reconciliation_reports (day, matched, settled, problems)
                VALUES (:day, :matched, :settled, CAST(:problems AS jsonb))
                ON CONFLICT (day) DO UPDATE SET matched = EXCLUDED.matched, settled = EXCLUDED.settled,
                    problems = EXCLUDED.problems, finished_at = now()""",
                Map.of("day", report.day(), "matched", report.matched(), "settled", report.settled(),
                        "problems", objectMapper.writeValueAsString(report.problems())));
    }

    @Override
    public Optional<ReconciliationReport> of(LocalDate day) {
        return jdbc.query("SELECT matched, settled, problems FROM reconciliation_reports WHERE day = :day",
                Map.of("day", day), (rs, rowNum) -> new ReconciliationReport(day, rs.getInt("matched"),
                        rs.getInt("settled"), objectMapper.readValue(rs.getString("problems"), PROBLEMS)))
                .stream().findFirst();
    }
}
