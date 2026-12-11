---
id: 2b795344-e5ab-4de3-8003-d10da39c5995
---

# Input Validation 1: Describing Good Input

Mama Put API now has clean services behind small interfaces, but its handlers still believe every word a client sends. A typo in a field name quietly becomes a price of 0, and a body the size of a library is read to the end. So how do we describe good input, and refuse everything else at the door?

## Before you start
<!-- bite: 9fe4cac2-672a-4123-bd40-0c35d2588655 -->

You should have:

1. Finished [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]], so Mama Put API has services behind small interfaces and `go test ./...` passes.
2. Read [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] if you want the idea before the Go version. It's not required.

After this lesson you will be able to:

1. Decode a JSON body strictly: size-capped, one object, no unknown fields.
2. Turn every decoding failure into a message a client developer can act on.
3. Check values with struct tags, and report every bad field at once.
4. Explain why the app shares one validator instead of making one per request.

Using the checks in every handler, for path and query values too, is [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Input Validation 2]].

## What input validation is
<!-- bite: 013ab70a-306c-4d4e-8ac4-699768e2a0e7 -->

**Input validation means checking everything a request brings in (the body, the path, the query) at the door, before any of it reaches your rules or your data, and refusing it with a clear message if it's the wrong shape.**

Go's standard library gives you a JSON decoder that can be made strict, and a way to cap the body's size. For checking the values themselves, almost every Go team adds one package, `go-playground/validator`. This is part 1 of 2: we build the strict decoder and the value checks. Part 2 puts them in every handler.

## Where we stopped
<!-- bite: a2ff2072-7f65-4058-8875-494714ebbc2a -->

The handlers decode bodies with a plain `json.NewDecoder(r.Body).Decode(&in)`. Here's what gets through today:

```bash
# a field that doesn't exist: silently ignored
curl -X POST localhost:8080/menu -H "X-Staff-Key: mama-secret" \
  -d '{"name":"Moi moi","priceNaira":800,"isFree":true}'

# a typo: also silently ignored, so the price is 0 and the service says "bad dish"
curl -X POST localhost:8080/menu -H "X-Staff-Key: mama-secret" \
  -d '{"name":"Moi moi","priceNiara":800}'

# a 2 GB body: read until the server runs out of memory
# an ID that can't be an ID: GET /menu/abc is looked up like any other
```

None of these are Mama's rules. They're about the **shape** of what came in. They need checking before the service ever sees them.

## Think of it like this
<!-- bite: c7b51101-3c4b-4738-9543-3326b463b709 -->

At Mama's stand, her son at the gate checks every order slip before it reaches her. Is it actually an order slip, not a shopping list? Is it readable? Is there a dish name and a number of plates? If not, he hands it straight back: "you forgot to say how many plates".

He doesn't decide if Mama has enough jollof left. That's Mama's job, because only she knows. He only checks that the slip makes sense.

**Where the picture stops working.** The son reads every slip with his eyes. Your server will meet slips written by programs that try to break it: slips the size of a library, slips with a thousand extra lines. The checks at the door have to be strict in ways no human gate-keeper would need.

## Terms used in this lesson
<!-- bite: 1aa25d0b-a9a7-4eef-a69e-e8b79e239c77 -->

1. **Validation**: This means checking that input has the right shape and sensible values: a name that's present and not too long, a price that's a positive number.
2. **Business rule**: This is a rule that needs to know the state of the app to check: "the dish is available", "the shop is open". It lives in the service, not at the door.
3. **Decoding**: This means turning the JSON text of a body into a Go value, like a `menu.NewDish`.
4. **Unknown field**: This is a field in the JSON that the Go struct doesn't have. By default Go ignores it. That's how typos hide.
5. **Struct tag**: This is the little label in backticks after a field, like `` `json:"name" validate:"required"` ``. Packages read the tags meant for them.
6. **Generic function**: This is a function that works with many types, given as a **type parameter** in square brackets, like `Decode[menu.NewDish]`.

## What to install
<!-- bite: c4fab0f1-4f71-462b-b308-a0fc7f1b8097 -->

One package, for checking values:

```bash
go get github.com/go-playground/validator/v10
```

`go get` downloads the package and records it in `go.mod`, with the exact version, under a new `require` line. It also writes `go.sum`, a list of fingerprints for every downloaded file, so anyone who builds the project later gets exactly the same code, or a loud error. Commit both files.

