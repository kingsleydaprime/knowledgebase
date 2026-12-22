---
id: 08d62a37-3909-4737-9d6d-1ae17991629c
---

# API Docs with OpenAPI 1: Schemas That Describe Themselves

**OpenAPI is a standard way to describe an HTTP API in a file that people and programs can both read.**

## Before you start
<!-- bite: f08fb87b-ec7f-4d3a-af9d-9c649dd36ebc -->

You should have the two versions of the menu from [[backend/frameworks/drogon/03-designing-the-api-properly/025-versioning-2|025 — Versioning 2]], and the hand-written parsers from [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|008 — Input Validation 1]].

After this lesson you will be able to:

1. Say what an OpenAPI document contains, and what Drogon does and doesn't give you.
2. Describe a body once, as a small table of fields.
3. Turn that table into JSON Schema, and check input with the same table.
4. Test that your answers match what you describe.

## What OpenAPI is
<!-- bite: e8a2342e-5155-4ed9-bc22-cbceaecde30c -->

The payments team wants to use `/v2/menu`, and they can't read C++. So you write them a page: the routes, the fields, the limits.

Two weeks later you raise the longest name from $80$ to $100$. The code changes. The page doesn't. Nobody lied, but now the page is wrong, and it will never tell you.

OpenAPI gives you a standard format for that page. It's one JSON file that lists every route, what you can send and what comes back. Because programs can read it, they can draw a web page from it, or write client code.

But a standard format doesn't stop the page from being wrong. For that, the description and the checking must come from **the same place**. That's what we build here.

## Think of it like this
<!-- bite: 7a2e1fa5-7fee-4366-8975-ac070dfc65d9 -->

A tailor writes your measurements on one card. The cutter cuts from that card, and the person at the till reads you the same card. If the card changes, both change.

If the cutter had his own copy, then one day the two would disagree, and you'd get short trousers.

**Where the picture stops working:** a card doesn't check anything. Ours will. The same table that describes a dish will also refuse a bad one.

## Terms used in this lesson
<!-- bite: 2db9e542-e779-4f66-a668-ab846800556d -->

1. **OpenAPI document**: This is a JSON or YAML file that describes a whole HTTP API. Tools often still call it "Swagger", its old name.
2. **JSON Schema**: This is the part that describes one JSON value: its type, its fields and its limits.
3. **Drift**: This is when the description and the code slowly stop agreeing.
4. **Shape**: This is our own name for a table of the fields in one JSON object.

## Step 1: what does Drogon give you?
<!-- bite: 657724ae-a460-4efc-8d95-3c93356de263 -->

Nothing, for this. There's no OpenAPI or Swagger support anywhere in Drogon 1.9.14. In some frameworks, a library reads your types and writes the document. C++ can't list the fields of a struct while it runs, so nobody can do that for you here.

You have three ways:

| Way | How | The trouble |
|---|---|---|
| Write the file by hand | you type `openapi.yaml` | it drifts |
| File first | a tool writes C++ from your file | its code must fit Drogon |
| Tables first | one table checks input **and** writes the file | you write a small helper |

We'll take the third. The helper is about sixty lines, and after it, a limit is written in one place.

## Step 2: one field, one row
<!-- bite: f639afb0-cd73-445a-bff7-c5e9e924f268 -->

Create `src/shared/Schema.h`:

```cpp
struct Field
{
    std::string name;
    std::string type;            // "string", "integer", "boolean" or "object"
    std::string about;           // one sentence for a person
    std::optional<int64_t> min;  // for a string, the shortest length
    std::optional<int64_t> max;  // for a string, the longest length
    int64_t step = 1;            // 100 means "a multiple of 100"
    std::string only;            // the one value allowed, such as NGN
    std::vector<Field> fields;   // for an object, what's inside
    bool required = true;
};

using Shape = std::vector<Field>;

Json::Value jsonSchema(const Shape &shape);
void check(const Shape &shape, const Json::Value &body,
           const std::string &prefix, std::vector<Issue> &issues);
```

A `Shape` is just a list of rows. Two functions read it: one writes a description, the other checks a body.

