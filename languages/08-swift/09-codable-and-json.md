---
id: 4475e416-82f2-4083-ba24-73be2c809121
---

# Codable and JSON

**Codable is Swift's built-in way of turning your types into JSON and back again, with the mapping synthesised by the compiler as long as every property is itself Codable.**

## Before you start
<!-- bite: bafab62c-ea21-48ae-a3bf-21555a0f362e -->

You should already be able to write a raw-valued enum and say what an unknown raw value returns from [[languages/08-swift/05-enums-and-pattern-matching|05 — Enums and Pattern Matching]], and read a throwing call with `try` from [[languages/08-swift/06-error-handling|06 — Error Handling]].

After this lesson you will be able to:

1. Decode a three-field JSON object into a `Codable` struct with no hand-written mapping.
2. Convert snake-case server keys by strategy or per-property `CodingKeys`, and say what omitting a key excludes.
3. Name the date strategies and set one explicitly instead of inheriting the default.
4. Decode leniently where it counts: missing or null fields, unknown enum values, and one bad element in a list.

Every trace here is modelled in Python beside the rule it illustrates — synthesised conformance and the date parsers are stated language rules, and the Swift snippets are written-not-run (see "About this lesson").

## What Codable and JSON are
<!-- bite: 0ab16fd3-166a-4d09-9c70-55f07f38bc24 -->

[[languages/08-swift/08-structs-classes-and-initialisation|Lesson 08]] left every model type fully built, with all its starting data in place. But models in an app rarely stay on the device: a server sends JSON, the app builds a `User` from it, and later sends one back. Codable is the built-in mechanism for that round trip. Mark a struct `Codable` and the compiler writes the mapping for you — property by property, type-checked — leaving only the two decisions the notes keep returning to: dates, and values the server invents after your build shipped.

## Think of it like this
<!-- bite: bf5e200b-b662-4b62-a68b-d9665ebf8f9d -->

Think of a customs form that fills itself in from the parcel. Every labelled box on the form matches a labelled part of the parcel, so packing is just walking the labels in order, and unpacking is the same walk backwards. A `Codable` type is a parcel whose labels the compiler generates: each property is a box, each JSON key its label, and no clerk re-types the form by hand.

**Where the analogy stops working.** A real form accepts whatever handwriting fills it, and a wrong date format is somebody's problem at the border. The synthesised mapping is stricter and plainer: a date in the wrong format, a missing non-optional key, or an enum value the installed build cannot name fails the decode outright. The two customisations in this lesson exist exactly at those labelled boxes.

## Where we stopped
<!-- bite: 5fb899af-0daf-463d-8a47-7a206dca29d9 -->

The LoadState snippet from [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]] is the thread so far, reached by name; this lesson adds standalone snippets of its own — the User decode programme, the snake-case fragment, the Product custom decoder and the Status and Safe fragments. No cumulative project folder was invented for them. A snippet shown in full is a whole programme; a snippet leaning on a decoder, a `data` value or an `Item` defined elsewhere is labelled a fragment. Outputs are what each snippet should print or return, modelled in `scripts/diagrams/swift_course.py`; nothing here was run on the authoring machine.

## Terms used in this lesson
<!-- bite: 33d503d6-c12f-40b2-8e60-a99330df60e3 -->

1. **Codable**: The combined conformance for turning a type into data and back. A type conforming to both halves gets both directions.
2. **Synthesised conformance**: Encoding and decoding written by the compiler automatically, as long as every property is itself Codable.
3. **`CodingKeys`**: The enum naming the JSON keys a type codes, one case per property included in the mapping.
4. **Key decoding strategy**: A decoder setting, like `.convertFromSnakeCase`, that rewrites server keys to property names in bulk.

## Terms used in this lesson: failure handling
<!-- bite: 2f7507ed-6ca7-4f2e-8a1b-fd892387d86c -->

5. **Date decoding strategy**: A decoder setting deciding how JSON date text becomes a `Date`, set explicitly rather than inherited.
6. **`decodeIfPresent`**: Decoding an optional from a key that may be missing or null, returning nil for either.
7. **`DecodingError`**: The error a failed decode throws, carrying which key or type failed and the coding path to it.
8. **Coding path**: The trail of keys from the JSON root to the value that failed, held in the error's context.