The `/v10` at the end is part of the import path. When a Go package makes a breaking change, its import path gets a new version number, so old code that imports `/v9` keeps working.

Everything else in this lesson is from the standard library.

## Step 1: one strict decoder for every handler
<!-- bite: cb04ffb4-d0ae-4507-bc80-55fafd8c8d4d -->

Every handler that reads a body will use the same function, so the rules are the same everywhere. Replace `ReadJSON` in `internal/httpx/json.go` with this:

```go
package httpx

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"mime"
	"net/http"
	"strings"
)

const maxBodyBytes = 1 << 20 // 1 MB

// InputError means the request itself was wrong: bad JSON, a bad value, a bad ID.
type InputError struct {
	Message string       `json:"error"`
	Fields  []FieldError `json:"fields,omitempty"`
}

type FieldError struct {
	Field   string `json:"field"`
	Message string `json:"message"`
}

func (e *InputError) Error() string { return e.Message }

func decodeJSON(w http.ResponseWriter, r *http.Request, dst any) error {
	mediaType, _, _ := mime.ParseMediaType(r.Header.Get("Content-Type"))
	if mediaType != "application/json" {
		return &InputError{Message: "send the body as JSON, with Content-Type: application/json"}
	}

	dec := json.NewDecoder(http.MaxBytesReader(w, r.Body, maxBodyBytes))
	dec.DisallowUnknownFields()

	if err := dec.Decode(dst); err != nil {
		return &InputError{Message: describeJSONError(err)}
	}
	if err := dec.Decode(&struct{}{}); !errors.Is(err, io.EOF) {
		return &InputError{Message: "the body must hold one JSON object, and nothing after it"}
	}
	return nil
}
```

Four protections, in the order they happen:

1. **The content type.** A client must say it's sending JSON. `mime.ParseMediaType` reads `application/json; charset=utf-8` correctly, so we compare only the type itself. This replaces the `onlyJSON` middleware from the [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]] practice: the check now lives where bodies are read.
2. **`http.MaxBytesReader`** wraps the body so that reading more than 1 MB fails with an error instead of carrying on. Without it, a client can send gigabytes and your server will try to hold it all. A menu item is a few hundred bytes; 1 MB is generous. It also tells the server to close the connection, so the client can't keep pushing.
3. **`DisallowUnknownFields`** makes the decoder fail on any field the struct doesn't have. `"priceNiara"`, with two letters swapped, is now an error that names it, instead of a silent zero. (One thing it won't catch: Go matches names without caring about upper or lower case, so `"pricenaira"` still lands in `PriceNaira`. That's harmless, since the value goes where it was meant to.)
4. **One object only.** After decoding, we try to decode again into an empty struct, and expect `io.EOF`, which means "nothing left". A body like `{"name":"Moi moi"}{"name":"Akara"}` would otherwise be half-read without anyone noticing.

## Messages a person can read
<!-- bite: eb5489c7-2937-43c9-bb05-793631045fb1 -->

The error messages are the other half of the job. Go's JSON errors are written for Go programmers (`json: cannot unmarshal string into Go struct field NewDish.priceNaira of type int`). The person reading yours is building a phone app. Add this:

```go
func describeJSONError(err error) string {
	var syntaxErr *json.SyntaxError
	var typeErr *json.UnmarshalTypeError
	var tooBig *http.MaxBytesError

	switch {
	case errors.Is(err, io.EOF):
		return "the body is empty"
	case errors.Is(err, io.ErrUnexpectedEOF):
		return "the JSON is cut off before the end"
	case errors.As(err, &syntaxErr):
		return fmt.Sprintf("the JSON is broken near character %d", syntaxErr.Offset)
	case errors.As(err, &typeErr):
		return fmt.Sprintf("%q must be a %s", typeErr.Field, typeErr.Type)
	case errors.As(err, &tooBig):
		return fmt.Sprintf("the body is larger than %d bytes", tooBig.Limit)
	case strings.HasPrefix(err.Error(), "json: unknown field "):
		field := strings.TrimPrefix(err.Error(), "json: unknown field ")
		return fmt.Sprintf("%s is not a field we accept", field)
	default:
		return "the body isn't valid JSON"
	}
}
```