## Step 2: the shapes of a new dish
<!-- bite: de6fead3-bd4a-43c0-8f51-c753a7516d5e -->

These go in `src/menu/MenuShapes.cpp`:

```cpp
const Shape kNewDishV1{
    {.name = "name", .type = "string", .about = "What customers see", .min = 1, .max = 80},
    {.name = "priceNaira", .type = "integer", .about = "Whole naira", .min = 1, .max = 100000}};

const Shape kMoney{
    {.name = "amount", .type = "integer", .about = "In kobo: 150000 is ₦1500",
     .min = 100, .max = 10'000'000, .step = 100},
    {.name = "currency", .type = "string", .only = "NGN"}};

const Shape kNewDishV2{
    {.name = "name", .type = "string", .about = "What customers see", .min = 1, .max = 80},
    {.name = "price", .type = "object", .fields = kMoney}};
```

`.name = "name"` is a **designated initialiser**. You name the parts you want to set, in the same order as in the struct, and the others keep their defaults.

Keep all the shapes in this one file, in this order. C++ builds the constants in one file from top to bottom, so `kMoney` is ready when `kNewDishV2` needs it. Across two files, there's no such promise.

## Step 3: from a shape to JSON Schema
<!-- bite: 3921edae-0ae6-4f1c-93b6-198e55ed1082 -->

In `src/shared/Schema.cpp`:

```cpp
Json::Value jsonSchema(const Shape &shape)
{
    Json::Value schema;
    schema["type"] = "object";
    for (const Field &field : shape)
    {
        const bool text = field.type == "string";
        Json::Value one;
        one["type"] = field.type;
        if (field.type == "object") one = jsonSchema(field.fields);
        if (!field.about.empty()) one["description"] = field.about;
        if (field.min) one[text ? "minLength" : "minimum"] = Json::Int64(*field.min);
        if (field.max) one[text ? "maxLength" : "maximum"] = Json::Int64(*field.max);
        if (field.step > 1) one["multipleOf"] = Json::Int64(field.step);
        if (!field.only.empty()) one["enum"].append(field.only);
        schema["properties"][field.name] = one;
        if (field.required) schema["required"].append(field.name);
    }
    return schema;
}
```

For `price`, an object inside an object, the function calls itself.

## Seeing one table do two jobs
<!-- bite: 52efd07f-c886-4993-95b0-d86268f3160c -->

![One shape goes to jsonSchema, which writes the description, and to check, which refuses bad input, so both always have the same limits](../../../images/drogon4-one-table.svg)

Change `80` to `100` in the table, and the page and the check both change. There's no second place to forget.

## Step 4: check a body with the same shape
<!-- bite: 561ba876-9ad0-4a93-a848-d296b7910d7a -->

```cpp
void check(const Shape &shape, const Json::Value &body,
           const std::string &prefix, std::vector<Issue> &issues)
{
    if (!body.isObject()) return issues.push_back({"body", prefix, "must be a JSON object"});
    for (const Field &field : shape)
    {
        const std::string path = prefix + field.name;
        if (!body.isMember(field.name))
        {
            if (field.required) issues.push_back({"body", path, path + " is required"});
            continue;
        }
        const Json::Value &value = body[field.name];
        if (!hasType(value, field.type))
            issues.push_back({"body", path, path + " must be of type " + field.type});
        else if (field.type == "object")
            check(field.fields, value, path + ".", issues);
        else
            checkLimits(field, value, path, issues);
    }
}
```

The `prefix` builds names like `price.amount`. `hasType` is four short lines, with `isString`, `isInt64`, `isBool` and `isObject`.

## Step 4: the limits
<!-- bite: 7df64f8f-53d0-4087-ba6d-0980dbc43756 -->

