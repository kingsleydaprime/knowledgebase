package com.mamaput.mamaput.chat;

/** This person is writing something. It's not kept anywhere, because in a few seconds it's worth nothing. */
public record Typing(long orderId, long userId) {
}
