package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.NotAllowedException;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.UsersRepository;
import org.springframework.stereotype.Service;

@Service
public class RidersService {

    private final OrdersRepository orders;
    private final UsersRepository users;
    private final Policy policy;

    public RidersService(OrdersRepository orders, UsersRepository users, Policy policy) {
        this.orders = orders;
        this.users = users;
        this.policy = policy;
    }

    public Order assign(AuthUser actor, long orderId, long riderId) {
        if (!policy.can(actor, Action.ORDER_UPDATE_STATUS)) {
            throw new NotAllowedException();
        }
        users.findById(riderId)
                .filter(user -> user.role() == Role.RIDER)
                .orElseThrow(() -> new NotARiderException(riderId));
        return orders.assignRider(orderId, riderId).orElseThrow(() -> new OrderNotFoundException(orderId));
    }
}
