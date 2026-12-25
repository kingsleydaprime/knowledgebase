package com.mamaput.mamaput.chat;

import java.time.OffsetDateTime;

public record ChatMessage(long orderId, int number, long senderId, String clientId, String text,
                          OffsetDateTime sentAt) {
}
