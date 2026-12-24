package com.mamaput.mamaput.jobs;

import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.util.List;

/** A job for each day. It runs the morning after, at this time in Lagos. since is the first day that counts. */
public record Schedule(JobKind kind, LocalTime at, CatchUp catchUp, LocalDate since) {

    static final ZoneId LAGOS = ZoneId.of("Africa/Lagos");
    static final int MOST_DAYS = 7;

    static final List<Schedule> ALL = List.of(
            new Schedule(JobKind.DAILY_SUMMARY, LocalTime.of(6, 0), CatchUp.EVERY, LocalDate.of(2026, 12, 1)),
            new Schedule(JobKind.RECONCILE, LocalTime.of(6, 30), CatchUp.EVERY, LocalDate.of(2026, 12, 1)),
            new Schedule(JobKind.CLEAN_UP, LocalTime.of(3, 0), CatchUp.LATEST, LocalDate.of(2026, 12, 1)));

    /** The last day whose job should have run by now. That's yesterday, or the day before if it's still too early. */
    LocalDate lastDue(Instant now) {
        ZonedDateTime inLagos = now.atZone(LAGOS);
        LocalDate today = inLagos.toLocalDate();
        return inLagos.toLocalTime().isBefore(at) ? today.minusDays(2) : today.minusDays(1);
    }

    /** All days that should have a job by now, the oldest first. */
    List<LocalDate> dueDays(Instant now) {
        LocalDate last = lastDue(now);
        LocalDate first = catchUp == CatchUp.EVERY ? last.minusDays(MOST_DAYS - 1) : last;
        if (first.isBefore(since)) {
            first = since;
        }
        return first.isAfter(last) ? List.of() : first.datesUntil(last.plusDays(1)).toList();
    }
}
