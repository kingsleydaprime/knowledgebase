---
id: 98f82543-2b4c-46be-9022-4169f05c6d8e
---

# Installing DynamoDB Local and Connecting

**DynamoDB Local is a downloadable stand-in for the AWS DynamoDB service that runs on your own machine and answers the same API shapes over HTTP, on port $8000$ by default.**

## Before you start
<!-- bite: 9f1d97f2-519d-42bd-9dae-d9b409ca5529 -->

You need:

- a terminal you can type commands into;
- Docker, so the stand-in can run in a container instead of being installed as a system service;
- the theory counterparts first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats loose files, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns the key-value idea, exact key in and value out. This subject teaches what DynamoDB does with that idea, and links back instead of repeating the survey.

You do not need an AWS account for any lesson in this subject. Never call the real service from these pages: the only endpoint taught here is the local one.

**After this lesson you will be able to:**

1. start DynamoDB Local in a container on port $8000$ and stop it;
2. talk to it with the AWS CLI using dummy credentials that exist only for the local stand-in;
3. explain the credential trap that turns a forgotten endpoint flag into a real AWS call;
4. say honestly that every command and reply in this subject is written-not-run or modelled, and why.

**How to study it:** type every command yourself, predict each answer before reading the modelled one, and keep the honesty labelling in view. This lesson opens the subject: everything later stands on talking only to Local.

## What DynamoDB Local is
<!-- bite: 53e55852-1274-445d-ac9f-8046a0e5c69e -->

DynamoDB lives in AWS and answers over an API, so how do you run its laptop stand-in, point a CLI at it, and prove you did not accidentally talk to the real service? DynamoDB itself is Amazon's managed key-value and document database: there is no server for you to install in production, no SQL connection to open, and no process to patch. Your application sends signed API requests to an AWS endpoint and the service answers. Local mimics those request and reply shapes on localhost, so code can be shaped and modelled before it ever touches AWS.

The mimicry is partial, and this subject says so in every lesson. Local has no Global Tables, its streams behave differently or are absent, and its limits and capacity behaviour are not the service's. The production target taught here is always the AWS API shape; Local is the laptop rehearsal room, labelled written-not-run wherever no run happened. At authoring time the local Docker inventory held no `amazon/dynamodb-local` image and the Python `moto` library was not installed, so nothing was pulled, nothing was installed, and no CLI output in this subject is quoted as observed. The pin is therefore honest and bare: the image is `amazon/dynamodb-local` with no version number invented. Your first live run records the digest you actually pulled.

This subject builds one data layer throughout: **Mama Put**, the food-ordering business from the other engine subjects, as a single DynamoDB table holding customers, dishes, orders and payments.

## Think of it like this
<!-- bite: 9d6ae6fb-aa76-46f0-a4fa-3a2293f6fb04 -->

Think of DynamoDB Local as a rehearsal room with the same shop counter as the real Mama Put. You can practise taking orders at the counter, writing slips and reading them back, and nobody pays or eats anything yet. The real shop is across town in AWS, where the counter is a service you rent by the request.

**Where the picture stops working.** A rehearsal room can be rearranged at will, and Local can too: features the real shop has, such as Global Tables, simply are not in the room, and the room's till behaves differently from the real till. Learning the counter moves is the point; trusting the room for production behaviour would be the mistake. Every lesson names which is which.

## 1. Why this lesson exists
<!-- bite: 7b9c0c7c-53a6-445f-a14c-7411e9abb976 -->

Every later lesson in this subject sends API-shaped requests somewhere. If the endpoint is wrong, you are either modelling against the wrong stand-in or, worse, spending real money in a real account. The version trap of other subjects becomes an endpoint trap here, and it is the first thing to learn on purpose: prove which server answered before trusting any reply.

## Terms used in this lesson
<!-- bite: f546f301-71c4-4e2b-baad-84ed590fa91a -->

1. **Endpoint**: This is the address a client sends requests to. For Local in this subject it is always `http://localhost:8000`, written out in full until the habit holds.
2. **AWS CLI**: This is Amazon's command-line client. The `aws dynamodb` commands below are API operations sent over HTTP, not SQL statements.
3. **Dummy credentials**: These are invented access key and secret values used only against Local, which accepts any well-formed credentials because it is not checking them against an account.
4. **Service**: This is the real DynamoDB running inside AWS. Requests there need real credentials, are billed per request or capacity, and are never sent from this subject.
5. **In-memory mode**: This is a Local start option where data lives only while the process runs. Stopping the container throws the teaching table away, which is wrong for work you mean to keep.

