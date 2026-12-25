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
    private final Diary diary;

    public ToolAnswers(JsonMapper json, Diary diary) {
        this.json = json;
        this.diary = diary;
    }

    /** The result as JSON. If the work fails: what's wrong, and the hint, which says what to do next. */
    public CallToolResult answer(String tool, String hint, Supplier<?> work) {
        return (CallToolResult) answerOrAsk(tool, hint, work);
    }

    /** The same, but the work may also give a question for the person. That goes out as it is. */
    public CallToolOutcome answerOrAsk(String tool, String hint, Supplier<?> work) {
        try {
            Object result = work.get();
            if (result instanceof InputRequiredResult question) {
                write(tool, "asked", null);
                return question;
            }
            write(tool, "ok", result instanceof PlacedForAi placed ? placed.order().id() : null);
            return text(json.writeValueAsString(result), false);
        } catch (ApiException ex) {
            write(tool, ex.code(), null);
            return text(PlainText.of(ex.getMessage()) + " " + hint, true);   // a dish's name may be in it
        } catch (RuntimeException ex) {
            LOG.error("a tool failed", ex);
            write(tool, "our-mistake", null);
            return text("Something went wrong at Mama Put. Tell the person, and don't try again now.", true);
        }
    }

    /** Only for somebody who logged in. If the diary doesn't work, the person still gets the answer. */
    private void write(String tool, String result, Long orderId) {
        try {
            Assistant.connected().ifPresent(assistant -> diary.write(assistant, tool, result, orderId));
        } catch (RuntimeException ex) {
            LOG.error("the diary lost a call of {}", tool, ex);
        }
    }

    private static CallToolResult text(String text, boolean error) {
        return CallToolResult.builder().addContent(TextContent.builder(text).build()).isError(error).build();
    }
}
