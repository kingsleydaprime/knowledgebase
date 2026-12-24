package com.mamaput.mamaput.links;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Short links")
@RestController
@RequestMapping("/links")
public class LinksController {

    private final LinksService linksService;
    private final String publicUrl;

    public LinksController(LinksService linksService, @Value("${mama.put.public-url}") String publicUrl) {
        this.linksService = linksService;
        this.publicUrl = publicUrl;
    }

    @Operation(summary = "Make a short link to one of our pages")
    @PostMapping
    @RequiresPermission(Action.LINKS_WRITE)
    public ResponseEntity<Envelope<LinkView>> create(AuthUser currentUser, @Valid @RequestBody NewLink input) {
        LinkView view = LinkView.of(linksService.create(input, currentUser.id()), publicUrl);
        return ResponseEntity.created(URI.create(view.shortUrl())).body(new Envelope<>(view, null));
    }

    @Operation(summary = "The newest 100 links, with their clicks")
    @GetMapping
    @RequiresPermission(Action.LINKS_WRITE)
    public Envelope<List<LinkView>> list() {
        return new Envelope<>(linksService.newest().stream()
                .map(link -> LinkView.of(link, publicUrl)).toList(), null);
    }

    @Operation(summary = "Switch a link off, for good")
    @PostMapping("/{code}/disable")
    @RequiresPermission(Action.LINKS_WRITE)
    public Envelope<LinkView> disable(@PathVariable String code) {
        return new Envelope<>(LinkView.of(linksService.disable(code), publicUrl), null);
    }
}
