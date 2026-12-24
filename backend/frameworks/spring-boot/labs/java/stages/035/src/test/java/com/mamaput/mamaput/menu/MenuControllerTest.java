package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.auth.AccessTokens;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.UsersRepository;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.mamaput.mamaput.shared.IdempotencyStore;
import com.mamaput.mamaput.shared.Page;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest(MenuController.class)
@Import(Policy.class)   // the gate needs the real policy
class MenuControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private MenuService menuService;

    @MockitoBean
    private PhotoService photoService;

    // The authenticate filter needs these two. @WebMvcTest starts filters, but not @Repository or @Configuration classes.
    @MockitoBean
    private AccessTokens accessTokens;

    @MockitoBean
    private UsersRepository users;

    @MockitoBean   // for the idempotency filter
    private IdempotencyStore idempotencyStore;

    @Test
    void listsTheMenu() throws Exception {
        when(menuService.list(any(ListMenuQuery.class))).thenReturn(
                new Page<>(List.of(new Dish(1, "Jollof rice", 1500, true, 40, null)), 1));
        mockMvc.perform(get("/menu"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data[0].name").value("Jollof rice"))
                .andExpect(jsonPath("$.meta.total").value(1));
    }
}
