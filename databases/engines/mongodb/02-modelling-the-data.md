---
id: f1e31290-115d-4fab-bb13-0ae9754b0817
---

# Modelling the Data

**Modelling data in MongoDB is deciding, for each fact, whether it lives inside the document that is read with it or in a document of its own that other documents point at.**

## Before you start
<!-- bite: 9d5e1f77-185d-4a46-8591-e5a977b3b910 -->

You need:

- the running container and connection from [[databases/engines/mongodb/01-installing-mongodb-and-connecting|01 — Installing MongoDB and Connecting]];
- the home-subject theory first: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns the document model as an idea and already counted embedded against referenced reads on a small menu. This lesson teaches MongoDB's specific behaviour for that same decision, and never re-teaches the survey. The relational starting point is [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]]: the four Mama Put tables this lesson turns into documents.

**After this lesson you will be able to:**

1. create the four Mama Put collections as documents, with variants embedded in dishes and orders referencing customers and dishes;
2. say, with counts, what embedding buys and what referencing buys for this menu;
3. declare a validator that refuses a negative price, and model the delivery-address rule;
4. state the document size limit and why bounded arrays matter more than the limit in practice.

**How to study it:** read each document shape slowly, predict the counts in the worked examples before reading the answers, and keep the relational tables from the PostgreSQL subject beside you. Every number here is a Python model on the seed, asserted in the diagram script, because no server run stands behind this subject yet.

## What modelling data in MongoDB is
<!-- bite: 45b08ef9-f7b0-4d94-a81a-acbcc73b9a3f -->

MongoDB lets a dish carry its variants inside it and an order point at a dish instead, so which parts of Mama Put belong inside one document and which belong in a document of their own? The server enforces far less than a relational schema does: there are no foreign keys to refuse a dangling reference, although a validator can refuse a document whose own fields break stated rules. The grouping choice, called the aggregate, is therefore your main correctness tool. Data inside one document changes as one unit; data copied across documents must be kept consistent by your code, or by a transaction in [[databases/engines/mongodb/06-transactions-and-concurrency|lesson 06]].

This is the Mama Put data layer taking its document shape: `customers`, `dishes`, `orders` and `payments`, the same four sets the PostgreSQL subject built as tables, with the same five customers, six dishes, eight orders and seven payments.

## Think of it like this
<!-- bite: adfb0c29-6e3b-4496-a254-f0f377de7325 -->

Think of a dish document as a menu card with the variants written on the back of the same card. Anyone ordering reads the one card and sees the dish, its price, its sizes and its nutrition together. An order slip is different: it writes down which customer and which dish, by name on the slip, rather than carrying a photocopy of the whole menu card.

**Where the picture stops working.** Paper cards are never copied by a computer at midnight, and a photocopy on paper cannot go stale in three places at once while a fourth place is being updated. Every interesting MongoDB modelling question begins where the copies disagree, and the worked examples count those copies before choosing.

## Where we stopped
<!-- bite: ea6f3d04-6611-44fb-b057-7c1b71099b67 -->

[[databases/engines/mongodb/01-installing-mongodb-and-connecting|Lesson 01]] ended with an empty `mama_put` database and a proven connection, its answers labelled modelled expectations. Nothing is stored yet: `show collections` shows no collections. This lesson creates all four collections and seeds them with five customers, six dishes, eight orders and seven payments, the dataset every later lesson in this subject uses until it deliberately grows a bigger copy for index work in [[databases/engines/mongodb/05-indexes|lesson 05]].

## Terms used in this lesson
<!-- bite: a3910973-ccf3-443a-82a3-9f1259d8aa25 -->

1. **Document**: This is one self-contained record with named fields, such as one dish together with its variants.
2. **Collection**: This is a group of documents kept together, such as a `dishes` collection holding one document per dish. Documents in one collection may carry different fields.
3. **BSON**: This stands for Binary JSON, and JSON stands for JavaScript Object Notation. BSON is the binary storage form of a document, adding types text does not have, such as dates and `ObjectId` values.
4. **ObjectId**: This is MongoDB's usual 12-byte identifier value, made of a 4-byte timestamp, 5 random bytes and a 3-byte counter. A document's `_id` field holds it by default.
5. **Embed**: This means storing related data as a nested document or array inside its parent, such as variants inside a dish document.
6. **Reference**: This means storing an identifier for a document in another collection, such as an order holding a `dishId`, and fetching that document separately when needed.