## Step 1: start the stand-in
<!-- bite: e70e637f-2a5e-422f-b2a3-41ce8f15c359 -->

```sh
docker run --name mama-put-dynamodb-local -d \
  -p 8000:8000 \
  amazon/dynamodb-local -inMemory
```

Read it piece by piece. `--name mama-put-dynamodb-local` names the container. `-d` runs it in the background. `-p 8000:8000` publishes the container's port $8000$ as port $8000$ on your machine, so the endpoint is the memorable `http://localhost:8000`. `amazon/dynamodb-local` is the image, with no tag claimed in this subject: no version number is invented here, and a first live run should record what was actually pulled. `-inMemory` is the documented start flag shape for a throwaway teaching table; because data then lives only in the process, restarting Local starts again from an empty table list. That is a feature for lessons and a trap for anything you meant to keep. To stop and remove the rehearsal server: `docker stop mama-put-dynamodb-local`, then `docker rm mama-put-dynamodb-local`.

This command is written, not run, for this subject: the author's Docker inventory at authoring time listed many local images and no `amazon/dynamodb-local`, and the rules of this build pull nothing. On your machine, run it once and keep the container while studying.

## Step 2: dummy credentials, set only for Local
<!-- bite: 71f29476-12db-4c9c-9a81-319c5197911f -->

```sh
export AWS_ACCESS_KEY_ID=dummy
export AWS_SECRET_ACCESS_KEY=dummy
export AWS_DEFAULT_REGION=eu-west-1
```

These three values exist only so the CLI will sign requests to Local. Local does not validate them against any account. Set them in the terminal session you are teaching in, and understand what each protects against. The access key and secret are placeholders: any well-formed string works locally, and the word `dummy` is chosen so the values can never be mistaken for real ones in a screenshot, a log or a commit. The region is required by the CLI's signing shape even though Local has no regions; pick one and keep it boring.

The trap this avoids deserves its own paragraph. The usual AWS setup writes real credentials into a file with `aws configure`, and the CLI then sends requests to the real AWS endpoint by default. If a tired human writes real credentials once and later forgets `--endpoint-url http://localhost:8000` on a create-table command, the request goes to the real service and creates a real, billed table. The defence in this subject is mechanical: dummy values in the session, the endpoint flag on every command, and never running `aws configure` for these lessons at all. Section 2 prices that trap by counting its parts.

## Step 3: the first two commands
<!-- bite: 318f2c82-9510-44cf-aff1-fc5ffd58eb7d -->

```sh
aws dynamodb list-tables --endpoint-url http://localhost:8000
aws dynamodb create-table --endpoint-url http://localhost:8000 \
  --table-name mama-put \
  --attribute-definitions AttributeName=PK,AttributeType=S AttributeName=SK,AttributeType=S \
  --key-schema AttributeName=PK,KeyType=HASH AttributeName=SK,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST
```

The first command asks which tables the stand-in holds. The modelled answer on a fresh `-inMemory` start is an empty table list; after the modelled create, the same question answers one table named `mama-put`. These replies are the Python model's counts, asserted in `scripts/diagrams/db_engines_dynamodb.py`, not observed CLI output, and the first live run on your machine is what will confirm the exact JSON wrapping. [[databases/engines/dynamodb/02-modelling-the-data-1|Lesson 02]] replaces this bare table with the real key design, GSIs included, because key schemas cannot be altered after creation: creating the final shape belongs there, and this lesson creates only enough table to prove the endpoint answers.

## Worked example 1: the endpoint port arithmetic
<!-- bite: 07a239bb-dd82-4376-9410-8a65fec5b568 -->

**Formula.** Host-versus-container port difference $=$ host port $-$ container port.

**Knowns:** the lesson command publishes host port $8000$ to container port $8000$. Local's own documented default port is $8000$.

**Want:** the difference $= ?$

## Worked example 1 continued: the endpoint port arithmetic
<!-- bite: 6c63a2ac-0e47-477a-8fd1-06981afeb324 -->

**Put in the values:**

$$\begin{aligned}
\text{difference} &= 8000 - 8000 &&\text{subtract host from container as stated} \\
&= 0 &&\text{result}
\end{aligned}$$

The difference is $\mathbf{0}$: the address you type, `http://localhost:8000`, reaches the container port Local listens on. Published-port subtraction is the whole proof here, and it is modelled arithmetic, not a measured connection, because no Local run happened for this subject.

![The laptop sends CLI requests to DynamoDB Local on host port 8000 and gets modelled answers back.](images/dy-01-local-endpoint.svg)

## Worked example 2: fresh, then one created table
<!-- bite: 25bba023-6f5c-4349-ae78-a0bbe6ff6747 -->