`errors.As` is the partner of `errors.Is`. `errors.Is` asks "is it this exact error?"; `errors.As` asks "is it an error of this **type**, and if so, give it to me", so you can read its fields, like `syntaxErr.Offset`. The unknown-field error has no type of its own in the standard library, so we read its message. That's the one ugly line in this lesson, and it's the usual way Go code handles it.

## Step 2: checking values with tags
<!-- bite: 69007366-e864-42f0-b0e0-4122cad267cd -->

The decoder now guarantees the JSON has the right **fields** with the right **types**. It doesn't check the **values**: an empty name, a price of -500, a name of 4,000 characters all decode fine.

That's what `validator` is for. You describe the rules in a `validate` tag on each field. Update the input types in `internal/menu/menu.go`:

```go
type NewDish struct {
	Name       string `json:"name"       validate:"required,max=80"`
	PriceNaira int    `json:"priceNaira" validate:"required,gt=0,lte=1000000"`
	Special    bool   `json:"special"`
}

type DishChanges struct {
	Name       *string `json:"name"       validate:"omitempty,min=1,max=80"`
	PriceNaira *int    `json:"priceNaira" validate:"omitempty,gt=0,lte=1000000"`
	Available  *bool   `json:"available"`
	Special    *bool   `json:"special"`
}
```

Read the tags like a sentence. A new dish's name is **required** and at **most 80** characters. Its price is required, **greater than 0**, and **less than or equal to** a million naira (a typo guard: nobody's jollof costs ₦15,000,000). For `DishChanges`, `omitempty` means "if this field wasn't sent (the pointer is nil), skip the other rules". When a field is sent, the rules apply to the value it points at.

And in `internal/orders/orders.go`:

```go
type NewOrder struct {
	DishID   string `json:"dishId"   validate:"required,numeric"`
	Quantity int    `json:"quantity" validate:"required,min=1,max=20"`
}

type StatusChange struct {
	Status Status `json:"status" validate:"required,oneof=pending ready collected"`
}
```

`oneof` lists the only values allowed. `numeric` means only digits, since our dish IDs are numbers written as text.

## Running the checks: `Decode[T]`
<!-- bite: 0dd66ec0-992f-4518-9e4c-b0b21d0851b0 -->

Now the code that runs the checks. Add to `internal/httpx/json.go`:

```go
var validate = newValidator()

func newValidator() *validator.Validate {
	v := validator.New(validator.WithRequiredStructEnabled())
	v.RegisterTagNameFunc(func(f reflect.StructField) string {
		name, _, _ := strings.Cut(f.Tag.Get("json"), ",")
		return name
	})
	return v
}

// Decode reads a JSON body into a T and checks its validate tags.
func Decode[T any](w http.ResponseWriter, r *http.Request) (T, error) {
	var v T
	if err := decodeJSON(w, r, &v); err != nil {
		return v, err
	}
	if err := validate.Struct(v); err != nil {
		return v, toInputError(err)
	}
	return v, nil
}

func toInputError(err error) error {
	var invalid validator.ValidationErrors
	if !errors.As(err, &invalid) {
		return err
	}
	fields := make([]FieldError, 0, len(invalid))
	for _, fe := range invalid {
		fields = append(fields, FieldError{Field: fe.Field(), Message: describeRule(fe)})
	}
	return &InputError{Message: "some fields are not valid", Fields: fields}
}

func describeRule(fe validator.FieldError) string {
	switch fe.Tag() {
	case "required":
		return "is required"
	case "max":
		return "must be at most " + fe.Param() + " long"
	case "min":
		return "must be at least " + fe.Param()
	case "gt":
		return "must be more than " + fe.Param()
	case "lte":
		return "must be at most " + fe.Param()
	case "oneof":
		return "must be one of: " + fe.Param()
	case "numeric":
		return "must be a number"
	default:
		return "is not valid (" + fe.Tag() + ")"
	}
}
```

Add `"reflect"` and `"github.com/go-playground/validator/v10"` to the imports.

## What `Decode` does
<!-- bite: 919bb00b-3c35-400b-b8b3-5bc91bd3ee2c -->

What each part does:

