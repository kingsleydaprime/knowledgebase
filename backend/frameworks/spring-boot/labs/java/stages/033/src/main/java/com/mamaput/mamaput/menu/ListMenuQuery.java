package com.mamaput.mamaput.menu;

import java.util.Arrays;
import java.util.List;

public record ListMenuQuery(
        int page, int limit, Boolean available, Integer minPrice, Integer maxPrice,
        String q, List<SortSpec> sort, List<String> fields) {

    private static final List<String> SORT_FIELDS =
            List.of("name", "-name", "priceNaira", "-priceNaira", "createdAt", "-createdAt");
    private static final List<String> DISH_FIELDS =
            List.of("id", "name", "priceNaira", "available", "portionsLeft", "photo");

    public static ListMenuQuery of(int page, int limit, Boolean available, Integer minPrice,
                                   Integer maxPrice, String q, String sortText, String fieldsText) {
        if (minPrice != null && maxPrice != null && minPrice > maxPrice) {
            throw new BadListQueryException("minPrice can't be more than maxPrice");
        }
        String search = q == null ? null : q.trim();
        if (search != null && search.isEmpty()) {
            search = null;
        }
        return new ListMenuQuery(page, limit, available, minPrice, maxPrice, search,
                parseSort(sortText), parseFields(fieldsText));
    }

    private static List<SortSpec> parseSort(String text) {
        List<SortSpec> sort = splitChecked(text, SORT_FIELDS, "sort").stream()
                .map(part -> part.startsWith("-")
                        ? new SortSpec(part.substring(1), true)
                        : new SortSpec(part, false))
                .toList();
        return sort.isEmpty() ? List.of(new SortSpec("name", false)) : sort;
    }

    /** An empty list means "every field". */
    private static List<String> parseFields(String text) {
        return splitChecked(text, DISH_FIELDS, "fields");
    }

    private static List<String> splitChecked(String text, List<String> allowed, String paramName) {
        if (text == null) {
            return List.of();
        }
        List<String> parts = Arrays.stream(text.split(","))
                .map(String::trim)
                .filter(part -> !part.isEmpty())
                .toList();
        for (String part : parts) {
            if (!allowed.contains(part)) {
                throw new BadListQueryException(
                        paramName + " can only use: " + String.join(", ", allowed));
            }
        }
        return parts;
    }
}
