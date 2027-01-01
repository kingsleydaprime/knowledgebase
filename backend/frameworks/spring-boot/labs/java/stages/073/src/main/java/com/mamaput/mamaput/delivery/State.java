package com.mamaput.mamaput.delivery;

public enum State {
    WANTED,       // not paid yet
    LOOKING,      // paid, and we want a rider
    COMING,       // there is one, and the kitchen cooks
    ON_THE_WAY,   // the rider has the food
    DELIVERED,
    CANCELLED
}
