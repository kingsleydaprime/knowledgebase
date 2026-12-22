---
id: 3498133c-6995-40fd-bdea-52e2b91cddbb
---

# API Docs with OpenAPI 2: Building, Serving and Checking the Document

**An API document is honest when a check fails the moment it stops matching the code.**

## Before you start
<!-- bite: a988b9ea-ae2f-4481-b072-87fe53049b2a -->

You should have the shapes and `jsonSchema` from [[backend/frameworks/drogon/03-designing-the-api-properly/026-api-docs-1|026 — API Docs with OpenAPI 1]].

After this lesson you will be able to:

1. Build a whole OpenAPI document from a table of operations.
2. Serve it, with a page where people can try each route.
3. Find a route that nobody described, using Drogon's own list.
4. Keep the document in Git, and give clients their types for free.

## What a complete document needs
<!-- bite: 5bf7bf03-477d-472a-873c-da1aa025119b -->

You can already describe a dish. A client needs more than that. Where do I send it? Do I need a key? What comes back when it works, and what when it doesn't?

Each of those answers belongs to an **operation**: one method on one path, such as `POST /v2/menu`. So we make one more table, with a row for each operation, and one function that turns the rows into the document.

Then we deal with the weak point. A table is something you have to remember to update. We'll make the program compare it with the routes Drogon really has.

## Think of it like this
<!-- bite: 605c1ab8-6329-486d-b72c-90751e9f5b62 -->

A new restaurant prints a menu card. It has every dish, with its price and what's in it. That's the document.

Every Monday, someone walks through the kitchen with the card and ticks off each pot. A pot that isn't on the card, or a dish with no pot, is found on Monday and not by a customer.

**Where the picture stops working:** the walk checks that the pots and the names match. It can't tell you whether the soup tastes as described. The shape tests from the last lesson do that part.

## Terms used in this lesson
<!-- bite: d80c0e3b-8598-46af-856e-e147c51a7ca7 -->

1. **Operation**: This is one method on one path.
2. **`$ref`**: This is a link inside the document that says "use the piece written over there".
3. **Swagger UI**: This is a ready-made web page that shows an OpenAPI document and lets you try the routes.
4. **Linter**: This is a program that reads a file and points out mistakes in it.

## Step 1: one row for each operation
<!-- bite: 154a8d7f-890c-4a93-af43-a4fa20d23992 -->

Create `src/docs/Operations.h`:

```cpp
struct Operation
{
    drogon::HttpMethod method;
    std::string path;            // the same text as in the route
    std::string id;              // a unique name; clients use it as a function name
    std::string summary;
    std::string body;            // the name of a schema, or empty
    std::string answer;          // the name of a schema, or empty for a 204
    int success = 200;
    std::vector<int> problems;   // the errors it can give
    bool kitchen = false;        // needs the staff key
    std::vector<std::string> query;  // names of query parameters
};

std::vector<Operation> menuOperations(const std::string &prefix);
std::vector<Operation> orderOperations();
```

`menuOperations` takes the prefix, just like `mountMenu`. So `/v1/menu` and `/v2/menu` get their rows from the same eight lines.

## Step 1: some rows
<!-- bite: cf3fd3c3-4ef3-449a-ae17-7d46558582d8 -->

```cpp
std::vector<Operation> menuOperations(const std::string &prefix)
{
    using namespace drogon;
    return {
        {Get, prefix, "listDishes", "List the menu", "", "DishPage", 200, {400}, false,
         {"available", "minPrice", "maxPrice", "q", "sort", "fields", "page", "limit"}},
        {Get, prefix + "/{dishId}", "getDish", "Get one dish", "", "Dish", 200, {400, 404}},
        {Post, prefix, "addDish", "Add a dish", "NewDish", "Dish", 201, {400, 401}, true},
        {Delete, prefix + "/{dishId}", "removeDish", "Remove a dish", "", "", 204,
         {400, 401, 404, 422}, true},
        // and the other four
    };
}
```

Look at `problems`. It's the part most documents leave out, and the part a client developer needs most. `removeDish` can give a 422, because a dish that has orders can't be deleted.

## Step 2: a row becomes an entry
<!-- bite: c023527a-4dbd-4395-99d4-b11486eb161b -->

