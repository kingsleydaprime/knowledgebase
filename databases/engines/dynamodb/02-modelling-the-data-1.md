---
id: 2ce96b5a-2da8-48e6-a5a3-0f57a42e64b6
---

# Modelling the Data 1: One Table from Four Questions

**Modelling data in DynamoDB is choosing partition keys and sort keys so that each question you must answer becomes one exact lookup or one neighbourhood read, then storing every needed fact where that read will find it.**

## Before you start
<!-- bite: 903da43a-a40b-4ba9-8e6d-6e5c04ffffe5 -->

You need:

- the running stand-in and endpoint habit from [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|01 — Installing DynamoDB Local and Connecting]];
- the home-subject theory first: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns key-value as an idea, exact key in and value out, and this lesson is its DynamoDB home. The survey's coat-check ticket survives as `GetItem`; everything beyond one exact lookup, the sort-key neighbourhoods and the index keys, is this subject's real content.

**After this lesson you will be able to:**

1. name the $26$ modelled base items of the Mama Put single table and the partition key that holds each kind;
2. read Ada's whole order history out of one partition by its sort keys, and say why that ordering is designed, not sorted after the fact;
3. create the table with a partition key and a sort key, declaring the secondary indexes [[databases/engines/dynamodb/06-indexes-1|lessons 06]] will use, because key schemas are fixed at creation;
4. state the documented $400$ KB item limit and price one modelled item against it.

**How to study it:** predict each partition's contents before reading the worked examples, and keep counting items by kind. Every count here is modelled in Python over the canonical seed and labelled as such; no Local run stands behind the table creation shape.

## What modelling data in DynamoDB is
<!-- bite: 813cdca5-65a3-4be5-817c-abcdc76042c1 -->

A menu, a customer history, an order and its payment all have to live in one table, so which keys place each fact where the questions will look for it? A table holds items, and each item carries attributes under a primary key made of a partition key, sometimes called the hash key, and optionally a sort key, sometimes called the range key. Items sharing a partition key form one partition, stored sorted by sort key, so a read can ask for one item, or for the slice of a partition whose sort keys begin with a prefix. There are no joins and no foreign keys: related facts are brought together either by sharing a partition, by duplicating a fact under a second key, or by a secondary index, and the design decides which, question by question.

That is access-pattern-first design, and it inverts the relational habit. In PostgreSQL you normalise the facts and let questions join them; here you list the questions first, kitchen board, customer history, dish takings, payment lookup, and let each question dictate a key. Single-table design is the disciplined form of that habit: one table whose items of many kinds share a naming scheme, so reads that the application needs are neighbourhood reads in one place.

## Think of it like this
<!-- bite: 4e7babd8-fac4-4474-bf53-e365effe3fea -->

Think of a partition as one customer's folder in Mama Put's filing cabinet, with dividers in a fixed order. Ada's folder holds her customer card first, then her order slips in order number sequence, because the folder is sorted by divider label. A dish is its own folder: one card saying Jollof rice, portions and price. A payment slips into the folder of the order it pays for.

**Where the picture stops working.** Paper folders hold only originals, and a paper folder cannot be in two cabinets at once. DynamoDB happily stores the same fact under a second key or in a secondary index, and charges you a write for every copy. The design question is never where the one true slip lives; it is which copies pay for themselves in reads, which is why [[databases/engines/dynamodb/06-indexes-1|lesson 06]] prices index entries before anybody builds them.

## Where we stopped
<!-- bite: 90c0749f-4153-4866-a4fc-18c5e74543e3 -->

[[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|Lesson 01]] ended with an endpoint habit and a modelled count of $0$ tables fresh, $1$ after a bare create. This lesson replaces the bare table with the real design and seeds it, in the model, with the canonical facts: $5$ customers, $6$ dishes, $8$ orders and $7$ payments, $26$ base items in one table. The canonical names prices and counts are copied from the PostgreSQL subject and never reinvented here.

## Terms used in this lesson
<!-- bite: 77146b41-3dea-4a4c-9d2c-afdfe39ff91a -->

1. **Item**: This is one stored record, like one row, holding named attributes. A customer profile, a dish and an order are each one item in this subject.
2. **Partition key**: This is the attribute, here always the string `PK`, whose value chooses the partition an item lives in. All items with the same partition key value are stored together.
3. **Sort key**: This is the optional second key attribute, here `SK`, ordered within a partition. Reads can ask for a prefix of sort keys, so neighbouring facts are designed neighbours.
4. **Primary key**: This is the pair, partition key plus sort key where present, that identifies exactly one item. `GetItem` needs the whole pair.
5. **Single-table design**: This is storing several entity kinds in one table under a shared key naming scheme, so the reads the application needs are partition neighbourhood reads.
6. **Access pattern**: This is one named question the application must answer, such as Ada's orders, written down before any key is chosen.

## More terms used in this lesson
<!-- bite: 893e36b1-53f3-4769-9516-218c9380bdd4 -->

