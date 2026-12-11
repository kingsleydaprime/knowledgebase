---
id: 09c568b8-97d5-4326-81e8-10f4b2b497b0
---

# Errors and Structured Responses 1: One Shape, in Business Words

Mama Put API now refuses bad input clearly, but it answers in four different shapes, and every package picks its own status codes for its own errors. So how do we make every error say what went wrong in the same way, in words a program can check and a person can read?

## Before you start
<!-- bite: f5e70236-7914-4191-b109-4d6a0d46ad58 -->

You should have:

1. Finished [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Input Validation 2]], so every body goes through `httpx.Decode` and every ID through `httpx.PathID`.
2. Read [[languages/02-go/05-errors|Errors]] in the Go course, or be ready to. This lesson uses wrapping, `errors.Is` and `errors.As` a lot.

After this lesson you will be able to:

1. Wrap and unwrap errors, and say why `errors.Is` looks inside.
2. Give the app one error type that says what **kind** of thing went wrong, without knowing anything about HTTP.
3. Give every error a short code for programs and a message for people.

Turning these errors into responses, in one place, is [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]].

## What a structured response is
<!-- bite: 818f3735-b55d-42b6-95b5-a6272bf671bf -->

**A structured response means every answer your API gives has the same, predictable shape: successes look one way, errors look another, and every error says what went wrong in words a program can check and a person can read.**

In Go, errors are ordinary values that functions return. That makes one design possible that's hard in other languages: handlers **return** their errors, and a single function decides how every error looks on the wire. This is part 1 of 2. Here we give the app one error type that speaks in business words. Part 2 writes the one function that turns it into a response.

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

You met `fmt.Errorf("...: %w", err)` in [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]]. Here's why it matters. Suppose `orders.Service.Place` adds context to an error before returning it:

```go
dish, err := s.dishes.Get(in.DishID)
if err != nil {
	return Order{}, fmt.Errorf("place order for dish %s: %w", in.DishID, err)
}
```

The error that comes out now has the message `place order for dish 7: dish not found`, which is much better in a log. But it's a **new** error value, so `err == menu.ErrDishNotFound` is false. That's why Go has `errors.Is`: it checks the error, then the error it wraps, then the one *that* wraps, all the way down. `%w` is what makes the chain. (`%v` would copy the message and break the chain.)

`errors.As` walks the same chain, looking for an error of a given **type**. That's what the rest of this lesson builds on: wherever an error comes from, and however many layers wrap it, one function at the top can find out what it really is.

![With %w, "handler: place order for dish 7: dish not found" unwraps to "place order for dish 7: dish not found", which unwraps to menu.ErrDishNotFound, an *apperr.Error of kind NotFound, so errors.Is and errors.As find it; with %v the same text is copied but Unwrap gives nil, errors.Is is false, and the client gets a 500 instead of a 404](../../../images/nh-error-chain.svg)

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

## What's in it, and what isn't
<!-- bite: f0954c19-b94d-4e4c-aa83-4fa6844ee409 -->

Look at what's in it and what isn't.

**A `Kind`, not a status code.** The service says "this was not found" or "this broke a rule". It never says 404 or 422. Remember from [[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]]: services don't know HTTP exists. The same error might come out of a background job, where there's no status at all. Only the HTTP layer turns a kind into a number.

**A `Code` for programs, a `Message` for people.** The phone app checks `code == "shop-closed"` to show a "come back at 7" screen. It must never parse the message, because you'll want to reword messages, and translate them one day. The code is a promise; the message isn't.

**`Err` and `Unwrap`.** If the error was caused by something else (a database error, for example), it's kept inside. `Unwrap` lets `errors.Is` and `errors.As` see it. It's logged and **never** sent to the client.

**`iota`** numbers the constants for you: `Internal` is 0, `Invalid` is 1, and so on. `Internal` is first on purpose, so a `Kind` someone forgot to set is treated as our fault, not the client's.

## The features use it
<!-- bite: c4124768-6816-42da-ab36-af234dfde414 -->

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

They're still sentinels: made once, shared, checked with `errors.Is`. Your tests from [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] pass without a change. Run `go test ./...` to see.

## The Go in this lesson
<!-- bite: f167f9dd-61a7-42b7-85f7-85c2d9f618dd -->

