---
id: 09c568b8-97d5-4326-81e8-10f4b2b497b0
---

# Errors and Structured Responses 1: One Shape, in Business Words

**A structured response means every answer your API gives has the same, predictable shape: successes look one way, errors look another, and every error says what went wrong in words a program can check and a person can read.** In Go, errors are ordinary values that functions return. That makes one design possible that's hard in other languages: handlers **return** their errors, and a single function decides how every error looks on the wire.

## Before you start
<!-- bite: f5e70236-7914-4191-b109-4d6a0d46ad58 -->

You should have:

1. Finished [[backend/frameworks/net-http/02-the-core-backend/007-validation-1|lesson 6]], so every body goes through `httpx.Decode` and every ID through `httpx.PathID`.
2. Read [[languages/02-go/05-errors|Errors]] in the Go course, or be ready to. This lesson uses wrapping, `errors.Is` and `errors.As` a lot.

After this lesson you will be able to:

1. Wrap and unwrap errors, and say why `errors.Is` looks inside.
2. Give the app one error type that says what **kind** of thing went wrong, without knowing anything about HTTP.
3. Write handlers that return errors, and turn every error into a problem-details response in one place.
4. Give every request an ID that's in the response, the error and the log.
5. Wrap every success in the same `{ "data": ... }` envelope.

## Where we stopped
<!-- bite: 5077dee3-6ee3-4eb0-ab62-1cf0ba0b54e0 -->

Mama Put API answers in four different shapes: bare JSON for success, `{"error", "fields"}` for bad input, plain text from `http.Error` for "not found", and the mux's own `404 page not found` for unknown routes. Each package has its own `writeError` with its own `switch`. And every handler repeats:

```go
if err != nil {
	writeError(w, err)
	return
}
```

When a customer rings to say "the app said something went wrong", you have nothing to search your logs for.

## Think of it like this
<!-- bite: 7f4ada1f-e900-41d5-824d-1721e2f21443 -->

When something goes wrong at Mama's stand, she doesn't explain it a new way each time. She has three or four set answers: "that one has finished", "we're closed, come back at 7", "you can't order fifty plates". Her son knows them by heart, so whoever asks gets the same clear answer.

And every order slip gets a number written on it. When a customer comes back angry about "my order", Mama asks "what's your number?" and finds the slip at once.

**Where the picture stops working.** Mama only tells the customer what they need to know. She'd never say "the gas cylinder exploded and my son is in hospital". Your API must be the same: some errors (a database crash) are none of the client's business. They get a polite "something went wrong on our side, here's your number", and the full story goes in your log.

## Terms used in this lesson
<!-- bite: b32b4125-fa66-4dce-bcf4-68a85c2de276 -->

1. **Error value**: In Go, an error is a value of the built-in `error` interface, which has one method, `Error() string`. Functions return it; nothing is thrown.
2. **Wrapping**: This means making a new error that adds context ("place order: ...") and keeps the original inside it, so code higher up can still find the original.
3. **Error kind**: This is a small, fixed list of what can go wrong (not found, invalid, conflict, a broken rule) that the service uses to describe an error, without saying anything about HTTP.
4. **Problem details**: This is a standard JSON shape for HTTP API errors, from RFC 9457. It has a `type`, `title`, `status` and `detail`, and you can add your own fields. Its content type is `application/problem+json`.
5. **Envelope**: This is a wrapper object around every successful answer, like `{ "data": ... }`, so there's always room to add `meta` (page numbers, for example) without changing the shape.
6. **Request ID**: This is a unique label given to each request. It's sent back in a header and included in errors and logs, so one request can be followed everywhere.
7. **Context**: This is the `context.Context` every request carries (`r.Context()`). It can hold values for the request, like its ID, and it's cancelled when the client goes away.

## Step 1: wrapping, and why `errors.Is` looks inside
<!-- bite: fc0bf7b9-5f89-467d-84bc-0bae37e658eb -->

You met `fmt.Errorf("...: %w", err)` in lesson 5. Here's why it matters. Suppose `orders.Service.Place` adds context to an error before returning it:

```go
dish, err := s.dishes.Get(in.DishID)
if err != nil {
	return Order{}, fmt.Errorf("place order for dish %s: %w", in.DishID, err)
}
```