## The free case
<!-- bite: fd23fcdc-a78a-4e88-939d-f77f7a4b080f -->

```swift
struct User: Codable {
    let id: String
    let name: String
    let email: String
}

let user = try JSONDecoder().decode(User.self, from: data)
let data = try JSONEncoder().encode(user)
```

**The compiler synthesises the encoding and decoding** as long as every property is itself `Codable`. Nested structs, arrays, optionals and enums with raw values all work automatically.

**This is one of Swift's best features** — no annotations, no reflection, no third-party library, and it's type-checked.

## The free case: three fields, no mapping
<!-- bite: 2d5fa7fa-77f8-4d00-8eb0-4a868e398e8e -->

The fragment leans on a `data` value defined elsewhere. Modelled over one JSON object — `id` is `"u1"`, `name` is `"Ada"`, `email` is `"ada@example.com"` — the synthesised decode carries exactly the struct's $3$ fields, in the model's dictionary, and the synthesised encode of that value reproduces the same $3$-field object. That round trip is the whole free case: the property kinds the synthesis covers automatically are nested structs, arrays, optionals and raw-value enums, $4$ kinds named in the notes. The synthesis itself is a stated compiler rule; the field-by-field round trip is the modelled part.

## Step 1: predict the decoded user
<!-- bite: 7192c109-457c-4345-aa14-32fe37dfbe8d -->

Write the User snippet as a whole programme — the JSON text is spelled out in the programme, so nothing leans on a `data` defined elsewhere — and predict the three printed lines before you look at the code:

## Step 1: the programme
<!-- bite: d1bae10e-c1ae-4449-9c0d-d231a9c36ef3 -->

```swift
import Foundation
struct User: Codable {
    let id: String
    let name: String
    let email: String
}
let json = """
{"id":"u1","name":"Ada","email":"ada@example.com"}
"""
do {
    let data = Data(json.utf8)
    let user = try JSONDecoder().decode(User.self, from: data)
    print(user.name)
    print(user.email)
    print(user.id)
} catch {
    print("failed")
}
```

**Done when** the programme should print `Ada`, `ada@example.com` and `u1`, in that order — written-not-run here, so on your machine the lines either match that or they do not, and deleting the `email` field from the JSON while keeping the struct should move the outcome to the `failed` line by the missing-key rule in Worked example 2.

## Key naming
<!-- bite: 5a5ed79a-d0b3-444d-b338-e43736bd5238 -->

```swift
let decoder = JSONDecoder()
decoder.keyDecodingStrategy = .convertFromSnakeCase    // user_name → userName
```

Or per-property:

```swift
struct User: Codable {
    let id: String
    let displayName: String

    enum CodingKeys: String, CodingKey {
        case id
        case displayName = "display_name"
    }
}
```

**Defining `CodingKeys` means listing every key you want included** — omitting one excludes that property entirely, which is either the bug or the feature depending on intent.

## Key naming: converting and omitting
<!-- bite: 18ade6a9-d855-49b5-9ac9-ba2ad7152a2f -->

Modelled one key at a time. The strategy conversion turns `display_name` into `displayName` and `user_id` into `userId`, rewriting each underscore-joined key into camelCase before the synthesised mapping sees it; a key with no underscore, like `id`, passes through unchanged. The per-property form is the surgical version: `CodingKeys` lists exactly $2$ keys here, `id` and `displayName`, with the second renamed to the server's `display_name`. Because defining `CodingKeys` means listing every key included, a property left off the list is excluded from coding entirely — modelled once by a JSON object carrying an extra `secret` key, which the $2$-key decoded model does not carry.

## Dates, which is where it usually goes wrong
<!-- bite: 9e67546b-8edb-48b8-a72d-5d0f37cfd77e -->

```swift
decoder.dateDecodingStrategy = .iso8601                     // the common case
decoder.dateDecodingStrategy = .secondsSince1970
decoder.dateDecodingStrategy = .custom { ... }
```

