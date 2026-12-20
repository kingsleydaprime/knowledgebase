---
id: a7aeae40-90ee-423d-954a-a48a9f1e092b
---

# Installing Elasticsearch and Connecting

**Elasticsearch is a distributed search and analytics engine built on Lucene that stores JSON documents in inverted indexes, so text questions are answered by relevance ranking instead of table scans.**

## Before you start
<!-- bite: 9e2309b2-683a-4ea1-96da-3c3ce4df2c01 -->

You need:

- a terminal you can type commands into, with Docker and `curl` (the command-line HTTP client) available;
- the theory counterparts first: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] explains why a database beats files and names Elasticsearch as the relevance-ranking answer, and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns document and search models as ideas. This subject teaches what Elasticsearch does with those ideas, and links back instead of repeating them.

You do not need a programming language for this lesson.

**After this lesson you will be able to:**

1. start the pinned Elasticsearch 8 line in a single-node container with its data directory kept in a volume;
2. say the laptop-only security spellings and why they must never reach production;
3. read the `GET /` and `GET /_cluster/health` shapes and prove which server answered;
4. index a first dish document and say honestly that every shape here is written, not run.

**How to study it:** type every command yourself. Before each modelled reply, predict what it will show, then check against your own node when you run it. Honesty first: when this subject was written, `docker images` on the author's machine listed many images but no Elasticsearch image at all, nothing was pulled, and no server was run. Every REST shape in all ten lessons is therefore labelled WRITTEN-NOT-RUN and modelled in Python, never quoted as observed `curl` output.

## What Elasticsearch is
<!-- bite: 165e8bc4-d5c7-4430-ab14-2328a7c5452c -->

Elasticsearch answers text questions by relevance instead of scanning rows, so how do you start one node on your laptop, prove it is the version you asked for, and index a first dish without fooling yourself? A node is one running copy of the server; a cluster is the nodes working as one system; an index is a collection of JSON documents built for searching; a document is one JSON object, such as one dish. On a laptop it usually runs as one node inside a container, which is a sealed box with its own files and settings.

In this subject the search copy grows beside PostgreSQL, which stays the system of record: a searchable dish index first, then customer search, with every Elasticsearch document a rebuildable copy of a PostgreSQL row. Safely ignore any lesson phrasing that sounds like Elasticsearch owns Mama Put's orders, payments or money; it never does here.

This subject teaches the ideas of the [[databases/index|databases subject]] from Elasticsearch's side. The theory stays there; here you learn the commands, the mapping names, the traps and the exact words the REST API uses back at you.

## Think of it like this
<!-- bite: 84133ec6-d9fa-4318-a46a-65771f5923cc -->

Think of the inverted index as the index at the back of a cookery book. The book's pages are the dishes in order, but at the back every interesting word has its own entry — "rice" sends you to pages 1 and 5, "spicy" to page 4 — so you never read the whole book to answer a word question. Elasticsearch builds that back-of-book index for every word in every document, and ranks the hits instead of merely listing them.

**Where the picture stops working.** A printed book index is finished when the book is printed. A search index is live machinery: new documents are invisible until a refresh (lesson 08), old versions hide inside immutable segments until merges discard them (lesson 10), and the index is split into shard copies across nodes (lesson 11). The catalogue picture gets you the vocabulary; the worked examples price where it bends.

## 1. Why this lesson exists
<!-- bite: ebc924e5-0b70-42c0-9a00-ce78c7c554df -->

Every later lesson in this subject sends REST requests to a real server. If the connection is wrong, every result after it is a guess. Two version traps hide here. First, this vault pins `docker.elastic.co/elasticsearch/elasticsearch:8`, the floating 8 line, labelled unverified because no 8 image was present locally to run. Second, security is on by default in the 8 line, so the naive container start most tutorials copy either refuses anonymous laptop requests or demands a generated password and certificate dance. The single-node laptop spellings in Step 1 exist to teach that trap honestly, with the production warning attached in the same breath.

## Terms used in this lesson
<!-- bite: f909093c-791e-434a-97d9-a79801c8a00d -->

1. **Node**: This is one running Elasticsearch server process. Everything in lessons 01 to 10 runs on one node; lesson 11 adds more.
2. **Cluster**: This is the set of nodes that act as one system and answer as one API. A one-node cluster is still a cluster, with cluster health to read.
3. **Index**: This is a collection of JSON documents built for searching, roughly a search-optimised table. Lesson 02 defines it fully.
4. **Document**: This is one JSON object stored in an index, such as one dish with name, price and tags fields.
5. **JVM heap**: This is the Java virtual machine memory the server uses to hold its working structures, sized with `-Xms` (start) and `-Xmx` (maximum). This subject names the laptop sizing and does not deep-teach tuning.
6. **Near-real-time**: This is the visibility promise: a document is searchable shortly after indexing, after the next refresh (default every $1$ second), not instantly and not never.

