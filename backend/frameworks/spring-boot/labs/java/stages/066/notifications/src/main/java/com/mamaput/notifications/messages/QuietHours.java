package com.mamaput.notifications.messages;

import java.time.Instant;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** At night, phones stay silent. Night is night in Lagos, wherever our computer stands. */
@Component
public class QuietHours {

    static final ZoneId LAGOS = ZoneId.of("Africa/Lagos");

    private final LocalTime from;
    private final LocalTime until;

    public QuietHours(@Value("${notifications.quiet-from}") LocalTime from,
                      @Value("${notifications.quiet-until}") LocalTime until) {
        this.from = from;
        this.until = until;
    }

    /** The next moment when we may disturb people. If that's now, it returns now. */
    public Instant over(Instant now) {
        ZonedDateTime here = now.atZone(LAGOS);
        LocalTime time = here.toLocalTime();
        boolean evening = !time.isBefore(from);
        boolean morning = time.isBefore(until);
        boolean quiet = from.isAfter(until) ? evening || morning : evening && morning;
        if (!quiet) {
            return now;
        }
        ZonedDateTime end = here.with(until);
        return (morning ? end : end.plusDays(1)).toInstant();
    }
}
