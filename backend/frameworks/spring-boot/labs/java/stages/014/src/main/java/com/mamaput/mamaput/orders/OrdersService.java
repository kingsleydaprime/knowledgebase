package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import org.springframework.stereotype.Service;

@Service
public class OrdersService {

    private final OrdersRepository ordersRepository;
    private final MenuService menuService;

    public OrdersService(OrdersRepository ordersRepository, MenuService menuService) {
        this.ordersRepository = ordersRepository;
        this.menuService = menuService;
    }

    public Order place(PlaceOrder input) {
        if (input.quantity() < 1 || input.quantity() > 20) {
            throw new BadQuantityException();
        }
        Dish dish = menuService.getOrThrow(input.dishId());
        if (!dish.available()) {
            throw new DishUnavailableException();
        }
        return ordersRepository.placeTakingPortions(input.dishId(), input.quantity())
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
}
