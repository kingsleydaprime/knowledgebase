package com.mamaput.notifications.messages;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Instant;
import java.time.LocalTime;
import java.time.OffsetDateTime;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

class QuietHoursTest {

    private static Instant lagos(String time) {
        return OffsetDateTime.parse(time + "+01:00").toInstant();
    }

    @ParameterizedTest
    @CsvSource({
        "2026-12-07T20:59, 2026-12-07T20:59",
        "2026-12-07T21:00, 2026-12-08T07:00",
        "2026-12-07T23:59, 2026-12-08T07:00",
        "2026-12-08T00:00, 2026-12-08T07:00",
        "2026-12-08T06:59, 2026-12-08T07:00",
        "2026-12-08T07:00, 2026-12-08T07:00",
        "2026-12-31T22:00, 2027-01-01T07:00"})
    void theNight(String planned, String goesOut) {
        assertEquals(lagos(goesOut), new QuietHours(LocalTime.of(21, 0), LocalTime.of(7, 0)).over(lagos(planned)));
    }

    @Test
    void aRestAtNoonAndNoRestAtAll() {
        QuietHours noon = new QuietHours(LocalTime.of(12, 0), LocalTime.of(14, 0));
        assertEquals(lagos("2026-12-07T14:00"), noon.over(lagos("2026-12-07T13:00")));
        assertEquals(lagos("2026-12-07T15:00"), noon.over(lagos("2026-12-07T15:00")));
        assertEquals(lagos("2026-12-07T11:00"), noon.over(lagos("2026-12-07T11:00")));
        QuietHours never = new QuietHours(LocalTime.NOON, LocalTime.NOON);
        assertEquals(lagos("2026-12-07T12:00"), never.over(lagos("2026-12-07T12:00")));
    }
}
