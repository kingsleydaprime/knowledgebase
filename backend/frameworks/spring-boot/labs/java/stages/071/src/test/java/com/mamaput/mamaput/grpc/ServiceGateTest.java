package com.mamaput.mamaput.grpc;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.mamaput.contracts.customers.v1.GetContactRequest;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.grpc.menu.v1.GetDishRequest;
import com.mamaput.mamaput.grpc.menu.v1.MenuLookupGrpc;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.PlainJWT;
import io.grpc.BindableService;
import io.grpc.ClientInterceptor;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import io.grpc.Status;
import io.grpc.StatusRuntimeException;
import java.nio.file.Path;
import java.time.Instant;
import java.util.Date;
import java.util.List;
import java.util.stream.Collectors;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;
import org.springframework.grpc.server.lifecycle.GrpcServerLifecycle;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

@SpringBootTest
@ExtendWith(OutputCaptureExtension.class)
class ServiceGateTest {

    @DynamicPropertySource
    static void callers(DynamicPropertyRegistry settings) {
        settings.add("mama.put.callers-folder", TestCaller.FOLDER::toString);
    }

    @Autowired
    GrpcServerLifecycle server;

    @Autowired
    UsersRepository users;

    @Autowired
    List<BindableService> services;

    ManagedChannel channel;

    @BeforeEach
    void connect() {
        channel = ManagedChannelBuilder.forAddress("127.0.0.1", server.getPort()).usePlaintext().build();
    }

    @AfterEach
    void hangUp() {
        channel.shutdownNow();
    }

    private Status.Code contact(long id, ClientInterceptor... who) {
        return code(() -> CustomerLookupGrpc.newBlockingStub(channel).withInterceptors(who)
                .getContact(GetContactRequest.newBuilder().setId(id).build()));
    }

    private Status.Code dish(ClientInterceptor... who) {
        return code(() -> MenuLookupGrpc.newBlockingStub(channel).withInterceptors(who)
                .getDish(GetDishRequest.newBuilder().setId(1).build()));
    }

    private static Status.Code code(Runnable call) {
        try {
            call.run();
            return Status.Code.OK;
        } catch (StatusRuntimeException ex) {
            return ex.getStatus().getCode();
        }
    }

    @Test
    void eachProgramMayDoWhatItNeedsAndNoMore(CapturedOutput log) {
        User ada = users.create("ada-gate@test.example", "Ada", "x");
        assertEquals(Status.Code.OK, contact(ada.id(), TestCaller.as("notifications")));
        assertTrue(log.getOut().contains("notifications read the contact of customer " + ada.id()));
        assertTrue(!log.getOut().contains("ada-gate@test.example"));
        assertEquals(Status.Code.OK, dish(TestCaller.as("notifications")));
        assertEquals(Status.Code.OK, dish(TestCaller.as("kitchen-tv")));
        assertEquals(Status.Code.PERMISSION_DENIED, contact(ada.id(), TestCaller.as("kitchen-tv")));
        assertEquals(Status.Code.PERMISSION_DENIED, dish(TestCaller.as("newcomer")));   // we have its key, but no list for it
    }

    /** A missing customer would be NOT_FOUND, so this also shows that nobody looks before the gate. */
    @Test
    void whoDoesNotSayWhoTheyAreGetsNothing() {
        Instant now = Instant.now();
        JWTClaimsSet good = new JWTClaimsSet.Builder().issuer("notifications").audience(Callers.US)
                .expirationTime(Date.from(now.plusSeconds(60))).build();
        assertEquals(Status.Code.UNAUTHENTICATED, contact(999_999));
        assertEquals(Status.Code.UNAUTHENTICATED, dish());
        for (String header : List.of("", "Bearer ", "Bearer x.y.z", TestCaller.token("notifications", "notifications", claims -> { }),
                "Bearer " + new PlainJWT(good).serialize(),   // no signature at all
                "Bearer " + TestCaller.token("notifications", "kitchen-tv", claims -> { }),   // signed by somebody else
                "Bearer " + TestCaller.token("nobody", "notifications", claims -> { }),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.issuer(null)),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.audience("some-other-program")),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.audience((String) null)),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.expirationTime(null)),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.expirationTime(Date.from(now.minusSeconds(120)))),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.expirationTime(Date.from(now.plusSeconds(3_600)))))) {
            assertEquals(Status.Code.UNAUTHENTICATED, contact(999_999, TestCaller.with(header)), header);
        }
    }

    @Test
    void whileAKeyChangesBothAreGood() {
        assertEquals(Status.Code.OK, dish(TestCaller.as("notifications")));
        assertEquals(Status.Code.OK, dish(TestCaller.with("Bearer " + TestCaller.token("notifications", "notifications.2", claims -> { }))));
    }

    /** A new method without a line in NEEDS is closed, and this test says so before anybody wonders why. */
    @Test
    void eachMethodHasItsRule() {
        assertEquals(ServiceGate.NEEDS.keySet(), services.stream().map(service -> service.bindService())
                .filter(service -> service.getServiceDescriptor().getName().startsWith("mamaput."))
                .flatMap(service -> service.getMethods().stream())
                .map(method -> method.getMethodDescriptor().getFullMethodName()).collect(Collectors.toSet()));
    }

    @Test
    void withoutKeysNobodyComesIn() throws Exception {
        Callers nobody = new Callers(Path.of("no-such-folder"));
        assertTrue(nobody.whoSent(TestCaller.token("notifications", "notifications", claims -> { })).isEmpty());
        assertThrows(Exception.class, () -> {   // a broken file stops us at the start
            Path folder = java.nio.file.Files.createTempDirectory("broken");
            java.nio.file.Files.writeString(folder.resolve("notifications.pem"), "nonsense");
            new Callers(folder);
        });
    }
}
