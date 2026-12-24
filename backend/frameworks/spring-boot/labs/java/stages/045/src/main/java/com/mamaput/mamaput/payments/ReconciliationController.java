package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.jobs.JobsStore;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.time.Clock;
import java.time.LocalDate;
import java.time.ZoneId;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Admin")
@RestController
public class ReconciliationController {

    private final ReconciliationReports reports;
    private final JobsStore jobs;
    private final Clock clock;

    public ReconciliationController(ReconciliationReports reports, JobsStore jobs, Clock clock) {
        this.reports = reports;
        this.jobs = jobs;
        this.clock = clock;
    }

    @Operation(summary = "Do our books agree with Paystack's for this day?")
    @GetMapping("/admin/reconciliations/{day}")
    @RequiresPermission(Action.JOBS_READ)
    public Envelope<ReconciliationReport> report(@PathVariable LocalDate day) {
        return new Envelope<>(reports.of(day).orElseThrow(DayNotCheckedException::new), null);
    }

    @Operation(summary = "Compare this day again. The worker does it soon.")
    @PostMapping("/admin/reconciliations/{day}")
    @RequiresPermission(Action.JOBS_RUN)
    @ResponseStatus(HttpStatus.ACCEPTED)
    public void again(@PathVariable LocalDate day) {
        if (!day.isBefore(LocalDate.ofInstant(clock.instant(), ZoneId.of("Africa/Lagos")))) {
            throw new DayNotOverException();
        }
        jobs.redo(JobKind.RECONCILE, day.toString());
    }
}
