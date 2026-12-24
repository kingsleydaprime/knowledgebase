package com.mamaput.mamaput.menu;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;

public record RestockItem(long dishId, @Min(-200) @Max(200) int add) {
}
