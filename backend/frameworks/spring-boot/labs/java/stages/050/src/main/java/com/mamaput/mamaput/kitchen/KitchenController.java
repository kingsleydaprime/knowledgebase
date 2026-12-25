package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

@Tag(name = "Kitchen")
@RestController
@RequestMapping("/kitchen")
public class KitchenController {

    private final Screens screens;

    public KitchenController(Screens screens) {
        this.screens = screens;
    }

    @Operation(summary = "The orders to cook, and then every change, for as long as you stay connected")
    @GetMapping(path = "/orders/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    @RequiresPermission(Action.ORDER_LIST_ALL)
    public ResponseEntity<SseEmitter> stream(AuthUser currentUser) {
        return ResponseEntity.ok()
                .header("X-Accel-Buffering", "no")   // tells nginx to pass each line on at once
                .body(screens.open(currentUser));
    }
}
