---
id: 4ab84d28-4274-429d-bca6-8e45e7a10991
---

# JSON and Serialisation

**Serialisation is turning the data inside your program into JSON a client can read, and parsing it back — in C++, by hand, field by field, because the language cannot look inside its own types.**

## Before you start
<!-- bite: 449c9a41-d7a6-497a-9af6-35c22ee4049e -->

You should already have the uniform API from [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]: every JSON success enveloped, every matched failure a problem, validation parses at the door, and the pin at $8$ — with every mapping in the project already hand-written across [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]–[[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]] and never yet inventoried as a whole.

After this lesson you will be able to:

1. Inventory every hand-written field mapping in the project and count what each one writes.
2. State the library decision for this subject — stay with Drogon's JSON values — and the reasons weighed against the alternatives.
3. Parse untrusted JSON safely: presence and type before any trusted read, with size and depth caps named.
4. Say what C++26 reflection would change, why it changes nothing today, and recount the pin.

## What serialisation is
<!-- bite: 881eefad-3ee5-4e91-a6b9-39a7d62d0556 -->

**Serialisation is writing your program's values out as JSON text; parsing is reading that text back into values you can trust.** Almost every app sends and receives JSON this way. In this project the writing already happens in two shared helpers (`dishJson`, `problemResponse` and their envelope builders) and the reading in [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s parse functions — this lesson inventories that hand work as one system, weighs the library alternatives against it out loud, and writes down the rules that keep hand parsing safe. No code changes its library in this lesson; one test gains a mapping check, and the decision itself is the deliverable.

## Think of it like this
<!-- bite: 2ee55b7d-44f1-4575-b60e-d0b5f52986ed -->

Think of the kitchen tickets. Somebody must write each order down in the dining room's shorthand — dish, price, ready or not — and somebody else must read it back without guessing. If the person writing forgets a line, the kitchen cooks from an incomplete ticket and nobody notices until the plate is wrong.

**Where the analogy stops working.** A forgotten ticket line is visible on paper. A forgotten field in a hand-written mapping is invisible in the output — the JSON simply lacks the field, the client simply never sees it, and no error fires anywhere until a user reports the missing thing. Step 3's key-count test exists because the failure is silent by construction.

## Where we stopped
<!-- bite: 8be05567-ba2b-4ace-b551-9c6fb6c7b368 -->

Remember [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]–[[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]? Every endpoint already maps by hand, and the project runs on Drogon's bundled JSON values — the `Json::Value` the handlers build with bracket assignments and read with `asString()` and friends. Three facts now stand together:

1. `dishJson` writes $4$ named fields; `problemResponse` writes $6$ (plus validation's seventh) — every assignment spelled by a person.
2. [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|Lesson 008]]'s parses read each field back by name, guarded by type checks, in the mirror image of the writers.
3. No library was ever chosen in the open. The JSON type arrived with Drogon in [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]] and the hand work grew around it by accretion.

This lesson makes the choice deliberate, inventories the cost, and prices the famous workarounds on their merits — the same weighing the subject's earlier reference note on this topic already carried, now tied to the project that actually pays them.

## Terms used in this lesson
<!-- bite: 7116d1ad-4319-441c-933c-e4d0d20d67a5 -->