## More terms used in this lesson
<!-- bite: 1aaaf304-4092-4f7a-9290-531fd49d038b -->

7. **Aggregate**: This is a group of data read and written together as one unit, such as a dish with its variants. The word also names aggregation pipelines in [[databases/engines/mongodb/03-querying-1|lesson 03]]; here it means the grouping.
8. **Validator**: This is a rule declared on a collection that the server checks against documents on write, such as a price that must be a number of at least 1.
9. **CRUD**: This stands for create, read, update and delete, the four basic operations [[databases/engines/mongodb/03-querying-1|lessons 03]] builds its queries from.

## 1. Customers and dishes: what belongs inside
<!-- bite: 6adc723f-3d16-4084-9b4d-4bda4c9a329a -->

A customer carries an address and a spice preference, both read whenever the customer is read, and belonging to exactly one customer. They embed:

```javascript
{
  _id: ObjectId("000000000000000000000001"),
  name: "Ada Okafor",
  phone: "08030000001",
  address: { city: "Lagos" },
  preferences: { spice: "hot" },
  createdAt: ISODate("2026-12-10T10:00:00Z")
}
```

The seed customers are Ada Okafor (Lagos, hot), Tunde Bakare (Ibadan, mild), Chioma Eze (Lagos, mild), Musa Bello (Kano, mild) and Ngozi Obi (Enugu, hot), with the five patterned teaching phones `08030000001` to `08030000005`. Two of five prefer hot spice, the same answer the PostgreSQL subject's document query gave.

A dish embeds its variants, its tags and its nutrition facts, because the menu page reads all of them together and a variant belongs to exactly one dish:

```javascript
{
  _id: ObjectId("000000000000000000000101"),
  name: "Jollof rice",
  price_naira: 1500,
  available: true,
  portions_left: 12,
  tags: ["rice", "party"],
  nutrition: { kcal: 640, protein_g: 18 },
  variants: [
    { name: "Regular", price_naira: 1500 },
    { name: "Party tray", price_naira: 4200 }
  ],
  createdAt: ISODate("2026-12-10T10:00:00Z")
}
```

Money stays whole naira in an integer-shaped number, never a floating decimal, for the same reason as in the PostgreSQL subject: totals must add exactly. The seed dishes keep the PostgreSQL names and prices: Jollof rice at 1500, Beans and plantain at 1200, Pounded yam and egusi at 2500 but unavailable with zero portions, Suya platter at 2000, Fried rice at 1800 and Moi moi at 900. Each carries two variants: Beans and plantain (Regular 1200, Extra plantain 1600), Pounded yam and egusi (Regular 2500, Mini 1800), Suya platter (Regular 2000, Sharing platter 3500), Fried rice (Regular 1800, Small 1200), and Moi moi (Single 900, Pack of four 3200). The top-level `price_naira` is the Regular price, matching the relational subject's dish price, so every money total in later lessons agrees across subjects.

## 2. Orders and payments: what points instead
<!-- bite: 1fd0a82e-4f45-4a46-90d3-95234ab6c753 -->

An order embeds its items, because an item belongs to exactly one order and is never read without it. Each item references its dish, because a dish is shared by many orders and queried on its own. The order also references its customer:

```javascript
{
  _id: ObjectId("000000000000000000000201"),
  customerId: ObjectId("000000000000000000000001"),
  items: [
    { dishId: ObjectId("000000000000000000000101"), variant: "Regular",
      quantity: 2, total_naira: 3000 }
  ],
  total_naira: 3000,
  status: "ready",
  fulfilment: "delivery",
  deliveryAddress: { text: "12 Sample Street, Lagos" },
  createdAt: ISODate("2026-12-10T12:05:00+01:00")
}
```

