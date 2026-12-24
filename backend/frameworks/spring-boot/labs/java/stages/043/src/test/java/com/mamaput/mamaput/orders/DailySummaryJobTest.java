package com.mamaput.mamaput.orders;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.shared.Mailer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

/** 9 March 2001 in Lagos runs from 23:00 on the 8th to 23:00 on the 9th in UTC. */
@SpringBootTest
@ActiveProfiles("postgres")
class DailySummaryJobTest {

    @Autowired
    DailySummaryJob job;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoBean
    Mailer mailer;

    long dishId;

    @BeforeEach
    void ordersAroundMidnight() {
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira) "
                + "VALUES ('Summary test rice', 1000) RETURNING id", Long.class);
        paidAt("2001-03-08T22:59:59Z", 1);       // still the 8th
        paidAt("2001-03-08T23:00:00Z", 1000);
        paidAt("2001-03-09T22:59:59Z", 2000);
        paidAt("2001-03-09T23:00:00Z", 1);       // the 10th already
        paidAt(null, 1);                         // never paid
    }

    private void paidAt(String time, int naira) {
        jdbc.update("INSERT INTO orders (dish_id, quantity, total_naira, paid_at) VALUES (?, 1, ?, ?::timestamptz)",
                dishId, naira, time);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM daily_summaries WHERE day = '2001-03-09'");
    }

    @Test
    void addsUpOneDayInLagosAndSendsItOnce() {
        job.run("2001-03-09");
        job.run("2001-03-09");
        verify(mailer, times(1)).send(anyString(), eq("Mama Put on 2001-03-09"), eq("Paid orders: 2. Money: ₦3,000"));
    }

    @Test
    void aSecondTryTellsTheSameNumbers() {
        doThrow(new IllegalStateException("mail is down")).doNothing().when(mailer).send(any(), any(), any());
        assertThrows(IllegalStateException.class, () -> job.run("2001-03-09"));
        paidAt("2001-03-09T12:00:00Z", 5000);   // somebody changes the past
        job.run("2001-03-09");
        verify(mailer, times(2)).send(anyString(), anyString(), eq("Paid orders: 2. Money: ₦3,000"));
    }
}
