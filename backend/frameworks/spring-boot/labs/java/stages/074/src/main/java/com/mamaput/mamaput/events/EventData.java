package com.mamaput.mamaput.events;

/** What an event says. Other programs read this. So: add a field if you like, but never rename or remove one. */
public sealed interface EventData {

    String type();

    int version();

    record OrderPaid(long orderId, Long customerId, long dishId, int plates, int totalNaira) implements EventData {

        @Override
        public String type() {
            return "order.paid";
        }

        @Override
        public int version() {
            return 1;
        }
    }

    record OrderReady(long orderId, Long customerId, long dishId) implements EventData {

        @Override
        public String type() {
            return "order.ready";
        }

        @Override
        public int version() {
            return 1;
        }
    }

    record OrderCollected(long orderId, Long customerId) implements EventData {

        @Override
        public String type() {
            return "order.collected";
        }

        @Override
        public int version() {
            return 1;
        }
    }

    /** reason is one word for programs: "no-rider" or "customer-cancelled". */
    record OrderCancelled(long orderId, Long customerId, String reason) implements EventData {
        @Override
        public String type() {
            return "order.cancelled";
        }

        @Override
        public int version() {
            return 1;
        }
    }
}
