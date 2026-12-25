package com.mamaput.mamaput.shared;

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
