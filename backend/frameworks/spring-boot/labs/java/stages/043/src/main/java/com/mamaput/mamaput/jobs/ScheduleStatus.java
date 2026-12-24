package com.mamaput.mamaput.jobs;

/** Days are written like 2026-12-23. behind means: lastDone should be lastDue by now, and it isn't. */
public record ScheduleStatus(String kind, String lastDue, String lastDone, boolean behind) {
}
