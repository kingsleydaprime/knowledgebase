package com.mamaput.mamaput.jobs;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.time.Clock;
import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Admin")
@RestController
public class QueuesController {

    private final JobsStore store;
    private final Clock clock;

    public QueuesController(JobsStore store, Clock clock) {
        this.store = store;
        this.clock = clock;
    }

    @Operation(summary = "How many jobs wait, run, are done or failed")
    @GetMapping("/admin/queues")
    @RequiresPermission(Action.JOBS_READ)
    public Envelope<List<QueueCount>> queues() {
        return new Envelope<>(store.counts(), null);
    }

    @Operation(summary = "Did the daily jobs run?")
    @GetMapping("/admin/schedules")
    @RequiresPermission(Action.JOBS_READ)
    public Envelope<List<ScheduleStatus>> schedules() {
        return new Envelope<>(Schedule.ALL.stream().map(schedule -> {
            String lastDue = schedule.lastDue(clock.instant()).toString();
            String lastDone = store.lastDone(schedule.kind());
            return new ScheduleStatus(schedule.kind().wire(), lastDue, lastDone, !lastDue.equals(lastDone));
        }).toList(), null);
    }
}
