---
id: ea5695ab-22eb-4cbf-b3b1-7f9882ab62c4
---

# Docker for Java Apps

**Docker packages a Java application with everything it needs to run — a base image, the built jar, and a declared way to start it — so the same artifact runs identically on any machine with a daemon.**

## Before you start
<!-- bite: 11a1b846-5a11-4642-ab95-029146c0d499 -->

You need [[languages/01-java/03-tooling/01-build-tools|01 — Build Tools]] for what goes into the jar this lesson packages, and [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|03 — Batch Processing & Performance]] for why the database in the compose stack carries the tuning flags it does. Docker CLI and daemon are present on the authoring machine and `docker info` answers; the base-image pull was attempted once and timed out (verdict in Where we stopped), so the Dockerfile below is a labelled fragment and the half that could run — building and running the jar with plain `javac`/`jar`/`java` — is run for real.

After this lesson you will be able to:

1. Read a compose stack (app, database, broker) and say what survives `down`, what only `down -v` deletes, and why that distinction is a data-loss decision.
2. Explain a multi-stage build: compile in the JDK stage, ship only the jar into the runtime stage.
3. Raise a container's file-descriptor limit with `ulimits` and say what soft vs hard means for the broker that needs it.

Study route: core concepts and the compose file, the multi-stage shape, the jar run (Worked example 1) with its picture, then descriptor limits.

## What Docker is
<!-- bite: 888c4ebd-a2b0-4cae-822d-aa3270f18060 -->

Why does an app run on your laptop and break on the server? Because the laptop has things the server doesn't: a JDK, a database, a broker, all set up by hand. Docker packs the app and what it needs into an image, so the same thing runs everywhere.

## Core concepts
<!-- bite: f692904f-0193-40e4-95ab-3f84af9ae35b -->

The last lesson tuned a pipeline that ran on one laptop, assembled by hand: a JDK installed there, a MySQL configured there, a broker started there. Move the machine and every piece is a fresh negotiation. What carries the whole arrangement, unchanged? Docker does the carrying, with four nouns:

- **Image** — a blueprint (`mysql:8`, `eclipse-temurin:21-jdk-alpine`)
- **Container** — a running instance of an image
- **Volume** — data that persists beyond a single container's lifecycle
- **docker-compose** — orchestrates multiple containers (app + DB + broker) as one unit

## Think of it like this
<!-- bite: 6f36717d-083a-4e9e-8527-ea472cae6aee -->

Think of an image as a sealed lunchbox packed in a kitchen: the sandwich, the drink, the napkin, all flat-packed with instructions printed on the lid. A container is the lunchbox opened on a desk — same contents, now in use, and whatever crumbs you make stay in that box until you throw it away. A volume is the one zip pocket that survives the box being thrown: the house keys you take out before you bin it. Compose is the catering order that packs three lunchboxes — app, database, broker — to arrive together, wired to each other, every time.

**Where the analogy stops working.** A lunchbox's contents do not reach back into the kitchen: a container is isolated by namespaces and cgroups, with its own filesystem layer, its own process table view, and hard resource ceilings — and two lunchboxes from the same blueprint share no crumbs unless a volume explicitly connects them. The zip pocket, in other words, is the only shared surface by default, which is why the database's data lives there and nowhere else.

## Where we stopped
<!-- bite: 7ab4954a-1cc1-4b0c-84f0-e900045b4cb7 -->

**Source:** condensed from the Docker sections of `record-id-generator-java/learning/10-docker-and-performance-tuning.md`. Project-grounded: the compose stack (MySQL plus RabbitMQ with a named volume) and the multi-stage Gradle build are the pipeline's own deployment shapes, preserved below. No project tree appears: the lesson prints a Dockerfile and runs a scratch `DockerGreeter` jar, not project files. Run status, honestly split. Measured: `DockerGreeter` compiled under `javac -Xlint:all`, packaged with `jar`, and run via `java -jar` — the exact artifact the Dockerfile's builder stage produces. Not run: the image build itself. `docker info` answers on this machine, `postgres:16-alpine` and `rabbitmq:4-alpine` images are present locally (both used, labelled, in earlier lessons of this batch), but no Temurin image is present, and the single bounded pull attempt for this lesson — `docker pull eclipse-temurin:21-jdk-alpine` under a $60$-second timeout — timed out mid-download with layers incomplete and no image landing (verified by `docker images | grep temurin` afterwards: nothing). Per the one-attempt discipline, no retry was made: the Dockerfile is therefore a labelled fragment, the jar it packages is the measured half, and no `docker run` of the built image is claimed anywhere below.

