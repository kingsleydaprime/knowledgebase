package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.EnumSet;
import java.util.Set;
import java.util.stream.Collectors;
import org.junit.jupiter.api.Test;

class PolicyTest {

    private final Policy policy = new Policy();

    /** Everything a role may do when it asks about nobody's order in particular. */
    private Set<Action> allowed(Role role) {
        return EnumSet.allOf(Action.class).stream()
                .filter(action -> policy.can(new AuthUser(1, role), action))
                .collect(Collectors.toSet());
    }

    @Test
    void matchesTheTableWeAgreedWithMama() {
        assertEquals(Set.of(Action.ORDER_PLACE, Action.ORDER_LIST), allowed(Role.CUSTOMER));
        assertEquals(allowed(Role.CUSTOMER), allowed(Role.RIDER));   // a rider can be hungry, too
        assertEquals(EnumSet.complementOf(EnumSet.of(Action.USER_CHANGE_ROLE)), allowed(Role.STAFF));
        assertEquals(EnumSet.allOf(Action.class), allowed(Role.ADMIN));
    }

    @Test
    void customersReadOnlyTheirOwnOrders() {
        AuthUser ada = new AuthUser(1, Role.CUSTOMER);
        assertTrue(policy.can(ada, Action.ORDER_READ, 1L));
        assertFalse(policy.can(ada, Action.ORDER_READ, 2L));
        assertFalse(policy.can(ada, Action.ORDER_READ, null));   // an old order that belongs to nobody
    }
}
