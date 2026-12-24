package com.mamaput.mamaput.orders;

public class BadQuantityException extends RuntimeException {

    public BadQuantityException() {
        super("Quantity must be between 1 and 20");
    }
}