**Formula.** Tables after creation $=$ tables before $+$ tables created.

**Knowns:** a fresh `-inMemory` Local holds $0$ tables in the model. The lesson creates $1$ table named `mama-put`.

**Want:** the table count after creation $= ?$

## Worked example 2 continued: fresh, then one created table
<!-- bite: 7374b9b6-a555-46bf-b971-38d6fc686c15 -->

**Put in the values:**

$$\begin{aligned}
\text{after} &= 0 + 1 &&\text{add the one created table} \\
&= 1 &&\text{result}
\end{aligned}$$

The modelled count is $\mathbf{1}$ table, named `mama-put`. If your own first live `list-tables` answers a different fresh count, you are talking to a stand-in that already holds tables, or to yesterday's container left running: stop, check which process owns port $8000$, and start again before lesson work.

![Modelled table counts moving from zero tables fresh to one table after creation.](images/dy-01-empty-tables.svg)

## Worked example 3: the three-part credential trap
<!-- bite: 225e6a85-8916-449f-a87c-8982a76f7820 -->

**Formula.** Trap parts present $=$ endpoint forgotten $(1)$ $+$ real credentials stored $(1)$ $+$ a billed command sent $(1)$, when all three coincide.

**Knowns:** the safe lesson shape sets $2$ dummy credential values in the session and passes the endpoint flag on $1$ command line at a time. The unsafe shape stores real credentials once with `aws configure`.

**Want:** how many of the trap's three parts the lesson shape allows $= ?$

## Worked example 3 continued: the three-part credential trap
<!-- bite: c30e2b83-bee1-414b-ba8e-1ad8f129d970 -->

**Put in the values:**

$$\begin{aligned}
\text{dummy values in session} &= 2 &&\text{access key and secret, both dummy} \\
\text{real credentials stored} &= 0 &&\text{aws configure never run for these lessons} \\
\text{parts present} &= 0 &&\text{the trap needs all three parts at once}
\end{aligned}$$

The lesson shape allows $\mathbf{0}$ of the trap's parts: there are no stored real credentials to sign a real request with, and the endpoint flag is repeated until it is muscle memory. The one command that can still hurt is a real credential pasted into the session by hand; the word `dummy` is there so your eye catches it.

![Dummy local credentials against the three-part trap of a forgotten endpoint and stored real credentials.](images/dy-01-dummy-credentials.svg)

## Worked example 4: one item, put and got back
<!-- bite: baa05b47-2669-4f58-a2cf-de81b23736f0 -->

**Formula.** Items returned by an exact-key get $=$ items stored under that exact key: $1$ put under `DISH#1` and `DISH#1`, then $1$ get with the same key.

**Knowns:** the modelled put stores Jollof rice, price $1500$, under partition key `DISH#1` and sort key `DISH#1`. The modelled get asks for exactly that pair.

**Want:** items returned $= ?$

## Worked example 4 continued: one item, put and got back
<!-- bite: 2d385c7a-0d5b-4584-84b5-665b82e32aca -->

**Put in the values:**

$$\begin{aligned}
\text{stored under key} &= 1 &&\text{one modelled PutItem} \\
\text{returned by GetItem} &= 1 &&\text{same exact key, same item}
\end{aligned}$$

The modelled answer is **1 item**, Jollof rice at $1500$, returned by exact key. This is the whole key-value promise of [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] in one round trip, and it is labelled modelled because the put and get were computed in Python, not sent to a running Local. [[databases/engines/dynamodb/02-modelling-the-data-1|Lesson 02]] designs the keys this round trip will use for all of Mama Put.

![One modelled PutItem stores the Jollof dish item and an exact-key GetItem returns it.](images/dy-01-put-get-model.svg)

## Common pitfalls
<!-- bite: 1c9476a1-13b9-4149-bb35-d79c217fecaf -->

1. **Forgetting the endpoint flag once.** One `create-table` without `--endpoint-url http://localhost:8000` goes to real AWS. Repeat the flag on every command until a missing flag feels like a typo, and keep dummy credentials so even that mistake cannot sign a real request.
2. **Running `aws configure` for a local lesson.** It stores real credentials where a forgotten flag can reach them. Session-only dummy values are the whole defence.
3. **Treating Local as the service.** No Global Tables, different streams, different limits. Every lesson flags the gap where it matters; [[databases/engines/dynamodb/12-replication-and-scaling|lesson 12]] is built on it.
4. **Quoting a version nobody ran.** This subject claims no Local version number, because none was run. Record your own first live digest instead of borrowing one.
5. **Losing teaching data without noticing.** `-inMemory` forgets everything on restart. That is correct for drills and wrong for a table you spent an hour seeding; [[databases/engines/dynamodb/02-modelling-the-data-1|lesson 02]] says when to drop the flag.
6. **Proving the wrong server answered.** A leftover container or another service on port $8000$ answers first. The modelled fresh count of $0$ tables is your tripwire.

