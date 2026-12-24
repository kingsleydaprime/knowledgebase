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
        int totalNaira = dish.priceNaira() * input.quantity();
        return ordersRepository.create(input.dishId(), input.quantity(), totalNaira);
    }

    public Order getOrThrow(long orderId) {
        return ordersRepository.findById(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    public Order changeStatus(long orderId, String status) {
        Order current = getOrThrow(orderId);
        Order updated = new Order(current.id(), current.dishId(), current.quantity(),
                current.totalNaira(), status);
        ordersRepository.replace(updated);
        return updated;
    }
}
