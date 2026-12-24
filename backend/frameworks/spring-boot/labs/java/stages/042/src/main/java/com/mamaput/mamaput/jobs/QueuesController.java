package com.mamaput.mamaput.jobs;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Admin")
@RestController
public class QueuesController {

    private final JobsStore store;

    public QueuesController(JobsStore store) {
        this.store = store;
    }

    @Operation(summary = "How many jobs wait, run, are done or failed")
    @GetMapping("/admin/queues")
    @RequiresPermission(Action.JOBS_READ)
    public Envelope<List<QueueCount>> queues() {
        return new Envelope<>(store.counts(), null);
    }
}
