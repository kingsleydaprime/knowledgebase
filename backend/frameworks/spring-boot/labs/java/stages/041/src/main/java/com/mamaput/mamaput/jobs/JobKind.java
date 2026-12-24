package com.mamaput.mamaput.jobs;

public enum JobKind {

    SEND_RECEIPT("send-receipt", 5, 5),
    SEND_WEBHOOK("send-webhook", 10, 15);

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
