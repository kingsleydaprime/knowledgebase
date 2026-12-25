package com.mamaput.notifications;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.dao.DataAccessResourceFailureException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest(HealthController.class)
class HealthControllerTest {

    @Autowired
    MockMvc web;

    @MockitoBean
    JdbcTemplate jdbc;

    @Test
    void wellAndNotWell() throws Exception {
        web.perform(get("/health")).andExpect(status().isOk()).andExpect(content().json("{\"status\": \"ok\"}"));
        when(jdbc.queryForObject(anyString(), any(Class.class))).thenThrow(new DataAccessResourceFailureException("gone"));
        web.perform(get("/health")).andExpect(status().isServiceUnavailable());
    }
}
