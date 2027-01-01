package com.mamaput.mamaput.delivery;

import com.mamaput.mamaput.delivery.News.Accepted;
import com.mamaput.mamaput.delivery.News.Arrived;
import com.mamaput.mamaput.delivery.News.NoAnswer;
import com.mamaput.mamaput.delivery.News.NoRider;
import com.mamaput.mamaput.delivery.News.NotWanted;
import com.mamaput.mamaput.delivery.News.Paid;
import com.mamaput.mamaput.delivery.News.PickedUp;
import com.mamaput.mamaput.delivery.News.RiderFound;
import com.mamaput.mamaput.delivery.Step.BookRider;
import com.mamaput.mamaput.delivery.Step.CancelBooking;
import com.mamaput.mamaput.delivery.Step.GiveBack;
import com.mamaput.mamaput.delivery.Step.SetOrder;
import java.util.ArrayList;
import java.util.List;

/** The whole plan of a delivery. No database, no network and no clock: the same question always gets the same answer. */
final class Plan {

    static final int MOST_ATTEMPTS = 2;

    private Plan() {
    }

    static Decision decide(Delivery now, News news) {
        return switch (news) {
            // A rider that we don't need (any more) must not come, wherever we are now.
            case Accepted(int attempt, String id) when !isOurs(now, attempt, id) -> stay(now, new CancelBooking(id));
            case RiderFound(int attempt, String id) when !isOurs(now, attempt, id) -> stay(now, new CancelBooking(id));

            case Paid() when now.state() == State.WANTED ->
                    new Decision(State.LOOKING, 1, null, List.of(new SetOrder("awaiting_rider"), new BookRider(1)));
            case Accepted(int attempt, String id) when now.state() == State.LOOKING ->
                    new Decision(State.LOOKING, attempt, id, List.of());
            case RiderFound(int attempt, String id) when now.state() == State.LOOKING ->
                    new Decision(State.COMING, attempt, id, List.of(new SetOrder("pending")));
            case PickedUp(String id) when now.state() == State.COMING && id.equals(now.bookingId()) ->
                    new Decision(State.ON_THE_WAY, now.attempt(), id, List.of(new SetOrder("collected")));
            case Arrived(String id) when now.state() == State.ON_THE_WAY && id.equals(now.bookingId()) ->
                    new Decision(State.DELIVERED, now.attempt(), id, List.of());

            case NoRider(int attempt) when now.state() == State.LOOKING && attempt == now.attempt() -> onceMore(now);
            case NoAnswer(int attempt) when now.state() == State.LOOKING && attempt == now.attempt() -> onceMore(now);
            case NotWanted() when now.state() == State.LOOKING -> undo(now, "customer-cancelled");
            default -> stay(now);   // too late, twice, or about something else
        };
    }

    private static boolean isOurs(Delivery now, int attempt, String bookingId) {
        return now.state() != State.CANCELLED && attempt == now.attempt()
                && (now.bookingId() == null || now.bookingId().equals(bookingId));
    }

    private static Decision onceMore(Delivery now) {
        if (now.attempt() == MOST_ATTEMPTS) {
            return undo(now, "no-rider");
        }
        List<Step> steps = letGo(now);
        steps.add(new BookRider(now.attempt() + 1));
        return new Decision(State.LOOKING, now.attempt() + 1, null, steps);
    }

    /** Backwards: the last thing that we did is the first one that we undo. */
    private static Decision undo(Delivery now, String reason) {
        List<Step> steps = letGo(now);
        steps.add(new GiveBack(reason));
        return new Decision(State.CANCELLED, now.attempt(), now.bookingId(), steps);
    }

    /** They may still find a rider for this booking tomorrow. So we don't only forget it, we cancel it. */
    private static List<Step> letGo(Delivery now) {
        return now.bookingId() == null ? new ArrayList<>() : new ArrayList<>(List.of(new CancelBooking(now.bookingId())));
    }

    private static Decision stay(Delivery now, Step... steps) {
        return new Decision(now.state(), now.attempt(), now.bookingId(), List.of(steps));
    }
}