The error that comes out now has the message `place order for dish 7: dish not found`, which is much better in a log. But it's a **new** error value, so `err == menu.ErrDishNotFound` is false. That's why Go has `errors.Is`: it checks the error, then the error it wraps, then the one *that* wraps, all the way down. `%w` is what makes the chain. (`%v` would copy the message and break the chain.)

`errors.As` walks the same chain, looking for an error of a given **type**. That's what the rest of this lesson builds on: wherever an error comes from, and however many layers wrap it, one function at the top can find out what it really is.

## Step 2: one error type for the whole app
<!-- bite: 360fbcca-b030-4338-a1b3-6a7867431dd1 -->

Every feature has been inventing its own errors, and every `writeError` has its own idea of which status goes with which. Let's give the whole app one error type. Make a new package, `internal/apperr/apperr.go`:

```go
package apperr

import "strings"

type Kind int

const (
	Internal Kind = iota
	Invalid
	Unauthenticated
	Forbidden
	NotFound
	Conflict
	RuleBroken
	TooManyRequests
)

type FieldError struct {
	Field   string `json:"field"`
	Message string `json:"message"`
}

type Error struct {
	Kind    Kind
	Code    string       // short and stable, for programs: "dish-not-found"
	Message string       // for people: "That dish isn't on the menu."
	Fields  []FieldError // for Invalid: which fields, and why
	Err     error        // what caused it, if anything; logged, never sent
}

func (e *Error) Error() string {
	if e.Err != nil {
		return e.Message + ": " + e.Err.Error()
	}
	return e.Message
}

func (e *Error) Unwrap() error { return e.Err }

func New(kind Kind, code, message string) *Error {
	return &Error{Kind: kind, Code: code, Message: message}
}

func InvalidFields(fields []FieldError) *Error {
	return &Error{Kind: Invalid, Code: "invalid-fields", Message: "Some fields are not valid.", Fields: fields}
}

// Title turns "dish-not-found" into "Dish not found".
func (e *Error) Title() string {
	t := strings.ReplaceAll(e.Code, "-", " ")
	if t == "" {
		return "Error"
	}
	return strings.ToUpper(t[:1]) + t[1:]
}
```

Look at what's in it and what isn't.

**A `Kind`, not a status code.** The service says "this was not found" or "this broke a rule". It never says 404 or 422. Remember from lesson 4: services don't know HTTP exists. The same error might come out of a background job, where there's no status at all. Only the HTTP layer turns a kind into a number.

**A `Code` for programs, a `Message` for people.** The phone app checks `code == "shop-closed"` to show a "come back at 7" screen. It must never parse the message, because you'll want to reword messages, and translate them one day. The code is a promise; the message isn't.

**`Err` and `Unwrap`.** If the error was caused by something else (a database error, for example), it's kept inside. `Unwrap` lets `errors.Is` and `errors.As` see it. It's logged and **never** sent to the client.

**`iota`** numbers the constants for you: `Internal` is 0, `Invalid` is 1, and so on. `Internal` is first on purpose, so a `Kind` someone forgot to set is treated as our fault, not the client's.

Now the features use it. In `internal/menu/menu.go`, replace the two sentinels:

```go
var (
	ErrDishNotFound = apperr.New(apperr.NotFound, "dish-not-found", "That dish isn't on the menu.")
	ErrBadDish      = apperr.New(apperr.Invalid, "bad-dish", "A dish needs a name and a positive price.")
)
```

And in `internal/orders/orders.go`:

```go
var (
	ErrOrderNotFound   = apperr.New(apperr.NotFound, "order-not-found", "We can't find that order.")
	ErrBadQuantity     = apperr.New(apperr.Invalid, "bad-quantity", "You can order between 1 and 20 plates.")
	ErrDishUnavailable = apperr.New(apperr.RuleBroken, "dish-unavailable", "That dish has finished for today.")
	ErrShopClosed      = apperr.New(apperr.RuleBroken, "shop-closed", "Mama Put is closed. We open at 7am.")
	ErrBadStatusChange = apperr.New(apperr.Conflict, "bad-status-change", "An order can't go back to an earlier status.")
)
```

They're still sentinels: made once, shared, checked with `errors.Is`. Your tests from lesson 5 pass without a change. Run `go test ./...` to see.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2: One Error Handler]].

## About this lesson
<!-- bite: ecc19697-f87d-4d2d-ad60-769aaa80cc0c -->

Part 1 of 2 of the old lesson *Errors and Structured Responses*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2: One Error Handler]] until it is brought to the standard.
