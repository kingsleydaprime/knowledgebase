package com.mamaput.mamaput.grpc;

import com.mamaput.mamaput.grpc.menu.v1.DishMessage;
import com.mamaput.mamaput.grpc.menu.v1.GetDishRequest;
import com.mamaput.mamaput.grpc.menu.v1.GetDishesRequest;
import com.mamaput.mamaput.grpc.menu.v1.GetDishesResponse;
import com.mamaput.mamaput.grpc.menu.v1.MenuLookupGrpc;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.DishNotFoundException;
import com.mamaput.mamaput.menu.MenuService;
import io.grpc.Status;
import io.grpc.stub.StreamObserver;
import java.util.Set;
import org.springframework.stereotype.Service;

/** The menu for our own programs. They see what the kitchen sees, so nobody else may reach this port. */
@Service
public class MenuGrpc extends MenuLookupGrpc.MenuLookupImplBase {

    private static final int MOST = 100;

    private final MenuService menu;

    public MenuGrpc(MenuService menu) {
        this.menu = menu;
    }

    @Override
    public void getDish(GetDishRequest request, StreamObserver<DishMessage> answer) {
        try {
            answer.onNext(toMessage(menu.show(request.getId())));
            answer.onCompleted();
        } catch (DishNotFoundException ex) {
            answer.onError(Status.NOT_FOUND.withDescription(ex.getMessage()).asException());
        }
    }

    @Override
    public void getDishes(GetDishesRequest request, StreamObserver<GetDishesResponse> answer) {
        if (request.getIdsCount() > MOST) {
            answer.onError(Status.INVALID_ARGUMENT.withDescription("At most 100 ids in one call.").asException());
            return;
        }
        answer.onNext(GetDishesResponse.newBuilder()
                .addAllDishes(menu.showAll(Set.copyOf(request.getIdsList())).values().stream()
                        .map(MenuGrpc::toMessage).toList())
                .build());
        answer.onCompleted();
    }

    private static DishMessage toMessage(Dish dish) {
        DishMessage.Builder message = DishMessage.newBuilder()
                .setId(dish.id())
                .setName(dish.name())
                .setPriceKobo(dish.priceNaira() * 100L)
                .setAvailable(dish.available())
                .setPortionsLeft(dish.portionsLeft());
        if (dish.photo() != null) {
            message.setPhoto("/photos/" + dish.photo());
        }
        return message.build();
    }
}
