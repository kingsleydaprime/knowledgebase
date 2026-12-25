package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.auth.AccessTokens;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.StreamTickets;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.mcp.AssistantLimits;
import com.mamaput.mamaput.mcp.LoginServer;
import com.mamaput.mamaput.mcp.McpAddress;
import static org.hamcrest.Matchers.containsString;
import static org.hamcrest.Matchers.hasItem;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.mamaput.mamaput.shared.EtagConfig;
import com.mamaput.mamaput.shared.IdempotencyStore;
import com.mamaput.mamaput.shared.Page;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest(MenuController.class)
@Import({Policy.class, EtagConfig.class})   // the gate needs the real policy, and a phone needs the ETag
class MenuControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private MenuService menuService;

    @MockitoBean
    private PhotoService photoService;

    // The authenticate filter needs these three. @WebMvcTest starts filters, but not @Repository or @Configuration classes.
    @MockitoBean
    private AccessTokens accessTokens;

    @MockitoBean
    private UsersRepository users;

    @MockitoBean
    private StreamTickets streamTickets;

    @MockitoBean   // these three are for the assistants' filter
    private LoginServer loginServer;

    @MockitoBean
    private McpAddress mcpAddress;

    @MockitoBean
    private AssistantLimits assistantLimits;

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

    private void oneDish() {
        when(menuService.list(any(ListMenuQuery.class))).thenReturn(
                new Page<>(List.of(new Dish(1, "Jollof rice", 1500, true, 40, null)), 1));
    }

    @Test
    void aPhoneThatHasTheMenuGetsNothingButYes() throws Exception {
        oneDish();
        String etag = mockMvc.perform(get("/menu"))
                .andExpect(header().string("Cache-Control", "public, max-age=10"))
                .andExpect(header().stringValues("Vary", hasItem("Authorization")))
                .andReturn().getResponse().getHeader("ETag");
        mockMvc.perform(get("/menu").header("If-None-Match", etag))
                .andExpect(status().isNotModified())
                .andExpect(content().string(""));

        when(menuService.list(any(ListMenuQuery.class))).thenReturn(
                new Page<>(List.of(new Dish(1, "Jollof rice", 2000, true, 40, null)), 1));
        mockMvc.perform(get("/menu").header("If-None-Match", etag))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.data[0].priceNaira").value(2000));
    }

    /** Two copies of the app must write the same menu in the same way, or their ETags are different. */
    @Test
    void theOrderIsAlwaysTheSame() throws Exception {
        oneDish();
        mockMvc.perform(get("/menu")).andExpect(content().string(
                containsString("\"meta\":{\"limit\":20,\"page\":1,\"total\":1,\"totalPages\":1}")));
    }

    @Test
    void whatTheStaffSeesStaysOnTheirOwnPhone() throws Exception {
        oneDish();
        when(accessTokens.verify("tundes-token")).thenReturn(new AuthUser(2, Role.STAFF));
        when(users.findById(2)).thenReturn(Optional.of(new User(2, "tunde@example.com", "Tunde", "x", Role.STAFF, null)));
        mockMvc.perform(get("/menu").header("Authorization", "Bearer tundes-token"))
                .andExpect(jsonPath("$.data[0].portionsLeft").value(40))
                .andExpect(header().string("Cache-Control", "private, no-cache"));
    }

    @Test
    void nobodyKeepsAnError() throws Exception {
        when(menuService.show(999)).thenThrow(new DishNotFoundException(999));
        mockMvc.perform(get("/menu/999"))
                .andExpect(status().isNotFound())
                .andExpect(header().string("Cache-Control", "no-store"))
                .andExpect(header().doesNotExist("ETag"));
    }
}
