package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import com.mamaput.mamaput.shared.IdempotencyFilter;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Pattern;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Payments")
@RestController
@Validated
public class PaymentsController {

    private final PaymentsService paymentsService;
    private final RefundsService refundsService;

    public PaymentsController(PaymentsService paymentsService, RefundsService refundsService) {
        this.paymentsService = paymentsService;
        this.refundsService = refundsService;
    }

    @Operation(summary = "Start paying for an order. Send the customer to checkoutUrl.")
    @PostMapping("/orders/{orderId}/payments")
    @RequiresLogin
    public ResponseEntity<Envelope<CheckoutStarted>> startCheckout(AuthUser currentUser,
            @PathVariable long orderId,
            @RequestHeader(IdempotencyFilter.KEY)
            @Pattern(regexp = "[A-Za-z0-9_-]{8,128}",
                    message = "Idempotency-Key must be 8 to 128 letters, digits, - or _") String idempotencyKey) {
        CheckoutStarted started = paymentsService.startCheckout(currentUser, orderId);
        return ResponseEntity.status(201).body(new Envelope<>(started, null));
    }

    @Operation(summary = "Is it paid? status is started, succeeded or failed.")
    @GetMapping("/payments/{reference}")
    @RequiresLogin
    public Envelope<PaymentView> check(AuthUser currentUser, @PathVariable String reference) {
        return new Envelope<>(paymentsService.check(currentUser, reference), null);
    }

    @Operation(summary = "Give money back, all of it or a part. 202: it's on its way, but not there yet.")
    @PostMapping("/payments/{reference}/refunds")
    @RequiresPermission(Action.PAYMENTS_REFUND)
    public ResponseEntity<Envelope<RefundView>> refund(AuthUser currentUser, @PathVariable String reference,
            @RequestHeader(IdempotencyFilter.KEY)
            @Pattern(regexp = "[A-Za-z0-9_-]{8,128}",
                    message = "Idempotency-Key must be 8 to 128 letters, digits, - or _") String idempotencyKey,
            @Valid @RequestBody RefundRequest body) {
        RefundView refund = refundsService.request(currentUser, reference, body.amountKobo());
        return ResponseEntity.accepted().header("Location", "/payments/" + reference + "/refunds")
                .body(new Envelope<>(refund, null));
    }

    @Operation(summary = "What went back of this payment? status is requested, sending, pending, processed or failed.")
    @GetMapping("/payments/{reference}/refunds")
    @RequiresPermission(Action.PAYMENTS_REFUND)
    public Envelope<List<RefundView>> refunds(@PathVariable String reference) {
        return new Envelope<>(refundsService.of(reference), null);
    }
}