Three choices deserve a slow look. The order total is a historical snapshot: it records what was charged that day, so a later menu price change must not rewrite it. The delivery address embeds on the order for the same reason as in the relational schema: the rider needs the address as it was that day, while the customer document keeps the customer's own details once. And statuses are plain strings here, `pending`, `ready`, `collected` and `cancelled`, with no server-side list unless a validator declares one; inventing a status is possible in a way the relational `CHECK` forbade, which [[databases/engines/mongodb/03-querying-1|lesson 03]]'s report must handle by filtering explicitly.

The eight seed orders keep the PostgreSQL totals exactly: 3000, 2000, 4500, 3600, 1200, a cancelled 1500, 4000 and 3600, each with one item. Payments form their own collection, one document per live order in this teaching seed, seven in all, each holding an `orderId` reference, an `amount_naira` equal to its order total, a status of `paid` or `pending`, and a unique teaching reference such as `pay-teaching-1`. A payment is separate because providers retry and refund over time; in a real system, payment attempts repeat, and [[databases/engines/mongodb/12-from-a-backend|lesson 12]] returns to that.

## 3. Validation, and the size bound behind embedding
<!-- bite: fc217035-e05c-4500-8f3f-3eb108709177 -->

A collection validator is the guard that remains when the application is bypassed:

```javascript
db.createCollection("dishes", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["name", "price_naira"],
      properties: {
        name: { bsonType: "string" },
        price_naira: { bsonType: "number", minimum: 1 }
      }
    }
  },
  validationAction: "error",
  validationLevel: "strict"
})
```

Read the guard honestly. It checks fields it names and ignores fields it does not, unless you declare them. It is a document shape rule, not a join rule: it cannot check that an order's `dishId` exists, the way a foreign key could. The delivery-needs-an-address rule from the relational schema is modelled in the next worked examples; whether your validator should carry it by a conditional rule, or your backend should enforce it, is a first-live-run question this subject queues rather than guesses.

Every document also faces a hard size limit, 16 mebibytes in BSON form. Large files beyond documents belong in a separate store, the file-storage approach the reference material names as GridFS. For Mama Put, the practical lesson is not the ceiling itself but bounded arrays: variants per dish are bounded by the menu, while reviews, comments or order history per customer are not, and unbounded arrays should become referenced documents with a bounded recent slice embedded, the hybrid shape worked example 4-sized thinking leads to in a larger system.

## Worked example 1: embedded variants against referenced variants
<!-- bite: b5fa4216-0ebb-407c-b58b-c881b29690b8 -->

**Formula.** Reads with variants, embedded $= 1$; referenced $= 1 + |\text{variants}|$. Documents held, embedded $= |\text{dishes}|$; referenced $= |\text{dishes}| + |\text{variants}|$.

**Knowns:** 6 seed dishes, each with 2 variants, so 12 variants in all. Jollof rice is the dish read with its variants.

**Want:** documents held under each design, and reads for Jollof with variants $= ?$

## Worked example 1 continued: embedded variants against referenced variants
<!-- bite: 12dd5267-f408-4c29-8960-0b7f9182f0f7 -->

**Put in the values:** embedded, the menu is **6 documents** holding **12 variants** inside them, and Jollof with both variants costs **1 read**. Referenced, it is $6 + 12 = \mathbf{18}$ documents and Jollof costs $1 + 2 = \mathbf{3}$ reads. The theory lesson counted the same trade on a 3-dish teaching menu; at the canonical 6-dish size the gap is 6 documents against 18, and 1 read against 3, for the page the menu shows every visitor. Embed what belongs to one parent and is read with it.

![Reads for one dish with two variants: one embedded read against three referenced reads.](images/mongo-02-read-counts.svg)

## Worked example 2: the stale-copy count
<!-- bite: 69a42a2b-ec75-47de-ae4f-534262a877f8 -->

**Formula.** Stale copies after one price change $=$ documents that copied the price. Referencing leaves $1$ place to change.

**Knowns:** orders referencing Jollof rice are orders 1, 3 and 6: 3 orders in all, 2 of them live because order 6 is cancelled. Live order totals sum to 21900.

**Want:** stale copies if the menu price were copied into every order document, against updates needed when orders reference the dish $= ?$

