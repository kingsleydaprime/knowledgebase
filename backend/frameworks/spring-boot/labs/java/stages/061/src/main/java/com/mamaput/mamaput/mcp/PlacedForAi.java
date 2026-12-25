package com.mamaput.mamaput.mcp;

/** An order that waits for its money. payHere is null when the payment company doesn't answer. */
public record PlacedForAi(OrderForAi order, String payHere, String next) { }
