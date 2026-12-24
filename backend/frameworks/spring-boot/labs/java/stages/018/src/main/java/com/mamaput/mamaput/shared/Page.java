package com.mamaput.mamaput.shared;

import java.util.List;

public record Page<T>(List<T> items, long total) {
}
