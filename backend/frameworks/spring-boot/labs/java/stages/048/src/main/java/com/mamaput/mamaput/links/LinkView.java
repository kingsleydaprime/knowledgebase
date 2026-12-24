package com.mamaput.mamaput.links;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.time.OffsetDateTime;

/** What the staff sees. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public record LinkView(String code, String shortUrl, String url, OffsetDateTime createdAt,
                       OffsetDateTime expiresAt, OffsetDateTime disabledAt, long clicks) {

    public static LinkView of(Link link, String publicUrl) {
        return new LinkView(link.code(), publicUrl + "/l/" + link.code(), link.url(), link.createdAt(),
                link.expiresAt(), link.disabledAt(), link.clicks());
    }
}
