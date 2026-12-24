package com.mamaput.mamaput.jobs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.FakeClock;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;
import org.junit.jupiter.api.Test;

class WorkerTest {

    private static final JobKind KIND = JobKind.SEND_RECEIPT;   // five at once, five tries

    private final FakeClock clock = new FakeClock();
    private final InMemoryJobsStore store = new InMemoryJobsStore(clock);

    private static JobHandler handler(Consumer<String> work) {
        return new JobHandler() {
            @Override
            public JobKind kind() {
                return KIND;
            }

            @Override
            public void run(String about) {
                work.accept(about);
            }
        };
    }

    @Test
    void aJobThatNeverWorksIsTriedFiveTimes() {
        AtomicInteger tries = new AtomicInteger();
        JobHandler broken = handler(about -> {
            tries.incrementAndGet();
            throw new IllegalStateException("no mail today");
        });
        Worker worker = new Worker(store, List.of(broken));
        store.add(KIND, "17", Duration.ZERO);
        for (int hour = 0; hour < 10; hour++) {
            store.claim(KIND, 1).forEach(job -> worker.run(broken, job));
            assertTrue(store.claim(KIND, 1).isEmpty());   // it has to wait first
            clock.forward(Duration.ofHours(1));
        }
        assertEquals(5, tries.get());
        assertEquals("failed", store.statusOf(1));
    }

    @Test
    void aJobThatKillsTheWorkerIsGivenUpToo() {
        store.add(KIND, "17", Duration.ZERO);
        for (int i = 0; i < 5; i++) {
            assertEquals(1, store.claim(KIND, 1).size());   // and then the computer goes dark
            clock.forward(JobsStore.LEASE);
        }
        JobHandler never = handler(about -> {
            throw new AssertionError("it must not run a sixth time");
        });
        store.claim(KIND, 1).forEach(job -> new Worker(store, List.of(never)).run(never, job));
        assertEquals("failed", store.statusOf(1));
    }

    @Test
    void takesOnlyWhatItCanDoNowAndFinishesItBeforeStopping() throws Exception {
        CountDownLatch started = new CountDownLatch(5);
        CountDownLatch goOn = new CountDownLatch(1);
        Worker worker = new Worker(store, List.of(handler(about -> {
            started.countDown();
            try {
                goOn.await();
            } catch (InterruptedException ex) {
                throw new IllegalStateException(ex);
            }
        })));
        for (int i = 0; i < 8; i++) {
            store.add(KIND, "payment " + i, Duration.ZERO);
        }
        worker.takeJobs();
        worker.takeJobs();   // all five places are full
        started.await();
        assertEquals(3, store.claim(KIND, 100).size());   // the others are free for another worker
        Thread stopping = Thread.ofVirtual().start(() -> {
            try {
                worker.stop();
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        });
        goOn.countDown();
        stopping.join();
        for (int id = 1; id <= 5; id++) {
            assertEquals("done", store.statusOf(id));
        }
    }
}