1. **Serialisation**: Turning program values into JSON (or another wire format) for sending or saving. Here: a `Dish` struct becoming a JSON object with named fields.
2. **Parsing**: Turning received JSON text back into values. Here: a request body becoming a `NewDish` only through [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s guarded reads.
3. **Reflection**: A language feature letting the program inspect its own types — field names, types, order — at compile time or runtime. C++ has none usable yet; every other stack in this vault derives its mappings from it.
4. **Hand-written mapping**: Field assignments spelled out by a person — `json["priceNaira"] = dish.priceNaira;` — with no generator between the struct and the wire.
5. **Discarded parse**: A parse that failed without throwing, handing back a sentinel the caller must check before trusting anything. The safe way to read untrusted text when the parser's throwing variant would crash the handler.
6. **Zero-copy view**: A `std::string_view` or `std::span` naming bytes that already exist — a pointer and a length — borrowing without owning. Fast, and dangling the moment the buffer dies first.

## Why this is a whole note
<!-- bite: 4a92e4dc-8050-4ee9-a137-e28b36dba718 -->

In [[languages/02-go/index|Go]] you write a struct tag. In [[languages/03-rust/index|Rust]] you write `#[derive(Serialize)]`. In Java, Jackson reads annotations at runtime. All three turn a type into JSON with one line, because the language can inspect a type's fields — by reflection or by macro.

**C++ has neither.** There is no runtime reflection, and no stable macro system that can enumerate a struct's members. So every field-to-JSON mapping is written by hand, or generated by a preprocessor trick.

This is the single biggest ergonomic gap between C++ and every other stack in [[backend/frameworks/index|frameworks/]], and it's felt on every endpoint. Mama Put's $4$-field dish mapping is small; the gap is not about four fields — it is about paying a person's attention per field, per endpoint, forever, with no compiler check that the paying was complete.

## Step 1: inventory the hand mappings
<!-- bite: 966164b8-f392-4feb-a17e-1cac5ed0cd58 -->

Count what the project already writes, with the grep audit this subject keeps using:

```bash
grep -c 'json\["' src/shared/Responses.h
grep -n 'json\["' src/shared/Responses.h
```

Predict before running: `dishJson` writes $4$ dish fields (`id`, `name`, `priceNaira`, `available`), the envelope builders write `data` and `meta.count` ($2$ more seats), and `problemResponse` writes its $6$ fields plus `errors` when present. The greps turn "we map by hand" from a slogan into a count a reader can re-run — and the count is the inventory lesson 012 exists to produce. Read the writer and [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s reader side by side once: the parse checks exactly the field names the writer emits, in the opposite direction. That symmetry is the whole hand system — two spelled lists that must agree, with nothing but tests keeping them agreed.

**Done when** your notes hold the three counts ($4$ dish fields, $6$ problem fields, $1$ validation extra) with the grep output beside them, and you can point at the one place each list lives.

## Step 2: staying with Drogon's JSON, out loud
<!-- bite: 7ef23ef9-b08e-46eb-a3d4-f58763910222 -->

The decision, stated against its alternatives rather than inherited by accretion. **This project stays on Drogon's bundled JSON values** — the type [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]–[[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]] already use everywhere — and does not adopt a second JSON library. The reasons, in order:

1. The hand work is identical either way. A macro-listed mapping (the next section's `NLOHMANN_DEFINE_TYPE_NON_INTRUSIVE`) still spells every field by name, twice if the shape changes — the person still pays per field, now with a macro invocation to maintain beside the struct.
2. The current mappings already work through the whole arc: writers in `Responses.h`, readers guarded in `MenuSchemas.cpp`, problems and envelopes included. Switching libraries now would rewrite $4 + 6 + 1$ spelled assignments to arrive at the same spelled assignments in different syntax.
## Step 2: the dependency reason
<!-- bite: 166a6268-0021-42c2-ae82-b1bcea22297a -->

The first two reasons stand weighed; the third — the install record a new library would reopen — finishes the decision.

3. A new dependency is a new install fact for every learner's machine — the check-and-record discipline of [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]] would have to be reopened for a library this subject does not otherwise need.

Speed libraries change the calculus only where parsing is the hot path; Mama Put's menu is not that place, and the data lessons will say so with measurements if it ever becomes one. The decision is revisited the day a measured hot path or a second wire format demands it — in the open, in that lesson, not silently here.
**Done when** your notes hold the three reasons in your own words, and `CMakeLists.txt` is unchanged by this lesson — the decision's proof is the absence of a new link line.

## Seeing the mappings
<!-- bite: df359e75-e856-485f-93c7-66d9dced8017 -->

The hand system as one picture: struct fields in, spelled assignments across, JSON out — and the silent fifth field that never arrives.

![Serialisation by hand because C++ has no reflection: the Dish struct with 4 fields becomes dishJson writing 4 named assignments, the problem helper writes 6 fields, and a fifth struct field forgotten in the mapping is silently missing from every answer, 4 of 5 mapped, with no compiler check anywhere](../../../images/drogon2-mapping-hand.svg)

## nlohmann/json
<!-- bite: d0deeb56-80b7-4dc7-8110-c58738d9d95f -->

The most pleasant option, and the usual default — weighed in step 2 and not adopted for this project, recorded here so the weighing is checkable:

```cpp
#include <nlohmann/json.hpp>
using json = nlohmann::json;

json j;
j["id"] = 42;
j["email"] = "k@example.com";
j["tags"] = {"a", "b"};
std::string s = j.dump();

json parsed = json::parse(body);              // THROWS on malformed input
int id = parsed.at("id").get<int>();          // .at() throws if missing; [] does not
```

`ADL_SERIALIZER` / the macro gets you struct conversion:

```cpp
struct User {
    int64_t id;
    std::string email;
    std::optional<std::string> name;
};

NLOHMANN_DEFINE_TYPE_NON_INTRUSIVE(User, id, email, name)

json j = user;                                 // now works
User u = j.get<User>();
```

That macro is as close as C++ gets to `#[derive(Serialize)]` — and note you still **list every field by name**, twice if the struct changes. Add a field, forget the macro, and it silently doesn't serialise. There's no compiler check.

## nlohmann/json: parsing safely (continued)
<!-- bite: 4266eb4e-650b-4ea5-bb54-323e37e2b467 -->

The weighed alternative's builders stand shown; its safe-parse rules finish the section.

**Parsing untrusted input safely:**

```cpp
json parsed = json::parse(body, nullptr, /*allow_exceptions=*/false);
if (parsed.is_discarded()) { return respond(400, "invalid json"); }

if (!parsed.contains("email") || !parsed["email"].is_string()) {
    return respond(400, "email required");
}
```

Three things that bite:

- **`operator[]` on a missing key default-constructs it** (on a non-const object), like [[languages/05-cpp/10-the-stl-containers|`std::map`]]. Use `.at()` or `.contains()` for lookups
- **`.get<int>()` throws** if the type doesn't match. Wrap or use `allow_exceptions=false`
- **Deep nesting is a DoS vector** — `json::parse` recurses. Cap input size *and* depth

nlohmann is not the fastest. For hot paths, **simdjson** parses at gigabytes per second (and is read-only), or **RapidJSON** for a balance. Boost.JSON is a good middle option with allocator control.

Project translation, stated once: Drogon's JSON values carry the same three teeth — a missing-key read and a wrong-type conversion are the handler bugs [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s guards exist to prevent — which is why the safe-parse rules below are written against this project's types, not the weighed alternative's.

## The reflection situation
<!-- bite: ba41e30f-201d-4ed5-b828-df6181b0d4d0 -->

**C++26 gets static reflection** (P2996). It will let a library enumerate members at compile time and generate serialisation without macros or codegen:

```cpp
// C++26, roughly — not usable yet
template <typename T>
json serialise(const T &obj) {
    json j;
    template for (constexpr auto member : std::meta::nonstatic_data_members_of(^T)) {
        j[std::meta::identifier_of(member)] = obj.[:member:];
    }
    return j;
}
```

This closes the gap properly. **It is not usable today** — compiler support is experimental and the standard isn't finalised.

Until then, the options are:

## The reflection situation: the four options today
<!-- bite: 75a56a0d-257f-4f09-a502-b822b0ecf733 -->

Reflection itself is future work; the four options available today are weighed here.

**1. Macros listing every field** — nlohmann's approach. Simple, and it duplicates the field list.

**2. Boost.Describe** — a macro that registers metadata, which other libraries then consume generically:

```cpp
struct User { int64_t id; std::string email; };
BOOST_DESCRIBE_STRUCT(User, (), (id, email))
// now generic algorithms can enumerate members
```

**3. Code generation** — a build step reading a schema or your headers and emitting the mapping. Protobuf, Cap'n Proto, and oat++'s DTO system all do this. It's the most robust and it adds a build dependency.

**4. Don't use JSON.** For service-to-service traffic, **Protobuf + gRPC** sidesteps the whole problem: you define the message once in a `.proto`, and `protoc` generates C++ types with serialisation. Given how weak the JSON story is, gRPC is a genuinely more attractive option in C++ than it is elsewhere.

## Step 3: the mapping test — catching the silent fifth field
<!-- bite: e2b6f714-c85e-4b57-bc09-cfbba008ead7 -->

The failure mode step 1's inventory exposes has a mechanical guard: assert the writer's key count equals the struct's field count, in the test target that already links Drogon. Append to `tests/MenuServiceTest.cpp`:

```cpp
// tests/MenuServiceTest.cpp (appended before the final return in main)
{
    Dish dish{4, "Ofada rice", 2000, true};
    auto mapped = shared::dishJson(dish);
    assert(mapped.size() == 4);
    assert(mapped.isMember("id") && mapped.isMember("name") &&
           mapped.isMember("priceNaira") && mapped.isMember("available"));
}
```

## Step 3: what the count test cannot prove
<!-- bite: 4b4e73cd-5c29-427f-978e-f1e31da6c44a -->

The test stands written; its reach — and the two things it cannot reach — are stated here.

The test proves today's mapping complete — $4$ keys for $4$ fields — and, more importantly, it fails the day a fifth field joins `Dish` without joining `dishJson`: the count moves $5 - 4 = 1$ short and the build goes red at the test, not at a user's missing field. It cannot prove the *parser* agrees ([[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s parse checks are the other half, already in the same target), and it cannot prove a future field was remembered in the problem helper — counts guard shape, reviews guard intent, and both are stated rather than one dressed as the other.

**Done when** the test target builds and runs green with the mapping check, and your notes state the guarded counts ($4$ keys, $4$ fields, $0$ missing) beside the unguarded one they cannot reach.

## Worked example 1: counting the mappings
<!-- bite: 9ae1a626-fe15-4fdb-aadf-afc1bc760237 -->

Formula first — three counts, each a spelling a person maintains:

$$\text{dish fields} + \text{problem fields} + \text{extras} = \text{spelled assignments}$$

What we know: the dish writer spells $4$ fields; the problem writer spells $6$; validation adds $1$ (`errors`); envelopes add $2$ seats (`data`, `meta.count`). What we want: the total $=?$, and the forgotten-field shortfall $=?$

$$\begin{aligned}
\text{core} &= 4 + 6 &&\text{dish fields, problem fields} \\
\text{core} &= 10 &&\text{ten spelled assignments} \\
\text{with extras} &= 10 + 1 + 2 &&\text{errors, data, meta.count} \\
\text{with extras} &= \mathbf{13} &&\text{thirteen places a person spelled a name} \\
\text{forgotten fifth field} &= 5 - 4 &&\text{struct fields minus mapped} \\
\text{forgotten fifth field} &= \mathbf{1} &&\text{silently absent until step 3's test}
\end{aligned}$$

Thirteen spelled names is the whole hand system at menu scale — small enough to hold in the head, large enough that the $1$-short failure is guaranteed eventually without the count test. At the subject's later resources the same formula prices each new shape before it is written.


## Seeing the mappings counted
<!-- bite: 78569fdf-acd4-4278-b41d-6ee784ca9f55 -->

The count as one picture, beside the worked example that derives it.

![Counting the spelled mappings: core assignments 4 dish fields plus 6 problem fields make 10, with validation errors and the 2 envelope seats making 13 spelled names in all, and a forgotten fifth struct field leaving the mapping 1 short until the count test fails the build](../../../images/drogon2-mapping-counts.svg)

## Worked example 2: the pin, re-derived (references add no operation)
<!-- bite: 0b65d461-3dd8-4f34-b53b-23b5cf2d0098 -->

$$\text{pin} = \sum_{\text{templates}} (\text{operations on that template})$$

What we know: `/` carries $1$, `/health` carries $1$, `/menu` carries $2$, `/menu/specials` carries $1$, `/menu/{dishId}` carries $3$; a library decision and a mapping test declare $0$ pairs. What we want: $\text{pin} = ?$

$$\begin{aligned}
\text{pin} &= 1 + 1 + 2 + 1 + 3 &&\text{the five templates} \\
\text{pin} &= 2 + 2 + 1 + 3 &&\text{add the first pair} \\
\text{pin} &= 4 + 1 + 3 &&\text{add the next} \\
\text{pin} &= 5 + 3 &&\text{add the next} \\
\text{pin} &= \mathbf{8} &&\text{eight operations, plus } 0 \text{ from serialisation}
\end{aligned}$$

Classification carried whole: $5$ reads $+$ $3$ writes $= 8$; $6 \times 200$, $1 \times 201$, $1 \times 204$. Files unchanged at $18$: this lesson added a decision and a test assertion, not a file — the count that would have moved ($+1$ library dependency) is the one step 2 refused, stated so the refusal is auditable.


## Seeing the pin recounted
<!-- bite: 2ad2e037-4dd0-42af-8509-404e44b11f08 -->

The derivation as a picture, so this recount and the steps cannot drift apart.

![The pin re-derived after the library decision: templates carry 1 plus 1 plus 2 plus 1 plus 3 operations for a pin of 8, classified 5 reads and 3 writes and 6 answers of 200, 1 of 201 and 1 of 204, with the decision and the mapping test each adding 0 operations](../../../images/drogon2-pin-recount.svg)

## Validation
<!-- bite: 7d2b234a-bbfd-4ecf-ac9f-c2999cde04be -->

There's no Pydantic, no `validator` tags, no Bean Validation. You write it — as [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]] already does in this project, with `Parsed<T>` in C++20 dress rather than the C++23 factory below:

```cpp
struct CreateUser {
    std::string email;
    int age;

    static std::expected<CreateUser, std::string> from_json(const json &j) {
        CreateUser u;
        if (!j.contains("email") || !j["email"].is_string())
            return std::unexpected("email must be a string");
        u.email = j["email"];
        if (u.email.find('@') == std::string::npos)
            return std::unexpected("email is invalid");

        if (!j.contains("age") || !j["age"].is_number_integer())
            return std::unexpected("age must be an integer");
        u.age = j["age"];
        if (u.age < 0 || u.age > 130)
            return std::unexpected("age out of range");

        return u;
    }
};
```

Verbose, and it has one real virtue: **a static factory returning `std::expected` means an invalid `CreateUser` cannot be constructed.** Make the constructor private and the type itself carries the guarantee — the C++ version of [[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|parse-don't-validate]].

## Validation: parse, don't validate — in this project
<!-- bite: ba74c5a8-b5ac-4a8f-b460-b870bbfe4c29 -->

The factory stands shown; its virtue, deliberately kept, is translated to this project's C++20 parses here.

That's worth doing deliberately. The alternative — a plain struct filled in by the parser, validated somewhere later, maybe — is how validation gets skipped on the endpoint nobody reviewed. This project's `Parsed<NewDish>` spends the same virtue differently: the value member stays empty beside any issue, so an invalid shape cannot be *obtained* from the parse even though the struct type itself remains constructible — the guarantee lives in the door, stated here so nobody credits the struct with more than it carries.

`std::expected` is C++23. Before it, `tl::expected` or a `std::variant<T, Error>` — and, in this project, the C++20 `Parsed<T>` of [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]. → [[languages/05-cpp/12-exceptions-and-error-handling|Exceptions and Error Handling]]

## Seeing safe parsing
<!-- bite: 6368badf-d398-4999-915f-fd9c499a70ad -->

The safe-read order as one picture — presence and type before trust, caps before recursion.

![Reading untrusted JSON safely before any mapping counts: presence and type are checked before a field is trusted, a numeric name and fractional price together list 2 issues with 0 trusted reads, and input size and nesting depth are capped because parsers recurse on hostile input](../../../images/drogon2-parse-safely.svg)

## Strings and zero-copy
<!-- bite: 5f630cb0-3e13-4b3e-9f38-e7c91202d473 -->

```cpp
void handle(std::string_view body);           // no copy, no allocation
```

`std::string_view` and `std::span` are ideal for request parsing — a pointer and a length into the buffer that already exists. That's the C++ answer to [[languages/04-c/07-arrays-strings-and-decay|C's array decay]], and it removes a real cost on every request.

## Strings and zero-copy: the two hazards
<!-- bite: d733590e-9055-4410-8aa1-32b7fc0ab975 -->

The borrowing view stands introduced; its two hazards finish the section.

**Two hazards:**

```cpp
std::string_view sv = get_body();             // DANGLING if that returns by value
```

A view doesn't own. The buffer it points into must outlive it — and in an async handler, "outlive" means across suspension points, where the request buffer may have been recycled. **Copy anything you keep past an `await`.** This is [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s lifetime trap in string form: the handler's by-value `HttpRequestPtr` keeps the request alive across suspension, so a view into *that* request's buffer is safe for the handler's own frame — and unsafe the moment it is stored in a longer-lived object or captured into a lambda that outlives the handler.

And a `string_view` is **not NUL-terminated**, so `.data()` cannot be passed to a C API expecting a C string. `std::string(sv)` when you need one.

## Response building
<!-- bite: 33f3ff37-35ac-4685-b51b-47033bc2e013 -->

```cpp
auto resp = HttpResponse::newHttpJsonResponse(json);      // Drogon
resp->setStatusCode(k201Created);
resp->addHeader("Location", "/users/" + std::to_string(id));
```

In this project the building is already centralised: handlers call `shared::dishJson`/`dataJson` for successes and `shared::problemResponse` for failures, so the streaming and sizing advice below applies at those two doors, not per handler.

For anything large, **stream rather than buffer**:

```cpp
auto resp = HttpResponse::newStreamResponse(
    [file = std::move(file)](char *buf, std::size_t len) mutable -> std::size_t {
        return file.read(buf, len);            // called repeatedly; constant memory
    },
    "export.csv", CT_TEXT_PLAIN);
```

Building a 4GB response in a `std::string` will OOM. The streaming callback keeps memory constant, and it's the same requirement as every other stack here. The menu answers are small enough to buffer — the rule is recorded so the first large export reaches for streaming by habit rather than by outage.

## Compression and content negotiation
<!-- bite: caafc4d5-9a83-4aa4-96d6-4df78651df77 -->

```cpp
drogon::app().enableGzip(true).enableBrotli(true);
```

Frameworks handle this; Beast doesn't. If you're on Beast you implement `Accept-Encoding` parsing and compression yourself, which is another few hundred lines the other stacks give you free. In this project the two calls above are recorded as the chosen shape for the deployment arc to verify on the live package (LIVE entry 172) — spelling first, behaviour second, exactly as [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]'s records demand.

## The C++ in this lesson
<!-- bite: 03156da3-68c5-42ee-a028-6d58ad380458 -->

1. **Spelled assignments (`json["name"] = dish.name;`)**: The mapping itself. Each line is one field a person vouched for; the count test in step 3 is the only mechanical witness that the vouching was complete.
2. **Guard-then-read (`isMember` + `isString()` before `asString()`)**: [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|Lesson 008]]'s parse order, restated as the JSON rule: a conversion read on an unchecked value trusts the sender completely. Presence and type first, value second, every field.
3. **A discarded sentinel (`is_discarded()` in the weighed alternative)**: The non-throwing parse's shape — failure as a checkable value rather than an exception through a coroutine handler. This project's equivalent is [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]'s `issues` list beside an empty value: same contract, collected instead of discarded.
## The C++ in this lesson: continued
<!-- bite: 21b534b5-6d1a-4b6b-b31c-0ff4e38e269a -->

The last three language points, numbering on from the first half.

4. **`std::string_view` borrowing (`handle(std::string_view body)`)**: A pointer-plus-length into a buffer the caller owns. Safe inside the handler frame that owns the request; a dangling hazard in anything stored or captured beyond it — copy across suspension, always.
5. **Move-capture into a streaming callback (`[file = std::move(file)]`)**: [[backend/frameworks/drogon/02-the-core-backend/002-drogon|Lesson 002]]'s ownership fix doing resource duty: the stream lambda owns the file it reads from, so the response it feeds cannot outlive its source.
6. **Content type as a decision (`application/problem+json`)**: The header is part of the shape [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]] finished — clients branch on it. Setting it in the one problem helper, rather than per handler, is what keeps the branch honest.

## Common pitfalls and traps
<!-- bite: 394608f9-3a24-414c-9dcf-3355db232aec -->

1. **Forgetting a field in the mapping.** The output simply lacks it; nothing errors. Step 3's key-count test converts the silent omission into a red build — add the field to the struct, watch the test fail, then spell the assignment.
2. **Reading a missing key as a value.** Bracket reads on absent keys and unchecked conversions trust the sender's shape. Guard presence and type first ([[backend/frameworks/drogon/02-the-core-backend/008-validation-1|lesson 008]]), or the parse is decoration.
3. **Adopting a library to avoid spelling fields.** Macro lists still spell them, with a second list to keep in step. The saving is syntax, not attention — step 2's decision prices it honestly.
## Common pitfalls and traps: continued
<!-- bite: 7909b238-6f46-4fc7-95f2-754df2d90730 -->

The remaining pitfalls, numbering on from the first half.

4. **Keeping a `string_view` past its buffer.** A view into a temporary or a recycled request buffer dangles exactly as [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s captured reference did. Copy what outlives the handler's frame.
5. **Expecting reflection to arrive by upgrading.** Static reflection is C++26, not usable today (section above). Code written against it now is code that does not compile on any recorded toolchain in [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]].
6. **Buffering an unbounded response.** A `std::string` that grows with the data is an outage at export scale. Stream with constant memory when the size stops being countable — the decision is recorded in Response building before it is needed.

## Check your understanding
<!-- bite: 4509dff6-e3da-4177-9e41-c75d23bf89fc -->

Try each one before you open the answer.

1. <!-- q: mcq id="6e49d19f" -->
   A fifth field joins the `Dish` struct but nobody touches `dishJson`. What does the client see, and what catches it first now?

   - [ ] A compile error at the mapping
   - [x] The field simply absent from every dish answer — caught by step 3's key-count test failing ($5 - 4 = 1$ short)
   - [ ] The field present with a default value

   <details><summary>Answer</summary>

   Absence, silently — hand mappings omit without complaint. The count test ($4$ keys against $4$ fields, now $5$) turns the omission into a failing build before any client reports it.

   </details>

2. <!-- q: exact id="afb1a7ee" answer="13" -->
   Count the spelled assignments: $4$ dish fields, $6$ problem fields, $1$ validation extra, $2$ envelope seats. What is the total?

   <details><summary>Answer</summary>

   $4 + 6 = 10$, then $10 + 1 + 2 = 13$ spelled names — worked example 1's count.

   </details>

3. <!-- q: gap id="d30978a0" answers="is_discarded()" -->
   In the weighed alternative's non-throwing parse, the caller checks `___` before trusting anything parsed.

   <details><summary>Answer</summary>

   `is_discarded()` — failure as a checkable sentinel. This project's spelling of the same contract is the empty value beside a non-empty issues list.

   </details>

4. <!-- q: mcq id="58cf5c97" -->
   Why does step 2 keep Drogon's JSON values instead of adopting the macro-listed alternative?

   - [ ] The alternative cannot map nested objects
   - [x] The hand spelling is identical either way, the current mappings already work, and a new dependency reopens the install record for no saving of attention
   - [ ] Drogon's values are faster by benchmark

   <details><summary>Answer</summary>

   The field lists are spelled by a person in both worlds. Switching rewrites $13$ assignments into other syntax and adds an install fact — the decision states all three reasons rather than inheriting the type by accretion.

   </details>

5. <!-- q: open id="1ab45352" -->
   A `std::string_view` into the request body is stored in a member variable to be read by the next handler. Name the hazard and the fix in two sentences.

   <details><summary>Answer</summary>

   The view borrows the request buffer, which the next handler may never see alive — the buffer can be recycled once this handler's frame ends. Copy into an owning `std::string` anything kept past the handler, exactly [[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]'s rule for captured locals.

   </details>

6. <!-- q: exact id="b097bfcb" answer="8" -->
   This lesson adds a decision and a test assertion, declaring $0$ operations over templates carrying $1 + 1 + 2 + 1 + 3$. What is the pin?

   <details><summary>Answer</summary>

   $1 + 1 + 2 + 1 + 3 = 8$ operations, $5$ reads and $3$ writes. Serialisation choices are not operations.

   </details>

## Check your understanding: worked problems
<!-- bite: 36383f34-b32a-4745-a1d6-9c742a22d27d -->

1. <!-- q: exact id="9b1f38c5" answer="1" -->
   `Dish` grows to $5$ fields while `dishJson` still writes $4$ and the count test has not yet been updated. By how many is the mapping short?

   <details><summary>Answer</summary>

   $5 - 4 = 1$ field short — exactly the silent omission step 3's test exists to surface as a red build.

   </details>

2. <!-- q: open id="1d23aae9" -->
   An untrusted body arrives with a numeric `name` and a fractional `priceNaira`. Walk the safe-read order: what is checked, in what sequence, and how many issues result?

   <details><summary>Answer</summary>

   Presence and type first per field — `isString()` on the name fails, `isIntegral()` on the price fails — so $2$ issues are collected with $0$ trusted conversion reads performed. Values are read only after their guards pass.

   </details>

3. <!-- q: exact id="408faf80" answer="4" -->
   Step 3's test asserts the mapped object's size. How many keys does a correct `dishJson` output for today's `Dish` carry?

   <details><summary>Answer</summary>

   $4$: `id`, `name`, `priceNaira`, `available` — one per struct field, the count the test guards.

   </details>

4. <!-- q: mcq id="40ca3a3f" -->
   A colleague proposes writing next month's mapping code against C++26 static reflection "since it is nearly here". The subject's position is:

   - [ ] Adopt it now in the shapes it will take
   - [x] It is not usable today — experimental support, standard not finalised — so hand mappings remain the plan, revisited when toolchains record otherwise
   - [ ] Adopt it only behind a macro fallback

   <details><summary>Answer</summary>

   The second. [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|Lesson 001]]'s discipline forbids building on a spelling no recorded toolchain accepted; reflection closes the gap when it is usable, and the hand system it replaces is inventoried here so the replacement can be measured against $13$ spelled names.

   </details>

## Practice — independent task
<!-- bite: 054b3aff-4642-4ea3-986c-39122357e8a2 -->

1. Run step 1's greps and step 3's test, predicting each count ($4$, $6$, $13$ total seats; test green) before looking.
2. Break the mapping on purpose in a scratch copy of the test only: assert `mapped.size() == 5` against today's $4$-key output, watch it fail, then restore. Record both verdicts beside the $5 - 4 = 1$ shortfall arithmetic.
3. Write, in your notes, the one-paragraph version of step 2's decision for a service you choose next — library kept or adopted, with its reasons — so the habit transfers.

**Done when** the greps match their predictions, the deliberate size failure and its restore are both recorded, and the pin re-derives to $8$ with files still at $18$.

## Your project so far
<!-- bite: 76da4b98-c907-4158-9527-d5c91e036b87 -->

```text
mama-put-api/
├── CMakeLists.txt              ← builds the app and the test target; no JSON library added
├── DECISION-cpp.md             ← lesson 003's decision paragraph, unchanged
└── src/
    ├── main.cpp                ← root: holder, RequestId/Logger/ErrorCatch/Guard, run()
    ├── filters/
    │   └── RequestFilters.h    ← the four filters, problem-shaped refusals
    ├── shared/
    │   ├── Responses.h         ← every mapping spelled here: dish (4), lists, problems (6+1)
    │   ├── Errors.h            ← ErrorKind (6), AppError, ValidationError, factories
    │   ├── AppServices.h       ← the holder: 1 store, 1 service, install-once
    │   └── Validation.h        ← Issue, Parsed<T>
    └── menu/
        ├── Dish.h              ← Dish (4 fields), NewDish, DishChanges — the mapped shapes
        ├── MenuStore.h         ← IMenuStore plus MenuStore behind it
        ├── MenuStore.cpp
        ├── MenuService.h       ← the rules; throws AppError kinds
        ├── MenuService.cpp
        ├── MenuSchemas.h       ← the three descriptions of good input
        ├── MenuSchemas.cpp     ← hand parses: guard, then read, strip by omission
        ├── MenuController.h    ← the macro list: 6 operations declared
        └── MenuController.cpp  ← parse, call, answer through the shared mappings
tests/
└── MenuServiceTest.cpp         ← fake checks, parse checks, throw check, mapping count check
```

Eighteen files, $8$ operations, $13$ spelled names guarded by counts. The mapping system is inventoried and deliberately kept — which clears the ground for the data this mapping has been describing in memory: next, a database that holds it on disk.

## The summary
<!-- bite: cad33b5f-1025-4ae0-a80b-d77a165664de -->

> **C++'s web weakness is not performance — it's the absence of reflection.** Every other stack turns a type into JSON with one line; C++ makes you list the fields, or generate the code, or adopt Protobuf.
>
> C++26 reflection fixes this properly. Until then: **nlohmann for ergonomics, simdjson for speed, `std::expected` factories for validation, and seriously consider gRPC for service-to-service traffic.**

This is the concrete reason a CRUD-shaped service is more work in C++ than in Go or Rust — not the memory management, which RAII handles, but the sheer volume of hand-written mapping code. → [[backend/frameworks/drogon/02-the-core-backend/003-when-to-choose-cpp|When to Choose C++]]

In this project the summary is spent as step 2's decision: the hand lists stay, counted and tested, until a measured reason — a hot parse path, a second wire format, usable reflection on a recorded toolchain — reopens the choice in the open.

## Tradeoffs, limits and extensions
<!-- bite: 69630760-10b4-43e5-8653-3a390710a9c4 -->

Keeping Drogon's JSON values trades a macro's syntax for the already-working $13$ spelled assignments and an untouched install record, at the cost of paying per-field attention on every new shape — priced now at menu scale ($13$) and re-priced by worked example 1's formula at each resource the subject adds. The count test guards completeness of today's lists and nothing about tomorrow's intent: a field spelled into both struct and mapping can still be wrong in meaning, which no count can see. Compression and streaming spellings are recorded as chosen shapes for the deployment arc's live verification rather than asserted here, following [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|lesson 001]]'s discipline — the subject's claims stay where its evidence is.

## Before moving on
<!-- bite: e4cdf31c-2b5c-4adc-be37-4cf093e93433 -->

The hand system is inventoried, decided and guarded: **$4$ dish fields, $6$ problem fields, $13$ spelled names in all, $1$ shortfall caught by the count test, pin still $8$.**

But every value those mappings write still lives in a list that dies with the process. Ofada rice added yesterday is gone at restart, and two app copies would disagree about the menu entirely. Putting the data somewhere durable — Postgres, built by migrations — is next, and the mapping counts above become the column lists there.

**Next:** [[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|013 — Data with PostgreSQL 1: Tables and Migrations]]. Postgres in a container, credentials out of code, constrained tables as numbered migrations with a runner.

## Related
<!-- bite: f1d4d8fc-c9a9-433c-87fc-d2593c21d8d9 -->

- [[backend/frameworks/drogon/02-the-core-backend/002-drogon|Drogon and the Landscape]] — where responses get built
- [[languages/05-cpp/13-constexpr-and-compile-time|C++: constexpr]] — type traits, and the reflection that isn't there yet
- [[languages/05-cpp/12-exceptions-and-error-handling|C++: Exceptions]] — `std::expected`
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — what you're serialising
- [[backend/frameworks/drogon/index|Drogon]]

## About this lesson
<!-- bite: e1df11af-3830-43d4-8fa2-27901def9a72 -->

- **Not run against real Drogon yet:** the inventory greps, the mapping count test and the compression spellings are written-not-run in this subject's chosen shapes, modelled in `scripts/diagrams/drogon_batch2.py` (dish fields $4$, problem fields $6$ and $7$ with validation, total spelled seats $4 + 6 + 1 + 2 = 13$, forgotten-field shortfall $5 - 4 = 1$, pin $8$, files $18$), asserted there before drawing, not observed framework behaviour. The nlohmann/simdjson/Boost fragments above are the subject's earlier reference note's weighed alternatives, labelled as not adopted in step 2; no library was installed to check them. First real compile of the mapping test and the gzip/brotli spelling is LIVE entry 172, extended with this batch's items.
- **Level:** Intermediate. Part of [[backend/frameworks/drogon/index|Drogon]]: hand-written JSON mappings inventoried, the library decision stated, safe parsing, and the reflection gap priced.
- **Sources:** this lesson's pre-existing reference note on JSON and serialisation (headings and bite ids preserved verbatim above: why this is a whole note, nlohmann/json, the reflection situation, validation, strings and zero-copy, response building, compression, the summary — bodies retained with project decisions and counts added around them), [[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]–[[backend/frameworks/drogon/02-the-core-backend/011-errors-2|lesson 011]]'s mappings as they stand, and [[backend/frameworks/drogon/02-the-core-backend/003-when-to-choose-cpp|lesson 003]]'s decision paragraph this lesson extends.