```cpp
void checkLimits(const Field &field, const Json::Value &value,
                 const std::string &path, std::vector<Issue> &issues)
{
    if (field.type == "boolean") return;
    const bool text = field.type == "string";
    const int64_t size = text ? letters(trimmed(value.asString())) : value.asInt64();
    const std::string unit = text ? " characters" : "";
    if (!field.only.empty() && value.asString() != field.only)
        issues.push_back({"body", path, path + " must be " + field.only});
    else if (field.min && size < *field.min)
        issues.push_back({"body", path, path + " must be at least " + std::to_string(*field.min) + unit});
    else if (field.max && size > *field.max)
        issues.push_back({"body", path, path + " must be at most " + std::to_string(*field.max) + unit});
    else if (size % field.step != 0)
        issues.push_back({"body", path, path + " must be a multiple of " + std::to_string(field.step)});
}
```

`trimmed` moves here from `MenuSchemas.cpp`. `letters` is new, and it's the next step.

## Step 4: count letters, not bytes
<!-- bite: ffd73301-91a4-4fc8-90ff-b01d95360f3d -->

JSON Schema's `maxLength` counts **characters**. C++'s `size()` counts **bytes**. For "Jollof" they're equal. For "Ẹja" they aren't, because "Ẹ" takes three bytes.

If the page says "at most $80$ characters" and the code counts bytes, a Yoruba name could be refused at $60$. We trim spaces first, too, so say that in the description. In UTF-8, every byte after the first one of a character starts with the bits `10`. So count the bytes that don't:

```cpp
int64_t letters(const std::string &text)
{
    return std::count_if(text.begin(), text.end(),
                         [](unsigned char byte) { return (byte & 0xC0) != 0x80; });
}
```

`byte & 0xC0` keeps only the first two bits, and `0x80` is those bits when they're `10`.

## Step 5: the parsers get shorter
<!-- bite: 5dccc854-588a-4c36-81cc-e8a3d7d3ca62 -->

`parseNewDishV2` no longer needs `checkMoney`:

```cpp
shared::Parsed<NewDish> parseNewDishV2(const Json::Value &body)
{
    shared::Parsed<NewDish> result;
    shared::check(kNewDishV2, body, "", result.issues);
    if (!result.issues.empty()) return result;
    NewDish dish;
    dish.name = shared::trimmed(body["name"].asString());
    dish.priceNaira = static_cast<int>(body["price"]["amount"].asInt64() / 100);
    result.value = dish;
    return result;
}
```

`check` also refuses a body that isn't an object. For changes, a helper, `optional(shape)`, copies a shape and sets every `required` to `false`.

**Done when** `checkName`, `checkPrice` and `checkMoney` are deleted, and every bad body still gets a 400 that names the right field. Some messages have new words, so clients must read `code`, never the message.

## Step 6: do the answers match too?
<!-- bite: 2b3daea1-247a-4acf-bd7d-71764324e8fa -->

Input is safe now, because one table does both jobs. Answers are different. `dishV2` writes the JSON, and the shape `kDishV2` describes it. Those are two places, so they can drift.

`kDishV2` has five rows: `id`, `name`, `price`, `available` and `portionsLeft`. A test compares the two, in `MenuServiceTest.cpp`:

```cpp
const Json::Value json = menu::dishV2(someDish);
std::vector<shared::Issue> issues;
shared::check(menu::kDishV2, json, "", issues);
assert(issues.empty());                       // nothing missing, nothing of the wrong type
assert(json.size() == menu::kDishV2.size());  // and nothing extra
```

`check` finds a missing field or a wrong type. The second `assert` finds a field that somebody added and didn't describe.

**Done when** both versions have this test, and adding `json["spicy"] = true` to `dishV2` makes it fail.

## Worked example 1: write the schema yourself
<!-- bite: 44efa649-acf3-4d52-b0b4-086df2407f60 -->

**What we know.** The two rows of `kMoney`. **Unknown.** What `jsonSchema(kMoney)` returns $= ?$

```json
{ "type": "object",
  "required": ["amount", "currency"],
  "properties": {
    "amount": { "type": "integer", "description": "In kobo: 150000 is ₦1500",
                "minimum": 100, "maximum": 10000000, "multipleOf": 100 },
    "currency": { "type": "string", "enum": ["NGN"] } } }
```

![The amount row becomes minimum, maximum and multipleOf, and the currency row becomes an enum with one value](../../../images/drogon4-money-schema.svg)

**In words.** Each part of a row that you set becomes one keyword.