## Terms used in Docker for Java apps
<!-- bite: 4eae7429-f386-429e-9b3f-eed423890e6e -->

1. **Image**: A layered, read-only blueprint of a filesystem plus start instructions. Images are built from a `Dockerfile` and shared by reference (`mysql:8`, `eclipse-temurin:21-jre-alpine`); building one never runs your application.
2. **Container**: A running instance of an image, with a writable layer on top and its own namespaces. Delete the container and its writable layer goes with it — unless the data was on a volume.
3. **Volume**: Storage managed by Docker that outlives any single container. A named volume mounted at the database's data directory is what makes `docker compose down` survivable and `down -v` a data-loss decision.
4. **Multi-stage build**: A `Dockerfile` with several `FROM` stages: build in a fat stage (full JDK, sources, caches), then copy only the artifact into a lean runtime stage. Only the last stage ships.

## Terms used in Docker for Java apps: continued
<!-- bite: 9d775fcd-aa95-4db6-b923-90597d39a55e -->

5. **ENTRYPOINT**: The command a container runs as its main process, here `java -jar app.jar` in exec (JSON-array) form, so Java receives signals like `SIGTERM` directly instead of through a shell.
6. **Ulimit**: A per-process kernel ceiling, notably `nofile` (open file descriptors). A service declares `soft` (where it starts) and `hard` (the ceiling it may raise itself to) in compose's `ulimits` block.

**Done when** each term can be pointed at below — the volume in the compose file, the stages in the Dockerfile, the entrypoint at its last line.

## Core concepts: the compose stack, as a fragment
<!-- bite: 6236961b-99ba-4510-a8e4-7007df67fd8a -->

Labelled fragment — the projects' stack shape, preserved (no compose stack was run for this lesson; the two services' images exist locally but starting the stack proves nothing about the Java app inside it):

```yaml
services:
  mysql:
    image: mysql:8
    ports: ["3306:3306"]
    environment:
      MYSQL_ROOT_PASSWORD: root
      MYSQL_DATABASE: itc_db
    volumes:
      - mysql_data:/var/lib/mysql   # survives `docker compose down` (without -v)
  rabbitmq:
    image: rabbitmq:management
    ports: ["5672:5672", "15672:15672"]   # AMQP + management UI
volumes:
  mysql_data:
```

```bash
docker compose up -d      # start in background
docker compose ps         # check status
docker compose down       # stop (keeps volumes)
docker compose down -v    # stop AND delete volumes — only if losing that data is fine
```

## Multi-stage builds for a smaller production image
<!-- bite: 1f949844-725a-4ac0-97ef-f00a2ac22e83 -->

