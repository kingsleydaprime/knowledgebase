package com.mamaput.mamaput.kitchen;

import java.time.Duration;
import java.time.Instant;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/** What the kitchen sees. It only reads. Whoever wants to change an order goes to the order. */
public interface Board {

    /** Every card that isn't gone. Who paid first is first. */
    List<Card> open();

    Card card(long orderId);

    /** Also those that are gone. */
    List<Card> paidSince(Instant moment);

    /** Cards that are gone for so long, and their history. */
    int forget(Duration age);

    /** We count the cards. We don't keep a sum, because a sum is wrong as soon as something is counted twice. */
    default List<DishPlates> platesSince(Instant moment) {
        Map<String, List<Card>> byDish = paidSince(moment).stream().filter(card -> !card.status().equals("cancelled"))
                .collect(Collectors.groupingBy(Card::dish));
        return byDish.entrySet().stream()
                .map(dish -> new DishPlates(dish.getKey(), plates(dish.getValue()),
                        plates(dish.getValue().stream().filter(card -> isCooked(card.status())).toList())))
                .sorted(Comparator.comparing(DishPlates::ordered).reversed().thenComparing(DishPlates::dish)).toList();
    }

    private static boolean isCooked(String status) {
        return status.equals("ready") || status.equals("collected");
    }

    private static int plates(List<Card> cards) {
        return cards.stream().mapToInt(Card::quantity).sum();
    }
}