## Worked example 2: one bad body, how many issues?
<!-- bite: e89555b5-0ba2-4361-ad07-0128dc4a819a -->

A client sends `{"name": "  ", "price": {"amount": 250050}}` to version 2.

| Field | What `check` sees | Issue |
|---|---|---|
| `name` | $0$ characters after trimming | at least $1$ character |
| `price` | an object, so it looks inside | none |
| `price.amount` | in range, but $250050 \bmod 100 = 50$ | a multiple of $100$ |
| `price.currency` | it isn't there | required |

![The body has 3 issues: an empty name, an amount that isn't a multiple of 100, and no currency](../../../images/drogon4-three-issues.svg)

**In words.** The client gets all $3$ at once.

## Worked example 3: bytes and characters
<!-- bite: 14dcf4eb-a4d9-4969-b4c7-923fa5a7ce33 -->

**What we know.** In UTF-8, "Ẹ" is $3$ bytes, "₦" is $3$, and plain letters are $1$ each.

**Unknown.** The bytes and characters in "Ẹja" $= ?$

$$
\begin{aligned}
\text{bytes} &= 3 + 1 + 1 = \mathbf{5} \\
\text{characters} &= 1 + 1 + 1 = \mathbf{3}
\end{aligned}
$$

![The word Ẹja has 5 bytes and 3 characters, because the first letter takes 3 bytes](../../../images/drogon4-bytes.svg)

**In words.** `size()` says $5$ and `letters` says $3$. The page promises characters, so the code must count characters.

## Common mistakes
<!-- bite: f6a89aaa-e8c2-45f4-8a12-609078183763 -->

1. **Writing the limits again in the document.** It's right on the first day only.
2. **Shapes in several files that use each other.** One may be read before it's built, and it will be empty.
3. **Marking everything as required in an answer.** If a field is sometimes missing, a client will crash on the day it is.
4. **Counting bytes and promising characters.**
5. **Describing input and forgetting answers.** Clients read far more than they send.

## Check your understanding
<!-- bite: e6b63b0e-5cf5-4623-8b7c-c4ce67ae7a13 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a47c1be9" -->
   What does Drogon 1.9.14 offer for making an OpenAPI document?

   - [ ] A macro for each route
   - [ ] A plugin you switch on in `config.json`
   - [x] Nothing, so you write the file or build it yourself
   - [ ] A document at `/openapi.json` by default

   <details><summary>Answer</summary>

   There's no support in the framework. C++ also can't list a struct's fields at run time, so a table of fields does that job.

   </details>

2. <!-- q: mcq id="5e90d3f6" -->
   A library's docs say a book title can have $200$ characters. The code was changed to allow $300$. What's this called?

   - [ ] A breaking change
   - [x] Drift
   - [ ] Validation
   - [ ] A sunset

   <details><summary>Answer</summary>

   The description and the code no longer agree. If one table made both, it couldn't happen.

   </details>

3. <!-- q: mcq id="c3b7284d" -->
   A field is an integer from $5$ to $50$ in steps of $5$. Which JSON Schema keywords describe it?

   - [ ] `minLength`, `maxLength`, `enum`
   - [ ] `min`, `max`, `step`
   - [x] `minimum`, `maximum`, `multipleOf`
   - [ ] `from`, `to`, `by`

   <details><summary>Answer</summary>

   `minLength` and `maxLength` are for strings. `min`, `max` and `step` were only our own names in the table.

   </details>

4. <!-- q: gap id="18ed65a0" answers="characters;bytes" -->
   JSON Schema's `maxLength` counts ___, while `std::string::size()` counts ___.

   <details><summary>Answer</summary>

   Characters, and bytes. They're different as soon as someone types an accent or a naira sign.

   </details>

5. <!-- q: open id="f2068c7b" -->
   A clinic's API builds its input checks and its document from one table. A field in its **answers** was renamed, and the document still shows the old name. How is that possible, and what would catch it?

   <details><summary>Answer</summary>

   The table drives the input, but the answers are written by other code. The document only describes them. A test that builds a real answer and compares it with the described shape would fail as soon as the name changed.

   </details>

## Check your understanding: worked problems
<!-- bite: 07a3b117-b153-48e3-afcf-0e0e1515f0f8 -->

1. <!-- q: exact id="6bd1f935" answer="7" -->
   In UTF-8 a naira sign takes $3$ bytes and a digit takes $1$. How many bytes is "₦4500"?

   <details><summary>Answer</summary>

   $3 + 4 = \mathbf{7}$ bytes, for $5$ characters.

   </details>

2. <!-- q: exact id="93a5e0c2" answer="3" -->
   A shape needs `title` ($1$ to $50$ characters), `pages` (at least $1$) and `isbn`. A client sends `{"title": "", "pages": 0}`. How many issues are there?

   <details><summary>Answer</summary>

   The title is too short, the pages are below $1$, and `isbn` is missing: $\mathbf{3}$.

   </details>

3. <!-- q: exact id="2f8b47d6" answer="20" -->
   An integer field has a minimum of $5$, a maximum of $100$, and must be a multiple of $5$. How many different values are allowed?

   <details><summary>Answer</summary>

   $5, 10, \ldots, 100$, so $100 \div 5 = \mathbf{20}$.

   </details>

4. <!-- q: exact id="e7c4093a" answer="6" -->
   A shape has $4$ rows. One of them is an object with $3$ rows of its own. How many rows describe a plain value, not an object?

   <details><summary>Answer</summary>

   $4 - 1 = 3$ plain rows outside and $3$ inside: $3 + 3 = \mathbf{6}$.

   </details>

## Practice
<!-- bite: fd00e455-3a37-45fe-90d4-f4c2fbe62d73 -->

1. **Describe an order.** Write `kNewOrder` (`dishId` at least $1$, `quantity` $1$ to $20$) and `kOrder` for the answer. Use the first in the parser.
2. **Add an answer test** for `orderJson`, like the one for dishes.
3. **Break it.** Change the longest name to $5$ in the table, and nothing else. Send "Jollof rice". Then put it back.

**Done when** the parser for orders has no limits of its own, both tests pass, and your change of one number was enough to get a 400.

## Your project so far
<!-- bite: 2da4b15e-8be8-4d03-814b-cca394ddda19 -->

```text
mama-put-api/
├── src/shared/
│   └── Schema.h, .cpp           ← NEW: Field, Shape, jsonSchema, check, letters
├── src/menu/
│   ├── MenuShapes.h, .cpp       ← NEW: every shape of a dish, in one file
│   └── MenuSchemas.cpp          ← shorter: check first, then read
├── src/orders/
│   └── OrderShapes.h, .cpp      ← NEW: kNewOrder and kOrder
└── tests/MenuServiceTest.cpp    ← answers match their shapes
```

Only the changed files are shown. The API still has $32$ operations.

## Before moving on
<!-- bite: ba525625-2539-4a21-864f-95732cb673b0 -->

You can describe a dish, a price and an order. But the payments team also needs the addresses, the headers and the errors. How do these pieces become one document, and how do you notice a route that nobody described?

**Next:** [[backend/frameworks/drogon/03-designing-the-api-properly/027-api-docs-2|027 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]].

## Related
<!-- bite: 93b273a0-0d98-45d2-a6cf-dc25138b908b -->

- [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-1|The same step in Go]] — file first: the tool writes the types
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/025-api-docs-1|The same step in ASP.NET Core]] — the framework writes the document from the types
- [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|008 — Input Validation 1]] — the parsers that this lesson makes shorter

## About this lesson
<!-- bite: 6d6395bf-66d1-46ac-b3d9-7b718072b56d -->

- **Not run yet:** written on 2026-12-22. The Drogon 1.9.14 source was searched for OpenAPI and Swagger, and has neither. Still to check: `Schema.cpp` compiles with designated initialisers and a `vector<Field>` inside `Field`, every old bad body still gets a 400, and the answer tests fail when a field is added. The numbers are asserted in `scripts/diagrams/drogon_batch4.py`.
- **Level:** Intermediate. Lesson 026 of [[backend/frameworks/drogon/index|Drogon]]. Covers one table of fields that writes JSON Schema and checks input.
