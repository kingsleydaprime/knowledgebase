---
id: a7aeae40-90ee-423d-954a-a48a9f1e092b
---

# Installing Elasticsearch and Connecting

**Elasticsearch runs quietly in the background on your computer, and you talk to it by sending it web requests.**

## Before you start
<!-- bite: 9e2309b2-683a-4ea1-96da-3c3ce4df2c01 -->

You need:

- [[databases/engines/elasticsearch/00-introduction|00 — Introduction to Elasticsearch]], where you met the inverted index;
- a terminal, with Docker and `curl` installed.

You don't need a programming language.

**After this lesson you will be able to:**

1. start Elasticsearch on your laptop;
2. check that it is running, and which version answered;
3. save your first dish and read it back;
4. say which settings are only safe on your own laptop.

**Not run yet:** the commands in this lesson haven't been tried on a live server, so your replies may look slightly different.

## What we are installing
<!-- bite: 165e8bc4-d5c7-4430-ab14-2328a7c5452c -->

In the last lesson we saw how Elasticsearch finds a dish by its words. But where does it live, and how do we talk to it?

It isn't an app with a window and buttons. It is a **server**: a program that sits and waits for requests, then answers them. Your browser talks to websites the same way.

So there are two things to do here. First we start the server, using Docker so nothing gets scattered around your computer. Then we send it requests with `curl`, a small tool that sends web requests from the terminal.

## Think of it like this
<!-- bite: 84133ec6-d9fa-4318-a46a-65771f5923cc -->

Think of a food seller working behind a small window. You can't see the kitchen. You go to the window, say what you want, and something comes back through it.

Elasticsearch is the seller, and Docker is the shop it works in. The window has a number, called a **port**. Ours is 19200. Every `curl` command in this lesson is you walking up to window 19200 and asking for something.

**Where the picture stops working:** a seller can guess what you mean when you say it badly. A server can't. If the request is wrong, you get an error.

## 1. Why we check the version
<!-- bite: ebc924e5-0b70-42c0-9a00-ce78c7c554df -->

Can't we just start it and move on? We could, but two things catch people out.

1. **The wrong server may answer.** If an old Elasticsearch is already running on your computer, your requests may go to that one. So we always ask, "Who are you?"
2. **Version 8 is locked by default.** It wants a password and a secure connection. On your own laptop we turn that off to keep learning simple. On a real server, you never do.

## Terms used in this lesson
<!-- bite: f909093c-791e-434a-97d9-a79801c8a00d -->

1. **Node**: This is one running copy of Elasticsearch. We will have one.
2. **Cluster**: This is a group of nodes working together. One node alone still counts as a cluster.
3. **Document**: This is one record written in JSON, such as one dish.
4. **Index**: This is a group of documents you can search, such as all the dishes. Lesson 02 explains it fully.
5. **Container**: This is a sealed box that Docker runs a program in, with its own files and settings.
6. **Volume**: This is a storage space that Docker keeps outside the container, so your data stays when the container is deleted.
7. **Heap**: This is the part of the computer's memory that Elasticsearch works in.
8. **Refresh**: This is the moment when newly saved documents become visible to search. It normally happens about every second.

## Step 1: start Elasticsearch
<!-- bite: 80ab3978-c7f5-4795-9ff4-22372361a68d -->

Run this in your terminal. The first time takes a while, because Docker has to download it.

```sh
docker run --name mama-put-es -d \
  -p 19200:9200 \
  -v mama-put-es-data:/usr/share/elasticsearch/data \
  -e discovery.type=single-node \
  -e xpack.security.enabled=false \
  -e ES_JAVA_OPTS="-Xms512m -Xmx512m" \
  docker.elastic.co/elasticsearch/elasticsearch:8
```

## What each line of that command does
<!-- bite: f915088c-c1d1-4f51-b767-10f04edcf5d7 -->

Yh, I know, it's a lot of dashes. But each line does one small job:

- `--name mama-put-es -d` names the container and runs it in the background.
- `-p 19200:9200` opens window 19200 on your laptop. Inside the container, Elasticsearch listens on 9200.
- `-v mama-put-es-data:…` keeps your data in a volume.
- `discovery.type=single-node` says, "You are alone, don't wait for other nodes."
- `xpack.security.enabled=false` turns off the password.
- `ES_JAVA_OPTS="-Xms512m -Xmx512m"` gives it 512 MB of memory to work in.
- The last line says what to download: Elasticsearch, version 8.

