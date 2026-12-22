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
4. **Index**: This is a group of documents you can search, such as all the dishes. [[databases/engines/elasticsearch/02-modelling-the-data-1|Lesson 02]] explains it fully.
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
  docker.elastic.co/elasticsearch/elasticsearch:8.19.27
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
- The last line says what to download: Elasticsearch, version 8.19.27. You must write the full number, because `8` alone isn't found.

**Never use `xpack.security.enabled=false` on a real server.** Anybody who can reach it could read or delete your data. There, the password and the secure connection stay on.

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

Your dish is inside `_source`. This one is only for practice, so delete it. [[databases/engines/elasticsearch/02-modelling-the-data-1|Lesson 02]] builds the dishes properly:

```sh
curl -X DELETE "http://localhost:19200/dishes"
```

## Stopping and starting it again
<!-- bite: a021e9ba-ab95-4a6a-876c-f2a770b5b485 -->

Elasticsearch uses a lot of memory, so stop it when you finish for the day:

```sh
docker stop mama-put-es
```

The next time you want to study, start it again:

```sh
docker start mama-put-es
```

Give it about a minute. Your data is still there.

If you ever want to remove everything, data included:

```sh
docker rm -f mama-put-es
docker volume rm mama-put-es-data
```

## Reading the health reply
<!-- bite: f6d938fe-23ad-4167-bcb9-075a0ee5b43d -->

The health reply is long, but you only need three things from it:

- `number_of_nodes`: how many copies of Elasticsearch are running. You have 1.
- `status`: a colour, like a traffic light.
- `unassigned_shards`: pieces of data that have nowhere to live. You want 0.

What do the colours mean?

- **Green**: everything has a place.
- **Yellow**: your data is safe, but a spare copy has nowhere to go.
- **Red**: some data can't be reached.

![What to look for in the health reply: one node, and green when no spare copies are asked for.](images/es-01-health-shape.svg)

## Why yours may be yellow
<!-- bite: a048c961-0e82-47fb-aced-3701759ce174 -->

You may see yellow while your practice dish is there. Elasticsearch wants to keep a spare copy on a *second* node, and you have only one. Nothing is broken. In [[databases/engines/elasticsearch/03-modelling-the-data-2|lesson 03]] we tell it not to make spares.

## When the wrong server answers
<!-- bite: 68a8877a-ebcf-455d-a905-2308c9222eeb -->

You asked Docker for version 8. But who really answered you? Only the server itself can tell you, and that is why we send the "Who are you?" request.

If the number starts with `7.`, another Elasticsearch is sitting at that window. Do this:

1. Run `docker ps` to see which containers are running.
2. Check that `mama-put-es` is there, with `19200->9200` beside it.
3. If it isn't, run `docker logs mama-put-es` to see why it stopped.

![The version you asked for against the version that answered: it should begin with 8.](images/es-01-version-trap.svg)

## Reading the reply after you save
<!-- bite: d264890e-e52e-4fa6-9c0d-e024d811086e -->

When you saved Jollof Rice, the reply had these in it:

- `_index` is `dishes`: where it was saved.
- `_id` is `1`: the number you gave it.
- `result` is `created`: it's new. If you send the same command again, it says `updated`.
- `_version` is `1`: how many times this dish has been written.

![The reply to your first save: index dishes, id 1, created, version 1.](images/es-01-first-dish.svg)

## The two port numbers
<!-- bite: fbbbdcc1-985c-4019-9c07-5d210955c63d -->

Why does the command have two ports, `19200:9200`? The first is the window on **your laptop**. The second is the window **inside the container**.

You always use the first one. We picked 19200 because another program may already be using 9200. If 19200 is also taken, change only the first number, like `19300:9200`, and use 19300 in your `curl` commands.

![The settings in the run command: port 19200 on the laptop leads to 9200 inside, and the memory is fixed at 512 MB.](images/es-01-port-heap.svg)

## Common pitfalls
<!-- bite: 9cf427e9-524e-476a-ada1-1b7a0782fe03 -->

1. **Asking too early.** Elasticsearch needs up to a minute to wake up. If `curl` says "connection refused" or "empty reply", wait and try again.
2. **Using port 9200 in `curl`.** That's the window inside the container. Use 19200.
3. **Leaving the password off on a real server.** Do that only on your laptop.
4. **Forgetting the volume.** Without the `-v` line, deleting the container deletes your data too.
5. **Leaving it running all day.** It holds on to your memory. Run `docker stop mama-put-es` when you finish.

## Check your understanding
<!-- bite: 03fee6ef-9097-4cc3-a7f7-5a702f12c69c -->

Try each one before you open the answer.

1. <!-- q: mcq id="ecdba1b4" -->
   You asked Docker for Elasticsearch 8, but the server says its version starts with `7.`. What most likely happened?

   - [ ] Version 8 calls itself 7 so old programs keep working
   - [x] Another, older Elasticsearch answered you
   - [ ] `curl` changed the number
   - [ ] Docker ignored the version you asked for

   <details><summary>Answer</summary>

   Another server was already using that window. Run `docker ps`, find out what is running, and fix it before you continue.

   </details>

