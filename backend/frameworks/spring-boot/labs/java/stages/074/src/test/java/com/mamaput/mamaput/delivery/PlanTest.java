package com.mamaput.mamaput.delivery;

import static org.junit.jupiter.api.Assertions.assertEquals;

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
import java.util.List;
import org.junit.jupiter.api.Test;

/** The whole plan, without a database: where we are, what happens, and what we do. */
class PlanTest {

    static Delivery at(State state, int attempt, String bookingId) {
        return new Delivery(42, "3 Akoka Road", state, attempt, bookingId);
    }

    static void check(Delivery now, News news, State then, int attempt, String bookingId, Step... steps) {
        assertEquals(new Decision(then, attempt, bookingId, List.of(steps)), Plan.decide(now, news), now + " and " + news);
    }

    static void nothing(Delivery now, News news) {
        check(now, news, now.state(), now.attempt(), now.bookingId());
    }

    @Test
    void aGoodDay() {
        check(at(State.WANTED, 1, null), new Paid(), State.LOOKING, 1, null, new SetOrder("awaiting_rider"), new BookRider(1));
        check(at(State.LOOKING, 1, null), new Accepted(1, "ok-1"), State.LOOKING, 1, "ok-1");
        check(at(State.LOOKING, 1, "ok-1"), new RiderFound(1, "ok-1"), State.COMING, 1, "ok-1", new SetOrder("pending"));
        check(at(State.COMING, 1, "ok-1"), new PickedUp("ok-1"), State.ON_THE_WAY, 1, "ok-1", new SetOrder("collected"));
        check(at(State.ON_THE_WAY, 1, "ok-1"), new Arrived("ok-1"), State.DELIVERED, 1, "ok-1");
    }

    /** Their news can be faster than their answer. */
    @Test
    void aRiderBeforeWeKnowTheNumber() {
        check(at(State.LOOKING, 1, null), new RiderFound(1, "ok-1"), State.COMING, 1, "ok-1", new SetOrder("pending"));
        nothing(at(State.COMING, 1, "ok-1"), new Accepted(1, "ok-1"));
    }

    @Test
    void theSameNewsTwiceChangesNothing() {
        nothing(at(State.LOOKING, 1, null), new Paid());
        nothing(at(State.COMING, 1, "ok-1"), new RiderFound(1, "ok-1"));
        nothing(at(State.ON_THE_WAY, 1, "ok-1"), new PickedUp("ok-1"));
        nothing(at(State.DELIVERED, 1, "ok-1"), new Arrived("ok-1"));
    }

    @Test
    void newsThatDoesNotFitChangesNothing() {
        nothing(at(State.LOOKING, 1, "ok-1"), new PickedUp("ok-1"));
        nothing(at(State.COMING, 1, "ok-1"), new Arrived("ok-1"));
        nothing(at(State.COMING, 1, "ok-1"), new PickedUp("ok-2"));
        nothing(at(State.ON_THE_WAY, 1, "ok-1"), new Arrived("ok-2"));
    }

    @Test
    void aSecondTry() {
        for (News bad : List.of(new NoRider(1), new NoAnswer(1))) {
            check(at(State.LOOKING, 1, "ok-1"), bad, State.LOOKING, 2, null, new CancelBooking("ok-1"), new BookRider(2));
            check(at(State.LOOKING, 1, null), bad, State.LOOKING, 2, null, new BookRider(2));
            nothing(at(State.LOOKING, 2, "ok-2"), bad);   // about the first attempt, but we're at the second one
            nothing(at(State.COMING, 1, "ok-1"), bad);
        }
    }

    @Test
    void afterTheSecondOneWeUndoEverything() {
        for (News bad : List.of(new NoRider(2), new NoAnswer(2))) {
            check(at(State.LOOKING, 2, "ok-2"), bad, State.CANCELLED, 2, "ok-2", new CancelBooking("ok-2"), new GiveBack("no-rider"));
            check(at(State.LOOKING, 2, null), bad, State.CANCELLED, 2, null, new GiveBack("no-rider"));
            nothing(at(State.CANCELLED, 2, "ok-2"), bad);
        }
    }

    @Test
    void theCustomerCanStopItUntilSomebodyCooks() {
        check(at(State.LOOKING, 1, "ok-1"), new NotWanted(), State.CANCELLED, 1, "ok-1", new CancelBooking("ok-1"), new GiveBack("customer-cancelled"));
        for (State late : List.of(State.WANTED, State.COMING, State.ON_THE_WAY, State.DELIVERED, State.CANCELLED)) {
            nothing(at(late, 1, "ok-1"), new NotWanted());
        }
    }

    /** Wherever we are: a rider that isn't ours must not come. */
    @Test
    void aRiderThatNobodyNeedsIsSentAway() {
        for (State state : List.of(State.LOOKING, State.COMING, State.ON_THE_WAY, State.DELIVERED)) {
            for (News late : List.of(new Accepted(1, "ok-1"), new RiderFound(1, "ok-1"))) {
                check(at(state, 2, "ok-2"), late, state, 2, "ok-2", new CancelBooking("ok-1"));
            }
        }
        for (News late : List.of(new Accepted(2, "ok-2"), new RiderFound(2, "ok-2"))) {
            check(at(State.CANCELLED, 2, "ok-2"), late, State.CANCELLED, 2, "ok-2", new CancelBooking("ok-2"));
            check(at(State.CANCELLED, 2, null), late, State.CANCELLED, 2, null, new CancelBooking("ok-2"));
        }
    }
}
