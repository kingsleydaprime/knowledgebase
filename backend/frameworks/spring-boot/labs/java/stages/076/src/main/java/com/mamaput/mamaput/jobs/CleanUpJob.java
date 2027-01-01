package com.mamaput.mamaput.jobs;

import com.mamaput.mamaput.events.Outbox;
import com.mamaput.mamaput.kitchen.Board;
import com.mamaput.mamaput.mcp.Diary;
import java.time.Duration;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

@Component
public class CleanUpJob implements JobHandler {

    private static final Logger LOG = LoggerFactory.getLogger(CleanUpJob.class);

    private final JobsStore store;
    private final Diary diary;
    private final Outbox outbox;
    private final Board board;

    public CleanUpJob(JobsStore store, Diary diary, Outbox outbox, Board board) {
        this.store = store;
        this.diary = diary;
        this.outbox = outbox;
        this.board = board;
    }

    @Override
    public JobKind kind() {
        return JobKind.CLEAN_UP;
    }

    @Override
    public void run(String day) {
        LOG.info("forgot {} old jobs", store.forgetDone(Duration.ofDays(30)));
        LOG.info("forgot {} old calls of assistants", diary.forgetCalls(Duration.ofDays(90)));
        LOG.info("forgot {} old events", outbox.forgetPassedOn(Duration.ofDays(30)));
        LOG.info("forgot {} old cards of the kitchen", board.forget(Duration.ofDays(30)));
    }
}