1. **`fmt.Errorf("place order for dish %s: %w", id, err)`**: `%w` wraps `err`, so the new error remembers it. Only `%w` does this; `%v` and `%s` just copy the text.
2. **`func (e *Error) Unwrap() error`**: The method `errors.Is` and `errors.As` call to look inside an error. Your own error types should have it whenever they hold a cause.
3. **`type Kind int` with `const ( Internal Kind = iota; Invalid; ... )`**: `iota` counts up from 0 inside a `const` block. Each line without a value repeats the previous one's type and expression, with `iota` one higher. It's Go's way of making an enum.
4. **`t[:1]` and `t[1:]`**: **Slicing** a string: the part from the start up to (not including) index 1, and the part from index 1 to the end. Fine here because codes are plain ASCII letters.
5. **`strings.ToUpper` and `strings.ReplaceAll`**: Make text upper case, and swap every `-` for a space.

## Check your understanding
<!-- bite: b5f603bf-af09-46bf-af10-689cc733cf6a -->

Try each one before you open the answer.

1. <!-- q: mcq id="94fee999" -->
   `orders.Service.Place` returns `fmt.Errorf("place order: %v", menu.ErrDishNotFound)`, with `%v`. Higher up, code checks `errors.Is(err, menu.ErrDishNotFound)`. What does it get?

   - [x] `false`, because `%v` copied the text but didn't keep the error inside
   - [ ] `true`, because the message still says "dish not found"
   - [ ] `true`, because `errors.Is` compares messages
   - [ ] It panics

   <details><summary>Answer</summary>

   Only `%w` wraps. With `%v` the new error has no `Unwrap`, so the chain stops at the outer error and the sentinel is never found. The client would get a 500 instead of a 404.

   </details>

2. <!-- q: exact id="f620becf" answer="4" -->
   The kinds are declared as `Internal Kind = iota`, then `Invalid`, `Unauthenticated`, `Forbidden`, `NotFound`, `Conflict`, one per line. What number is `NotFound`?

   <details><summary>Answer</summary>

   4. `iota` starts at 0 and goes up by one each line: Internal 0, Invalid 1, Unauthenticated 2, Forbidden 3, NotFound 4.

   </details>

3. <!-- q: mcq id="86d73f47" -->
   Mama Put's phone app wants to show a "come back at 7" screen when the shop is closed. What should it check?

   - [x] `code == "shop-closed"`
   - [ ] The message contains "closed"
   - [ ] The status is 422
   - [ ] The message equals "Mama Put is closed. We open at 7am."

   <details><summary>Answer</summary>

   The code is a promise that won't change; the message can be reworded or translated. And 422 is shared by every broken rule, like a finished dish.

   </details>

4. <!-- q: gap id="076db0f0" answers="Not enough portions" -->
   An error has `Code: "not-enough-portions"`. `Title()` swaps each `-` for a space and makes the first letter upper case, so it returns ___.

   <details><summary>Answer</summary>

   `Not enough portions`. Only the first letter changes case.

   </details>

5. <!-- q: open id="41badf46" -->
   Why does `apperr.Error` have a `Kind` and not a `Status int`?

   <details><summary>Answer</summary>

   Services return these errors, and services don't know about HTTP. The same error could come out of a background job, a gRPC call or a command-line tool, each with its own way of saying "not found". Only the HTTP layer turns a kind into a status.

   </details>

## Before moving on
<!-- bite: b5c982a5-f323-4475-ab7f-70928cb46514 -->

Every error in the app is now an `*apperr.Error`, or wraps one: a kind, a code for programs, a message for people, and a cause that stays private. `errors.Is` and `errors.As` find them through any number of wraps.

But nothing turns them into responses yet. Each package still has its own `writeError`, and a phone app still meets four shapes.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2: One Error Handler]]. Request IDs, the problem-details shape, and handlers that return their errors to one function.

## Related
<!-- bite: f39b0952-6a13-4c87-931d-8e83533af86d -->

- [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Previous: Input Validation 2]]
- [[languages/02-go/05-errors|Errors]] — wrapping, `errors.Is` and `errors.As` in the Go course
- [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] — the idea across languages
- [[backend/frameworks/express/02-the-core-backend/009-errors-1|The same lesson in Express]] — an `AppError` class

## About this lesson
<!-- bite: ecc19697-f87d-4d2d-ad60-769aaa80cc0c -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, quiz) without running the code again.
- **Level:** Intermediate. Lesson 09, part 1 of 2 on errors and structured responses, in [[backend/frameworks/net-http/index|net/http]]. Covers wrapping with `%w`, `errors.Is` and `errors.As`, and one `apperr.Error` type with a kind, a code, a message and a cause. Written for Go 1.24 or later.
- **History:** split from the single "Errors and Structured Responses" lesson on 2026-12-10.
