package com.mamaput.notifications.office;

import com.mamaput.notifications.events.DeadLetters;
import com.mamaput.notifications.events.DeadLetters.DeadLetter;
import java.util.List;
import java.util.Map;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;

/** For us, not for customers. As in OfficeController, there's no login yet. */
@RestController
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "rabbitmq")
public class DeadLettersController {

    private final DeadLetters deadLetters;

    public DeadLettersController(DeadLetters deadLetters) {
        this.deadLetters = deadLetters;
    }

    @GetMapping("/dead-letters")
    public List<DeadLetter> look() {
        return deadLetters.look();
    }

    @PostMapping("/dead-letters/send-again")
    public Map<String, Integer> sendAgain() {
        return Map.of("sent", deadLetters.sendAgain());
    }
}
