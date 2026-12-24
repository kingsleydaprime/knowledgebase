package com.mamaput.mamaput.shared;

import java.sql.SQLException;
import java.util.Set;
import java.util.concurrent.ThreadLocalRandom;
import java.util.function.Supplier;
import org.springframework.stereotype.Component;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.TransactionDefinition;
import org.springframework.transaction.support.DefaultTransactionDefinition;
import org.springframework.transaction.support.TransactionTemplate;

@Component
public class Transactions {

    private static final Set<String> RETRYABLE = Set.of("40001", "40P01");

    private final PlatformTransactionManager transactionManager;
    private final TransactionTemplate plain;

    public Transactions(PlatformTransactionManager transactionManager) {
        this.transactionManager = transactionManager;
        this.plain = new TransactionTemplate(transactionManager);
    }

    /** One Read Committed transaction around the work. */
    public <T> T inTransaction(Supplier<T> work) {
        return plain.execute(status -> work.get());
    }

    /** Serializable, retried whole up to 3 attempts on 40001 / 40P01 only. */
    public <T> T inSerializable(Supplier<T> work) {
        var definition = new DefaultTransactionDefinition();
        definition.setIsolationLevel(TransactionDefinition.ISOLATION_SERIALIZABLE);
        var template = new TransactionTemplate(transactionManager, definition);
        for (int attempt = 1; attempt <= 3; attempt++) {
            try {
                return template.execute(status -> work.get());
            } catch (RuntimeException ex) {
                String state = sqlStateOf(ex);
                if (state == null || !RETRYABLE.contains(state) || attempt == 3) {
                    throw ex;
                }
                sleepBackoff(attempt);
            }
        }
        throw new IllegalStateException("unreachable: the loop above always returns or throws");
    }

    private static void sleepBackoff(int attempt) {
        long base = 20L * (1L << attempt);              // 40 ms after attempt 1, 80 ms after attempt 2
        long wait = base + ThreadLocalRandom.current().nextLong(20L);
        try {
            Thread.sleep(wait);
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("interrupted while retrying a transaction", interrupted);
        }
    }

    public static String sqlStateOf(Throwable thrown) {
        for (Throwable cause = thrown; cause != null; cause = cause.getCause()) {
            if (cause instanceof SQLException sql && sql.getSQLState() != null) {
                return sql.getSQLState();
            }
        }
        return null;
    }
}
