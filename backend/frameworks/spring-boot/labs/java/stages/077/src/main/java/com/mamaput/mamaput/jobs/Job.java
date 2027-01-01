package com.mamaput.mamaput.jobs;

/** about says which thing the job is for, like a payment's id. attempts counts this try too. requestId is only for the logs. */
public record Job(long id, JobKind kind, String about, int attempts, String requestId) {
}
