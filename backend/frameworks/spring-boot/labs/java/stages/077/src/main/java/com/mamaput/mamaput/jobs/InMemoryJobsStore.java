package com.mamaput.mamaput.jobs;

import com.mamaput.mamaput.shared.Trail;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.stream.Collectors;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryJobsStore implements JobsStore {

    private static class Row {
        Job job;
        String status = "waiting";
        Instant runAt;
    }

    private final List<Row> rows = new ArrayList<>();
    private final Clock clock;
    private long nextId = 1;

    public InMemoryJobsStore(Clock clock) {
        this.clock = clock;
    }

    @Override
    public synchronized boolean add(JobKind kind, String about, Duration delay) {
        if (rows.stream().anyMatch(row -> row.job.kind() == kind && row.job.about().equals(about))) {
            return false;
        }
        Row row = new Row();
        row.job = new Job(nextId++, kind, about, 0, Trail.id());
        row.runAt = clock.instant().plus(delay);
        rows.add(row);
        return true;
    }

    @Override
    public synchronized void redo(JobKind kind, String about) {
        rows.removeIf(row -> row.job.kind() == kind && row.job.about().equals(about)
                && (row.status.equals("done") || row.status.equals("failed")));
        add(kind, about, Duration.ZERO);
    }

    @Override
    public synchronized List<Job> claim(JobKind kind, int most) {
        List<Job> claimed = new ArrayList<>();
        for (Row row : rows) {
            boolean open = row.status.equals("waiting") || row.status.equals("running");
            if (claimed.size() < most && open && row.job.kind() == kind && !row.runAt.isAfter(clock.instant())) {
                row.job = new Job(row.job.id(), kind, row.job.about(), row.job.attempts() + 1, row.job.requestId());
                row.status = "running";
                row.runAt = clock.instant().plus(LEASE);
                claimed.add(row.job);
            }
        }
        return claimed;
    }

    @Override
    public void done(Job job) {
        change(job, "done", Duration.ZERO);
    }

    @Override
    public void failed(Job job, String error, Duration pause) {
        change(job, pause == null ? "failed" : "waiting", pause == null ? Duration.ZERO : pause);
    }

    @Override
    public void extend(Job job) {
        change(job, "running", LEASE);
    }

    private synchronized void change(Job job, String status, Duration untilRun) {
        for (Row row : rows) {
            if (row.job.equals(job) && row.status.equals("running")) {   // equal only with the same attempts
                row.status = status;
                row.runAt = clock.instant().plus(untilRun);
            }
        }
    }

    @Override
    public synchronized List<QueueCount> counts() {
        Map<String, List<Row>> groups = rows.stream()
                .collect(Collectors.groupingBy(row -> row.job.kind().wire() + " " + row.status, TreeMap::new, Collectors.toList()));
        return groups.values().stream().map(group -> {
            Row first = group.get(0);
            long late = !first.status.equals("waiting") ? 0 : group.stream()
                    .mapToLong(row -> Duration.between(row.runAt, clock.instant()).toSeconds()).max().orElse(0);
            return new QueueCount(first.job.kind().wire(), first.status, group.size(), Math.max(0, late));
        }).toList();
    }

    @Override
    public synchronized String lastDone(JobKind kind) {
        return rows.stream().filter(row -> row.job.kind() == kind && row.status.equals("done"))
                .map(row -> row.job.about()).max(Comparator.naturalOrder()).orElse(null);
    }

    @Override
    public synchronized int forgetDone(Duration age) {
        int before = rows.size();
        rows.removeIf(row -> row.status.equals("done") && row.runAt.isBefore(clock.instant().minus(age)));
        return before - rows.size();
    }

    /** For tests: waiting, running, done or failed. */
    synchronized String statusOf(long id) {
        return rows.stream().filter(row -> row.job.id() == id).findFirst().orElseThrow().status;
    }
}
