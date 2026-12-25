package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.auth.RequiresPermission;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

@Tag(name = "Streams")
@RestController
public class StreamsController {

    private final Screens screens;

    public StreamsController(Screens screens) {
        this.screens = screens;
    }

    @Operation(summary = "The orders to cook, and then every change, for as long as you stay connected")
    @GetMapping(path = "/kitchen/orders/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    @RequiresPermission(Action.ORDER_LIST_ALL)
    public ResponseEntity<SseEmitter> streamAll(AuthUser currentUser) {
        return stream(screens.openKitchen(currentUser));
    }

    @Operation(summary = "One order, and then every change of it")
    @GetMapping(path = "/orders/{orderId}/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    @RequiresLogin
    public ResponseEntity<SseEmitter> streamOne(AuthUser currentUser, @PathVariable long orderId) {
        return stream(screens.openOrder(currentUser, orderId));
    }

    private static ResponseEntity<SseEmitter> stream(SseEmitter emitter) {
        return ResponseEntity.ok()
                .header("X-Accel-Buffering", "no")   // tells nginx to pass each line on at once
                .body(emitter);
    }
}
