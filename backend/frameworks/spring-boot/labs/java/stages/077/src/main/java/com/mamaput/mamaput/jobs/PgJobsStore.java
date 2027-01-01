package com.mamaput.mamaput.jobs;

import com.mamaput.mamaput.shared.Trail;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgJobsStore implements JobsStore {

    /** Still ours? If another worker took the job over, it counted one more try. */
    private static final String OURS = " WHERE id = :id AND status = 'running' AND attempts = :attempts";

    private final NamedParameterJdbcTemplate jdbc;

    public PgJobsStore(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public boolean add(JobKind kind, String about, Duration delay) {
        return jdbc.update("""
                INSERT INTO jobs (kind, about, run_at, request_id)
                VALUES (:kind, :about, now() + make_interval(secs => :delay), :requestId)
                ON CONFLICT (kind, about) DO NOTHING""",
                new MapSqlParameterSource("kind", kind.wire()).addValue("about", about).addValue("delay", delay.toSeconds())
                        .addValue("requestId", Trail.id())) == 1;
    }

    @Override
    public void redo(JobKind kind, String about) {
        jdbc.update("""
                INSERT INTO jobs (kind, about) VALUES (:kind, :about)
                ON CONFLICT (kind, about) DO UPDATE SET status = 'waiting', attempts = 0, run_at = now()
                WHERE jobs.status IN ('done', 'failed')""", Map.of("kind", kind.wire(), "about", about));
    }

    @Override
    public List<Job> claim(JobKind kind, int most) {
        return jdbc.query("""
                UPDATE jobs
                SET status = 'running', attempts = attempts + 1, run_at = now() + make_interval(secs => :lease)
                WHERE id IN (
                    SELECT id FROM jobs
                    WHERE kind = :kind AND status IN ('waiting', 'running') AND run_at <= now()
                    ORDER BY run_at
                    LIMIT :most
                    FOR UPDATE SKIP LOCKED)
                RETURNING id, about, attempts, request_id""",
                Map.of("kind", kind.wire(), "most", most, "lease", LEASE.toSeconds()),
                (rs, rowNum) -> new Job(rs.getLong("id"), kind, rs.getString("about"), rs.getInt("attempts"), rs.getString("request_id")));
    }

    @Override
    public void done(Job job) {
        jdbc.update("UPDATE jobs SET status = 'done', finished_at = now(), last_error = NULL" + OURS,
                Map.of("id", job.id(), "attempts", job.attempts()));
    }

    @Override
    public void failed(Job job, String error, Duration pause) {
        if (pause == null) {
            jdbc.update("UPDATE jobs SET status = 'failed', finished_at = now(), last_error = :error" + OURS,
                    Map.of("id", job.id(), "attempts", job.attempts(), "error", error));
        } else {
            jdbc.update("UPDATE jobs SET status = 'waiting', last_error = :error, "
                            + "run_at = now() + make_interval(secs => :pause)" + OURS,
                    Map.of("id", job.id(), "attempts", job.attempts(), "error", error, "pause", pause.toSeconds()));
        }
    }

    @Override
    public void extend(Job job) {
        jdbc.update("UPDATE jobs SET run_at = now() + make_interval(secs => :lease)" + OURS,
                Map.of("id", job.id(), "attempts", job.attempts(), "lease", LEASE.toSeconds()));
    }

    @Override
    public List<QueueCount> counts() {
        return jdbc.query("""
                SELECT kind, status, count(*) AS count,
                       coalesce(max(extract(epoch FROM now() - run_at)) FILTER (WHERE status = 'waiting'), 0) AS late
                FROM jobs GROUP BY kind, status ORDER BY kind, status""",
                (rs, rowNum) -> new QueueCount(rs.getString("kind"), rs.getString("status"),
                        rs.getLong("count"), Math.max(0, rs.getLong("late"))));
    }

    @Override
    public String lastDone(JobKind kind) {
        return jdbc.queryForObject("SELECT max(about) FROM jobs WHERE kind = :kind AND status = 'done'",
                Map.of("kind", kind.wire()), String.class);
    }

    @Override
    public int forgetDone(Duration age) {
        return jdbc.update("DELETE FROM jobs WHERE status = 'done' "
                + "AND finished_at < now() - make_interval(secs => :age)", Map.of("age", age.toSeconds()));
    }
}