2. <!-- q: mcq id="e7eec553" -->
   A friend copies your `docker run` command to a server on the internet, with `xpack.security.enabled=false` still in it. Is that okay?

   - [ ] Yes, that is the normal setting for a real server
   - [x] No, anybody who reaches the server can read or delete the data
   - [ ] Yes, if the server's own password is long
   - [ ] Yes, because version 8 needs it

   <details><summary>Answer</summary>

   That setting removes the password. It's only safe on your own laptop. A real server keeps its password and a secure connection.

   </details>

3. <!-- q: mcq id="41387208" -->
   You have one node. You save a dish, check the health, and it is yellow. Why?

   - [ ] The node is broken
   - [x] Elasticsearch wants a spare copy on a second node, and there isn't one
   - [ ] The dish was lost
   - [ ] The memory is too small

   <details><summary>Answer</summary>

   A spare copy never sits on the same node as the original, because both would be lost together. With one node, the spare has nowhere to go. The dish itself is safe.

   </details>

4. <!-- q: mcq id="74f3495b" -->
   Which request tells you the version of the server that answered?

   - [ ] `GET /_cluster/health`
   - [x] `GET /`
   - [ ] `docker ps`
   - [ ] `GET /dishes/_doc/1`

   <details><summary>Answer</summary>

   `GET /` asks, "Who are you?" and the reply has the version number. `docker ps` tells you what you *asked* for, not who answered.

   </details>

5. <!-- q: mcq id="536677b7" -->
   Which setting tells Elasticsearch that it is alone and shouldn't wait for other nodes?

   - [ ] `xpack.security.enabled=false`
   - [ ] `ES_JAVA_OPTS="-Xms512m -Xmx512m"`
   - [x] `discovery.type=single-node`
   - [ ] `-p 19200:9200`

   <details><summary>Answer</summary>

   `discovery.type=single-node`. The others turn off the password, set the memory, and open the port.

   </details>

## Check your understanding: worked problems
<!-- bite: 08def005-92a8-4a46-b235-dc528bfcc34e -->

1. <!-- q: exact id="59a67292" answer="19300" -->
   Port 19200 is already taken, so you start the container with `-p 19300:9200`. Which port do you use in your `curl` commands?

   <details><summary>Answer</summary>

   19300. The first number is the one on your laptop. The 9200 is inside the container.

   </details>

2. <!-- q: exact id="989512d8" answer="3" -->
   You send the same `PUT /dishes/_doc/7` command three times. What is `_version` in the last reply?

   <details><summary>Answer</summary>

   3. The first write makes version 1, the second makes 2, and the third makes 3. The `result` says `created` the first time and `updated` after that.

   </details>

3. <!-- q: open id="07ba6257" -->
   Write the two requests you send to check that Elasticsearch is well. For each one, say what you look for.

   <details><summary>Answer</summary>

   Model answer: `GET /` tells me who answered, and I look for a version that starts with `8.`. `GET /_cluster/health` tells me how it is doing, and I look at `status` and `number_of_nodes`.

   </details>

4. <!-- q: open id="0d7659eb" -->
   Your friend asks, "Why is there a `-v` line in the command? It works without it." What do you say?

   <details><summary>Answer</summary>

   Model answer: It works, but the data then lives inside the container. If you delete the container, the data goes with it. The `-v` line keeps the data in a volume outside, so a new container can pick it up again.

   </details>

## Practice: do it without looking
<!-- bite: 34601ef7-c4ef-4fea-8f67-caeae24f7bbe -->

1. Stop and remove the container, but keep the volume.
2. Start it again from the command in Step 1.
3. Ask who is there, and how it is doing.
4. Save a dish of your own, read it back, then delete it.

**Done when** the version starts with `8.`, the health shows 1 node, and your dish came back.

## Before moving on
<!-- bite: 74e6fa32-60a6-4b6d-a777-74a2cbd8ca6f -->

You now have a search engine running on your laptop, and you can talk to it. `GET /` asks who it is, `GET /_cluster/health` asks how it is, and `PUT` saves a document.

But we let Elasticsearch decide for itself what a "price" is. Is it a number, or just some text? It guessed. Next, we stop letting it guess.

**Previous:** [[databases/engines/elasticsearch/00-introduction|00 — Introduction to Elasticsearch]].

**Next:** [[databases/engines/elasticsearch/02-modelling-the-data-1|02 — Modelling the Data 1: Mappings, Text and Keyword]].

## Related
<!-- bite: ddb2c983-0c97-453b-ba47-ed3da1ff20fe -->

- [[databases/engines/postgresql/index|PostgreSQL]], where Mama Put's real records live.
- [[databases/engines/elasticsearch/index|Elasticsearch]], the subject home.

## About this lesson
<!-- bite: 0475455b-3ef9-40e3-9134-3100d438d2c2 -->

**Level:** Beginner. **Covers:** running one Elasticsearch 8 node in Docker, the laptop-only settings, checking the version and the health, and saving a first document. The commands haven't been run on a live server yet. The numbers in the pictures are checked in `scripts/diagrams/db_engines_elasticsearch.py`.
