package com.mamaput.mamaput.mcp;

import java.util.List;

/** The dishes, and how many fit the search in all. So the AI can tell that there are more. */
public record FoundDishes(long found, List<DishForAi> dishes) { }