## Step 1: start one node, laptop spellings only
<!-- bite: 80ab3978-c7f5-4795-9ff4-22372361a68d -->

Run this once (WRITTEN-NOT-RUN shape; the first run pulls the pinned image, which this subject's author did not do):

```sh
docker run --name mama-put-es -d \
  -p 19200:9200 \
  -v mama-put-es-data:/usr/share/elasticsearch/data \
  -e discovery.type=single-node \
  -e xpack.security.enabled=false \
  -e ES_JAVA_OPTS="-Xms512m -Xmx512m" \
  docker.elastic.co/elasticsearch/elasticsearch:8
```

Read it piece by piece. `-p 19200:9200` publishes the container's REST port $9200$ as host port $19200$, so a busy $9200$ on your machine never blocks the lesson server. The volume keeps the data directory outside the container. `discovery.type=single-node` tells the node it is the whole cluster, so it never waits for peers that do not exist. `xpack.security.enabled=false` turns the 8 line's default-on security off for this laptop container only, because a passwordless, certificate-free local node is the teaching shape. **Never carry that spelling to production:** a real cluster keeps security on, uses authenticated users or API keys over TLS (transport layer security), and lesson 13 returns to what that costs. The heap spelling sets start and maximum heap equal at $512m$, the small laptop size named in this subject; a busier machine raises both together, and nobody in this subject sizes production heaps from a lesson.

On Linux hosts the container can also refuse to start over the host's virtual memory map count. The vault's DevOps reference names the host fix, `sudo sysctl -w vm.max_map_count=262144`, written here as a named trap, not a run performed for this subject.

## Step 2: prove who answered
<!-- bite: b128a654-130f-422d-8ac5-457415bb51ef -->

**Predict first:** you expect the version probe to answer a `version.number` beginning `8.`, one node, and no error. The written shapes (modelled, not observed):

```sh
curl http://localhost:19200/
curl http://localhost:19200/_cluster/health?pretty
```

Modelled answers, field by field: the root probe carries `cluster_name`, a `version` object whose `number` begins `8.`, and `tagline`; the health probe carries `status`, `number_of_nodes` $1$, `number_of_data_nodes` $1$, and unassigned-shard counts for the shards this subject creates. If your version number begins `7.`, you are talking to a different server than the one the command started, which is exactly the trap worked example 2 teaches you to catch.

![The path from docker run to a first answer: start the container behind the curl probes and read the version reply.](images/es-01-connect-path.svg)

## Step 3: the probes you will live in
<!-- bite: 263f56e8-199a-442f-a9fc-e5f428383cb9 -->

Four checks cover most of this subject:

- `GET /` reports cluster name and server version: who answered, in numbers;
- `GET /_cluster/health` reports status colour, node counts and shard counts: how the cluster is doing;
- `PUT /dishes/_doc/1` indexes one document under a known id, answering `result` and `_version`;
- `GET /dishes/_doc/1` reads one document back by id (a real-time read; search visibility is lesson 08's near-real-time story).

To stop the server without deleting anything: `docker stop mama-put-es`. To start it again: `docker start mama-put-es`. To remove it entirely, volume included only when you mean it: `docker rm mama-put-es`, then `docker volume rm mama-put-es-data`.

## Worked example 1: the fresh single-node health shape
<!-- bite: f6d938fe-23ad-4167-bcb9-075a0ee5b43d -->

**Formula.** Fresh single-node health is a set of named fields, not a feeling: nodes $= 1$, data nodes $= 1$, and status green only while nothing this subject created is unassigned. The laptop mapping therefore asks for $0$ replicas (lesson 02), because one node cannot hold a replica copy anywhere allowed.

**Knowns:** one container, no user index yet, security off on the laptop only, replicas $0$ in the lesson mapping. The shape is WRITTEN-NOT-RUN and modelled in `scripts/diagrams/db_engines_elasticsearch.py`.

**Want:** the node counts and the status rule $= ?$

## Worked example 1 continued: the fresh single-node health shape
<!-- bite: ac744f3a-13a3-4bcf-b395-453a870ac407 -->

**Put in the values:** nodes answer $\mathbf{1}$ and data nodes answer $\mathbf{1}$ in the model. Status reads green while the user's shards are all assigned, yellow the moment a replica is requested on this one node with nowhere to go (lesson 11 prices that), and red if a primary shard is lost. A live run may also count system-index shards in its totals; count the fields this subject created and do not panic at the difference, because the model here deliberately counts only the lesson's own shards.

![Fresh single-node health as modelled fields: one node, one data node, green only with zero replicas requested.](images/es-01-health-shape.svg)

## Worked example 2: the version trap, caught with one GET
<!-- bite: 68a8877a-ebcf-455d-a905-2308c9222eeb -->

**Formula.** The pin is a string in the command, and `GET /` is the server's own answer; trust the second one. The answered version must begin with the pinned major number $8$.

**Knowns:** the lesson commands pin `docker.elastic.co/elasticsearch/elasticsearch:8`. No image was present locally at writing time, so no answer was observed; the model expects a number beginning `8.`.

**Want:** the first characters of the version answer $= ?$

## Worked example 2 continued: the version trap, caught with one GET
<!-- bite: 9da38ba8-a796-406e-93a6-2214642206f6 -->

**Put in the values:** the wanted answer begins $\mathbf{8.}$. If yours begins with a different major version, the command behind your connection named the wrong image, or you reached a different server on the port (a leftover container, a system install, Kibana's neighbour). Stop, fix the container, and reconnect before doing lesson work; shapes later in this subject are labelled written-not-run for exactly this reason.

![The image pin against the answering version: an eight-line pin must be answered by a version beginning eight, modelled trap.](images/es-01-version-trap.svg)

## Worked example 3: index a first dish, then read it back
<!-- bite: d264890e-e52e-4fa6-9c0d-e024d811086e -->

**Formula.** One document under a known id costs one PUT and answers one modelled reply shape: index name, document id, `result` created, and `_version` $1$ for a first write. Reading back by id is real-time; finding it by search waits for refresh (lesson 08).

**Knowns:** dish $1$, Jollof rice at $1500$ naira, with the six document fields lesson 02 declares.

**Want:** the modelled reply fields, and the read-back rule $= ?$

## Worked example 3 continued: index a first dish, then read it back
<!-- bite: 106b6046-856e-40ff-9604-cb4c3546a4f3 -->

**Put in the values:** the written request is `PUT http://localhost:19200/dishes/_doc/1` with a JSON body naming `name`, `description`, `tags`, `category`, `price` and `available` — $\mathbf{6}$ fields, counted one by one. The modelled reply names `_index` dishes, `_id` $1$, `result` created and `_version` $\mathbf{1}$. A following `GET /dishes/_doc/1` reads the document back at once, while a search for rice may still miss until the next refresh; that split is lesson 08's whole first example, taught there with numbers.

![The first dish document replies with modelled fields: index dishes, id 1, created at version 1.](images/es-01-first-dish.svg)

## Worked example 4: the port door and the heap, in two subtractions
<!-- bite: fbbbdcc1-985c-4019-9c07-5d210955c63d -->

**Formula.** Host-port distance $=$ published $-$ container port. Heap equality is a pair check: start heap $=$ maximum heap on the laptop shape, so the JVM (Java virtual machine) never has to grow its heap mid-lesson.

**Knowns:** published $19200$, container $9200$; heap spellings `-Xms512m -Xmx512m`.

**Want:** the port distance, and whether the heap pair matches $= ?$

## Worked example 4 continued: the port door and the heap, in two subtractions
<!-- bite: 1239ae8e-d30c-4bae-bde9-7176bb01da31 -->

**Put in the values:** distance $= 19200 - 9200 = \mathbf{10000}$, one subtraction, everything else copied. Heap pair: start $512m$, maximum $512m$, and $512 = 512$ is true, so the pair matches the named laptop shape. Neither number was measured on a running server for this subject; both are the written spellings your own first run must confirm, heap behaviour included.

![Laptop run spellings side by side: host port 19200 to container 9200, and equal heap bounds of 512m.](images/es-01-port-heap.svg)

## Common pitfalls
<!-- bite: 9cf427e9-524e-476a-ada1-1b7a0782fe03 -->

1. **Carrying the security-off spelling to production.** `xpack.security.enabled=false` exists so a laptop container answers anonymous requests while you learn. On any shared network it is an open door with your data behind it; production keeps security on (lesson 13).
2. **Forgetting single-node discovery.** Without `discovery.type=single-node`, a lone node waits for master-eligible peers and the health probe stalls or reddens for a reason that is configuration, not data.
3. **Trusting the image tag instead of the version answer.** Only `GET /` tells you who replied. A `7.` answer under an `8` pin means a different server answered.
4. **Publishing on a busy host port.** If $9200$ is taken, the container fails for a host reason. The lesson publishes $19200$ so the door is free.
5. **Deleting the container and blaming the lesson for lost data.** Without the volume at `/usr/share/elasticsearch/data`, documents live and die with the container. The lesson command mounts it on purpose.
6. **Expecting search to see a just-indexed document instantly.** Read-back by id is real-time; search waits for refresh. Lesson 08 makes the miss visible with numbers.

## Limits: where this setup bends
<!-- bite: f3027e08-5e65-4ec7-9f77-6c9b169bd484 -->

- **Nothing here was run.** No Elasticsearch image existed locally at writing time, so every REST shape, reply field and heap spelling is WRITTEN-NOT-RUN and modelled in Python. Your first live run confirms or corrects each shape; the queued checks in the build list name them one by one.
- **The pin floats.** `elasticsearch:8` is the whole 8 line, not a patch version. A live run records the exact `version.number` it answered and this subject's shapes are re-checked against it.
- **A laptop container is not a production setup.** No TLS (transport layer security), no authenticated users, no snapshot repository, no replicas worth the name. Lessons 11 to 14 name what production adds.
- **Heap sizing is named, not taught.** Start equals maximum at $512m$ is the laptop shape. Production heap sizing against machine memory is an operational discipline this subject points at (lesson 13) and does not pretend to settle.

## Check your understanding
<!-- bite: 03fee6ef-9097-4cc3-a7f7-5a702f12c69c -->

Try each one before you open the answer.

1. <!-- q: mcq id="ecdba1b4" -->
   You run the lesson command pinning the `8` line, connect, and the version probe begins `7.`. What is the likeliest story?

   - [ ] Elasticsearch 8 reports itself as 7 for compatibility
   - [x] You connected to a different, older server than the one the command started
   - [ ] `curl` lowers the version number by one
   - [ ] The image tag is only a suggestion the server ignores

   <details><summary>Answer</summary>

   The connection reached an older server. The tag chooses the image; the version probe answers from whatever actually accepted the connection. Fix the container and reconnect before trusting results.
   </details>

2. <!-- q: mcq id="e7eec553" -->
   A teammate copies the lesson command into a small production VPS, security spelling included. Verdict?

   - [ ] Fine; single-node mode is the production shape
   - [x] Unsafe: security off on a reachable node exposes the cluster; production keeps security on with authentication over TLS
   - [ ] Fine if the VPS password is long
   - [ ] Required on every Elasticsearch 8 node

   <details><summary>Answer</summary>

   Unsafe. The spelling exists for an anonymous laptop container only. Section Step 1 and the pitfalls name it as never-production, for exactly this copy-paste move.
   </details>

3. <!-- q: mcq id="41387208" -->
   Your health probe shows yellow on the one-node laptop after you index dishes with $1$ replica requested. Why?

   - [ ] The node is broken and must be replaced
   - [x] A replica shard is unassigned because one node cannot hold a second copy anywhere allowed
   - [ ] Yellow always means lost documents
   - [ ] The heap is too small

   <details><summary>Answer</summary>

   Yellow means copies unassigned, not data lost: the primary serves reads while its replica waits for a second node. The lesson mapping asks for $0$ replicas on the laptop so health can read green; lesson 11 prices real replicas.
   </details>

4. <!-- q: mcq id="74f3495b" -->
   Which probe proves which server version answered?

   - [ ] `GET /_cluster/health` alone, by its colour
   - [x] `GET /`, by its `version.number` field
   - [ ] The container name you chose
   - [ ] The host port you published

   <details><summary>Answer</summary>

   `GET /` carries the answering server's own `version.number`, which must begin `8.` under the pin. Health reports cluster assignment, not version identity.
   </details>

5. <!-- q: mcq id="536677b7" -->
   Which environment spelling tells a lone node it is the whole cluster?

   - [ ] `xpack.security.enabled=false`
   - [ ] `ES_JAVA_OPTS="-Xms512m -Xmx512m"`
   - [x] `discovery.type=single-node`
   - [ ] `-p 19200:9200`

   <details><summary>Answer</summary>

   `discovery.type=single-node`. The security spelling disables authentication for the laptop, the heap spelling sizes JVM memory, and the port publishing is a Docker flag; only single-node discovery stops the node waiting for peers.
   </details>

## Check your understanding: worked problems
<!-- bite: 08def005-92a8-4a46-b235-dc528bfcc34e -->

Fresh numbers, same methods as the worked examples. All shapes are written-not-run; the arithmetic is the quiz.

1. <!-- q: exact id="59a67292" answer="10000" -->
   Your command publishes `-p 19200:9200`. By how much does the host port differ from the container port?

   <details><summary>Answer</summary>

   10000. $19200 - 9200 = \mathbf{10000}$, worked example 4's subtraction with the lesson numbers.
   </details>

2. <!-- q: exact id="989512d8" answer="6" -->
   The first-dish document names `name`, `description`, `tags`, `category`, `price` and `available`. How many fields does the document carry?

   <details><summary>Answer</summary>

   6. Counted one by one in worked example 3: $\mathbf{6}$ fields, declared properly as a mapping in lesson 02.
   </details>

3. <!-- q: open id="07ba6257" -->
   Write the two probes that prove who answered and how the cluster is assigned, naming the field in each that carries the proof.

   <details><summary>Answer</summary>

   Model answer: `GET /` proves identity through `version.number` (must begin `8.`), and `GET /_cluster/health` proves assignment through `status` with `number_of_nodes` and the unassigned-shard counts, as in worked examples 1 and 2.
   </details>

4. <!-- q: open id="0d7659eb" -->
   A classmate starts the node with `-Xms512m -Xmx1g` and asks why the lesson sets the pair equal. Answer in this subject's terms, including what was not measured.

   <details><summary>Answer</summary>

   Model answer: the lesson shape sets start equal to maximum ($512m$ both, worked example 4) so the laptop JVM holds a fixed heap for the whole lesson and the sizing question stays named instead of deep-taught. No heap behaviour was measured here; both spellings are written-not-run until a live run confirms them.
   </details>

## Practice: prove your own connection
<!-- bite: 34601ef7-c4ef-4fea-8f67-caeae24f7bbe -->

1. Start the container with the lesson command, pinning the `8` line, and confirm from `docker images` which exact image your pull recorded.
2. Run `GET /` and `GET /_cluster/health?pretty`; predict the version prefix and node count before reading the answers.
3. Index dish $1$ under `PUT /dishes/_doc/1` with the six fields, read it back with `GET /dishes/_doc/1`, then search for rice and note whether refresh timing shows.
4. Stop the container, start it again, and confirm the version probe still begins `8.` against the same volume.

**Done when** your version number begins `8.`, your node count reads $1$, dish $1$ reads back by id, and you can say which spellings were laptop-only and why.

## Before moving on
<!-- bite: 74e6fa32-60a6-4b6d-a777-74a2cbd8ca6f -->

You are ready for the next note when you can, without looking:

- start the pinned single node with its laptop spellings and recite the production warning;
- prove version and assignment in two probes;
- index one dish document and explain the read-back against search-visibility split.

**Recap:** Elasticsearch runs here as one node of a one-node cluster, pinned to the `8` line and labelled unverified. `GET /` names the answering version, `GET /_cluster/health` names the assignment, security-off and single-node discovery are laptop-only spellings, and every shape in this subject is written-not-run until a live eight-line run confirms it.

**Previous:** none in this subject; this lesson opens it. For the theory it builds on, read [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].

**Next:** [[databases/engines/elasticsearch/02-modelling-the-data-1|02 — Modelling the Data 1: Mappings, Text and Keyword]]. The empty index gets its mapping: fields declared before any document, text against keyword, and the dishes index beside PostgreSQL.

## Related
<!-- bite: ddb2c983-0c97-453b-ba47-ed3da1ff20fe -->

- Theory counterparts: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].
- System of record beside this search copy: [[databases/engines/postgresql/index|PostgreSQL]], whose six canonical dishes lesson 02 indexes.
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: 0475455b-3ef9-40e3-9134-3100d438d2c2 -->

**Level:** Beginner. Lesson 01 of the Elasticsearch subject, after [[databases/00-what-a-database-is-1|What a Database Is]] in the databases subject. Covers the single-node pinned container, the laptop-only security and discovery spellings with the never-in-production warning, the version and health probes, heap naming, and indexing a first dish document. **WRITTEN-NOT-RUN throughout:** at writing time `docker images` on the author's machine listed no Elasticsearch image (many other images were present), nothing was pulled or installed, and no server was run, so the pin `docker.elastic.co/elasticsearch/elasticsearch:8` is labelled unverified and every reply field is a modelled shape asserted in `scripts/diagrams/db_engines_elasticsearch.py`, never observed `curl` output. The concepts fold in the former NoSQL reference §7.1 and §7.2 (what Elasticsearch is; index, document, shard and replica), adapted to Mama Put and credited here rather than copied, with ageing tutorial shapes corrected rather than carried: no typed-endpoint assumptions beyond the current `_doc` shape are relied on, and no reply is quoted as if seen.