Every route sends the same kind of problem. Write it once, and let the routes **point** at it. In `src/docs/Document.cpp`:

```cpp
Json::Value ref(const std::string &kind, const std::string &name)
{
    Json::Value link;
    link["$ref"] = "#/components/" + kind + "/" + name;
    return link;
}
```

`jsonContent(schema)` puts a schema under `["application/json"]["schema"]`.

![Three operations point at one Problem and at one Dish, so each piece is written once](../../../images/drogon4-refs.svg)

## Step 2: the entry itself
<!-- bite: 15b90f2c-2947-4199-a8d0-8d42d37f1c2e -->

```cpp
Json::Value entryFor(const Operation &op)
{
    Json::Value entry;
    entry["operationId"] = op.id;
    entry["summary"] = op.summary;
    if (!op.body.empty())
    {
        entry["requestBody"]["required"] = true;
        entry["requestBody"]["content"] = jsonContent(ref("schemas", op.body));
    }
    Json::Value &ok = entry["responses"][std::to_string(op.success)];
    ok["description"] = "It worked";
    if (!op.answer.empty())
        ok["content"] = jsonContent(ref("schemas", op.answer + "Response"));
    for (const int status : op.problems)
        entry["responses"][std::to_string(status)] = ref("responses", "Problem");
    if (op.kitchen)
        entry["security"][0]["staffKey"] = Json::arrayValue;
    addParameters(entry, op);
    return entry;
}
```

`DishResponse` is the envelope, with `data` inside. `security` means "needs the staff key". You'll write `addParameters` in the practice.

## Step 3: put the document together
<!-- bite: 218bafeb-13a2-419a-a7bc-aed2e805be5e -->

```cpp
Json::Value document(const std::string &version, const std::vector<Operation> &operations,
                     const std::map<std::string, shared::Shape> &shapes, bool old)
{
    Json::Value doc;
    doc["openapi"] = "3.1.0";
    doc["info"]["title"] = "Mama Put API";
    doc["info"]["version"] = version;
    for (const auto &[name, shape] : shapes)
        doc["components"]["schemas"][name] = shared::jsonSchema(shape);
    addShared(doc);  // envelopes, the problem, the staff key, query parameters
    for (const Operation &op : operations)
    {
        Json::Value entry = entryFor(op);
        if (old && op.path.starts_with("/v1/")) entry["deprecated"] = true;
        doc["paths"][op.path][methodName(op.method)] = entry;
    }
    return doc;
}
```

`methodName` gives `"get"`, `"post"` and so on. `addShared` writes the rest, such as the problem from [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|010 — Errors and Structured Responses 1]].

Each version gets its own document, because `Dish` means a different shape in each.

## Step 4: serve it
<!-- bite: ba46d16e-a054-4a5a-8c0b-7693a8f8c9bc -->

Build each document **once**, when the program starts, and give out the same text every time:

```cpp
void serveDocument(const std::string &path, const Json::Value &doc)
{
    const std::string text = doc.toStyledString();
    drogon::app().registerHandler(
        path,
        [text](const drogon::HttpRequestPtr &,
               std::function<void(const drogon::HttpResponsePtr &)> &&callback) {
            auto resp = drogon::HttpResponse::newHttpResponse();
            resp->setContentTypeCode(drogon::CT_APPLICATION_JSON);
            resp->setBody(text);
            callback(resp);
        },
        {drogon::Get});
}
```

Call it for `/v1/openapi.json` and `/v2/openapi.json`, next to the three mounts in `main.cpp`. These addresses describe the API and aren't part of it, so we still say it has $32$ operations.

## Step 4: a page people can use
<!-- bite: 5fc2f186-23e0-440b-a579-71afb9993c3a -->

Send this HTML from `GET /docs`, with `CT_TEXT_HTML`:

```html
<!doctype html>
<html>
<head>
  <title>Mama Put API</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui.css">
</head>
<body>
  <div id="docs"></div>
  <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.17.14/swagger-ui-bundle.js"></script>
  <script>SwaggerUIBundle({ dom_id: "#docs", url: "/v2/openapi.json" });</script>
</body>
</html>
```

