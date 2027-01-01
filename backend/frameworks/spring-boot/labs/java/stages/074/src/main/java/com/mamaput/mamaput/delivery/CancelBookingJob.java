package com.mamaput.mamaput.delivery;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import org.springframework.stereotype.Component;

/** Undoing must work in the end. So this one has far more tries than all other jobs. */
@Component
public class CancelBookingJob implements JobHandler {

    private final OkadaClient okada;

    public CancelBookingJob(OkadaClient okada) {
        this.okada = okada;
    }

    @Override
    public JobKind kind() {
        return JobKind.CANCEL_BOOKING;
    }

    @Override
    public void run(String bookingId) {
        okada.cancel(bookingId);
    }
}
