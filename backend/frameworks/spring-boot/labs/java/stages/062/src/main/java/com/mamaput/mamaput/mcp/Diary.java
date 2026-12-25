package com.mamaput.mamaput.mcp;

import java.time.Duration;
import java.util.List;

/** What assistants did for each person, and how much they ordered today. */
public interface Diary {

    int MOST_ORDERS = 5;
    int MOST_NAIRA = 20_000;

    /** Would one more order for this much still fit into the person's day? */
    boolean hasRoom(long userId, int naira);

    /** The same question, but a yes also keeps the room for this quote. Call it right before the order. */
    boolean keepRoom(Assistant assistant, Quote quote);

    void write(Assistant assistant, String tool, String result, Long orderId);

    List<DiaryEntry> newest(long userId, int most);

    int forgetCalls(Duration olderThan);
}
