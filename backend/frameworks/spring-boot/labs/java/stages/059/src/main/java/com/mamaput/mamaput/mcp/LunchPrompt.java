package com.mamaput.mamaput.mcp;

import io.modelcontextprotocol.modern.McpException;
import io.modelcontextprotocol.modern.McpSchema.GetPromptResult;
import io.modelcontextprotocol.modern.McpSchema.PromptMessage;
import io.modelcontextprotocol.modern.McpSchema.Role;
import io.modelcontextprotocol.modern.McpSchema.TextContent;
import java.util.List;
import java.util.Locale;
import org.springframework.ai.mcp.annotation.McpArg;
import org.springframework.ai.mcp.annotation.McpPrompt;
import org.springframework.stereotype.Component;

/** A ready-made question. The person picks it from a list and fills in the budget. */
@Component
public class LunchPrompt {

    @McpPrompt(name = "plan_lunch", title = "Plan my lunch",
            description = "Finds a lunch on today's menu that fits your budget.")
    public GetPromptResult planLunch(
            @McpArg(name = "budget", description = "The most you want to spend, in naira, like 3000", required = true)
            String budget) {
        if (budget == null || !budget.matches("[1-9][0-9]{0,5}")) {
            throw McpException.invalidParams("The budget must be a whole number of naira, like 3000.");
        }
        String question = String.format(Locale.ROOT, """
                Look at today's menu at Mama Put with search_menu. Suggest a lunch for one person \
                that costs ₦%,d at most. Say what each dish costs, and the total.""", Integer.parseInt(budget));
        return GetPromptResult.builder(List.of(
                PromptMessage.builder(Role.USER, TextContent.builder(question).build()).build())).build();
    }
}
