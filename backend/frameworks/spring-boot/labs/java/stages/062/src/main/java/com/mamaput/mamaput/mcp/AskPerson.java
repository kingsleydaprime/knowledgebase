package com.mamaput.mamaput.mcp;

import io.modelcontextprotocol.modern.McpSchema.ElicitFormRequest;
import io.modelcontextprotocol.modern.McpSchema.ElicitResult;
import io.modelcontextprotocol.modern.McpSchema.InputRequiredResult;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import org.springframework.ai.mcp.annotation.context.McpModernSyncRequestContext;

/** The question that the assistant's app shows to the person. The AI can't answer it. */
final class AskPerson {

    enum Answer { NOT_ASKED, YES, NO, CANNOT_ASK }

    private static final String QUESTION = "order";
    private static final Map<String, Object> FORM = Map.of(
            "type", "object",
            "properties", Map.of("yes", Map.of("type", "boolean", "title", "Yes, order this")),
            "required", List.of("yes"));

    private AskPerson() {
    }

    static InputRequiredResult about(Quote quote) {
        String question = String.format(Locale.ROOT, "Order for ₦%,d? %d × “%s”. You pay later, on the payment page.",
                quote.totalNaira(), quote.plates(), quote.dish());   // our words and the money before their text
        return InputRequiredResult.builder()
                .elicit(QUESTION, ElicitFormRequest.builder(question, FORM).build())
                .requestState(quote.id())   // it comes back with the answer, and nobody can change it on the way
                .build();
    }

    static Answer answerAbout(Quote quote, McpModernSyncRequestContext call) {
        if (!call.clientCapabilities().supportsElicitationForm()) {
            return Answer.CANNOT_ASK;
        }
        ElicitResult answer = call.inputResponse(QUESTION, ElicitResult.class);
        if (answer == null || !quote.id().equals(call.requestState())) {
            return Answer.NOT_ASKED;   // no answer, or an answer to another question
        }
        boolean yes = answer.action() == ElicitResult.Action.ACCEPT
                && answer.content() != null && Boolean.TRUE.equals(answer.content().get("yes"));
        return yes ? Answer.YES : Answer.NO;
    }
}