The projects built with Gradle (their Dockerfile's builder stage ran `./gradlew build -x test`); the stage separation is the lesson, and the printed Dockerfile below uses the same stages with the builder steps this conversion actually ran locally — `javac` and `jar` — so every command in the builder stage is one that was executed, on the machine, against the same sources. The image build itself is a labelled fragment (see Where we stopped for the timed-out pull):

```dockerfile
# Stage 1: build with the full JDK
FROM eclipse-temurin:21-jdk-alpine AS builder
WORKDIR /app
COPY . .
RUN javac -Xlint:all -d out DockerGreeter.java && jar --create --file app.jar --main-class DockerGreeter -C out DockerGreeter.class

# Stage 2: run with only the JRE's runtime — no build tools in the shipped image
FROM eclipse-temurin:21-jre-alpine
WORKDIR /app
COPY --from=builder /app/app.jar app.jar
ENTRYPOINT ["java", "-jar", "app.jar"]
```

The build stage's JDK, Gradle cache, and source tree never make it into the final image — only the compiled jar does. Smaller image, smaller attack surface, faster pulls.

## Multi-stage builds: the projects' Gradle original
<!-- bite: d4d04384-0570-4ee8-98aa-d4d076fa5ebf -->

In the projects' Gradle spelling the builder line was `RUN ./gradlew build -x test` and the copy globbed `build/libs/*.jar`; the separation of stages, which is the transferable idea, is identical.

## Worked example 1: the jar the Dockerfile packages, built and run
<!-- bite: e139260d-a5f7-459e-b6ce-43ac5c932467 -->

**Step 1** — save as `DockerGreeter.java` and run the builder stage's commands by hand, in this order, from the folder holding the file:

```bash
javac -Xlint:all -d out DockerGreeter.java
jar --create --file app.jar --main-class DockerGreeter -C out DockerGreeter.class
java -jar app.jar
java -jar app.jar java-batch5
```

```java
public class DockerGreeter {
    public static void main(String[] args) {
        String name = args.length > 0 ? args[0] : "world";
        System.out.println("hello from the jar, " + name);
    }
}
```

## Worked example 1: what it printed
<!-- bite: 905f5096-5a31-4d18-8a7a-1656e56dad43 -->

It printed `hello from the jar, world` with no argument and `hello from the jar, java-batch5` with the argument — the packaged artifact running exactly as the runtime stage's `ENTRYPOINT ["java", "-jar", "app.jar"]` will run it, arguments forwarded after the jar name. This is the measured half of the Docker lesson: the builder stage's compile-and-package commands are real and were run; everything the daemon would add (layers, isolation, the runtime stage) is the fragment around them.

**Done when** your `java -jar app.jar` prints `hello from the jar, world` and your build used `-Xlint:all` with no warnings.

## Seeing the multi-stage flow
<!-- bite: 2d444f7b-2fe1-4675-9e3b-17e065f8d362 -->

The stage flow in one picture, with the measured half and the missing half labelled as they are — no image is claimed built.

![Multi-stage Docker build flow pictured beside the jar that was built and run for real: a builder stage with the full JDK compiles the sources and packages one jar, only that jar is copied into the runtime stage whose entrypoint runs java -jar app.jar, the same jar printed hello from the jar world locally under plain javac and jar, and the single bounded pull attempt for the Temurin base timed out with no image landed and none claimed](images/java-docker-multistage.svg)

## File descriptor limits inside containers
<!-- bite: 6e9352da-c7a7-4436-a5df-e8ee33f31d1f -->

A containerized broker or DB hitting Linux's default 1024-file-descriptor-per-process limit under real connection/queue volume rejects new connections with no obvious application-level cause. Fix via `ulimits` on the service:

```yaml
rabbitmq:
  image: rabbitmq:management
  ulimits:
    nofile:
      soft: 65536
      hard: 65536
```

`soft` is the limit the process starts with; `hard` is the ceiling it's allowed to raise itself to. 65536 is RabbitMQ's own documented minimum recommendation for anything beyond a single trivial connection — the kernel default of 1024 is a historical artifact, not a sensible modern default for a message broker or database.

## The Java in this lesson
<!-- bite: c0a09b38-b435-46e3-b0d3-c048715e7d4f -->

1. **The jar, run**: `DockerGreeter` compiled warning-free under `javac -Xlint:all`, packaged via `jar --create --main-class`, and `java -jar` printed `hello from the jar, world` (and `hello from the jar, java-batch5` with an argument) — the builder stage's commands executed locally, exactly as printed in the Dockerfile.
2. **The image, not built**: one bounded pull of `eclipse-temurin:21-jdk-alpine` timed out at $60$ s mid-download; `docker images` afterwards showed no Temurin image. The Dockerfile (both stages, the `COPY --from`) and the compose stack are labelled fragments; `docker run`/`docker compose` behaviour is nowhere claimed in this lesson.
3. **Daemon present**: `docker info` answers on this machine; `postgres:16-alpine` and `rabbitmq:4-alpine` images are present locally and were used, labelled and removed, in earlier lessons of this batch — their presence verifies those scratch runs, not this build.

## Common pitfalls and traps
<!-- bite: 1c135d68-b733-4fc0-aea0-d32b2db642e7 -->

1. **`docker compose down -v` as routine cleanup.** The flag deletes named volumes — the database's data directory lives on one precisely so ordinary `down` is survivable. `-v` is a deliberate data-loss decision, never a tidiness habit.
2. **Shipping the builder stage.** Sources, the JDK and build caches in the production image are size, pull time and attack surface travelling together; multi-stage exists so only the jar crosses.
3. **Debugging connection rejections at the application level.** A broker at the $1024$ descriptor ceiling rejects new connections with no application cause; the fix is `ulimits.nofile`, soft and hard both raised.

## Common pitfalls and traps: continued
<!-- bite: f58d4f52-2c06-4532-9ab9-8169d30a700f -->

4. **Shell-form entrypoints.** `ENTRYPOINT java -jar app.jar` puts a shell between the daemon's signals and the JVM; the exec JSON-array form makes Java PID $1$ and its signal recipient.
5. **Claiming a build you never ran.** A Dockerfile that merely *looks* right is a fragment until a daemon builds it — this lesson's pull timed out, and the text says so instead of borrowing the outcome.

## Check your understanding
<!-- bite: f5f3409f-a34a-4c30-8eb3-8fe38004aed7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="af5881ae" -->
   What is the difference between an image and a container, in this lesson's terms?

   - [ ] An image runs; a container is stored
   - [x] An image is a read-only blueprint; a container is a running instance of it with a writable layer
   - [ ] They are the same thing with different names

   <details><summary>Answer</summary>

   Blueprint versus running instance. The image (`eclipse-temurin:21-jre-alpine`) is built once and shared; each container started from it gets its own writable layer on top, deleted with the container unless data sits on a volume.

   </details>

2. <!-- q: gap id="4d6dcb6c" answers="volume|volumes" -->
   Database files placed on a named ___ survive `docker compose down` and are deleted only by `down -v`.

   <details><summary>Answer</summary>

   Volume. The compose fragment mounts `mysql_data` at `/var/lib/mysql` for exactly this reason: stop and remove the container freely, lose the data only by explicitly deleting volumes.

   </details>

3. <!-- q: open id="fbd79ca3" -->
   Explain what crosses from the builder stage into the runtime stage in this lesson's Dockerfile, and what deliberately does not.

   <details><summary>Answer</summary>

   Model answer: exactly one file crosses — `COPY --from=builder /app/app.jar app.jar` carries the compiled jar. The JDK, the sources and any build caches stay in the discarded builder stage, which is the point: smaller image, smaller attack surface, faster pulls. The Gradle-era original copied `build/libs/*.jar` the same way; the transferable idea is the boundary, not the build tool.

   </details>

4. <!-- q: mcq id="1df4c1ba" -->
   A broker container begins rejecting new connections at high connection counts, with nothing wrong in the application logs. The lesson's first suspect is:

   - [ ] The JVM heap inside the broker
   - [x] The $1024$ default file-descriptor ceiling — fix with `ulimits.nofile` raised (soft and hard)
   - [ ] The compose network name

   <details><summary>Answer</summary>

   The descriptor ceiling. Linux's historical $1024$ per-process default is far below a broker's documented $65536$ recommendation; the rejection presents at the connection layer with no application cause, which is why the `ulimits` block exists on the service.

   </details>

5. <!-- q: exact id="b2f4d2b2" answer="65536" -->
   The lesson's RabbitMQ service raises `nofile` soft and hard to what value?

   <details><summary>Answer</summary>

   $65536$. One step at a time: soft is where the process starts, hard is the ceiling it may raise to, and the fragment sets both to the broker's documented minimum — $\mathbf{65536}$, against the $1024$ kernel default.

   </details>

6. <!-- q: open id="7773d701" -->
   Write the runtime stage's entrypoint (exec form) for this lesson's jar and say why the array form is used.

   <details><summary>Answer</summary>

   Model answer: `ENTRYPOINT ["java", "-jar", "app.jar"]`. In exec/JSON-array form there is no intermediate shell: the JVM is the container's main process and receives daemon signals (such as `SIGTERM` on stop) directly, instead of a shell that may not forward them.

   </details>

## Check your understanding: worked problems
<!-- bite: a9101d75-b53c-4744-8211-843c4ac26218 -->

1. <!-- q: gap id="4e915b40" answers="builder|build" -->
   In a multi-stage build, the JDK-and-sources stage is the ___ stage, and only its artifact is copied forward.

   <details><summary>Answer</summary>

   Builder (build) stage. `FROM eclipse-temurin:21-jdk-alpine AS builder` names it, the `RUN` lines in it were executed locally as Worked example 1, and `COPY --from=builder` is the single doorway into the shipped stage.

   </details>

2. <!-- q: mcq id="43f3a72b" -->
   A teammate runs `docker compose down -v` "to clean up" before lunch, on the stack whose MySQL data lives on the `mysql_data` volume. What is true at lunch?

   - [ ] Containers are stopped; the database comes back intact afterwards
   - [x] Containers are stopped *and* the named volume is deleted — the database's data is gone
   - [ ] Nothing happens; `-v` only affects build caches

   <details><summary>Answer</summary>

   The data is gone. Plain `down` keeps volumes (that is their purpose — the compose fragment's comment says so); `down -v` deletes them. Cleanup that means losing the database is a decision to make on purpose, not a habit.

   </details>

3. <!-- q: exact id="d508d687" answer="64" -->
   The kernel default descriptor limit is $1024$ and the lesson raises it to $65536$. Type how many times larger the raised limit is: $65536 / 1024 = ?$

   <details><summary>Answer</summary>

   $64$. One step at a time: $65536 / 1024$; $1024 \times 64 = 65536$; so the raised ceiling is $\mathbf{64}$ times the default.

   </details>

4. <!-- q: open id="12621d11" -->
   This lesson ran the jar locally but never built the image. State the honest labels for (a) the builder stage's commands, (b) the Dockerfile as a whole, and (c) any `docker run` of the built image — with the toolchain reason.

   <details><summary>Answer</summary>

   Model answer: (a) run — `javac`/`jar`/`java -jar` executed on this machine and printed `hello from the jar, world`; (b) fragment — `docker info` answers but the single attempt to pull `eclipse-temurin:21-jdk-alpine` timed out at $60$ s mid-download leaving no image, and no retry was made under the one-attempt discipline, so no layer was built; (c) not claimed at all — no image existed to run. The picture and About repeat exactly this split.

   </details>

## Practice, not just theory
<!-- bite: 94a5d0e0-8fc9-4119-b86c-e6f2b8fa1fd6 -->

1. Rebuild Worked example 1's jar under a different main-class name and argument default; run it both ways and print both lines. (The Dockerfile's `RUN` and `ENTRYPOINT` lines change in exactly the two places the class name appears.)
2. On a machine with network access to the registry, make the one pull this lesson could not: `docker pull eclipse-temurin:21-jdk-alpine`, then build the printed Dockerfile against your jar's sources and `docker run --rm` the result — record the image size (`docker images`) and compare it with the builder stage's.
3. Write the compose `ulimits` block for a second service (the MySQL one) at the same $65536$ values, with a comment per line naming soft vs hard.

**Done when** your rebuilt jar prints both lines, your attempted build records its outcome and image size honestly (success or failure, with the command shown), and the ulimits block names both limits.

## Tradeoffs, limits and extensions
<!-- bite: 179397cf-5e67-41a5-b6e9-5323277e8430 -->

Run here: the jar's compile, package and execution — the Dockerfile builder stage's commands, executed locally. Fragment here: both Dockerfile stages as an image build (single pull attempt timed out at $60$ s, no Temurin image landed, no retry), `docker run` of the built image, the compose stack's behaviour, and the descriptor-limit effect at runtime. Present-and-used elsewhere in this batch, not here: `postgres:16-alpine` and `rabbitmq:4-alpine` scratch containers. The tradeoffs are the originals': multi-stage buys a smaller, safer runtime image at the price of a more complex Dockerfile; named volumes buy container disposability at the price of one catastrophic flag (`down -v`); raised ulimits buy connection headroom at the price of kernel resources a runaway process could actually consume. General Docker and compose depth beyond the Java packaging here lives in [[devops/03-docker/index|Docker (devops)]].

## Before moving on
<!-- bite: ac8be020-e0b8-45a8-9217-a653c3ba5159 -->

The pipeline is packaged: sources compile in a builder stage no production machine ships, one jar crosses into a runtime stage, and the database and broker it needs are declared beside it with their data on volumes that outlive containers. That completes this subject's taught sequence — language, JVM, tooling, persistence, and the applied systems the two SIWES projects actually built. What remains is proving you can say it all out loud, under questioning, which is a different skill from having typed it.

**Next:** [[languages/01-java/06-applied-systems/05-capstone-1-ingest-and-name-every-record|05 — Capstone 1]] — the beast-tier capstone that assembles this section's pipeline into one finished build. Beyond it, [[languages/01-java/interview/index|Java interview prep]] — the subject's interview bank, where this material (threading, persistence choices, queues, idempotency, batching, packaging) is asked the way interviewers ask it. The projects behind section 06 remain the honest evidence to bring to that conversation: `record-id-generator-java` and `direct-debit-sandbox-java`, whose learning notes this section distils.

## Related
<!-- bite: fa6daabb-fe2c-44ff-81a5-cd39f8d5b222 -->
- [[languages/01-java/03-tooling/01-build-tools|Build Tools & Project Structure]] — what actually goes into the jar this Dockerfile packages
- [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Batch Processing & Performance]] — MySQL tuning flags set via the same `command:` block shown here
- [[devops/03-docker/index|Docker (devops)]] — general Docker/compose concepts not specific to Java