**The default is `.deferredToDate`, which is a Core Data timestamp format nobody's API uses.** Set the strategy explicitly, always — a mismatched date format is the most common Codable failure.

**And note `.iso8601` doesn't accept fractional seconds by default**, which many APIs send. If you're getting date failures from a well-formed ISO string, that's why — use a custom formatter.

## Dates: the strategies are named, not run
<!-- bite: 8298c246-89d1-4255-ad38-774338bbb086 -->

Counted as named, $4$ strategies in all: the inherited default `deferredToDate` first, then the three setups the fragment spells out — `.iso8601`, `.secondsSince1970` and `.custom`. Their parsing behaviour is labelled reference at the originals' depth, not modelled from a run: the default is a Core Data timestamp format the notes say no API uses, so it is set explicitly, always; `.iso8601` is the common case and does not accept fractional seconds by default, which is why a well-formed ISO string with fractions can still fail until a custom formatter handles it. Nothing in the model parses a date; the names and the two warnings are the lesson.

## Custom decoding
<!-- bite: 11e113c8-5ea2-4ce1-99b5-c7072fa9ee33 -->

When the synthesised version isn't enough:

```swift
struct Product: Decodable {
    let id: String
    let price: Decimal
    let tags: [String]

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        id = try c.decode(String.self, forKey: .id)

        // API sends price as a string
        let raw = try c.decode(String.self, forKey: .price)
        price = Decimal(string: raw) ?? 0

        // tags may be absent
        tags = try c.decodeIfPresent([String].self, forKey: .tags) ?? []
    }
}
```

**`decodeIfPresent` with a default is the workhorse** — it handles both "key missing" and "value is null".

## Custom decoding: missing and null collapse
<!-- bite: 1021a95c-a838-4bf0-ac6c-fd7a4e491f3c -->

This fragment is a custom decoder leaning on a `Decoder` supplied by the framework, so it stays a labelled fragment and its container spelling is a stated shape at the originals' depth. The logic inside it is modelled over three payloads. A full payload — price string `"12.50"`, tags `["new"]` — decodes the price to the decimal $12.50$ and keeps the tags. A payload with the tags key missing entirely gives the default, $[]$. A payload with tags present but null also gives $[]$ — the two absences the notes name, "key missing" and "value is null", collapse through `decodeIfPresent` to the same default. The price conversion is the other half: the API's string is decoded as a string, then turned into a `Decimal`, with $0$ as the fallback when the string is not a number.

## The mobile-specific trap: strict enums
<!-- bite: b0d6eeb6-f3c0-4050-b954-a6f9bca87312 -->

```swift
enum Status: String, Codable { case active, suspended }
```

**If the server adds `"archived"`, decoding fails and the whole object is lost.** Old app versions live for years, so this breaks users who can't update → [[mobile/08-networking-on-mobile|API compatibility]].

**The fix:**

```swift
enum Status: String, Codable {
    case active, suspended, unknown

    init(from decoder: Decoder) throws {
        let raw = try decoder.singleValueContainer().decode(String.self)
        self = Status(rawValue: raw) ?? .unknown
    }
}
```

**Do this for every server-controlled enum.** It's a two-minute change that prevents a class of production breakage you cannot hotfix.

## The mobile-specific trap: archived, strictly and loosely
<!-- bite: 3f202941-ae29-4c47-adac-b957be7912ce -->

Modelled over the $2$ strict cases, `active` and `suspended`. The server value `"archived"` is not among them, so strict decoding returns no value — in lesson terms, the whole object decode fails and is lost. With the fix, the case list grows to $3$ by adding `unknown`, and the same `"archived"` decodes to `unknown` instead of failing: the raw lookup misses, the `?? .unknown` fallback catches it, and the surrounding object survives. That is the production rule at [[languages/08-swift/05-enums-and-pattern-matching|lesson 05]]'s depth, modelled here as two lookups.

## Failing gracefully on lists
<!-- bite: 5aa2ae9d-d3b9-44ec-a3bd-e31e16ce8a74 -->

One bad element shouldn't lose the whole response:

