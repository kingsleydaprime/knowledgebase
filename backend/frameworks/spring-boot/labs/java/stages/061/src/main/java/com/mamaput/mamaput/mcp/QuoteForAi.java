package com.mamaput.mamaput.mcp;

import java.util.Locale;

/** What an AI needs to know about a quote. The total is written the way people read it. */
public record QuoteForAi(String quoteId, String dish, int plates, String total, String goodFor) {

    static QuoteForAi of(Quote quote) {
        return new QuoteForAi(quote.id(), quote.dish(), quote.plates(),
                String.format(Locale.ROOT, "₦%,d", quote.totalNaira()), "5 minutes");
    }
}