## Worked example 2 continued: the stale-copy count
<!-- bite: 77e219d6-3cd7-43bd-9b68-914e7030b4c7 -->

**Put in the values:** copied, one Jollof price change leaves **3 stale order copies** until all three are rewritten, and reads between the rewrites see a mix of old and new prices. Referenced, the change is **1 update**, in the dish document, and every order sees the new price on its next read. The order totals themselves stay put under both designs, because they are history: 8 order documents totalling 23400 in all, 21900 live, whatever the menu does tomorrow. Copying a current fact and snapshotting a charged fact look alike in a document dump; the modeller must know which one each field is.

![One Jollof price change: one update when referenced, three stale copies when copied into orders.](images/mongo-02-stale-copies.svg)

## Worked example 3: two refusals, modelled honestly
<!-- bite: c0525854-67a9-41e4-b98e-67927f021a44 -->

**Formula.** A validator refuses a document when a stated rule evaluates false: $\text{price\_naira} > 0$ for a dish, and fulfilment delivery implies a present address for an order.

**Knowns:** the modelled rules are the validator in section 3 plus the delivery rule. Attempts: a dish named Bad at price $-5$; an order with fulfilment `delivery` and no address; a good Jollof dish at 1500.

**Want:** errors per attempt, and documents added $= ?$

## Worked example 3 continued: two refusals, modelled honestly
<!-- bite: b7543485-571d-475d-9211-7f877179583c -->

**Put in the values:** the price attempt gives **1 error**, because $-5$ is not over $0$. The delivery attempt gives **1 error**, because the address it needs is absent. The good dish gives **0 errors** and is accepted by the model. Each refused document adds **0 documents** to its collection. These are Python model outcomes asserted in the diagram script, not observed `mongosh` error text, and no error wording is quoted in this lesson because none was seen. When the first live run happens, record the server's actual refusal wording against this pair; refusals are exactly where a written-not-run subject must not invent.

![Two modelled refusals and one acceptance: a negative price and a delivery without an address add nothing.](images/mongo-02-refusals.svg)

## Worked example 4: how far the size bound really is
<!-- bite: 545a7954-aabb-4c64-9c78-ef077b41a6fb -->

**Formula.** Variants fitting by size alone $= \lfloor (\text{limit} - \text{base bytes}) / \text{bytes per variant} \rfloor$, with the limit $16 \times 1024 \times 1024$ bytes.

**Knowns:** the limit is $16777216$ bytes. The byte sizes are stated illustrative estimates, not measurements: a modelled base dish document of $512$ bytes and $120$ bytes per variant.

**Want:** the size-only ceiling on this model $= ?$

## Worked example 4 continued: how far the size bound really is
<!-- bite: 293d3ae9-3c40-47fe-9734-db2debfe2770 -->

**Put in the values:**

```text
16777216 - 512 = 16776704
16776704 / 120 = 139805.86...
floor = 139805 variants
```

The seed dish holds 2 variants against a modelled ceiling of **139805**. Size alone almost never stops embedding on a menu like this one. What stops it instead is growth without a bound (a review list that reaches thousands), whole-document rewrites on every embedded change in [[databases/engines/mongodb/07-how-it-stores-data|lesson 07]], and contention when many writers push to one document. Treat the ceiling as a backstop to respect, and boundedness as the real design rule.

