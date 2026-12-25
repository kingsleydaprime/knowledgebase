package com.mamaput.mamaput.shared;

import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.http.converter.HttpMessageNotReadableException;
import java.util.stream.Collectors;
import com.mamaput.mamaput.menu.DishNotFoundException;
import com.mamaput.mamaput.orders.BadQuantityException;
import com.mamaput.mamaput.orders.DishUnavailableException;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.servlet.resource.NoResourceFoundException;

@RestControllerAdvice
public class ApiErrors {

    @ExceptionHandler(DishNotFoundException.class)
    public ResponseEntity<Problem> dishNotFound(DishNotFoundException ex) {
        return problem(404, "dish-not-found", "Dish not found", ex.getMessage());
    }

    @ExceptionHandler(OrderNotFoundException.class)
    public ResponseEntity<Problem> orderNotFound(OrderNotFoundException ex) {
        return problem(404, "order-not-found", "Order not found", ex.getMessage());
    }

    @ExceptionHandler(DishUnavailableException.class)
    public ResponseEntity<Problem> dishUnavailable(DishUnavailableException ex) {
        return problem(422, "dish-unavailable", "Dish unavailable", ex.getMessage());
    }

    @ExceptionHandler(BadQuantityException.class)
    public ResponseEntity<Problem> badQuantity(BadQuantityException ex) {
        return problem(422, "bad-quantity", "Bad quantity", ex.getMessage());
    }

    @ExceptionHandler(NoResourceFoundException.class)
    public ResponseEntity<Problem> noRoute(NoResourceFoundException ex) {
        return problem(404, "not-found", "Not found",
                "No route matches " + ex.getResourcePath());
    }

    @ExceptionHandler(ResponseStatusException.class)
    public ResponseEntity<Problem> fromStatus(ResponseStatusException ex) {
        int status = ex.getStatusCode().value();
        String title = ex.getReason() != null ? ex.getReason() : "Request failed";
        return problem(status, "error-" + status, title, title);
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<Problem> invalidRequest(MethodArgumentNotValidException ex) {
        String detail = ex.getBindingResult().getFieldErrors().stream()
                .map(error -> error.getField() + ": " + error.getDefaultMessage())
                .collect(Collectors.joining("; "));
        return problem(400, "invalid-request", "Invalid request", detail);
    }

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    public ResponseEntity<Problem> typeMismatch(MethodArgumentTypeMismatchException ex) {
        return problem(400, "invalid-request", "Invalid request",
                "Parameter " + ex.getName() + " has the wrong type.");
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    public ResponseEntity<Problem> unreadable(HttpMessageNotReadableException ex) {
        return problem(400, "malformed-json", "Malformed JSON",
                "The request body is not valid JSON, or a value is missing or has the wrong type.");
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<Problem> unexpected(Exception ex) {
        System.err.println("Unhandled error: " + ex);
        return problem(500, "internal-error", "Something went wrong", "Something went wrong");
    }

    private ResponseEntity<Problem> problem(int status, String code, String title, String detail) {
        Problem body = new Problem(
                "https://mamaput.example/problems/" + code, title, status, detail, code);
        return ResponseEntity.status(status)
                .contentType(MediaType.APPLICATION_PROBLEM_JSON)
                .body(body);
    }
}
