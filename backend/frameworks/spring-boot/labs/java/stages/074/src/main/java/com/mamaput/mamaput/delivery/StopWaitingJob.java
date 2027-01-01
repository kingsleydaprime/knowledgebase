package com.mamaput.mamaput.delivery;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import org.springframework.stereotype.Component;

/** Written down together with each attempt, for ten minutes later. If a rider has come by then, it changes nothing. */
@Component
public class StopWaitingJob implements JobHandler {

    private final DeliveriesService service;

    public StopWaitingJob(DeliveriesService service) {
        this.service = service;
    }

    @Override
    public JobKind kind() {
        return JobKind.STOP_WAITING;
    }

    @Override
    public void run(String reference) {
        String[] parts = reference.split(":");
        service.hear(Long.parseLong(parts[0]), new News.NoAnswer(Integer.parseInt(parts[1])));
    }
}