```swift
struct Safe<T: Decodable>: Decodable {
    let value: T?
    init(from decoder: Decoder) throws {
        value = try? decoder.singleValueContainer().decode(T.self)
    }
}

let items = try decoder.decode([Safe<Item>].self, from: data).compactMap(\.value)
```

**Whether you want this is a judgement call** — silently dropping records hides server bugs. **Log what you dropped.**

## Failing gracefully on lists: three elements
<!-- bite: 7982ec8c-fb8f-4313-b80e-e7d7738c1191 -->

Modelled over a $3$-element list whose middle element is malformed — an object with no `id`. Each element decodes through `Safe` as a value or nil: `a`, then nil for the malformed middle, then `c`. The `compactMap` drops the nil, keeping $2$ values, `a` and `c`, and dropping $1$. The fragment leans on `Item` and a `data` value defined elsewhere, so it stays labelled; the keep-two-drop-one trace is the modelled part, and the judgement call stands as written in the notes: dropping records silently hides server bugs, so log what was dropped.

## Debugging failures
<!-- bite: a0a4ff98-901b-4855-99df-464e04efd22d -->

`DecodingError` is genuinely informative if you read it:

```swift
catch let DecodingError.keyNotFound(key, context) {
    print("Missing '\(key.stringValue)' at \(context.codingPath)")
} catch let DecodingError.typeMismatch(type, context) {
    print("Expected \(type) at \(context.codingPath)")
}
```

**`context.codingPath` tells you exactly where in the JSON it failed** — print it rather than guessing. Most "Codable is confusing" experiences are from catching the error generically and losing this.

## Debugging failures: reading the path
<!-- bite: b5440c1a-8d78-413f-a7b4-03d75abcb11e -->

Modelled as counting and joining. The fragment patterns $2$ error cases, `keyNotFound` and `typeMismatch`, each carrying a context whose coding path names the failure site. Joined as the model joins it, the path `user` then `email` reads `user.email` — the nested location a generic catch would have thrown away. The catch spellings lean on `DecodingError` from the framework, so they stay labelled fragments at the originals' depth; the lesson they teach is the habit: pattern-match the two cases, and print the coding path rather than guessing.

## Seeing the pipeline
<!-- bite: 137dd100-287a-4351-bb3d-10c545785fc4 -->

One picture for the lesson: the synthesised round trip, the snake-case conversion, the custom Product defaults, both Status outcomes, and the Safe list:

![Codable synthesis traced: a three field JSON object decodes into a User with no hand written mapping, snake case keys display_name and user_id become displayName and userId, a custom decoder turns the price string into Decimal and missing or null tags into an empty list, a strict Status loses archived where the unknown fallback keeps it, and a safe list of three elements keeps two after dropping one malformed element](images/sw-codable-pipeline.svg)

## Key insight
<!-- bite: 603aef7d-b1c5-4b79-bf75-acc6477b114f -->

**Codable removes the boilerplate and the reflection cost, and leaves you exactly two decisions: dates and unknown values.** Both have a correct answer — set the date strategy explicitly, and give every server-controlled enum an `unknown` case — and both are cheap to get right up front and expensive to discover in production.

## The Swift in this lesson
<!-- bite: bdce6722-a6e1-44f5-9489-2b88ce1bebb3 -->

1. **The free case**: a $3$-field `User` decodes and re-encodes with no hand-written mapping, properties themselves Codable — nested structs, arrays, optionals and raw enums, $4$ kinds, all automatic.
2. **Key naming two ways**: `.convertFromSnakeCase` rewriting `display_name` and `user_id` in bulk, or a $2$-key `CodingKeys` renaming per property — with anything unlisted excluded outright.
3. **Dates set explicitly**: $4$ named strategies counting the `deferredToDate` default nobody's API uses, `.iso8601` for the common case without fractional seconds by default, `.custom` for the rest.
4. **Custom decoding**: a price string becoming the decimal $12.50$, and `decodeIfPresent` collapsing missing and null tags to the same $[]$ default.
5. **Lenient where it matters**: `"archived"` failing a $2$-case strict `Status` but landing on `unknown` in the $3$-case fix, and a `Safe` list keeping $2$ of $3$ elements.