1. **`validate` is a package-level variable.** [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] said "no globals for dependencies", and this is the exception that proves the rule: the validator holds no data about your app, it's safe to use from many goroutines at once, and it caches what it learns about each struct, so building one per request would be slow. One shared copy is what its authors recommend.
2. **`RegisterTagNameFunc`** makes error messages use the JSON name (`priceNaira`) instead of the Go name (`PriceNaira`). The client never sees Go names.
3. **`Decode[T any]`** is a **generic** function. `T` is a type the caller picks: `httpx.Decode[menu.NewDish](w, r)` returns a `menu.NewDish`. One function, the same strict rules, for every input type in the app.
4. **`toInputError`** collects **every** failing field, not just the first. A client who sent an empty name and a negative price learns about both in one round trip.

## Seeing the whole door
<!-- bite: e2d4f764-f081-4c2c-b78b-c2f1ab84c5a3 -->

Here is every body's trip through the door, in the order the code runs the checks. The first check that fails answers 400 and the rest never run. Only the last one, the tags, collects every bad field before answering.

![A POST /menu body passes five checks in order: Content-Type is application/json, under 1 MB, only known fields, one object then nothing, and the validate tags; text/plain gets 400 send the body as JSON, a typo like priceNiara gets 400 naming the field, and a name of "" with a price of -5 gets one 400 listing both fields; a body that passes all five becomes a clean menu.NewDish for the service](../../../images/nh-strict-decoder.svg)

## The Go in this lesson
<!-- bite: bcedff4d-1ab8-4654-bc76-a2529057022d -->

1. **`const maxBodyBytes = 1 << 20`**: `<<` shifts the bits of 1 left by 20 places, which is 2 to the power 20, 1,048,576. It's the usual way to write "one megabyte" in Go.
2. **`type InputError struct { ... }` with `func (e *InputError) Error() string`**: Any type with an `Error() string` method satisfies the built-in `error` interface. So you can make your own error types that carry extra data, like a list of fields.
3. **`` `json:"fields,omitempty"` ``**: `omitempty` in a **json** tag means "leave this field out of the JSON when it's empty". Not the same as `omitempty` in a **validate** tag, which means "skip the rules when it's empty".
4. **`return &InputError{...}`**: We return a pointer to the error, because the `Error` method has a pointer receiver. Then `errors.As(err, &in)` with `var in *InputError` finds it.
5. **`mediaType, _, _ := mime.ParseMediaType(...)`**: The function returns three values; we only want the first. Each `_` throws one away.
6. **`dec.Decode(&struct{}{})`**: `struct{}` is the empty struct type, and `struct{}{}` is a value of it. We decode into it just to see whether anything is left.
7. **`var syntaxErr *json.SyntaxError` then `errors.As(err, &syntaxErr)`**: `errors.As` needs the address of a variable of the error type you're looking for. If the error matches, it fills the variable in and returns true.

## The Go in this lesson, continued
<!-- bite: 84f256ec-a91b-4b16-9527-9a0dfd81c42a -->

The rest of the Go this lesson used.

8. **`fmt.Sprintf("... %d", syntaxErr.Offset)`**: Like `Errorf`, but returns a string instead of an error.
9. **`strings.HasPrefix`, `strings.TrimPrefix`, `strings.Cut`**: Text helpers from the standard `strings` package. `Cut(s, ",")` splits at the first comma, giving the part before, the part after, and whether a comma was found.
10. **`func Decode[T any](w, r) (T, error)`**: A **generic** function. `[T any]` declares a type parameter called `T` that can be any type. Inside, `var v T` makes a zero value of whatever type the caller chose. The caller writes `httpx.Decode[NewDish](w, r)`.
11. **`func(f reflect.StructField) string`**: `reflect` is the package for looking at types while the program runs. The validator uses it to read your tags; here we only read the `json` tag of a field.
12. **`make([]FieldError, 0, len(invalid))`**: `make` builds a slice with a length (0, empty) and a **capacity** (room for `len(invalid)` items), so `append` won't need to grow it.
13. **`"github.com/go-playground/validator/v10"`**: Outside packages are imported by their full path. You use the name the package declares, here `validator`, even though the path ends in `v10`.