## About this lesson
<!-- bite: 394f2b8f-1274-42c0-bef8-dd9ee74c0614 -->

- **Source:** condensed from the Docker sections of `record-id-generator-java/learning/10-docker-and-performance-tuning.md`.
- **Run-verified:** `DockerGreeter` compiled with `javac -Xlint:all -d out DockerGreeter.java`, packaged with `jar --create --file app.jar --main-class DockerGreeter -C out DockerGreeter.class`, and run as `java -jar app.jar` (printed `hello from the jar, world`) and `java -jar app.jar java-batch5` (printed `hello from the jar, java-batch5`) — the Dockerfile builder stage's commands, executed locally. The picture's jar lines are asserted in `scripts/diagrams/java_course.py` from that run; its stage shapes are labelled fragment in the text.
- **Not run, stated plainly:** the image build. `docker info` answers on this machine; no Temurin image was present; the single bounded attempt `docker pull eclipse-temurin:21-jdk-alpine` (under a $60$-second timeout) timed out mid-download, layers incomplete, no image landing (`docker images | grep temurin` afterwards: nothing), and no retry was made. The Dockerfile, compose stack and `ulimits` block are therefore labelled fragments, and no `docker run`/`compose` outcome is claimed. (`postgres:16-alpine` and `rabbitmq:4-alpine` images *are* present locally and were used as labelled scratch containers in earlier lessons of this batch; that verifies those runs, not this build.)
- **Adaptation noted:** the projects' builder stage ran `./gradlew build -x test`; the printed builder runs `javac`/`jar` directly so its commands are the ones executed here. The stage boundary — only the jar crosses — is identical in both spellings.
- **Level:** Intermediate (project shapes, packaging half measured). **Covers:** image/container/volume/compose concepts with the `down` vs `down -v` data-loss distinction, the multi-stage build with the jar as the only crossing artifact, exec-form entrypoint, and file-descriptor ulimits for brokers and databases.
