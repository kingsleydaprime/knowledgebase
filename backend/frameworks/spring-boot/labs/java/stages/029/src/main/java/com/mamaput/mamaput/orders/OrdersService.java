package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.shared.Transactions;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.annotation.Isolation;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import org.springframework.stereotype.Service;

@Service
public class OrdersService {

    private final OrdersRepository ordersRepository;
    private final MenuService menuService;
    private final Transactions transactions;

    public OrdersService(OrdersRepository ordersRepository, MenuService menuService,
                         Transactions transactions) {
        this.ordersRepository = ordersRepository;
        this.menuService = menuService;
        this.transactions = transactions;
    }

    public Order place(AuthUser actor, PlaceOrder input) {
        if (input.quantity() < 1 || input.quantity() > 20) {
            throw new BadQuantityException();
        }
        Dish dish = menuService.getOrThrow(input.dishId());
        if (!dish.available()) {
            throw new DishUnavailableException();
        }
        return ordersRepository.placeTakingPortions(input.dishId(), input.quantity(), actor.id())
                .orElseThrow(() -> new NotEnoughPortionsException(dish.name(), input.quantity()));
    }

    public Order getOrThrow(long orderId) {
        return ordersRepository.findById(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    public Order changeStatus(long orderId, String status) {
        return ordersRepository.updateStatus(orderId, status)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    public Order changeQuantity(long orderId, int quantity) {
        if (quantity < 1 || quantity > 20) {
            throw new BadQuantityException();
        }
        try {
            return transactions.inSerializable(() -> {
                Order order = ordersRepository.findByIdForUpdate(orderId)
                        .orElseThrow(() -> new OrderNotFoundException(orderId));
                if (!"pending".equals(order.status())) {
                    throw new OrderNotPendingException();
                }
                int delta = quantity - order.quantity();
                if (delta == 0) {
                    return order;
                }
                if (delta > 0 && ordersRepository.pendingPlates() + delta > OrdersRepository.KITCHEN_LIMIT) {
                    throw new KitchenFullException();
                }
                int priceNaira = ordersRepository.adjustPortions(order.dishId(), delta)
                        .orElseThrow(() -> new NotEnoughPortionsException(
                                menuService.getOrThrow(order.dishId()).name(), quantity));
                ordersRepository.setQuantity(orderId, quantity, priceNaira * quantity);
                return new Order(orderId, order.dishId(), quantity, priceNaira * quantity,
                        order.status(), order.createdAt(), order.customerId());
            });
        } catch (RuntimeException ex) {
            if ("40001".equals(Transactions.sqlStateOf(ex))) {
                throw new BusyTryAgainException();
            }
            throw ex;
        }
    }

    @Transactional(isolation = Isolation.REPEATABLE_READ, readOnly = true)
    public KitchenSummary summary() {
        return ordersRepository.summary();
    }

    public CursorPage listOldestFirst(ListOrdersQuery query) {
        return ordersRepository.listOldestFirst(query);
    }
}