## Worked example 1: snake case, key by key
<!-- bite: 038c6a1c-68b9-4c98-933f-9e1d7e3ab6dd -->

Convert the payload `{"display_name": "Ada", "user_id": "u1"}` under `.convertFromSnakeCase`, one key at a time:

1. **First key.** `display_name` splits at the underscore into `display` and `name`; camelCase joins them as `displayName`.
2. **Second key.** `user_id` splits into `user` and `id`; camelCase joins them as `userId`.
3. **Values unchanged.** `"Ada"` and `"u1"` pass through as they were; only the keys were rewritten.

**Answer:** `{"displayName": "Ada", "userId": "u1"}` — $2$ keys converted, modelled in the diagram script.

## Worked example 2: missing tags and null tags
<!-- bite: 11cd8735-a8f2-4afb-9dc6-42ddb83742bc -->

Decode three Product payloads with `tags = try c.decodeIfPresent(...) ?? []`, one payload at a time:

1. **Tags present.** `{"id": "p1", "price": "12.50", "tags": ["new"]}` — the string `"12.50"` becomes the decimal $12.50$, and the present tags list is kept.
2. **Tags missing.** `{"id": "p2", "price": "3.00"}` — the key is absent, `decodeIfPresent` yields nil, and the default gives $[]$.
3. **Tags null.** `{"id": "p3", "price": "1.00", "tags": null}` — the key is present but null, `decodeIfPresent` again yields nil, and the default again gives $[]$.

**Answer:** present tags kept, both absences — missing and null — collapsing to $[]$, modelled in the diagram script.

## Worked example 3: archived, strict and loose
<!-- bite: 1ef32093-338e-472e-8f3b-dd3f303dea9e -->

Decode the server value `"archived"` two ways:

1. **Strictly, $2$ cases.** Look `"archived"` up among `active` and `suspended`. It is not there, the raw lookup returns nothing, and the whole object decode fails.
2. **With the fix, $3$ cases.** The case list is `active`, `suspended`, `unknown`. The lookup still misses...
3. **...and the fallback catches it.** `Status(rawValue:)` returning nothing falls through `?? .unknown`, so the value decodes as `unknown` and the object survives.

**Answer:** lost strictly, kept as `unknown` loosely — the two-minute fix for every server-controlled enum.

## Worked example 4: a list that loses one element
<!-- bite: 52dfc565-097c-4bfa-8121-de2386e08d57 -->

Decode a $3$-element list through `Safe<Item>`, then `compactMap` the values:

1. **Element `a`.** It decodes as an item, so its `Safe` value is `a`'s id.
2. **Middle element.** It has no `id`, so its decode fails inside `try?` and its value is nil — contained to this element.
3. **Element `c`.** It decodes cleanly, value held.
4. **Compact.** Dropping the one nil keeps `a` and `c`: $2$ kept, $1$ dropped.

**Answer:** $2$ of $3$ elements reach the app, with the dropped one logged — the judgement call the notes insist on, modelled in the diagram script.

## Common pitfalls and traps
<!-- bite: fa4f1e23-acfe-4d37-beae-4915e171a75b -->

1. **Inheriting the date default.** `.deferredToDate` is a Core Data timestamp format the notes say nobody's API uses; a mismatched date format is the most common Codable failure, so set the strategy explicitly, always.
2. **Blaming a well-formed ISO string.** `.iso8601` does not accept fractional seconds by default, which many APIs send — that mismatch, not the string, is the failure, and a custom formatter is the fix.
3. **Omitting a property from `CodingKeys` by accident.** Defining the list means listing every key included; the omitted property is excluded from coding entirely, bug or feature depending on intent.
4. **Decoding server enums strictly.** A new server value like `"archived"` fails the whole object for every old app version still installed. Add the `unknown` case with its custom decoder.
5. **Catching decode errors generically.** The `DecodingError` context's coding path says exactly where the JSON failed; losing it to a generic catch is most of "Codable is confusing".

## Check your understanding
<!-- bite: 011a9a4d-c636-4059-b58f-009a49f4589d -->

Try each one before you open the answer.