## Check your understanding
<!-- bite: ea63caeb-22ad-4bf6-b5b6-e92b8863f867 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2dc46996" -->
   A handler still uses a plain `json.NewDecoder(r.Body).Decode(&in)`, with no `DisallowUnknownFields`. A client sends `{"name":"Moi moi","priceNiara":800}`, with two letters swapped. What happens?

   - [x] It decodes without an error, `PriceNaira` stays 0, and the service refuses a dish with no price
   - [ ] The decoder answers that `priceNiara` is not a field
   - [ ] Go matches `priceNiara` to `PriceNaira` and the price is 800
   - [ ] The server crashes

   <details><summary>Answer</summary>

   An unknown field is ignored by default, so the typo vanishes and the price is the zero value, 0. With `DisallowUnknownFields`, the same body gets a 400 that names `"priceNiara"`. (Go does match names without caring about case, so `"pricenaira"` would have reached `PriceNaira`. A swapped letter matches nothing.)

   </details>

2. <!-- q: mcq id="5637bc73" -->
   A client sends `{"name":"Moi moi","priceNaira":800}{"name":"Akara","priceNaira":300}` to `POST /menu`. Why does `decodeJSON` try to decode a second time after the first one worked?

   - [x] To check nothing comes after the first object; here the second decode doesn't return `io.EOF`, so the request is refused
   - [ ] To read the Akara dish and add it too
   - [ ] To check the first object again with stricter rules
   - [ ] Because `Decode` always needs two calls to finish

   <details><summary>Answer</summary>

   The body must hold exactly one JSON value. Without the second decode, Moi moi would be added and Akara silently ignored.

   </details>

3. <!-- q: exact id="75852c7b" answer="1048576" -->
   `maxBodyBytes` is `1 << 20`. How many bytes is that?

   <details><summary>Answer</summary>

   1,048,576. Shifting 1 left by 20 places doubles it 20 times: $2^{20} = 1{,}048{,}576$, one megabyte.

   </details>

4. <!-- q: mcq id="2ef6192a" -->
   `DishChanges.PriceNaira` is `*int` with `` validate:"omitempty,gt=0,lte=1000000" ``. A client sends `PATCH /menu/1` with the body `{}`. What does validation do?

   - [x] It passes: the pointer is nil, so `omitempty` skips the other rules, and the dish is sent back unchanged
   - [ ] It fails with "priceNaira is required"
   - [ ] It fails with "priceNaira must be more than 0", because nil counts as 0
   - [ ] It panics on the nil pointer

   <details><summary>Answer</summary>

   `omitempty` means "if this field wasn't sent, skip its rules". Every field of `{}` is nil, so nothing is checked and nothing changes. You could decide an empty PATCH is a 400; just decide on purpose.

   </details>

5. <!-- q: open id="c1c40576" -->
   Wiring Dependencies said "no globals for dependencies", yet `validate` is a package-level variable. Why is that fine here?

   <details><summary>Answer</summary>

   The validator holds no data about the app, is safe to use from many goroutines at once, and caches what it learns about each struct. Building one per request would be slow and throw the cache away, so one shared copy is what its authors recommend.

   </details>

## Before moving on
<!-- bite: 871712e2-ea6e-405a-adf1-aba5bd61646a -->

You have a strict decoder (content type, a size cap, no unknown fields, one object) with messages a person can read, and value rules written as tags that report every bad field at once. `Decode[T]` runs both for any input type.

But no handler calls it yet. The handlers still decode the old way, and `GET /menu/abc` is still looked up as if `abc` could be a dish.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Input Validation 2: Checking Every Request]]. Every handler goes through `Decode`, path and query values get parsed too, and we draw the line between the door's checks and Mama's rules.

## Related
<!-- bite: 690b948e-8827-418a-af41-4246221bde0d -->

- [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Previous: Wiring Dependencies]]
- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] — the idea in any framework
- [[languages/02-go/09-generics|Generics]] — type parameters in the Go course
- [[backend/frameworks/express/02-the-core-backend/007-validation-1|The same lesson in Express]] — zod schemas instead of struct tags

## About this lesson
<!-- bite: def35dd6-621b-4726-b6f6-d5619d03bd7a -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, quiz) without running the code again.
- **Level:** Intermediate. Lesson 07, part 1 of 2 on input validation, in [[backend/frameworks/net-http/index|net/http]]. Covers a strict JSON decoder (content type, `MaxBytesReader`, `DisallowUnknownFields`, one object), readable decode errors, `validate` tags and a generic `Decode[T]`. Written for Go 1.24 or later and `go-playground/validator` v10.
- **History:** split from the single "Input Validation" lesson on 2026-12-10.
