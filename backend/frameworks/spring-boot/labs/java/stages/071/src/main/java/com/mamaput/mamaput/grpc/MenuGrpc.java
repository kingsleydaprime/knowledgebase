package com.mamaput.mamaput.grpc;

import com.mamaput.mamaput.grpc.menu.v1.DishMessage;
import com.mamaput.mamaput.grpc.menu.v1.GetDishRequest;
import com.mamaput.mamaput.grpc.menu.v1.GetDishesRequest;
import com.mamaput.mamaput.grpc.menu.v1.GetDishesResponse;
import com.mamaput.mamaput.grpc.menu.v1.MenuLookupGrpc;
import com.mamaput.mamaput.grpc.menu.v1.PortionsMessage;
import com.mamaput.mamaput.grpc.menu.v1.WatchPortionsRequest;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import io.grpc.stub.ServerCallStreamObserver;
import io.grpc.stub.StreamObserver;
import java.util.List;
import java.util.Set;
import org.springframework.stereotype.Service;

/** The menu for our own programs. They see what the kitchen sees, so ServiceGate asks each one who it is. */
@Service
public class MenuGrpc extends MenuLookupGrpc.MenuLookupImplBase {

    static final int MOST = 100;

    private final MenuService menu;
    private final PortionsWatch watch;

    public MenuGrpc(MenuService menu, PortionsWatch watch) {
        this.menu = menu;
        this.watch = watch;
    }

    @Override
    public void getDish(GetDishRequest request, StreamObserver<DishMessage> answer) {
        answer.onNext(toMessage(menu.show(request.getId())));   // if there's no such dish, GrpcErrors answers
        answer.onCompleted();
    }

    @Override
    public void getDishes(GetDishesRequest request, StreamObserver<GetDishesResponse> answer) {
        answer.onNext(GetDishesResponse.newBuilder()
                .addAllDishes(menu.showAll(checked(request.getIdsList())).values().stream()
                        .map(MenuGrpc::toMessage).toList())
                .build());
        answer.onCompleted();
    }

    @Override
    public void watchPortions(WatchPortionsRequest request, StreamObserver<PortionsMessage> answer) {
        watch.start(checked(request.getIdsList()), (ServerCallStreamObserver<PortionsMessage>) answer);
    }

    private static Set<Long> checked(List<Long> ids) {
        if (ids.size() > MOST) {
            throw new TooManyIdsException();
        }
        return Set.copyOf(ids);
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
