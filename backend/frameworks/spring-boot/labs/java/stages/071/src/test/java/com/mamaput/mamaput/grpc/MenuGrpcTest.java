package com.mamaput.mamaput.grpc;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;

import com.mamaput.mamaput.grpc.menu.v1.DishMessage;
import com.mamaput.mamaput.grpc.menu.v1.GetDishRequest;
import com.mamaput.mamaput.grpc.menu.v1.GetDishesRequest;
import com.mamaput.mamaput.grpc.menu.v1.MenuLookupGrpc;
import com.mamaput.mamaput.menu.MenuRepository;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import io.grpc.Status;
import io.grpc.StatusRuntimeException;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;
import java.util.stream.LongStream;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.grpc.server.lifecycle.GrpcServerLifecycle;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

/** Calls the menu over a real connection, like another program does. */
@SpringBootTest
class MenuGrpcTest {

    @DynamicPropertySource
    static void callers(DynamicPropertyRegistry settings) {
        settings.add("mama.put.callers-folder", TestCaller.FOLDER::toString);
    }

    @Autowired
    GrpcServerLifecycle server;

    @MockitoSpyBean
    MenuRepository repository;

    ManagedChannel channel;
    MenuLookupGrpc.MenuLookupBlockingStub menu;

    @BeforeEach
    void connect() {
        channel = ManagedChannelBuilder.forAddress("127.0.0.1", server.getPort()).usePlaintext()
                .intercept(TestCaller.as("notifications")).build();
        menu = MenuLookupGrpc.newBlockingStub(channel);
    }

    @AfterEach
    void hangUp() {
        channel.shutdownNow();
    }

    @Test
    void oneDish() {
        DishMessage jollof = menu.getDish(GetDishRequest.newBuilder().setId(1).build());
        assertEquals("Jollof rice", jollof.getName());
        assertEquals(150_000, jollof.getPriceKobo());
        assertEquals(40, jollof.getPortionsLeft());
        assertFalse(jollof.hasPhoto());
    }

    @Test
    void noSuchDish() {
        Status status = assertThrows(StatusRuntimeException.class,
                () -> menu.getDish(GetDishRequest.newBuilder().setId(999).build())).getStatus();
        assertEquals(Status.Code.NOT_FOUND, status.getCode());
        assertEquals("Dish 999 was not found.", status.getDescription());
    }

    @Test
    void manyDishesWithOneQuery() {
        Map<Long, String> names = menu.getDishes(GetDishesRequest.newBuilder()
                        .addIds(2).addIds(999).addIds(1).addIds(2).build()).getDishesList().stream()
                .collect(Collectors.toMap(DishMessage::getId, DishMessage::getName));
        assertEquals(Map.of(1L, "Jollof rice", 2L, "Beans and plantain"), names);
        verify(repository).findByIds(Set.of(1L, 2L, 999L));
        verify(repository, never()).findById(anyLong());
    }

    @Test
    void notMoreThanAHundred() {
        GetDishesRequest tooMany = GetDishesRequest.newBuilder()
                .addAllIds(LongStream.rangeClosed(1, 101).boxed().toList()).build();
        assertEquals(Status.Code.INVALID_ARGUMENT, assertThrows(StatusRuntimeException.class,
                () -> menu.getDishes(tooMany)).getStatus().getCode());
        verify(repository, never()).findByIds(any());
    }
}