## Limits: where this setup bends
<!-- bite: 187cbf83-7af0-4387-b219-322b9ae35b40 -->

- **No live run stands behind these pages.** Commands are written against the documented API shapes, counts are asserted in Python, and the first live run is queued in the subject's live-check list. Exact JSON wrapping on your Local build is yours to confirm with `list-tables`.
- **Local is not the service.** Features, limits, capacity behaviour and stream semantics differ. Production shapes are taught as the target and labelled service-side wherever Local cannot show them.
- **Dummy credentials protect only this endpoint.** They are not a security practice for real AWS work, where credentials come from instance roles and short-lived tokens, a topic for later operating work in [[databases/engines/dynamodb/14-operating-it-1|lesson 14]].
- **One stand-in owns port $8000$ at a time.** A second container needs a second published host port and a matching endpoint URL, or it will answer questions meant for the first.

## Check your understanding
<!-- bite: b3d8b54e-154b-4751-81bf-51552aee9d78 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5afc4195" -->
   You run `aws dynamodb create-table` with real credentials stored and no endpoint flag. What almost certainly happens?

   - [ ] Nothing; the CLI refuses without Local running
   - [ ] DynamoDB Local answers on port 8000 anyway
   - [x] The request goes to the real AWS service and can create a billed table
   - [ ] The command fails sign-in because the region is local

   <details><summary>Answer</summary>

   The real service answers. The endpoint flag is the only thing aiming the request at Local, and stored real credentials are exactly what can sign the real request, worked example 3's trap.
   </details>

2. <!-- q: mcq id="7f755369" -->
   Why are the local credential values the literal word `dummy`?

   - [ ] Local rejects any other placeholder
   - [x] The word cannot be mistaken for a real secret in a screenshot or log, and Local accepts any well-formed value
   - [ ] Dummy is the only access key AWS issues for local work
   - [ ] The CLI requires that exact string for port 8000

   <details><summary>Answer</summary>

   Visibility is the point. Local accepts any well-formed credentials because it checks nothing; `dummy` makes the placeholder readable as a placeholder everywhere it appears, worked example 3.
   </details>

3. <!-- q: mcq id="9b0e9425" -->
   Your fresh `-inMemory` Local answers a table count of $3$ on first `list-tables`. What do you conclude?

   - [ ] The model in this lesson was wrong about JSON wrapping
   - [ ] Local always starts with three example tables
   - [x] You connected to a stand-in already holding tables, or to a leftover process on port 8000
   - [ ] The endpoint flag was forgotten

   <details><summary>Answer</summary>

   A fresh in-memory stand-in holds $0$ tables in the model, worked example 2. Three tables means another process owns the port or old data survived; find out whose before writing, exactly as the Redis subject's fresh `DBSIZE` tripwire worked.
   </details>

4. <!-- q: mcq id="dcee2466" -->
   What does stopping an `-inMemory` Local container do to the teaching table?

   - [ ] Nothing; data persists in the image
   - [x] The table is gone; the next start begins from an empty list
   - [ ] The table is exported to port 8000 automatically
   - [ ] Only dishes are kept, orders are dropped

   <details><summary>Answer</summary>

   In-memory mode keeps data only while the process runs. A restart is a fresh stand-in with $0$ tables, worked example 2's starting point.
   </details>

5. <!-- q: mcq id="56dff783" -->
   Which claim about this subject's evidence is honest?

   - [ ] CLI output was observed on Local and quoted verbatim
   - [ ] A pinned Local version was run for every lesson
   - [x] No Local image was present and nothing was pulled, so commands are written-not-run and counts are Python-modelled
   - [ ] Moto stood in for Local in every diagram

   <details><summary>Answer</summary>

   The honest claim is the third option: no `amazon/dynamodb-local` image was in the local inventory, `moto` was not installed, and the subject labels everything modelled or written-not-run rather than inventing a run.
   </details>

## Check your understanding: worked problems
<!-- bite: f2d54f94-e6b6-462a-bda1-d44ab4f10cc5 -->

Fresh numbers, same methods. These are modelled counts, asserted in the diagram script's quiz checks where a number is exact.

