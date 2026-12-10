---
id: 2b795344-e5ab-4de3-8003-d10da39c5995
---

# Input Validation 1: Describing Good Input

**Input validation means checking everything a request brings in (the body, the path, the query) at the door, before any of it reaches your rules or your data, and refusing it with a clear message if it's the wrong shape.** Go's standard library gives you a JSON decoder that can be made strict and a way to cap the body's size. For checking the values themselves, almost every Go team adds one package, `go-playground/validator`.

## Before you start
<!-- bite: 9fe4cac2-672a-4123-bd40-0c35d2588655 -->

You should have:

1. Finished [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|lesson 5]], so Mama Put API has services behind small interfaces and `go test ./...` passes.
2. Read [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] if you want the idea before the Go version. It's not required.

After this lesson you will be able to:

1. Decode a JSON body strictly: size-capped, one object, no unknown fields.
2. Turn every decoding failure into a message a client developer can act on.
3. Check values with struct tags, and report every bad field at once.
4. Parse path and query values into real types, and refuse bad ones.
5. Say which checks belong at the door and which belong in the service.

## Where we stopped
<!-- bite: a2ff2072-7f65-4058-8875-494714ebbc2a -->

The handlers decode bodies with a plain `json.NewDecoder(r.Body).Decode(&in)`. Here's what gets through today:

```bash
# a field that doesn't exist: silently ignored
curl -X POST localhost:8080/menu -H "X-Staff-Key: mama-secret" \
  -d '{"name":"Moi moi","priceNaira":800,"isFree":true}'

# a typo: also silently ignored, so the price is 0 and the service says "bad dish"
curl -X POST localhost:8080/menu -H "X-Staff-Key: mama-secret" \
  -d '{"name":"Moi moi","pricenaira":800}'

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

1. **The content type.** A client must say it's sending JSON. `mime.ParseMediaType` reads `application/json; charset=utf-8` correctly, so we compare only the type itself. This replaces the `onlyJSON` middleware from lesson 3's practice: the check now lives where bodies are read.
2. **`http.MaxBytesReader`** wraps the body so that reading more than 1 MB fails with an error instead of carrying on. Without it, a client can send gigabytes and your server will try to hold it all. A menu item is a few hundred bytes; 1 MB is generous. It also tells the server to close the connection, so the client can't keep pushing.
3. **`DisallowUnknownFields`** makes the decoder fail on any field the struct doesn't have. `"pricenaira"` with a small n is now an error that names it, instead of a silent zero.
4. **One object only.** After decoding, we try to decode again into an empty struct, and expect `io.EOF`, which means "nothing left". A body like `{"name":"Moi moi"}{"name":"Akara"}` would otherwise be half-read without anyone noticing.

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

What each part does:

1. **`validate` is a package-level variable.** Lesson 5 said "no globals for dependencies", and this is the exception that proves the rule: the validator holds no data about your app, it's safe to use from many goroutines at once, and it caches what it learns about each struct, so building one per request would be slow. One shared copy is what its authors recommend.
2. **`RegisterTagNameFunc`** makes error messages use the JSON name (`priceNaira`) instead of the Go name (`PriceNaira`). The client never sees Go names.
3. **`Decode[T any]`** is a **generic** function. `T` is a type the caller picks: `httpx.Decode[menu.NewDish](w, r)` returns a `menu.NewDish`. One function, the same strict rules, for every input type in the app.
4. **`toInputError`** collects **every** failing field, not just the first. A client who sent an empty name and a negative price learns about both in one round trip.

**Next:** [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Input Validation 2: Checking Every Request]].

## About this lesson
<!-- bite: def35dd6-621b-4726-b6f6-d5619d03bd7a -->

Part 1 of 2 of the old lesson *Input Validation*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/02-the-core-backend/008-validation-2|Input Validation 2: Checking Every Request]] until it is brought to the standard.
