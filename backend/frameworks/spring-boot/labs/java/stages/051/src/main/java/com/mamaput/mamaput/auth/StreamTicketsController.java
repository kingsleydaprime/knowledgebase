package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Streams")
@RestController
public class StreamTicketsController {

    private final StreamTickets tickets;

    public StreamTicketsController(StreamTickets tickets) {
        this.tickets = tickets;
    }

    @Operation(summary = "A ticket for a browser, which can't send a token when it opens a stream")
    @PostMapping("/stream-tickets")
    @ResponseStatus(HttpStatus.CREATED)
    @RequiresLogin
    public Envelope<TicketView> give(AuthUser currentUser, @Valid @RequestBody TicketRequest input) {
        String ticket = tickets.give(currentUser.id(), input.path());
        return new Envelope<>(new TicketView(ticket, StreamTickets.GOOD_FOR.toSeconds()), null);
    }
}
