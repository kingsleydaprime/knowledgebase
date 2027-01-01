package com.mamaput.mamaput.delivery;

import com.mamaput.mamaput.delivery.News.Accepted;
import com.mamaput.mamaput.delivery.News.Arrived;
import com.mamaput.mamaput.delivery.News.Paid;
import com.mamaput.mamaput.delivery.News.PickedUp;
import com.mamaput.mamaput.delivery.News.RiderFound;
import com.mamaput.mamaput.delivery.Step.BookRider;
import com.mamaput.mamaput.delivery.Step.SetOrder;
import java.util.List;

/** The whole plan of a delivery. No database, no network and no clock: the same question always gets the same answer. */
final class Plan {

    private Plan() {
    }

    static Decision decide(Delivery now, News news) {
        return switch (news) {
            case Paid() when now.state() == State.WANTED ->
                    new Decision(State.LOOKING, 1, null, List.of(new SetOrder("awaiting_rider"), new BookRider(1)));
            case Accepted(int attempt, String id) when now.state() == State.LOOKING && attempt == now.attempt() ->
                    new Decision(State.LOOKING, attempt, id, List.of());
            case RiderFound(int attempt, String id) when now.state() == State.LOOKING && attempt == now.attempt() ->
                    new Decision(State.COMING, attempt, id, List.of(new SetOrder("pending")));
            case PickedUp(String id) when now.state() == State.COMING && id.equals(now.bookingId()) ->
                    new Decision(State.ON_THE_WAY, now.attempt(), id, List.of(new SetOrder("collected")));
            case Arrived(String id) when now.state() == State.ON_THE_WAY && id.equals(now.bookingId()) ->
                    new Decision(State.DELIVERED, now.attempt(), id, List.of());
            default -> stay(now);   // too late, twice, or about something else
        };
    }

    private static Decision stay(Delivery now) {
        return new Decision(now.state(), now.attempt(), now.bookingId(), List.of());
    }
}