7. **Adjacency key**: This is a key value built from a neighbour's identity, such as `CUSTOMER#1` on an order item, so the neighbour's facts sit in the same partition as the item.
8. **Attribute**: This is one named value inside an item, such as `total_naira` holding $3000$ on order $1$. Items of different kinds carry different attributes; no column list is declared in advance.
9. **GSI**: This stands for global secondary index. It is a separate table with its own partition key, defined in [[databases/engines/dynamodb/06-indexes-1|lesson 06]]; this lesson declares its keys at creation.
10. **LSI**: This stands for local secondary index. It shares the base table's partition key with an alternate sort key, and can only be defined at creation; [[databases/engines/dynamodb/06-indexes-1|lesson 06]] works it through.

## 1. The four questions that design the table
<!-- bite: b89ade61-8f81-42a8-9068-8f2edf4a7c2a -->

Write the questions first, in words a till operator would use. One: show me this customer's orders, for the history screen and the evening report. Two: show me one dish, for the menu and the portions guard in [[databases/engines/dynamodb/08-transactions-and-concurrency-1|lesson 08]]. Three: show me the payment for this order, for idempotent checkout in [[databases/engines/dynamodb/16-from-a-backend-1|lesson 16]]. Four: show me orders by dish and by status, for the kitchen board and the takings report, which [[databases/engines/dynamodb/06-indexes-1|lesson 06]] turns into secondary indexes. Each question needs a designed path: a partition it reads, a sort-key prefix it scans within that partition, or an index built for it. A question with no designed path will be answered by an expensive whole-table `Scan` in [[databases/engines/dynamodb/04-querying-1|lesson 04]], which is the feeling this design exists to prevent.

## 2. One table, four item kinds
<!-- bite: 1326872f-94ee-4743-b907-88d1d9215662 -->

The naming scheme is one line long. Customer profiles and dishes use their own identity as both keys: `PK` and `SK` are both `CUSTOMER#1`, or both `DISH#1`. Orders live inside their customer's partition as adjacency items: `PK` is `CUSTOMER#1` and `SK` is `ORDER#1`, carrying dish identity, total, status and fulfilment as ordinary attributes. Payments live inside their order's partition: `PK` is `ORDER#1` and `SK` is `PAYMENT#1`, carrying amount, status and the provider reference. The counts are the canonical seed's: $5$ profiles, $6$ dishes, $8$ orders, $7$ payments, $26$ base items, and worked example 1 counts them in the open.

Duplicates are a deliberate tool here, not a smell to apologise for. The order's dish identity stored on the order item is the seed of [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s by-dish index; a fact copied under a second key costs a write each time it changes and pays back on every read that would otherwise hunt for it. What single-table design refuses is copying without a named question paying for the copy.

## 3. Creating the table with its final key schema
<!-- bite: c27a44d6-9de5-4c6b-9706-4460ffdbb24c -->

```sh
aws dynamodb create-table --endpoint-url http://localhost:8000 \
  --table-name mama-put \
  --attribute-definitions \
    AttributeName=PK,AttributeType=S \
    AttributeName=SK,AttributeType=S \
    AttributeName=GSI1PK,AttributeType=S AttributeName=GSI1SK,AttributeType=S \
    AttributeName=GSI2PK,AttributeType=S AttributeName=GSI2SK,AttributeType=S \
    AttributeName=LSISK,AttributeType=S \
  --key-schema AttributeName=PK,KeyType=HASH AttributeName=SK,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes \
    IndexName=ByStatus,KeySchema=AttributeName=GSI1PK,KeyType=HASH,AttributeName=GSI1SK,KeyType=RANGE,Projection=ProjectionType=ALL \
    IndexName=ByDish,KeySchema=AttributeName=GSI2PK,KeyType=HASH,AttributeName=GSI2SK,KeyType=RANGE,Projection=ProjectionType=ALL \
  --local-secondary-indexes \
    IndexName=ByCustomerStatus,KeySchema=AttributeName=PK,KeyType=HASH,AttributeName=LSISK,KeyType=RANGE,Projection=ProjectionType=ALL
```

Do not memorise the flag spelling; it is written-not-run and queued for the first live run. Memorise what it declares and why it declares it now. The base key is `PK` as hash and `SK` as range. Two GSIs are declared because [[databases/engines/dynamodb/06-indexes-1|lesson 06]]'s questions need them and GSI keys must be attribute definitions from the start. One LSI is declared because an LSI can only be created with the table; adding cousin-by-status later means a new table and a copy. Billing starts `PAY_PER_REQUEST`, the on-demand shape, because [[databases/engines/dynamodb/10-how-it-stores-data-1|lesson 10]] argues provisioned against on-demand on numbers and this lesson should not bake in a capacity guess before that argument exists. Index projection `ALL` is the teaching choice: projected copies make index reads item-complete, at the price [[databases/engines/dynamodb/06-indexes-1|lesson 06]] counts.

## 4. The item limit, stated now
<!-- bite: 4444f0b8-e758-42ab-98ce-62422ed89044 -->

