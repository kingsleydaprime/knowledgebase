package com.mamaput.mamaput.jobs;

/** lateSeconds: how long the oldest of them has been due. 0 if none is late. */
public record QueueCount(String kind, String status, long count, long lateSeconds) {
}