Swagger UI reads the document and draws the page. Note the exact version in the address, `5.17.14`. Without it, your page could change on a day when you changed nothing.

**Done when** `/docs` shows $14$ operations, the kitchen's ones have a padlock, and "Try it out" on `getDish` gives you a real dish.

## Step 5: ask Drogon what it really has
<!-- bite: 337a9120-d329-488e-b644-35335f8a38b1 -->

Drogon can list every route: `app().getHandlersInfo()` gives a path, a method and a description for each. Compare that with our tables:

```cpp
using Route = std::pair<std::string, int>;  // path and method

std::set<Route> undescribed(const std::vector<Operation> &operations)
{
    std::set<Route> described, missing;
    for (const Operation &op : operations)
        described.insert({op.path, op.method});
    for (const auto &[path, method, description] : drogon::app().getHandlersInfo())
    {
        const bool ours = path.starts_with("/v1/") || path.starts_with("/v2/") ||
                          path.starts_with("/orders");
        if (ours && !path.ends_with("/openapi.json") && !described.contains({path, method}))
            missing.insert({path, method});
    }
    return missing;
}
```

We leave out `/`, `/health` and `/docs`, which aren't for clients, and the old `/menu`, which is the same as `/v1/menu`.

## Step 5: stop if something is missing
<!-- bite: fd47e3ec-9b7c-47f8-9430-b0e4ddafbd36 -->

The list is complete once the app has started, and that's when a **beginning advice** runs:

```cpp
drogon::app().registerBeginningAdvice([operations] {
    const auto missing = undescribed(operations);
    for (const auto &[path, method] : missing)
        LOG_ERROR << "not in the API document: " << path << " method " << method;
    if (!missing.empty() && std::getenv("CHECK_DOCS")) std::exit(1);
});
```

Set `CHECK_DOCS=1` on your laptop and the build server, and a forgotten route stops the program. In production you only get a log line.

![Drogon's list and the table are compared: a route in both is fine, and a route only in Drogon's list stops the build](../../../images/drogon4-audit.svg)

## Step 6: keep it in Git, and share it
<!-- bite: 6338ce93-1560-4b57-8edc-aa306f8aeadb -->

Save what the program serves, check it, and commit it:

```bash
mkdir -p openapi
curl -s localhost:8080/v2/openapi.json > openapi/v2.json   # and the same for v1
npx @redocly/cli lint openapi/v2.json
git diff openapi/
npx openapi-typescript openapi/v2.json -o mama-put.d.ts
```

1. **The linter** finds mistakes in the document, such as two operations with one `operationId`.
2. **`git diff`** shows a changed limit as clients will see it. A red line that removes a field is a breaking change, caught before any phone finds it.
3. **The last line** is what clients get for free. The payments team's editor now knows that a dish has a `price` with an `amount`. If they write `dish.priceNaira`, it's underlined in red.

There are generators for many languages, C++ too, and they all start from this file.

## Worked example 1: does the audit add up?
<!-- bite: 0a906be5-e003-42a4-8789-1512e6aa448f -->

**What we know.** The API has $32$ operations. The tables describe $8$ for `/v1/menu`, $8$ for `/v2/menu` and $6$ for orders.

**Unknown.** The operations left out on purpose $= ?$

$$
\begin{aligned}
\text{described} &= 8 + 8 + 6 = 22 \\
\text{left out} &= 32 - 22 = \mathbf{10}
\end{aligned}
$$

![Of 32 operations, 22 are described and 10 are left out on purpose: 8 on the old menu address and 2 root routes](../../../images/drogon4-described.svg)

**In words.** The $10$ are the $8$ on the old `/menu` and the $2$ root routes. If the sum gave $11$, one route would be hiding.

## Worked example 2: how many in each document?
<!-- bite: b8cbcf9d-0a12-4bcf-a080-2de5a5f5eea7 -->

**What we know.** Each document has its own $8$ menu operations and the same $6$ order operations.

**Unknown.** The operations in each, and in both together $= ?$

$$
\begin{aligned}
\text{one document} &= 8 + 6 = \mathbf{14} \\
\text{both} &= 14 + 14 = \mathbf{28}
\end{aligned}
$$

![Each document has 14 operations, 28 in total, and the 6 order operations are in both](../../../images/drogon4-two-docs.svg)

