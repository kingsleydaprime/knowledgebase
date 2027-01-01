package com.mamaput.mamaput.shared;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.web.context.request.ServletRequestAttributes;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.HttpMediaTypeNotSupportedException;
import org.springframework.web.HttpRequestMethodNotSupportedException;
import org.springframework.web.multipart.MaxUploadSizeExceededException;
import org.springframework.web.multipart.MultipartException;
import org.springframework.web.multipart.support.MissingServletRequestPartException;
import jakarta.validation.ConstraintViolationException;
import jakarta.validation.ConstraintViolation;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.http.converter.HttpMessageNotReadableException;
import java.util.List;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.MissingRequestHeaderException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.servlet.resource.NoResourceFoundException;

@RestControllerAdvice
public class ApiErrors {

    private static final Logger LOG = LoggerFactory.getLogger(ApiErrors.class);

    public static final String HOW_TO_LOG_IN = "howToLogIn";

    @ExceptionHandler(ApiException.class)
    public ResponseEntity<Problem> apiError(ApiException ex) {
        return problem(ex.kind().status(), ex.code(), titleFor(ex.code()), ex.getMessage());
    }

    @ExceptionHandler(TooManyRequestsException.class)
    public ResponseEntity<Problem> tooManyRequests(TooManyRequestsException ex) {
        ResponseEntity<Problem> answer = apiError(ex);
        return ResponseEntity.status(answer.getStatusCode())
                .headers(answer.getHeaders())
                .header("Retry-After", String.valueOf(ex.retryAfterSeconds()))
                .body(answer.getBody());
    }

    static String titleFor(String code) {
        String words = code.replace('-', ' ');
        return Character.toUpperCase(words.charAt(0)) + words.substring(1);
    }

    @ExceptionHandler(NoResourceFoundException.class)
    public ResponseEntity<Problem> noRoute(NoResourceFoundException ex) {
        return problem(404, "route-not-found", "Not found",
                "No route matches " + ex.getResourcePath());
    }

    @ExceptionHandler(ResponseStatusException.class)
    public ResponseEntity<Problem> fromStatus(ResponseStatusException ex) {
        int status = ex.getStatusCode().value();
        String title = ex.getReason() != null ? ex.getReason() : "Request failed";
        return problem(status, "error-" + status, title, title);
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<Problem> invalidRequest(MethodArgumentNotValidException ex) {
        List<InputIssue> issues = ex.getBindingResult().getFieldErrors().stream()
                .map(error -> new InputIssue("body", error.getField(), error.getDefaultMessage()))
                .toList();
        return problemWith(400, "invalid-request", "Invalid request",
                "The request is not valid.", issues);
    }

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    public ResponseEntity<Problem> typeMismatch(MethodArgumentTypeMismatchException ex) {
        return problem(400, "invalid-request", "Invalid request",
                "Parameter " + ex.getName() + " has the wrong type.");
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    public ResponseEntity<Problem> unreadable(HttpMessageNotReadableException ex) {
        return problem(400, "malformed-json", "Malformed JSON",
                "The request body is not valid JSON, or a value is missing or has the wrong type.");
    }

    @ExceptionHandler(ConstraintViolationException.class)
    public ResponseEntity<Problem> invalidParameter(ConstraintViolationException ex) {
        List<InputIssue> issues = ex.getConstraintViolations().stream()
                .map(violation -> new InputIssue("query", lastSegment(violation), violation.getMessage()))
                .toList();
        return problemWith(400, "invalid-request", "Invalid request",
                "The request is not valid.", issues);
    }

    private static String lastSegment(ConstraintViolation<?> violation) {
        String path = violation.getPropertyPath().toString();
        int dot = path.lastIndexOf('.');
        return dot < 0 ? path : path.substring(dot + 1);
    }

    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    public ResponseEntity<Problem> methodNotAllowed(HttpRequestMethodNotSupportedException ex) {
        return problem(405, "method-not-allowed", "Method not allowed",
                "Method " + ex.getMethod() + " is not supported for this path.");
    }

    @ExceptionHandler(MissingRequestHeaderException.class)
    public ResponseEntity<Problem> missingHeader(MissingRequestHeaderException ex) {
        return problem(400, "missing-header", "Missing header",
                "This route needs the header " + ex.getHeaderName() + ".");
    }

    @ExceptionHandler(MaxUploadSizeExceededException.class)
    public ResponseEntity<Problem> uploadTooLarge(MaxUploadSizeExceededException ex) {
        return apiError(new TooLargeException("A photo can be at most 2 MB."));
    }

    @ExceptionHandler({MissingServletRequestPartException.class, MultipartException.class})
    public ResponseEntity<Problem> badUpload(Exception ex) {
        return problem(400, "invalid-upload", "Invalid upload",
                "Send the photo as multipart/form-data, in a field called photo.");
    }

    @ExceptionHandler(HttpMediaTypeNotSupportedException.class)
    public ResponseEntity<Problem> wrongContentType(HttpMediaTypeNotSupportedException ex) {
        return problem(415, "unsupported-content-type", "Unsupported content type",
                "This route doesn't accept " + ex.getContentType() + ".");
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<Problem> unexpected(Exception ex) {
        LOG.error("unhandled error", ex);   // everything for us, and for the customer only the number
        return problem(500, "internal-error", "Something went wrong", "Something went wrong");
    }

    private ResponseEntity<Problem> problem(int status, String code, String title, String detail) {
        return problemWith(status, code, title, detail, null);
    }

    private ResponseEntity<Problem> problemWith(int status, String code, String title, String detail,
                                                List<InputIssue> errors) {
        Problem body = new Problem(
                "https://mamaput.example/problems/" + code, title, status, detail, code,
                fromTheRequest("requestId"), errors);
        ResponseEntity.BodyBuilder answer = ResponseEntity.status(status)
                .contentType(MediaType.APPLICATION_PROBLEM_JSON);
        String howToLogIn = fromTheRequest(HOW_TO_LOG_IN);   // the assistants' filter says more
        if (howToLogIn != null) {
            answer.header("WWW-Authenticate", howToLogIn);
        } else if (status == 401) {
            answer.header("WWW-Authenticate", "Bearer realm=\"mama-put\"");   // tells the client how to log in
        }
        return answer.body(body);
    }

    private static String fromTheRequest(String attribute) {
        if (RequestContextHolder.getRequestAttributes() instanceof ServletRequestAttributes attrs) {
            Object value = attrs.getRequest().getAttribute(attribute);
            return value == null ? null : value.toString();
        }
        return null;
    }
}
