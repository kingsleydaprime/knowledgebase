package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.orders.OrdersRepository;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryDiary implements Diary {

    private static final ZoneId LAGOS = ZoneId.of("Africa/Lagos");

    private record Tried(long userId, int naira, Instant at) { }

    private record Call(long userId, DiaryEntry entry) { }

    private final Map<String, Tried> tried = new LinkedHashMap<>();   // by the quote's id
    private final List<Call> calls = new ArrayList<>();
    private final OrdersRepository orders;
    private final Clock clock;

    public InMemoryDiary(OrdersRepository orders, Clock clock) {
        this.orders = orders;
        this.clock = clock;
    }

    @Override
    public synchronized boolean hasRoom(long userId, int naira) {
        return hasRoomBeside("", userId, naira);
    }

    @Override
    public synchronized boolean keepRoom(Assistant assistant, Quote quote) {
        if (!hasRoomBeside(quote.id(), assistant.userId(), quote.totalNaira())) {
            return false;
        }
        tried.put(quote.id(), new Tried(assistant.userId(), quote.totalNaira(), clock.instant()));
        return true;
    }

    private boolean hasRoomBeside(String quoteId, long userId, int naira) {
        Instant now = clock.instant();
        LocalDate today = LocalDate.ofInstant(now, LAGOS);
        int count = 0;
        int sum = naira;
        for (Map.Entry<String, Tried> entry : tried.entrySet()) {
            Tried one = entry.getValue();
            if (one.userId() == userId && !entry.getKey().equals(quoteId)
                    && LocalDate.ofInstant(one.at(), LAGOS).equals(today)
                    && (orders.findByKey(userId, "quote-" + entry.getKey()).isPresent()
                            || one.at().isAfter(now.minus(Duration.ofMinutes(1))))) {
                count++;
                sum += one.naira();
            }
        }
        return count < MOST_ORDERS && sum <= MOST_NAIRA;
    }

    @Override
    public synchronized void write(Assistant assistant, String tool, String result, Long orderId) {
        calls.addFirst(new Call(assistant.userId(), new DiaryEntry(
                OffsetDateTime.now(clock), assistant.app(), tool, result, orderId)));
    }

    @Override
    public synchronized List<DiaryEntry> newest(long userId, int most) {
        return calls.stream().filter(call -> call.userId() == userId).limit(most).map(Call::entry).toList();
    }

    @Override
    public synchronized int forgetCalls(Duration olderThan) {
        int before = calls.size();
        OffsetDateTime end = OffsetDateTime.now(clock).minus(olderThan);
        calls.removeIf(call -> call.entry().at().isBefore(end));
        return before - calls.size();
    }
}