![Today's two variants per dish against a modelled size-only ceiling of 139805, with illustrative byte estimates.](images/mongo-02-size-bound.svg)

## Common pitfalls
<!-- bite: f111c670-b8c9-4cb2-b5f9-6435904c8fcd -->

1. **Embedding shared, changing facts.** A dish price copied into order documents goes stale in every copy; count the copies before embedding, as worked example 2 did.
2. **Referencing what is always read together.** Splitting variants into their own documents turns 1 menu read into 3, for no sharing benefit.
3. **Letting an array grow without a bound.** Variants are bounded by a menu; reviews and histories are not. Reference the overflow and embed a bounded recent slice.
4. **Assuming references are checked.** An order can point at a dish that does not exist. There is no foreign key; the application, a validator, or a transaction discipline must hold the line.
5. **Expecting a validator to check undeclared fields.** A `$jsonSchema` validator ignores fields it does not name. Declare what you mean to guard.
6. **Confusing a snapshot with a copy.** An order total must stay as charged; a menu price must move. Labelling each field's intent is modelling work no engine does for you.

## Limits: where this modelling bends
<!-- bite: 1361148d-9739-4bf2-b7aa-729195b8a037 -->

- **Referential integrity is yours.** Deleting a dish leaves orders pointing at nothing unless your code prevents or cleans it. [[databases/engines/mongodb/06-transactions-and-concurrency|Lesson 06]] shows the transaction tool for changes that must agree.
- **Validators are shape rules, not schema enforcement by default.** Collections accept documents of differing shapes unless a validator says otherwise, and even then only for the rules declared.
- **Embedding trades update cost for read cost.** Changing one embedded variant rewrites its whole document; [[databases/engines/mongodb/07-how-it-stores-data|lesson 07]] counts that trade.
- **The relational schema is not always wrong.** Where questions are unplanned and joins are the point, the theory lesson's advice stands, and the decision framework in the reference material argues for the relational default. MongoDB earns its place here where the menu page's access pattern is known.
- **One payment per order is a teaching simplification.** Real providers attempt, fail and refund; [[databases/engines/mongodb/12-from-a-backend|lesson 12]] returns to payment attempts from the backend.

## Check your understanding
<!-- bite: 808c1f30-544a-49ef-8027-f74011a8c52d -->

Try each one before you open the answer.

1. <!-- q: mcq id="5be11c7d" -->
   A dish's variants belong only to that dish and are read with it on the menu page. Embed or reference?

   - [ ] Reference them, so each variant is a document of its own
   - [x] Embed them in the dish document
   - [ ] Copy the dish into every order
   - [ ] Store variants only in the backend code

   <details><summary>Answer</summary>

   Embed. One parent, read together: 1 read against $1 + 2 = 3$ for a two-variant dish, and no sharing is lost because nothing else needs a variant independently.
   </details>

2. <!-- q: open id="9d8b9fee" -->
   Why does an order reference its customer instead of embedding the customer document?

   <details><summary>Answer</summary>

   Model answer: a customer appears in many orders, so embedding copies one changing fact into every order and leaves stale copies after any customer change. Referencing keeps one place to update, and the join happens in application code or by lookup.
   </details>

3. <!-- q: exact id="a4e7d36a" answer="3" -->
   Jollof rice is referenced by seed orders 1, 3 and 6. If its menu price were copied into each order document and then changed once, how many stale copies would the change leave?

   <details><summary>Answer</summary>

   3. One stale copy per order document that embedded the price, order 6's cancelled copy included. Referencing would need 1 update, in the dish document.
   </details>

4. <!-- q: mcq id="c14f6a0e" -->
   What does the lesson validator refuse?

   - [ ] Any document longer than twenty fields
   - [x] A dish whose price is not a number of at least 1, or which lacks a required field
   - [ ] An order whose dish does not exist
   - [ ] A status the menu team dislikes

   <details><summary>Answer</summary>

   The validator checks only the rules it declares: required fields and the named properties. It cannot check that a referenced dish exists, because that is a cross-document rule no shape validator sees.
   </details>

5. <!-- q: gap id="594d766d" answers="reference" -->
   Data embedded in a dish document changes as one unit with the dish. Data shared across many orders should instead be reached by a ___ so it lives in exactly one place.

   <details><summary>Answer</summary>

   reference. A reference keeps one authoritative copy and sends readers to it; embedding copies the fact and owes updates in every copy.
   </details>

## Check your understanding: worked problems
<!-- bite: 431e6b1f-f08a-4042-ba57-b254f8aee114 -->

Fresh menus, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="13cf26f4" answer="6" -->
   A dish document holds its variants as separate referenced documents, and the dish has 5 variants. Reading the dish with all five costs how many reads?

   <details><summary>Answer</summary>

   6. One read for the dish plus one per variant document: $1 + 5 = 6$, against 1 read when embedded, the trade from worked example 1 at a bigger size.
   </details>

2. <!-- q: exact id="e201269f" answer="12" -->
   A Suya price is copied into each of 12 order documents. The menu price changes. How many stale copies does the change leave behind?

   <details><summary>Answer</summary>

   12. One stale copy per order document that embedded the price. Referencing the dish instead would need 1 update, in the menu document.
   </details>

3. <!-- q: open id="f26ef73e" -->
   Write the validator fragment that requires `name` as a string and `price_naira` as a number of at least 1.

   <details><summary>Answer</summary>

   Model answer: required `["name", "price_naira"]` with properties `name: { bsonType: "string" }` and `price_naira: { bsonType: "number", minimum: 1 }`, as in section 3. Its refusals here are modelled, with error text to be recorded on the first live run.
   </details>

4. <!-- q: open id="da83335a" -->
   A delivery order document has no `deliveryAddress`. Under the relational schema this was refused by a named constraint. In MongoDB, name the two honest places the rule can live, and what neither place may borrow from the relational world.

   <details><summary>Answer</summary>

   Model answer: a collection validator expressing the conditional rule, if the live server accepts it as written, or backend validation before the write, with the model asserting refusal either way. Neither place gets a foreign key or a cross-document check for free; the rule is about this document's own fields.
   </details>

## Practice: build the four collections
<!-- bite: 6ce7fb5e-8160-412b-82e6-ec67f14214d4 -->

1. Create the `dishes` validator from section 3, then insert the six seed dish documents with their variants, tags and nutrition values.
2. Insert the five customers with embedded address and preferences, the eight orders with embedded items and referenced customer and dish, and the seven payments.
3. Run the two modelled refusals from worked example 3, predicting the outcome first: price $-5$, and a delivery order with no address. Record the server's actual wording on your run.
4. Count documents per collection without looking: customers, dishes, orders, payments.

**Done when** the counts are 5, 6, 8 and 7 (26 documents in all), the Jollof document shows both variants inside it, an order shows a reference rather than a copied dish, and both bad documents were refused.

## Before moving on
<!-- bite: f23818a3-fe7d-48a9-a738-955b293cce84 -->

You are ready for the next note when you can, without looking:

- draw the dish document and the order document from memory, and say why each nested part lives where it does;
- count reads and stale copies for embed against reference on any small menu;
- state what a validator can and cannot refuse.

**Recap:** variants, tags, nutrition, items and delivery addresses embed because they belong to one parent and are read with it; customers and dishes are referenced because they are shared. Validators guard document shape, never references, and every refusal in this lesson is a labelled Python model awaiting its first live wording.

**Previous:** [[databases/engines/mongodb/01-installing-mongodb-and-connecting|01 — Installing MongoDB and Connecting]].

**Next:** [[databases/engines/mongodb/03-querying-1|03 — Querying 1: find, Updates and Pipelines]]. The seeded documents get questions worth asking: filters on nested fields, updates, and the aggregation pipeline that totals the evening.

## Related
<!-- bite: 51fb4e99-8595-4738-925d-86366f8b807d -->

- Home subject for the document model: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], whose embedded-menu counts this lesson grows to the canonical menu.
- Relational starting point: [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]], and the same four sets as tables in [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 — Modelling the Data]].
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: bcc79574-e67b-4ccd-a9c5-2ae75ea5da2d -->

**Level:** Beginner. Part of the MongoDB subject. Covers documents and collections in binary JSON form, the aggregate grouping, embedded variants, tags and nutrition, referenced customers and dishes, order items, whole-naira money, collection validators, and the 16 mebibyte document bound. Folded from the former NoSQL reference: section 2.1 on document stores as background credited to the home lesson, section 3.1 on binary storage and the size limit, section 3.2 on core concepts, section 3.4 on embedding against referencing, and section 3.5 on schema validation, each adapted to Mama Put and credited here rather than copied. Written, not run: document shapes are taught as the written seed, read counts and stale-copy counts are Python models on that seed asserted in `scripts/diagrams/db_engines_mongodb.py`, validator refusals are modelled outcomes with no error text quoted, and validator wording is queued for the first live run on the pinned `mongo:7`.
