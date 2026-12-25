package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.ApiException;
import io.modelcontextprotocol.modern.McpSchema.CallToolOutcome;
import io.modelcontextprotocol.modern.McpSchema.CallToolResult;
import io.modelcontextprotocol.modern.McpSchema.InputRequiredResult;
import io.modelcontextprotocol.modern.McpSchema.TextContent;
import java.util.function.Supplier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import tools.jackson.databind.json.JsonMapper;

/** Every tool answers through here, so that no exception of ours ever reaches the AI by itself. */
@Component
public class ToolAnswers {

    private static final Logger LOG = LoggerFactory.getLogger(ToolAnswers.class);

    private final JsonMapper json;

    public ToolAnswers(JsonMapper json) {
        this.json = json;
    }

    /** The result as JSON. If the work fails: what's wrong, and the hint, which says what to do next. */
    public CallToolResult answer(String hint, Supplier<?> work) {
        return (CallToolResult) answerOrAsk(hint, work);
    }

    /** The same, but the work may also give a question for the person. That goes out as it is. */
    public CallToolOutcome answerOrAsk(String hint, Supplier<?> work) {
        try {
            Object result = work.get();
            return result instanceof InputRequiredResult question ? question
                    : text(json.writeValueAsString(result), false);
        } catch (ApiException ex) {
            return text(ex.getMessage() + " " + hint, true);
        } catch (RuntimeException ex) {
            LOG.error("a tool failed", ex);
            return text("Something went wrong at Mama Put. Tell the person, and don't try again now.", true);
        }
    }

    private static CallToolResult text(String text, boolean error) {
        return CallToolResult.builder().addContent(TextContent.builder(text).build()).isError(error).build();
    }
}
