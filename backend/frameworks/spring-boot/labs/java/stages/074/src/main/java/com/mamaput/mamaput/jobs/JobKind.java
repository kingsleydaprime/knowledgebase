package com.mamaput.mamaput.jobs;

public enum JobKind {

    BOOK_RIDER("book-rider", 5, 8),
    STOP_WAITING("stop-waiting", 5, 100),
    CANCEL_BOOKING("cancel-booking", 5, 1000),   // undoing must work in the end
    SEND_REFUND("send-refund", 1, 5),
    SEND_WEBHOOK("send-webhook", 10, 15),
    SHRINK_PHOTO("shrink-photo", 1, 3),       // hard work for the processor, so one at a time
    CHECK_PAYMENTS("check-payments", 1, 3),
    CANCEL_UNPAID("cancel-unpaid", 1, 3),
    DAILY_SUMMARY("daily-summary", 1, 10),
    RECONCILE("reconcile", 1, 10),
    CLEAN_UP("clean-up", 1, 3);

    private final String wire;
    private final int atOnce;
    private final int mostTries;

    JobKind(String wire, int atOnce, int mostTries) {
        this.wire = wire;
        this.atOnce = atOnce;
        this.mostTries = mostTries;
    }

    public String wire() {
        return wire;
    }

    /** How many of these one worker does at the same time. */
    public int atOnce() {
        return atOnce;
    }

    public int mostTries() {
        return mostTries;
    }
}
