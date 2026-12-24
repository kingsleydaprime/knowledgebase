package com.mamaput.mamaput.links;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.Clock;
import java.util.HashSet;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class LinksServiceTest {

    private final LinksRepository links = new InMemoryLinksRepository();
    private final LinksService service = new LinksService(links,
            new LinkCopies(Clock.systemUTC()), new ClickCounter(links), Set.of("mamaput.example", "www.mamaput.example"));

    @Test
    void numbersBecomeShortCodes() {
        assertEquals("0", Base62.of(0));
        assertEquals("Z", Base62.of(61));
        assertEquals("10", Base62.of(62));
        assertEquals("1000", Base62.of(238_328));
        assertEquals("4c92", Base62.of(1_000_000));
        assertEquals("ZZZZ", Base62.of(14_776_335));
    }

    @Test
    void noTwoNumbersHaveTheSameCode() {
        Set<String> codes = new HashSet<>();
        for (long number = 238_328; number < 338_328; number++) {
            codes.add(Base62.of(number));
        }
        assertEquals(100_000, codes.size());
    }

    @ParameterizedTest
    @ValueSource(strings = {
            "https://mamaput.example/menu?promo=friday",
            "https://www.mamaput.example",
            "HTTPS://MamaPut.example/menu"})
    void ourOwnPagesAreFine(String url) {
        assertEquals(url, service.create(new NewLink(url, null), 1).url());
    }

    @ParameterizedTest
    @ValueSource(strings = {
            "https://mamaput.example.evil.example/pay",
            "https://evilmamaput.example/pay",
            "https://evil.example/mamaput.example",
            "https://mamaput.example@evil.example/pay",
            "https://mamaput.example\\@evil.example/pay",
            "https://evil.example#@mamaput.example/",
            "https://ada@mamaput.example/",
            "https://mamaput.example:8443/menu",
            "http://mamaput.example/menu",
            "//mamaput.example/menu",
            "/menu",
            "javascript:alert(1)",
            "https:mamaput.example",
            "https://mamaput.example/menu\r\nSet-Cookie: a=b",
            "https://"})
    void everythingElseIsRefused(String url) {
        assertThrows(BadDestinationException.class, () -> service.create(new NewLink(url, null), 1));
        assertEquals(0, links.newest(1).size());
    }

    @Test
    void lettersThatAHeaderCannotHoldAreWrittenInAnotherWay() {
        assertEquals("https://mamaput.example/%E1%BB%8Dbe", service.create(new NewLink("https://mamaput.example/ọbe", null), 1).url());
    }
}
