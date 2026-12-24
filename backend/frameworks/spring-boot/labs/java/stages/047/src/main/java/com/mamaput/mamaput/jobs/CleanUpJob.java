package com.mamaput.mamaput.jobs;

import com.mamaput.mamaput.shared.Buckets;
import java.time.Duration;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

@Component
public class CleanUpJob implements JobHandler {

    private static final Logger LOG = LoggerFactory.getLogger(CleanUpJob.class);

    private final JobsStore store;
    private final Buckets buckets;

    public CleanUpJob(JobsStore store, Buckets buckets) {
        this.store = store;
        this.buckets = buckets;
    }

    @Override
    public JobKind kind() {
        return JobKind.CLEAN_UP;
    }

    @Override
    public void run(String day) {
        LOG.info("forgot {} old jobs and {} full buckets", store.forgetDone(Duration.ofDays(30)), buckets.forgetFull());
    }
}
