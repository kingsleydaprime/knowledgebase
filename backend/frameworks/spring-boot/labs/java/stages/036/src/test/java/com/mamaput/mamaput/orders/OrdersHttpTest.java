package com.mamaput.mamaput.orders;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.Role;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

@SpringBootTest
@AutoConfigureMockMvc
class OrdersHttpTest {

    private static final String ONE_JOLLOF = """
            {"dishId": 1, "quantity": 1}""";

    @Autowired
    MockMvc mockMvc;

    @Autowired
    TestUsers testUsers;

    String ada;

    @BeforeEach
    void addAda() {
        ada = testUsers.bearer(testUsers.add(Role.CUSTOMER));
    }

    private MockHttpServletRequestBuilder order(String key, String body) {
        return post("/orders").header("Authorization", ada).header("Idempotency-Key", key)
                .contentType(MediaType.APPLICATION_JSON).content(body);
    }

    private static String newKey() {
        return UUID.randomUUID().toString();
    }

    @Test
    void orderingNeedsALogin() throws Exception {
        mockMvc.perform(post("/orders").contentType(MediaType.APPLICATION_JSON).content(ONE_JOLLOF))
                .andExpect(status().isUnauthorized())
                .andExpect(content().contentType(MediaType.APPLICATION_PROBLEM_JSON))
                .andExpect(header().exists("WWW-Authenticate"))
                .andExpect(jsonPath("$.code").value("login-required"));
    }

    @Test
    void aRetryGetsTheFirstAnswerAgain() throws Exception {
        String key = newKey();
        String first = mockMvc.perform(order(key, ONE_JOLLOF))
                .andExpect(status().isCreated())
                .andExpect(header().doesNotExist("Idempotent-Replayed"))
                .andReturn().getResponse().getContentAsString();
        mockMvc.perform(order(key, ONE_JOLLOF))
                .andExpect(status().isCreated())
                .andExpect(header().string("Idempotent-Replayed", "true"))
                .andExpect(content().string(first));
    }

    @Test
    void aBadQuantityIsNamed() throws Exception {
        mockMvc.perform(order(newKey(), """
                        {"dishId": 1, "quantity": 0}"""))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code").value("invalid-request"))
                .andExpect(jsonPath("$.errors[0].path").value("quantity"));
    }

    @Test
    void somebodyElsesOrderIsNotFound() throws Exception {
        String where = mockMvc.perform(order(newKey(), ONE_JOLLOF)).andReturn().getResponse().getHeader("Location");
        mockMvc.perform(get(where).header("Authorization", ada)).andExpect(status().isOk());
        String bayo = testUsers.bearer(testUsers.add(Role.CUSTOMER));
        mockMvc.perform(get(where).header("Authorization", bayo)).andExpect(status().isNotFound());
    }
}