**In words.** $28$ is more than the $22$ we described, because the $6$ order operations are in both: $28 - 6 = 22$.

## Worked example 3: a forgotten route
<!-- bite: dacf7107-85c2-4d0d-baca-b1e2c1ddefdd -->

Bola adds `GET /v2/menu/{dishId}/photo` and tells nobody.

| Route | Drogon's list | Our table | Result |
|---|---|---|---|
| `GET /v2/menu` | yes | yes | fine |
| `GET /v2/menu/{dishId}/photo` | yes | no | **not described** |
| `GET /v2/openapi.json` | yes | no | skipped by name |
| `GET /health` | yes | no | skipped |

![Of four routes the audit accepts one, skips two and reports the photo route](../../../images/drogon4-photo.svg)

**In words.** The program names the route and stops. Bola adds one row.

## Common mistakes
<!-- bite: 2e28f1aa-a67e-4883-adf7-c1e7c7e215eb -->

1. **Two operations with the same `operationId`.** Generators make a function from each name, and one replaces the other.
2. **Leaving out the errors.** Clients then learn about your 422 from their users.
3. **Running the audit before the app starts.** The list isn't complete yet, so everything looks fine.
4. **A `$ref` to a name that doesn't exist.** The page shows an empty box. The linter finds it.
5. **Putting a real key in an example.** Documents get shared. Write `demo-staff-key`.

## Check your understanding
<!-- bite: 7b629ad3-eca0-41d5-b3dd-40d67293348d -->

Try each one before you open the answer.

1. <!-- q: mcq id="b05e6fd8" -->
   In OpenAPI, what does `operationId` do?

   - [ ] It counts how often a route is called
   - [x] It gives each operation a unique name, which generators use for functions
   - [ ] It's the ID of the last request
   - [ ] It sets the order on the page

   <details><summary>Answer</summary>

   A generated client might have `getBook()` because the operation's name is `getBook`. So no two may be the same.

   </details>

2. <!-- q: mcq id="497ad2c1" -->
   A hotel's program compares its document with the framework's list of routes. It finds `/rooms/{id}/minibar` only in the framework's list. What does that mean?

   - [ ] The route is broken
   - [x] The route works, but nobody described it
   - [ ] The document promises something that doesn't exist
   - [ ] The route is deprecated

   <details><summary>Answer</summary>

   It's in the real list, so it answers. It's missing from the document, so no client knows about it. The third option would be the other direction.

   </details>

3. <!-- q: mcq id="dc83b70f" -->
   Why load `swagger-ui-dist@5.17.14` and not just `swagger-ui-dist`?

   - [ ] It's faster
   - [ ] Browsers need the number
   - [x] The page stays the same until you choose to change it
   - [ ] It works without the internet

   <details><summary>Answer</summary>

   Without a version you get whatever is newest today. That could look different, or break, without any change from you.

   </details>

4. <!-- q: gap id="7f16e94b" answers="$ref" -->
   In a JSON document that describes an API, the key `___` points at a piece written somewhere else in the same file.

   <details><summary>Answer</summary>

   `$ref`. For example, `"#/components/schemas/Book"` means the schema called `Book` in this document.

   </details>

5. <!-- q: open id="30cda85e" -->
   A pull request changes one number in a table. The committed document now shows `"maxLength": 40` where it said `80`. Why is that line useful to a reviewer?

   <details><summary>Answer</summary>

   It shows the change as clients will see it. A stricter limit is a breaking change: names of $50$ characters used to be accepted and will now be refused. In the C++ it looked like a small number in a table.

   </details>

## Check your understanding: worked problems
<!-- bite: 0dbc0743-07bd-45c9-a884-1a4186a0831c -->

1. <!-- q: exact id="85f3c06d" answer="4" -->
   A framework lists $27$ operations. The document describes $21$, and $2$ more are left out on purpose. How many did somebody forget?

   <details><summary>Answer</summary>

   $27 - 21 - 2 = \mathbf{4}$.

   </details>

