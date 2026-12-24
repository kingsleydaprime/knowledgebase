package com.mamaput.mamaput.links;

import java.net.URI;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import java.util.Set;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
public class LinksService {

    private final LinksRepository links;
    private final LinkCopies copies;
    private final ClickCounter counter;
    private final Set<String> allowedHosts;

    public LinksService(LinksRepository links, LinkCopies copies, ClickCounter counter,
                        @Value("${mama.put.link-hosts}") Set<String> allowedHosts) {
        this.links = links;
        this.copies = copies;
        this.counter = counter;
        this.allowedHosts = allowedHosts;
    }

    public Link create(NewLink input, long createdBy) {
        return links.create(checked(input.url()), createdBy, input.expiresAt());
    }

    public Optional<Link> click(String code) {
        // Whatever else somebody types, the database needn't see it.
        Optional<Link> link = code.matches("[0-9a-zA-Z]{4,11}") ? copies.get(code, links::find) : Optional.empty();
        link.ifPresent(found -> counter.count(code));
        return link;
    }

    public Link disable(String code) {
        Link link = links.disable(code).orElseThrow(() -> new LinkNotFoundException(code));
        copies.forget(code);   // the other copies of the app need up to 10 seconds more
        return link;
    }

    public List<Link> newest() {
        return links.newest(100);
    }

    /** Our links may only lead to our own pages. */
    private String checked(String url) {
        URI uri;
        try {
            uri = URI.create(url.trim());
        } catch (IllegalArgumentException ex) {
            throw new BadDestinationException("This isn't a valid address.");
        }
        if (!"https".equalsIgnoreCase(uri.getScheme())) {
            throw new BadDestinationException("The address must start with https://.");
        }
        if (uri.getRawUserInfo() != null || uri.getPort() != -1) {
            throw new BadDestinationException("The address can't have a user name or a port.");
        }
        if (uri.getHost() == null || !allowedHosts.contains(uri.getHost().toLowerCase(Locale.ROOT))) {
            throw new BadDestinationException("A short link can only lead to: " + String.join(", ", allowedHosts));
        }
        return uri.toASCIIString();   // a header can't hold letters like ọ
    }
}
