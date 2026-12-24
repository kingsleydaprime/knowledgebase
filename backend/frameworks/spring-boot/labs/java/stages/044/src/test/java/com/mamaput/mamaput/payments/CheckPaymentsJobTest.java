package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import org.junit.jupiter.api.Test;

class CheckPaymentsJobTest {

    private static final SeenPayment PAID = new SeenPayment("success", 100_000, "NGN", 1_500);

    private final InMemoryPaymentsRepository payments = new InMemoryPaymentsRepository();
    private final PaymentsService service = mock(PaymentsService.class);
    private final PaymentProvider provider = mock(PaymentProvider.class);
    private final RefundsRepository refunds = new InMemoryRefundsRepository(payments);
    private final RefundsService refundsService = mock(RefundsService.class);
    private final CheckPaymentsJob job = new CheckPaymentsJob(payments, service, provider, refunds, refundsService);

    private void startPayments(int count) {
        for (int i = 1; i <= count; i++) {
            payments.create(i, "mp-" + i, 100_000);
        }
    }

    @Test
    void oneSilentAnswerDoesNotStopTheOthers() {
        startPayments(3);
        when(provider.verify(anyString())).thenReturn(PAID);
        when(provider.verify("mp-2")).thenThrow(new PaymentCompanyException());
        job.run("this hour");
        verify(service).settle("mp-1", PAID);
        verify(service).settle("mp-3", PAID);
        verify(service, times(2)).settle(any(), any());
    }

    @Test
    void stopsAskingWhenPaystackIsDown() {
        startPayments(100);
        when(provider.verify(anyString())).thenThrow(new PaymentCompanyException());
        assertThrows(PaymentCompanyException.class, () -> job.run("this hour"));
        verify(provider, times(5)).verify(anyString());
        verify(service, never()).settle(any(), any());
        assertEquals(100, payments.unfinished().size());
    }

    @Test
    void asksAboutRefundsThatAreOnTheirWay() {
        startPayments(2);
        when(provider.verify(anyString())).thenReturn(PAID);
        refunds.startSending(refunds.create(1, 500, "staff", 1L).id());
        refunds.create(2, 500, "staff", 1L);   // not sent yet, so there's nothing to ask
        job.run("this hour");
        verify(refundsService).check("mp-1");
        verify(refundsService, never()).check("mp-2");
    }
}
