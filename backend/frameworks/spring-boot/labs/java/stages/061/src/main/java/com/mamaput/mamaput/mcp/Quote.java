package com.mamaput.mamaput.mcp;

/** What an order would cost. Nothing is ordered yet. */
public record Quote(String id, long dishId, String dish, int plates, int totalNaira) { }