1. <!-- q: mcq id="e9b4ecb3" -->
   A struct marks itself `Codable` and every property is a `String`, an array, an optional or a raw-value enum. What mapping code must the author write?

   - [ ] A full decoder and encoder by hand
   - [x] None — the compiler synthesises both while every property is Codable
   - [ ] A `CodingKeys` enum covering every property

   <details><summary>Answer</summary>

   None. Synthesised conformance covers nested structs, arrays, optionals and raw-value enums automatically; `CodingKeys` is only for renaming or excluding.

   </details>

2. <!-- q: exact id="4e01a018" answer="3" -->
   `struct User: Codable` has `id`, `name` and `email`. How many fields does the synthesised decode carry?

   <details><summary>Answer</summary>

   $3$ fields — one per property, with no hand-written mapping.

   </details>

3. <!-- q: gap id="01f8b309" answers="explicitly" -->
   The default date strategy is a format nobody's API uses, so the lesson's rule is to set it ___ on every decoder.

   <details><summary>Answer</summary>

   Explicitly — always. A mismatched date format is the most common Codable failure, and `.iso8601` still refuses fractional seconds by default.

   </details>

4. <!-- q: mcq id="3c216d10" -->
   A `CodingKeys` enum lists `id` and `displayName` only. What happens to a fourth property left off the list?

   - [x] It is excluded from coding entirely
   - [ ] It is coded under its property name anyway
   - [ ] The compiler refuses the conformance

   <details><summary>Answer</summary>

   Excluded entirely. Defining `CodingKeys` means listing every key included — the omission is either the bug or the feature, depending on intent.

   </details>

5. <!-- q: open id="2935b33d" -->
   Why is `decodeIfPresent` with a default called the workhorse of custom decoding in these notes?

   <details><summary>Answer</summary>

   Model answer: it handles both absences a server can send — the key missing entirely and the value present but null — returning nil for either, so one `?? []` default covers both, as Worked example 2 traces.

   </details>

6. <!-- q: exact id="67e431ad" answer="2" -->
   `DecodingError` is pattern-matched as `keyNotFound` and `typeMismatch` in this lesson. How many cases is that fragment handling?

   <details><summary>Answer</summary>

   $2$ cases — each carrying a context whose coding path names where the JSON failed.

   </details>

## Check your understanding: worked problems
<!-- bite: 5baddd4a-11a4-4a0b-be23-c28f9a471e0f -->

1. <!-- q: exact id="b4e50202" answer="homeTown" accept="homeTown" -->
   A decoder uses `.convertFromSnakeCase`, and the JSON key is `"home_town"`. What property name should the synthesised mapping look for?

   <details><summary>Answer</summary>

   `homeTown` — the underscore is removed and the following part capitalised, as `display_name` becomes `displayName` in the lesson.

   </details>

2. <!-- q: exact id="08314b59" answer="[]" accept="[]" -->
   A custom decoder reads `tags` with `decodeIfPresent(...) ?? []`, and the payload is `{"id": "p9", "price": "2.00", "tags": null}`. What should `tags` be after decoding?

   <details><summary>Answer</summary>

   $[]$ — null yields nil from `decodeIfPresent`, and the default replaces it, the same collapse as a missing key.

   </details>

3. <!-- q: exact id="b5fccc70" answer="unknown" accept="unknown" -->
   A server-controlled `Status` enum has cases `active`, `suspended` and `unknown`, decoded with the fallback `Status(rawValue: raw) ?? .unknown`. The server sends `"paused"`, which names no case. What should decode?

   <details><summary>Answer</summary>

   `unknown` — the raw lookup misses and the fallback catches it, so the surrounding object survives instead of failing.

   </details>

4. <!-- q: open id="97087e89" -->
   A list payload holds three elements with ids `"x"`, one malformed element with no id, and `"z"`. Predict, from this lesson, how many elements `[Safe<Item>]` plus `compactMap(\.value)` keeps, and name the accompanying habit the notes require.

   <details><summary>Answer</summary>

   Model answer: $2$ kept — `x` and `z`, with the malformed middle element dropped as nil — and the habit is to log what was dropped, because silently dropping records hides server bugs.

   </details>

