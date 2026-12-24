package com.mamaput.mamaput.jobs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.stream.Stream;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

@SpringBootTest
@ActiveProfiles("postgres")
class JobsStoreTest {

    private static final JobKind KIND = JobKind.SEND_RECEIPT;

    @Autowired
    JobsStore store;

    @Autowired
    JdbcTemplate jdbc;

    @BeforeEach
    void emptyQueue() {
        jdbc.update("DELETE FROM jobs");
    }

    private Job claimOne() {
        List<Job> jobs = store.claim(KIND, 1);
        assertEquals(1, jobs.size());
        return jobs.get(0);
    }

    private String status() {
        return jdbc.queryForObject("SELECT status FROM jobs", String.class);
    }

    @Test
    void theSameJobIsWrittenDownOnce() {
        assertTrue(store.add(KIND, "17", Duration.ZERO));
        assertFalse(store.add(KIND, "17", Duration.ZERO));
        store.done(claimOne());
        assertFalse(store.add(KIND, "17", Duration.ZERO));   // not even after it's done
        assertTrue(store.claim(KIND, 1).isEmpty());
    }

    @Test
    void aJobThatIsDoneCanBeDoneAgain() {
        store.redo(KIND, "17");   // nobody wrote it down before
        Job job = claimOne();
        store.redo(KIND, "17");   // somebody is busy with it, so nothing changes
        assertTrue(store.claim(KIND, 1).isEmpty());
        store.failed(job, "no mail", null);
        store.redo(KIND, "17");
        assertEquals(1, claimOne().attempts());
    }

    @Test
    void aSlowWorkerCannotSpoilTheJobOfTheNextOne() {
        store.add(KIND, "17", Duration.ZERO);
        Job slow = claimOne();
        assertTrue(store.claim(KIND, 1).isEmpty());
        jdbc.update("UPDATE jobs SET run_at = now()");   // its minute is over
        Job next = claimOne();
        assertEquals(2, next.attempts());
        store.done(slow);
        store.failed(slow, "too late", null);
        assertEquals("running", status());
        store.done(next);
        assertEquals("done", status());
    }

    @Test
    void aBusyWorkerKeepsItsJob() {
        store.add(KIND, "17", Duration.ZERO);
        Job job = claimOne();
        jdbc.update("UPDATE jobs SET run_at = now()");
        store.extend(job);
        assertTrue(store.claim(KIND, 1).isEmpty());
    }

    @Test
    void fourWorkersNeverTakeTheSameJob() throws Exception {
        for (int i = 0; i < 100; i++) {
            store.add(KIND, "payment " + i, Duration.ZERO);
        }
        List<Future<List<Long>>> workers = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(4)) {
            for (int i = 0; i < 4; i++) {
                workers.add(threads.submit(() -> Stream.generate(() -> store.claim(KIND, 3))
                        .takeWhile(jobs -> !jobs.isEmpty()).flatMap(List::stream).map(Job::id).toList()));
            }
        }
        List<Long> taken = new ArrayList<>();
        for (Future<List<Long>> worker : workers) {
            taken.addAll(worker.get());
        }
        assertEquals(100, taken.size());
        assertEquals(100, taken.stream().distinct().count());
    }
}
