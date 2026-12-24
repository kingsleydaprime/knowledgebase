package com.mamaput.mamaput.shared;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.util.Map;

@JsonInclude(JsonInclude.Include.NON_NULL)
public record Envelope<T>(T data, Map<String, Object> meta) {
}