**Never use `xpack.security.enabled=false` on a real server.** Anybody who can reach it could read or delete your data. Lesson 13 shows how to keep it locked.

**On Linux**, if the container stops by itself, check `docker logs mama-put-es`. If it complains about `vm.max_map_count`, run `sudo sysctl -w vm.max_map_count=262144` and start it again.

## Step 2: ask who is there
<!-- bite: b128a654-130f-422d-8ac5-457415bb51ef -->

Give it about a minute to wake up, then send two requests:

```sh
curl "http://localhost:19200/"
curl "http://localhost:19200/_cluster/health?pretty"
```

The first one asks, "Who are you?" Look for `version`, then `number`. It should start with `8.`. If it starts with `7.`, a different server answered you.

The second one asks, "How are you?" Look for `status`, which is a colour, and `number_of_nodes`, which should be 1.

![The path from docker run to a first answer: start the container behind the curl probes and read the version reply.](images/es-01-connect-path.svg)

## Step 3: save your first dish
<!-- bite: 263f56e8-199a-442f-a9fc-e5f428383cb9 -->

Now let's give it something to keep. This saves Jollof Rice as dish number 1:

```sh
curl -X PUT "http://localhost:19200/dishes/_doc/1?pretty" \
  -H "Content-Type: application/json" \
  -d '{"name": "Jollof Rice", "price": 1500}'
```

Look for `"result": "created"` in the reply. Now read it back:

```sh
curl "http://localhost:19200/dishes/_doc/1?pretty"
```

Your dish is inside `_source`. This one is only for practice, so delete it. Lesson 02 builds the dishes properly:

```sh
curl -X DELETE "http://localhost:19200/dishes"
```

## Stopping and starting it again
<!-- bite: a021e9ba-ab95-4a6a-876c-f2a770b5b485 -->

Elasticsearch uses a lot of memory, so stop it when you finish for the day:

```sh
docker stop mama-put-es
docker start mama-put-es
```

Your data is still there when you start it again. To remove everything, data included:

```sh
docker rm -f mama-put-es
docker volume rm mama-put-es-data
```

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

**Previous:** [[databases/engines/elasticsearch/00-introduction|00 — Introduction to Elasticsearch]].

**Next:** [[databases/engines/elasticsearch/02-modelling-the-data-1|02 — Modelling the Data 1: Mappings, Text and Keyword]]. The empty index gets its mapping: fields declared before any document, text against keyword, and the dishes index beside PostgreSQL.

## Related
<!-- bite: ddb2c983-0c97-453b-ba47-ed3da1ff20fe -->

- Theory counterparts: [[databases/00-what-a-database-is-1|00 — What a Database Is 1: Why Not Just Files]] and [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].
- System of record beside this search copy: [[databases/engines/postgresql/index|PostgreSQL]], whose six canonical dishes lesson 02 indexes.
- Subject home: [[databases/engines/elasticsearch/index|Elasticsearch]].

## About this lesson
<!-- bite: 0475455b-3ef9-40e3-9134-3100d438d2c2 -->

**Level:** Beginner. Lesson 01 of the Elasticsearch subject, after [[databases/00-what-a-database-is-1|What a Database Is]] in the databases subject. Covers the single-node pinned container, the laptop-only security and discovery spellings with the never-in-production warning, the version and health probes, heap naming, and indexing a first dish document. **WRITTEN-NOT-RUN throughout:** at writing time `docker images` on the author's machine listed no Elasticsearch image (many other images were present), nothing was pulled or installed, and no server was run, so the pin `docker.elastic.co/elasticsearch/elasticsearch:8` is labelled unverified and every reply field is a modelled shape asserted in `scripts/diagrams/db_engines_elasticsearch.py`, never observed `curl` output. The concepts fold in the former NoSQL reference §7.1 and §7.2 (what Elasticsearch is; index, document, shard and replica), adapted to Mama Put and credited here rather than copied, with ageing tutorial shapes corrected rather than carried: no typed-endpoint assumptions beyond the current `_doc` shape are relied on, and no reply is quoted as if seen.
