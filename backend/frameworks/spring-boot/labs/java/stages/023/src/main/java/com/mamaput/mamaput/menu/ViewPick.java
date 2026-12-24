package com.mamaput.mamaput.menu;

import tools.jackson.databind.ObjectMapper;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class ViewPick {

    private static final ObjectMapper MAPPER = new ObjectMapper();

    private ViewPick() {
    }

    public static Object pick(Object view, List<String> fields) {
        if (fields.isEmpty()) {
            return view;
        }
        Map<?, ?> presented = MAPPER.convertValue(view, Map.class);
        Map<String, Object> picked = new LinkedHashMap<>();
        picked.put("id", presented.get("id"));
        for (String field : fields) {
            if (presented.containsKey(field)) {
                picked.put(field, presented.get(field));
            }
        }
        return picked;
    }
}