An item may be at most $400$ KB, the documented ceiling this subject teaches and verifies live. The limit is generous for Mama Put's slips and fatal for a tempting design error: stuffing a whole order history, or a menu photograph as data, into one item. Worked example 4 prices a modelled order item in bytes against that ceiling with a stated counting model, because DynamoDB's own size accounting is its business and the lesson's model is ours, labelled as such.

## Check your understanding
<!-- bite: cdc75c0e-0b56-4508-b415-cd79af8ac919 -->

Try each one before you open the answer.

1. <!-- q: mcq id="27873065" -->
   Which key choice makes "Ada's orders in order" a one-partition read?

   - [ ] One item per customer holding all her orders as a list attribute
   - [x] `PK` `CUSTOMER#1` on every Ada order, with `SK` values `ORDER#1`, `ORDER#2`, `ORDER#8`
   - [ ] A separate table per customer, created on demand
   - [ ] Random sort keys, sorted by the client after reading

   <details><summary>Answer</summary>

   Shared partition key plus designed sort keys. The partition is stored sorted by `SK`, so the prefix read returns the history in order with no client sort, worked example 2.
   </details>

2. <!-- q: mcq id="86d33b66" -->
   Why must the by-status local index be declared in the create-table shape of section 3?

   - [ ] Local refuses tables without secondary indexes
   - [ ] Indexes only work when billing is on-demand
   - [x] An LSI can only be defined at table creation; later means a new table and a copy
   - [ ] The CLI requires all indexes in one command

   <details><summary>Answer</summary>

   Creation-time is the LSI rule. GSIs can be added later as separate tables; the local index shares the base partition key and alternate sort key, so it belongs to the table's birth, [[databases/engines/dynamodb/06-indexes-1|lesson 06]].
   </details>

3. <!-- q: mcq id="d144a2fa" -->
   A design stores a customer's entire order history in one item. Which documented limit does it walk toward?

   - [ ] The $1$ MB query page
   - [x] The $400$ KB maximum item size
   - [ ] The $100$ item transaction limit
   - [ ] The $35$ day recovery window

   <details><summary>Answer</summary>

   The $400$ KB item ceiling. Histories belong in many items inside one sorted partition, worked example 4, which is also why the limit is named in modelling rather than operations.
   </details>

4. <!-- q: mcq id="b25aa7d6" -->
   Order $6$ is cancelled. What are Jollof's live takings on this seed?

   - [ ] $9000$, counting every Jollof order
   - [ ] $4500$, counting only pending orders
   - [x] $7500$, orders $1$ and $3$ without cancelled order $6$
   - [ ] $3600$, the largest single order

   <details><summary>Answer</summary>

   $7500 = 9000 - 1500$, worked example 3. All-takings and live takings are different questions, and the cancelled order stays stored, excluded by the question, not deleted by the design.
   </details>

5. <!-- q: mcq id="27725108" -->
   What does single-table design refuse, even though it duplicates facts?

   - [ ] Storing more than one entity kind in one table
   - [ ] Using string partition keys
   - [x] Copying a fact under a second key when no named access pattern pays for the copy
   - [ ] Declaring indexes at creation time

   <details><summary>Answer</summary>

   Duplication is priced per read it serves. A copy with no pattern paying for it is a write cost with no read dividend, section 2's rule.
   </details>

## Before moving on
<!-- bite: ac85fc02-81dd-43ca-af37-2d12f34b0432 -->

You can design a single table from its access questions and state the item limit. **Next:** [[databases/engines/dynamodb/03-modelling-the-data-2|03 — Modelling the Data 2: One Table from Four Questions, Worked]], which counts the table, reads Ada's partition and Jollof's orders, and tests one order against 400 KB.

## Related
<!-- bite: a93079fd-e0ff-4ec3-b31c-19bad20a4e1c -->

- Home subject for the key-value model: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].
- Same seed as relational tables: [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 — Modelling the Data]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 5c2e89f4-4e58-4b95-bfe3-8bd16f0838c7 -->

**Level:** Beginner. Part of the DynamoDB subject, part 1 of 2 on modelling the data, after [[databases/engines/dynamodb/01-installing-dynamodb-local-and-connecting|lesson 01]] and [[databases/40-nosql-models-1|NoSQL Models]] in the databases subject. Covers access-pattern-first single-table design, partition and sort keys, adjacency items for orders and payments, creation-time index declaration, and the documented $400$ KB item limit, all on the canonical Mama Put seed of $5$ customers, $6$ dishes at $1500$, $1200$, $2500$, $2000$, $1800$ and $900$, $8$ orders and $7$ payments with live takings $21900$. The key-value framing of exact key in and value out is folded from the former NoSQL reference §2.2, credited in plain text rather than linked because that file is deleted at merge; the reference's giant-hash-map picture is corrected in-lesson, since a partition sorted by sort key is a neighbourhood structure, not a single hash lookup. Written-not-run throughout: no `amazon/dynamodb-local` image was present locally, nothing was pulled, `moto` was not installed, and the create-table spelling, the LSI behaviour in Local and the item-size accounting are queued for the first live run. Every count and the byte model are asserted in Python in `scripts/diagrams/db_engines_dynamodb.py` before drawing.