2. <!-- q: exact id="ce29a714" answer="17" -->
   A bookshop has $2$ versions with $5$ book operations each. Both documents also contain the same $7$ customer operations. How many different operations are described?

   <details><summary>Answer</summary>

   $5 + 5 + 7 = \mathbf{17}$. The two documents show $12 + 12 = 24$, and $7$ of those are counted twice.

   </details>

3. <!-- q: exact id="09d7eb52" answer="26" -->
   A document has $9$ operations. Each one has $1$ success response, and together they have $17$ error responses. How many responses are described?

   <details><summary>Answer</summary>

   $9 + 17 = \mathbf{26}$.

   </details>

4. <!-- q: exact id="64be1fa3" answer="2050" -->
   A problem's shape takes $150$ bytes, and a `$ref` to it takes $40$. It's used $20$ times. How many bytes do you save by writing it once and pointing at it $20$ times?

   <details><summary>Answer</summary>

   Written out every time: $150 \times 20 = 3000$. With pointers: $150 + 40 \times 20 = 950$. That saves $3000 - 950 = \mathbf{2050}$.

   </details>

## Practice
<!-- bite: 0fd61814-6490-41cb-80fc-86725a5d4523 -->

1. **Finish the tables.** Write the other four rows for the menu and the six for orders.
2. **Finish `Document.cpp`.** `addParameters` gives each name in braces `"in": "path"`, `"required": true` and an integer schema. Each query name becomes `ref("parameters", name)`. `addShared` describes those parameters once, plus the envelopes, the `Problem`, and `staffKey` (an `apiKey` in the header `X-Staff-Key`).
3. **Check the other direction.** A row with no route is a promise the API doesn't keep. Write `unrouted(operations)` and add it to the advice.
4. **Forget something.** Delete one row, and start the app with `CHECK_DOCS=1`. Then put it back.

**Done when** both documents pass the linter, both checks are silent, and deleting a row stops the program with the name of the route.

## Your project so far
<!-- bite: 36b447e6-3401-4bae-b70d-0cd78e5c73e3 -->

```text
mama-put-api/
├── openapi/
│   ├── v1.json                  ← NEW: saved from the running app
│   └── v2.json                  ← NEW
└── src/
    ├── main.cpp                 ← serves both documents and /docs; the audit
    └── docs/
        ├── Operations.h, .cpp   ← NEW: one row for each operation
        ├── Document.h, .cpp     ← NEW: the rows become one document
        └── Audit.h, .cpp        ← NEW: undescribed
```

Only the changed files are shown. This is the end of the third section. Mama Put has a list you can page through, indexes you've measured, two versions and a document that can't quietly go wrong.

## Before moving on
<!-- bite: a97826b5-f3bd-4a60-aa5b-cb747de2bc50 -->

The document says that kitchen routes need `X-Staff-Key`. But everybody in the kitchen sends the same key, and it's written in the code. If Tunde leaves, how do you stop his key without stopping Kemi's? And how do you know who deleted the jollof?

**Next:** [[backend/frameworks/drogon/04-who-can-do-what/028-authentication-1|028 — Authentication 1: Passwords, Sessions and Tokens]].

## Related
<!-- bite: 0ec44c8d-ce8e-4945-af3a-a68b4114fbe2 -->

- [[backend/frameworks/net-http/03-designing-the-api-properly/025-api-docs-2|The same step in Go]] — tests real answers against the document
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/026-api-docs-2|The same step in ASP.NET Core]]
- [[backend/frameworks/drogon/03-designing-the-api-properly/026-api-docs-1|026 — API Docs with OpenAPI 1]] — the shapes this document is made from

## About this lesson
<!-- bite: 403ff174-e521-4a1d-9fa1-0a06d4b9d0c4 -->

- **Not run yet:** written on 2026-12-22 from the Drogon 1.9.14 source (`getHandlersInfo` and `registerBeginningAdvice` in `HttpAppFramework.h`, and `HttpControllersRouter.cc`, which returns the path as it was registered). Still to check: both documents pass the linter, `/docs` shows 14 operations, and the audit finds a deleted row and nothing else. The counts are asserted in `scripts/diagrams/drogon_batch4.py`.
- **Level:** Intermediate. Lesson 027 of [[backend/frameworks/drogon/index|Drogon]]. Covers building and serving an OpenAPI document, and checking it against Drogon's own routes.