1. <!-- q: exact id="94a6db07" answer="1" -->
   Your command publishes host port $8001$ to container port $8000$. By how much does the host port differ from the container port?

   <details><summary>Answer</summary>

   1: $8001 - 8000 = \mathbf{1}$, worked example 1's subtraction with the host port moved, and your endpoint URL must then read `http://localhost:8001`.
   </details>

2. <!-- q: exact id="8a619337" answer="2" -->
   A fresh stand-in holds $0$ tables. You create `mama-put` and then a second scratch table `probe`. How many tables does `list-tables` model?

   <details><summary>Answer</summary>

   2: $0 + 1 + 1 = \mathbf{2}$, worked example 2's addition with one more creation.
   </details>

3. <!-- q: open id="a1216530" -->
   A teammate pastes real credentials into the session, then runs every command with the endpoint flag. Is the lab safe? Name the one habit that still protects the real account.

   <details><summary>Answer</summary>

   Model answer: not fully safe. One forgotten endpoint flag now signs a real request, which is two of the trap's three parts, worked example 3. Returning to literal `dummy` values keeps even that mistake unauthenticated, so no real table can be created.
   </details>

4. <!-- q: open id="7fe47137" -->
   Write the two commands, in order, that prove a brand-new `-inMemory` stand-in is the one answering you.

   <details><summary>Answer</summary>

   Model answer: `aws dynamodb list-tables --endpoint-url http://localhost:8000` expecting the modelled fresh count of $0$ tables, then the same command again after one create expecting $\mathbf{1}$, worked examples 2 and 4's endpoint discipline. On your first live run, compare counts and shapes, not invented version strings.
   </details>

## Practice: prove your own endpoint
<!-- bite: e11f669e-b77c-44a8-966d-dc7a8a80e1f7 -->

1. Start the container with the lesson command, accepting that no image version is claimed here.
2. Set the three dummy session values. Do not run `aws configure`.
3. Run `list-tables` with the endpoint flag and predict the fresh count before looking.
4. Stop the container, remove it, start it again, and confirm the table list is fresh again under `-inMemory`.

**Done when** your endpoint URL reads `http://localhost:8000` in every command, your credential values read `dummy` in the session, your fresh table count matches your prediction, and you can say which of the trap's three parts your setup still allows. It should allow none.

## Before moving on
<!-- bite: 830548f5-4af6-4aa3-9844-335f2fa32ff0 -->

You are ready for the next note when you can, without looking:

- start Local and aim every CLI command at `http://localhost:8000` with dummy session credentials;
- recite the three parts of the credential trap and which one your habit removes;
- explain, in one sentence, why this subject quotes no Local version and no observed CLI output.

**Recap:** DynamoDB is an AWS service reached over an API; DynamoDB Local rehearses those shapes on port $8000$ and differs from the service where it matters. Dummy credentials plus a repeated endpoint flag keep a laptop lesson from ever becoming a billed accident.

**Previous:** none; this lesson opens the subject. For the theory it builds on, read [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].

**Next:** [[databases/engines/dynamodb/02-modelling-the-data-1|02 — Modelling the Data 1: One Table from Four Questions]]. The empty stand-in gets its real key design: one table, partition and sort keys, and the Mama Put items placed by access pattern.

## Related
<!-- bite: 8cce66f9-6f97-495c-96e4-52fc39d4182d -->

- Theory counterparts: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].
- Same project, relational side: [[databases/engines/postgresql/index|PostgreSQL]].
- Subject home: [[databases/engines/dynamodb/index|DynamoDB]].

## About this lesson
<!-- bite: 73351039-7867-48ef-870f-15f71c82027d -->

**Level:** Beginner. Part of the DynamoDB subject, after [[databases/00-what-a-database-is-1|What a Database Is]] and [[databases/40-nosql-models-1|NoSQL Models]] in the databases subject. Covers starting DynamoDB Local as the laptop stand-in on port $8000$, dummy session credentials against `http://localhost:8000`, the `aws configure` credential trap, and honest evidence labelling. The key-value framing, exact key in and value out, is folded from the former NoSQL reference §2.2 and the key-lookup slice of §8.2, credited in plain text rather than linked because that file is deleted at merge; the reference's larger-than-RAM decision rule is corrected in-lesson, since the choice here is made by endpoint discipline and access patterns, not memory size. Written-not-run throughout: at authoring time `docker images` on the author's machine listed no `amazon/dynamodb-local` image and the Python `moto` library was not installed, nothing was pulled or installed, and no AWS endpoint was called. Every count is modelled in Python in `scripts/diagrams/db_engines_dynamodb.py` and asserted before drawing; CLI spellings, the `-inMemory` flag shape and exact reply wrapping are queued for the first live run in the subject's live-check list.
