package com.mamaput.mamaput.links;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.util.Optional;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

/** For people with a phone in their hand, so its errors are small pages and not JSON. */
@Tag(name = "Short links")
@RestController
public class FollowLinkController {

    private final LinksService linksService;
    private final Clock clock;

    public FollowLinkController(LinksService linksService, Clock clock) {
        this.linksService = linksService;
        this.clock = clock;
    }

    @Operation(summary = "Go where the short link leads")
    @GetMapping("/l/{code}")
    public ResponseEntity<String> follow(@PathVariable String code) {
        Optional<Link> link = linksService.click(code);
        if (link.isEmpty()) {
            return page(HttpStatus.NOT_FOUND, "We don't know this link. Is there a typing mistake in it?");
        }
        if (link.get().hasEnded(clock.instant())) {
            return page(HttpStatus.GONE, "This special is over.");
        }
        // 302 and not 301: the phone must ask us every time.
        return ResponseEntity.status(HttpStatus.FOUND).location(URI.create(link.get().url())).build();
    }

    private static ResponseEntity<String> page(HttpStatus status, String text) {
        return ResponseEntity.status(status)
                .contentType(new MediaType(MediaType.TEXT_HTML, StandardCharsets.UTF_8))
                .body("""
                        <!doctype html>
                        <html lang="en">
                        <meta name="viewport" content="width=device-width">
                        <title>Mama Put</title>
                        <p>%s</p>
                        <p><a href="/menu">See today's menu</a></p>
                        </html>
                        """.formatted(text));
    }
}
