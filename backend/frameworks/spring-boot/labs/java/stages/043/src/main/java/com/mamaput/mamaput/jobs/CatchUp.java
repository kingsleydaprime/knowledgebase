package com.mamaput.mamaput.jobs;

/** What to do about the days when no worker was running. */
public enum CatchUp {
    /** Each day is its own piece of work: do them all, up to a week back. */
    EVERY,
    /** One run cleans up behind all of them: do only the last one. */
    LATEST
}
