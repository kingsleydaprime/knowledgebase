package com.mamaput.mamaput.delivery;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryDeliveriesRepository implements DeliveriesRepository {

    private final Map<Long, Delivery> deliveries = new ConcurrentHashMap<>();
    private final Map<Long, List<String>> diaries = new ConcurrentHashMap<>();

    @Override
    public void want(long orderId, String address) {
        deliveries.put(orderId, new Delivery(orderId, address, State.WANTED, 1, null));
    }

    @Override
    public Optional<Delivery> find(long orderId) {
        return Optional.ofNullable(deliveries.get(orderId));
    }

    @Override
    public void save(long orderId, Decision decision) {
        deliveries.computeIfPresent(orderId, (id, old) ->
                new Delivery(id, old.address(), decision.state(), decision.attempt(), decision.bookingId()));
    }

    @Override
    public void writeDown(long orderId, News news, State from, State to) {
        diaries.computeIfAbsent(orderId, id -> new ArrayList<>()).add(news + ": " + from + " -> " + to);
    }

    @Override
    public List<String> diary(long orderId) {
        return List.copyOf(diaries.getOrDefault(orderId, List.of()));
    }
}
