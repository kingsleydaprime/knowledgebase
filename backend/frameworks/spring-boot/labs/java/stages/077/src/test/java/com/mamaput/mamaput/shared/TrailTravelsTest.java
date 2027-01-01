package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.events.EventData.OrderReady;
import com.mamaput.mamaput.events.Outbox;
import com.mamaput.mamaput.jobs.Job;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.jobs.JobsStore;
import java.time.Duration;
import java.util.List;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockMvcRequestBuilders;

/** From the request into the job, the event and the log. */
@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("postgres")
@ExtendWith(OutputCaptureExtension.class)
class TrailTravelsTest {

    @Autowired
    JobsStore jobs;

    @Autowired
    Outbox outbox;

    @Autowired
    Transactions transactions;

    @Autowired
    JdbcTemplate jdbc;

    @Autowired
    MockMvc mockMvc;

    @BeforeEach
    @AfterEach
    void empty() {
        jdbc.update("DELETE FROM jobs WHERE about LIKE 'trail-%'");
        jdbc.update("DELETE FROM outbox");
    }

    @Test
    void jobsAndEventsKeepTheNumber() {
        try (var step = Trail.follow("9f1c")) {
            jobs.add(JobKind.CANCEL_BOOKING, "trail-1", Duration.ZERO);
            transactions.inTransaction(() -> {
                outbox.say(new OrderReady(42, 7L, 1));
                return null;
            });
        }
        jobs.add(JobKind.CANCEL_BOOKING, "trail-2", Duration.ZERO);
        List<Job> claimed = jobs.claim(JobKind.CANCEL_BOOKING, 100).stream().filter(job -> job.about().startsWith("trail-")).toList();
        assertEquals("9f1c", claimed.stream().filter(job -> job.about().equals("trail-1")).findFirst().orElseThrow().requestId());
        assertNull(claimed.stream().filter(job -> job.about().equals("trail-2")).findFirst().orElseThrow().requestId());
        assertEquals("9f1c", jdbc.queryForObject("SELECT event::jsonb->>'requestId' FROM outbox", String.class));
    }

    @Test
    void oneLineForEachRequestAndNothingFromTheQuestionMarkOn(CapturedOutput output) throws Exception {
        String id = mockMvc.perform(MockMvcRequestBuilders.get("/menu?ticket=very-private").header("X-Request-Id", "mine"))
                .andReturn().getResponse().getHeader("X-Request-Id");
        String line = output.getOut().lines().filter(one -> one.contains("GET /menu -> 200")).findFirst().orElseThrow();
        assertTrue(line.contains("[" + id + "]"), line);
        assertFalse(line.contains("very-private") || id.equals("mine"), line);   // nobody but the gateway chooses the number
        assertNull(Trail.id());
    }
}
