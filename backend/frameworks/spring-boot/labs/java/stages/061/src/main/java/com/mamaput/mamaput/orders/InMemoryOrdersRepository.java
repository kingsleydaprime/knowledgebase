package com.mamaput.mamaput.orders;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.Comparator;
import java.util.OptionalInt;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuRepository;
import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryOrdersRepository implements OrdersRepository {

    private final List<Order> orders = new ArrayList<>();
    private final MenuRepository menuRepository;
    private final Map<String, Long> idsByKey = new HashMap<>();
    private long nextId = 1;

    public InMemoryOrdersRepository(MenuRepository menuRepository) {
        this.menuRepository = menuRepository;
    }

    @Override
    public synchronized Optional<Order> findByKey(long customerId, String key) {
        Long orderId = idsByKey.get(customerId + " " + key);
        return orderId == null ? Optional.empty() : findById(orderId);
    }

    @Override
    public synchronized Optional<Order> placeTakingPortions(long dishId, int quantity, long customerId, String key,
                                                            Integer agreedNaira) {
        Optional<Order> already = findByKey(customerId, key);
        if (already.isPresent()) {
            return already;
        }
        Optional<Dish> found = menuRepository.findById(dishId);
        if (found.isEmpty()) {
            return Optional.empty();
        }
        Dish dish = found.get();
        if (!dish.available() || dish.portionsLeft() < quantity
                || (agreedNaira != null && dish.priceNaira() * quantity != agreedNaira)) {
            return Optional.empty();
        }
        if (pendingPlates() + quantity > KITCHEN_LIMIT) {
            throw new KitchenFullException();
        }
        menuRepository.replace(new Dish(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), dish.portionsLeft() - quantity, dish.photo()));
        Order order = new Order(nextId++, dishId, quantity,
                dish.priceNaira() * quantity, "pending", OffsetDateTime.now(), customerId, null, null);
        orders.add(order);
        idsByKey.put(customerId + " " + key, order.id());
        return Optional.of(order);
    }

    @Override
    public synchronized Optional<Order> findById(long orderId) {
        return orders.stream().filter(order -> order.id() == orderId).findFirst();
    }

    @Override
    public synchronized Optional<Order> updateStatus(long orderId, String status) {
        for (int i = 0; i < orders.size(); i++) {
            Order current = orders.get(i);
            if (current.id() == orderId) {
                Order updated = new Order(current.id(), current.dishId(), current.quantity(),
                        current.totalNaira(), status, current.createdAt(), current.customerId(), current.paidAt(),
                        current.riderId());
                orders.set(i, updated);
                return Optional.of(updated);
            }
        }
        return Optional.empty();
    }

    @Override
    public synchronized Optional<Order> assignRider(long orderId, long riderId) {
        for (int i = 0; i < orders.size(); i++) {
            Order old = orders.get(i);
            if (old.id() == orderId) {
                orders.set(i, new Order(orderId, old.dishId(), old.quantity(), old.totalNaira(), old.status(),
                        old.createdAt(), old.customerId(), old.paidAt(), riderId));
                return Optional.of(orders.get(i));
            }
        }
        return Optional.empty();
    }

    @Override
    public synchronized Optional<Order> findByIdForUpdate(long orderId) {
        return findById(orderId);
    }

    @Override
    public synchronized OptionalInt adjustPortions(long dishId, int delta) {
        Optional<Dish> found = menuRepository.findById(dishId);
        if (found.isEmpty()) {
            return OptionalInt.empty();
        }
        Dish dish = found.get();
        if (dish.portionsLeft() < delta || (!dish.available() && delta > 0)) {
            return OptionalInt.empty();
        }
        menuRepository.replace(new Dish(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), dish.portionsLeft() - delta, dish.photo()));
        return OptionalInt.of(dish.priceNaira());
    }

    @Override
    public synchronized boolean setQuantity(long orderId, int quantity, int totalNaira) {
        for (int i = 0; i < orders.size(); i++) {
            Order current = orders.get(i);
            if (current.id() == orderId) {
                orders.set(i, new Order(current.id(), current.dishId(), quantity,
                        totalNaira, current.status(), current.createdAt(), current.customerId(), current.paidAt(),
                        current.riderId()));
                return true;
            }
        }
        return false;
    }

    @Override
    public synchronized boolean markPaid(long orderId, int paidNaira) {
        for (int i = 0; i < orders.size(); i++) {
            Order old = orders.get(i);
            if (old.id() == orderId && old.paidAt() == null && !old.status().equals("cancelled")
                    && old.totalNaira() == paidNaira) {
                orders.set(i, new Order(orderId, old.dishId(), old.quantity(), paidNaira, old.status(),
                        old.createdAt(), old.customerId(), OffsetDateTime.now(), old.riderId()));
                return true;
            }
        }
        return false;
    }

    @Override
    public synchronized DayTotal totalOn(LocalDate day) {
        List<Order> paid = orders.stream().filter(order -> order.paidAt() != null && order.paidAt()
                .atZoneSameInstant(ZoneId.of("Africa/Lagos")).toLocalDate().equals(day)).toList();
        return new DayTotal(paid.size(), paid.stream().mapToLong(Order::totalNaira).sum());
    }

    @Override
    public synchronized List<Order> unpaidSince(Instant moment) {
        return orders.stream().filter(order -> order.status().equals("pending") && order.paidAt() == null
                && order.createdAt().toInstant().isBefore(moment)).limit(100).toList();
    }

    @Override
    public synchronized List<Order> toCook() {
        return orders.stream()
                .filter(order -> order.status().equals("pending") && order.paidAt() != null)
                .sorted(Comparator.comparing(Order::paidAt).thenComparing(Order::id))
                .toList();
    }

    @Override
    public synchronized KitchenSummary summary() {
        ZoneId lagos = ZoneId.of("Africa/Lagos");
        LocalDate today = LocalDate.now(lagos);
        long pendingOrders = 0;
        long pendingPlates = 0;
        long takingsNaira = 0;
        for (Order order : orders) {
            if (order.status().equals("pending")) {
                pendingOrders++;
                pendingPlates += order.quantity();
            }
            if (order.paidAt() != null && order.paidAt().atZoneSameInstant(lagos).toLocalDate().equals(today)) {
                takingsNaira += order.totalNaira();
            }
        }
        List<DishStock> dishes = menuRepository.list().stream()
                .filter(Dish::available)
                .sorted(Comparator.comparing(Dish::name))
                .map(dish -> new DishStock(dish.name(), dish.portionsLeft()))
                .toList();
        return new KitchenSummary(pendingOrders, pendingPlates, takingsNaira, dishes);
    }

    @Override
    public synchronized long pendingPlates() {
        return orders.stream()
                .filter(order -> order.status().equals("pending"))
                .mapToLong(Order::quantity)
                .sum();
    }

    @Override
    public synchronized CursorPage listOldestFirst(ListOrdersQuery query, Long customerId) {
        List<Order> rows = orders.stream()
                .filter(order -> customerId == null || customerId.equals(order.customerId()))
                .filter(order -> query.status() == null || order.status().equals(query.status()))
                .filter(order -> query.after() == null || isAfter(order, query.after()))
                .sorted(Comparator.comparing(Order::createdAt).thenComparing(Order::id))
                .limit(query.limit() + 1)
                .toList();
        if (rows.size() <= query.limit()) {
            return new CursorPage(rows, null);
        }
        Order last = rows.get(query.limit() - 1);
        return new CursorPage(rows.subList(0, query.limit()), new OrderCursor(last.createdAt(), last.id()));
    }

    private static boolean isAfter(Order order, OrderCursor cursor) {
        int byTime = order.createdAt().compareTo(cursor.t());
        return byTime > 0 || (byTime == 0 && order.id() > cursor.id());
    }

    @Override
    public synchronized List<Order> newestOf(long customerId, int most) {
        return orders.stream()
                .filter(order -> Long.valueOf(customerId).equals(order.customerId()))
                .sorted(Comparator.comparing(Order::createdAt).thenComparing(Order::id).reversed())
                .limit(most)
                .toList();
    }
}
