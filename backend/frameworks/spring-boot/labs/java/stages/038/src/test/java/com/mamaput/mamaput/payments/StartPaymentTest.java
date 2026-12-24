package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

@SpringBootTest
class StartPaymentTest {

    @Autowired
    PaymentsService payments;

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @MockitoBean
    PaymentProvider provider;

    AuthUser ada;
    Order order;

    @BeforeEach
    void adaOrders() {
        ada = testUsers.add(Role.CUSTOMER);
        order = orders.place(ada, new PlaceOrder(1, 1), UUID.randomUUID().toString());
    }

    @Test
    void asksForOurPriceInKobo() {
        when(provider.startCheckout(anyString(), anyInt(), anyString())).thenReturn("https://pay.test/abc");
        CheckoutStarted started = payments.startCheckout(ada, order.id());
        assertEquals("https://pay.test/abc", started.checkoutUrl());
        assertTrue(started.reference().startsWith("mp-" + order.id() + "-"));
        verify(provider).startCheckout(anyString(), eq(order.totalNaira() * 100), eq(started.reference()));
    }

    @Test
    void nobodyPaysForAnotherCustomersOrder() {
        AuthUser bayo = testUsers.add(Role.CUSTOMER);
        assertThrows(OrderNotFoundException.class, () -> payments.startCheckout(bayo, order.id()));
        verifyNoInteractions(provider);
    }
}
