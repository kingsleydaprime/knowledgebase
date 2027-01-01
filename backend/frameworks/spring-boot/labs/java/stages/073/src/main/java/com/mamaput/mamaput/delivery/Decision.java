package com.mamaput.mamaput.delivery;

import java.util.List;

/** Where we are now, and what has to be done for it. */
public record Decision(State state, int attempt, String bookingId, List<Step> steps) {
}
