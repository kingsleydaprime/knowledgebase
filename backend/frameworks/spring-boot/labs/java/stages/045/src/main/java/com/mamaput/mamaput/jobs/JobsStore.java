package com.mamaput.mamaput.jobs;

import java.time.Duration;
import java.util.List;

public interface JobsStore {

    /** How long a worker keeps a job to itself, unless it asks for more. */
    Duration LEASE = Duration.ofMinutes(1);

    /** False if this job was written down before. Then nothing changes. */
    boolean add(JobKind kind, String about, Duration delay);

    /** Writes the job down, or starts it from the beginning if it's done or given up. */
    void redo(JobKind kind, String about);

    List<Job> claim(JobKind kind, int most);

    void done(Job job);

    /** Tries again after pause, or never again if pause is null. */
    void failed(Job job, String error, Duration pause);

    /** "I'm still busy with it": a new minute from now. */
    void extend(Job job);

    List<QueueCount> counts();

    /** The highest about that is done, so for a daily job the last day. Null if there's none. */
    String lastDone(JobKind kind);

    /** Deletes jobs that were done longer ago than this. Failed ones stay: somebody must look. */
    int forgetDone(Duration age);
}
