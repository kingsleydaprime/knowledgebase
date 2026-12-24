package com.mamaput.mamaput.links;

import static org.hamcrest.Matchers.containsString;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.Role;
import java.time.OffsetDateTime;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("postgres")
class FollowLinkTest {

    private static final String FRIDAY = "https://mamaput.example/menu?promo=friday";

    @Autowired
    MockMvc mockMvc;

    @Autowired
    TestUsers testUsers;

    @Autowired
    LinksRepository links;

    @Autowired
    ClickCounter counter;

    @Autowired
    JdbcTemplate jdbc;

    /** Other tests delete their users, and a user with links can't be deleted. */
    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM links");
    }

    private Link link(OffsetDateTime expiresAt) {
        return links.create(FRIDAY, testUsers.add(Role.STAFF).id(), expiresAt);
    }

    @Test
    void aLinkLeadsToItsPageAndIsCounted() throws Exception {
        Link link = link(OffsetDateTime.now().plusHours(1));
        mockMvc.perform(get("/l/" + link.code()))
                .andExpect(status().isFound())   // 302. With a 301 we'd never hear of this phone again
                .andExpect(header().string("Location", FRIDAY))
                .andExpect(header().string("Cache-Control", "no-store"));
        mockMvc.perform(get("/l/" + link.code()));
        counter.writeDown();   // or wait for a second
        assertEquals(2, links.find(link.code()).orElseThrow().clicks());
    }

    @Test
    void aLinkThatHasEndedSaysSo() throws Exception {
        Link over = link(OffsetDateTime.now().minusSeconds(1));
        Link disabled = link(null);
        String staff = testUsers.bearer(testUsers.add(Role.STAFF));
        mockMvc.perform(post("/links/" + disabled.code() + "/disable").header("Authorization", staff))
                .andExpect(jsonPath("$.data.disabledAt").exists());
        for (Link link : new Link[] {over, disabled}) {
            mockMvc.perform(get("/l/" + link.code()))
                    .andExpect(status().isGone())
                    .andExpect(header().doesNotExist("Location"))
                    .andExpect(content().contentTypeCompatibleWith(MediaType.TEXT_HTML))
                    .andExpect(content().string(containsString("This special is over.")));
        }
    }

    @Test
    void anUnknownLinkIsAPageForPeople() throws Exception {
        for (String code : new String[] {"zzzzzzz", "abc", "4c92!", "4c92\0"}) {
            mockMvc.perform(get("/l/{code}", code))
                    .andExpect(status().isNotFound())
                    .andExpect(content().contentTypeCompatibleWith(MediaType.TEXT_HTML));
        }
    }

    @Test
    void onlyTheStaffMakesLinks() throws Exception {
        String body = """
                {"url": "https://mamaput.example/menu?promo=friday"}""";
        String ada = testUsers.bearer(testUsers.add(Role.CUSTOMER));
        String tunde = testUsers.bearer(testUsers.add(Role.STAFF));
        mockMvc.perform(post("/links").header("Authorization", ada).contentType(MediaType.APPLICATION_JSON).content(body))
                .andExpect(status().isForbidden());
        mockMvc.perform(post("/links").header("Authorization", tunde).contentType(MediaType.APPLICATION_JSON).content(body))
                .andExpect(status().isCreated())
                .andExpect(header().string("Location", containsString("/l/")));
        Link newest = links.newest(1).getFirst();
        assertEquals(FRIDAY, newest.url());
        assertTrue(newest.code().length() >= 4);
        assertFalse(newest.hasEnded(OffsetDateTime.now().plusYears(50).toInstant()));   // printed links live long
    }
}
