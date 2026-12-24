package com.mamaput.mamaput.jobs;

/** Knows how to do one kind of job. Every job may run twice, so ask what happens then. */
public interface JobHandler {

    JobKind kind();

    /** Throwing means: it didn't work, try again later. */
    void run(String about);
}
