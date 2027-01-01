package com.mamaput.mamaput.delivery;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.delivery.Step.BookRider;
import com.mamaput.mamaput.delivery.Step.CancelBooking;
import com.mamaput.mamaput.delivery.Step.GiveBack;
import com.mamaput.mamaput.delivery.Step.SetOrder;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import org.junit.jupiter.api.Test;

/** 100,000 days with news in any order, twice, too late, or not at all. Some things must be true after each of them. */
class ManyDaysTest {

    private static News any(Random dice) {
        int attempt = 1 + dice.nextInt(2);
        String booking = "ok-" + attempt;   // each attempt has a booking of its own
        return switch (dice.nextInt(9)) {
            case 0 -> new News.Paid();
            case 1 -> new News.Accepted(attempt, booking);
            case 2, 3 -> new News.RiderFound(attempt, booking);
            case 4 -> new News.PickedUp(booking);
            case 5 -> new News.Arrived(booking);
            case 6 -> new News.NoRider(attempt);
            case 7 -> new News.NoAnswer(attempt);
            default -> new News.NotWanted();
        };
    }

    @Test
    void whateverHappensNobodyIsCheated() {
        int[] ends = new int[State.values().length];
        for (int seed = 0; seed < 100_000; seed++) {
            Random dice = new Random(seed);
            Delivery now = new Delivery(42, "3 Akoka Road", State.WANTED, 1, null);
            List<News> day = new ArrayList<>(List.of(new News.Paid()));
            for (int i = dice.nextInt(14); i > 0; i--) {
                day.add(any(dice));
            }
            List<Step> steps = new ArrayList<>();
            for (News news : day) {
                Decision decision = Plan.decide(now, news);
                steps.addAll(decision.steps());
                now = new Delivery(42, now.address(), decision.state(), decision.attempt(), decision.bookingId());
            }
            ends[now.state().ordinal()]++;
            String what = "day " + seed + ": " + day + " -> " + now + " " + steps;
            long moneyBack = steps.stream().filter(GiveBack.class::isInstance).count();
            assertEquals(now.state() == State.CANCELLED ? 1 : 0, moneyBack, what);
            assertTrue(moneyBack == 0 || !steps.contains(new SetOrder("pending")), () -> "cooked and paid back, " + what);
            assertTrue(steps.stream().filter(BookRider.class::isInstance).count() <= 2, what);
            for (News news : day) {   // each rider who said yes is the one who comes, or was sent away
                if (news instanceof News.RiderFound(int attempt, String id)) {
                    boolean comes = now.state() != State.CANCELLED && id.equals(now.bookingId());
                    assertTrue(comes || steps.contains(new CancelBooking(id)), () -> "a rider too many, " + what);
                }
            }
        }
        for (State state : List.of(State.LOOKING, State.COMING, State.ON_THE_WAY, State.DELIVERED, State.CANCELLED)) {
            assertTrue(ends[state.ordinal()] > 100, "we've hardly ever seen " + state);   // or this test would say little
        }
    }
}
