package com.mamaput.mamaput.jobs;

import com.mamaput.mamaput.shared.Backoff;
import com.mamaput.mamaput.shared.Trail;
import jakarta.annotation.PreDestroy;
import java.time.Duration;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;
import java.util.concurrent.ThreadLocalRandom;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Profile;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
@Profile("worker")
public class Worker {

    private static final Logger LOG = LoggerFactory.getLogger(Worker.class);

    private final JobsStore store;
    private final List<JobHandler> handlers;
    private final Map<JobKind, Semaphore> places = new EnumMap<>(JobKind.class);
    private final Set<Job> inHand = ConcurrentHashMap.newKeySet();
    private final ExecutorService threads = Executors.newVirtualThreadPerTaskExecutor();
    private volatile boolean stopping;

    public Worker(JobsStore store, List<JobHandler> handlers) {
        this.store = store;
        this.handlers = handlers;
        handlers.forEach(handler -> places.put(handler.kind(), new Semaphore(handler.kind().atOnce())));
    }

    /** Once a second: take as many jobs as we have free places, and not one more. */
    @Scheduled(fixedDelayString = "${mama.put.job-pause}")
    public void takeJobs() {
        for (JobHandler handler : handlers) {
            Semaphore free = places.get(handler.kind());
            int room = stopping ? 0 : free.drainPermits();
            int taken = 0;
            try {
                for (Job job : room == 0 ? List.<Job>of() : store.claim(handler.kind(), room)) {
                    taken++;
                    inHand.add(job);
                    threads.submit(() -> {
                        try {
                            run(handler, job);
                        } finally {
                            inHand.remove(job);
                            free.release();
                        }
                    });
                }
            } finally {
                free.release(room - taken);   // the places we didn't need
            }
        }
    }

    void run(JobHandler handler, Job job) {
        try (var step = Trail.follow(job.requestId())) {   // the same number as in the app, maybe hours later
            runNow(handler, job);
        }
    }

    private void runNow(JobHandler handler, Job job) {
        String name = job.kind().wire() + " " + job.about();
        try {
            if (job.attempts() > job.kind().mostTries()) {
                throw new IllegalStateException("the worker died every time");
            }
            handler.run(job.about());
            store.done(job);
            LOG.info("{}: done", name);
        } catch (Exception ex) {
            boolean giveUp = job.attempts() >= job.kind().mostTries();
            Duration pause = giveUp ? null
                    : Backoff.pause(job.attempts(), ThreadLocalRandom.current().nextDouble());
            store.failed(job, ex.toString(), pause);
            if (giveUp) {
                LOG.error("{}: GIVEN UP after {} tries, {}", name, job.attempts(), ex.getClass().getSimpleName());
            } else {
                LOG.warn("{}: failed, {}, again in {} s", name, ex.getClass().getSimpleName(), pause.toSeconds());
            }
        }
    }

    @Scheduled(fixedRate = 20_000)
    public void keepOurJobs() {
        inHand.forEach(store::extend);
    }

    /** Spring calls this when the program is asked to stop: no new jobs, and half a minute to finish the old ones. */
    @PreDestroy
    public void stop() throws InterruptedException {
        stopping = true;
        threads.shutdown();
        LOG.info("stopping, {} jobs in hand", inHand.size());
        if (!threads.awaitTermination(30, TimeUnit.SECONDS)) {
            LOG.warn("not finished in time: {}", inHand);
        }
    }
}