## Practice — independent task
<!-- bite: 91809fc6-5bb9-4da6-a4bc-bfbc350cd760 -->

1. Take the `CodingKeys` fragment and remove `displayName` from the list on paper. Predict which property the decoded model now lacks, then run and compare.
2. Change the Step 1 programme's JSON email value, predict the second printed line, then run and compare.

**Done when** both predictions match what the programmes should do — the same $3$ fields minus the omitted one, and the new email on the second line — and you can decode missing-versus-null tags to $[]$ and an unknown server enum value to `unknown` without running anything.

## Tradeoffs, limits and extensions
<!-- bite: 1d2e09ed-6ac8-4380-b614-3e30a47b3b4e -->

The bargain is stated in the original notes and kept whole: Codable removes the boilerplate and the reflection cost, is type-checked, and needs no third-party library — and leaves exactly two decisions, dates and unknown values, both cheap to get right up front and expensive to discover in production. Set the date strategy explicitly because the inherited default serves nobody's API, give every server-controlled enum its `unknown` case because old versions live for years, and treat both as the standing rules rather than per-endpoint judgements. Around the edges, `CodingKeys` is the double-edged version of the same honesty: listing keys renames precisely, but omitting one excludes it entirely. And `Safe` list decoding is a judgement call, not a default — it keeps one bad element from losing a whole response, at the price of hiding server bugs unless what was dropped is logged.

## Before moving on
<!-- bite: b199b194-3554-4e1b-9eca-ecb515cc464b -->

Models now round-trip through JSON with dates set on purpose and unknown server values absorbed instead of fatal. One shape of failure remains that JSON cannot carry: work that is still running when the screen that asked for it goes away. That is the next lesson's whole subject.

**Next:** [[languages/08-swift/10-concurrency-and-actors|10 — Concurrency and Actors]]. Structured concurrency, actors and reentrancy, `@MainActor`, and Swift 6 making data races a compile error.

## Related
<!-- bite: fe7563a2-8aa4-4de2-9abf-3697b06db0bf -->
- [[languages/08-swift/05-enums-and-pattern-matching|enums]] — the unknown-case pattern
- [[mobile/08-networking-on-mobile|networking]] — why old clients matter
- [[languages/08-swift/06-error-handling|error handling]]

## About this lesson
<!-- bite: eaf7cc9e-f3e3-4118-8d25-50ae0f592ee6 -->

- **Not run yet:** no Swift compiler exists on the authoring machine (one bounded recheck: `which swift swiftc` found nothing; `/usr/bin/swift*`, `/opt/swift*/usr/bin/swiftc` and `~/.swiftly/bin/swift` do not exist; nothing was installed or downloaded), so the User programme and every trace above are what they should print or return, modelled in `scripts/diagrams/swift_course.py` (the $3$-field `User` round trip; snake-case `display_name` and `user_id` becoming `displayName` and `userId`; a $2$-key `CodingKeys` model carrying no unlisted property; the price string `"12.50"` decoding to the decimal $12.50$ with missing and null tags both giving $[]$; `"archived"` failing $2$ strict `Status` cases and landing on `unknown` among $3$; a `Safe` list keeping `a` and `c` and dropping $1$ of $3$; the $2$ `DecodingError` cases and the joined path `user.email`) — asserted there before drawing, not observed Swift behaviour. Synthesised conformance, key and date strategy behaviour, the custom-decoder container spelling and the `DecodingError` patterns stay labelled reference at the originals' depth, with the $4$ named date strategies counted rather than parsed. A LIVE-style queue entry for this subject puts the first real compile-and-run of these snippets first among [[languages/08-swift/06-error-handling|lesson 06]]–[[languages/08-swift/09-codable-and-json|lesson 09]]'s risks, ahead of any Codable fixture.
- **Level:** Intermediate. Part of [[languages/08-swift/index|Swift]]: free serialisation, and the two things that must be customised — dates, and unknown enum values. `[reference]` — from the pre-conversion notes for this subject (Aug 2026), read from sources rather than learned through shipped production experience; modelled traces do not turn that into run evidence.
- **Sources:** the Swift subject's pre-conversion lesson 09 notes and subject page (reference, Aug 2026).
