---
id: e2d052bf-0448-4f82-8d4a-e154c11166ef
---

# Build Tools & Project Structure

**A build tool is the programme that fetches a Java project's dependencies, compiles its sources in the right order, runs its tests and packs the result into a runnable jar, so the steps never have to be typed by hand twice.**

## Before you start
<!-- bite: f147ec4a-7bb1-4873-852a-8a1405dc21c2 -->

You need [[languages/01-java/01-language/02-fundamentals|02 — Fundamentals]] for packages and compilation, [[languages/01-java/01-language/09-core-apis|09 — Core APIs]] for files and modules, and [[languages/01-java/02-jvm-and-concurrency/01-jvm-internals|01 — JVM Internals]] for the bytecode every build here produces. Plain `javac`/`java` is present on this machine; no `mvn` and no `gradle` is on the PATH, so Maven and Gradle spellings below are labelled fragments and the manual compile steps underneath them are what actually runs.

After this lesson you will be able to:

1. Compile a two-file programme by hand with `javac`, package it with `jar`, and run both the classes and the jar.
2. Read a Maven lifecycle and a Gradle task list and say which manual step each phase or task replaces.
3. Explain what the wrapper pins, why a global install is never assumed, and which files are committed versus ignored.
4. Choose package-by-role, package-by-feature or hexagonal layout for a project shape and defend the choice in one sentence.

Study route: the manual steps first (Worked example 1, run), then Maven versus Gradle as fragments, then what to commit, the three project layouts, config files and the `.http` file.

## What build tools are
<!-- bite: 118f8e4e-67a1-425d-9c2d-8be5f17ae2a9 -->

Sections 01 and 02 compiled every programme by hand: one `javac` command, one `java` command, done. But what happens when the programme needs a library you did not write, in a particular version, with three files that must compile in dependency order before a fourth can? Typed by hand, that is a page of commands retyped every morning — and one typo silently compiles yesterday's classes. A build tool is that page of commands, written once as configuration and run the same way by every developer and every CI machine.

## Think of it like this
<!-- bite: cd702bfe-f438-42d1-96f8-eaa15321fd03 -->

Think of a busy bakery's morning routine done by one trusted assistant. The recipe cards are your source files. The assistant fetches ingredients from the supplier's shelves instead of you driving to them (dependencies), bakes in the only order that works — dough before loaves (compile order) — cuts a tester slice before boxing (test), and packs finished jars and loaves each labelled with what is inside (package). You stop saying how; you say what, once, and the routine repeats identically every day.

**Where the analogy stops working.** Nothing physical is fetched or baked: a dependency is a jar file copied into a local cache, and "testing a slice" is code executing assertions. The assistant also never improvises — Maven's steps are fixed phases and Gradle's are named tasks, and the machine does exactly what the configuration says, including when the configuration is wrong.

## Where we stopped
<!-- bite: f4ca50e8-dbae-4d9c-bc3d-0a591ace9e1a -->

Section 03 has no project spine of its own, and this lesson keeps that shape: one pair of scratch files, `Receipt.java` and `BuildStepsCheck.java`, compiled and packaged by hand in Worked example 1 — lesson programmes, not a project tree. The source split is preserved exactly: this file is merged from `record-id-generator-java/learning/02-build-tools-and-architecture.md` and `direct-debit-sandbox-java/learning/07-build-tools-and-project-structure.md`, so the Gradle, wrapper, layout and config shapes below come from the two SIWES projects' own notes. Run status, stated once: the manual `javac` and `jar` steps ran on this machine; every Maven, Gradle, wrapper and Bazel spelling is a labelled fragment, because neither tool is on the PATH here.

## Terms used in build tools
<!-- bite: a631a8a5-50e0-4a44-a3b4-b7dbb3ff13bc -->

1. **Build tool**: A programme that automates fetching dependencies, compiling sources, running tests and packaging output from a configuration file. Maven and Gradle are the two in this lesson; Bazel is the monorepo variant.
2. **Dependency**: A library your code uses but you did not write — a logging facade, a JSON parser — declared by name and version so the tool fetches the exact jar. Worked example 1's intentional failure shows the compile error when one is missing.
3. **Lifecycle phase**: One fixed step in Maven's single ordered sequence — validate, compile, test, package, install, deploy — where running a later phase always runs every earlier one first.

## Terms used in build tools: continued
<!-- bite: 83121a75-dca2-4a01-91e7-68793ec5a572 -->

4. **Task**: One named unit of work in Gradle's flexible graph — `build`, `bootRun`, `run`, `dependencies` below. Unlike Maven phases, tasks can be composed, conditioned and skipped by real build code.
5. **Wrapper**: The committed `gradlew`/`gradlew.bat` scripts plus `gradle/wrapper/*` that download and pin the exact Gradle version a project needs, so no global install is assumed.
6. **Incremental build**: A build that recompiles only what changed since the last run. Gradle does this by default; Maven's fixed lifecycle rebuilds in full every time (table below).
7. **Artifact**: The packaged output of a build — usually a `.jar` — that the compile step's classes are packed into, exactly as Worked example 1 packs them by hand.

**Done when** each term can be pointed at in the manual steps: `javac` is compile, `jar` is package, and the missing-symbol failure is the dependency term with its teeth showing.

## Setting up the JDK
<!-- bite: bfbead70-5a1d-4b67-a8af-631593600d2f -->

```bash
java -version
update-alternatives --list java     # see installed versions
```

Multiple JDKs can coexist. Enterprise Java standardizes on an **LTS (Long Term Support)** release — Java 21 as of this writing, and the version measured throughout this subject. `JAVA_HOME` tells build tools and IDEs which JDK to use:

```bash
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
export PATH=$JAVA_HOME/bin:$PATH
```

The two fragments above are environment spellings, shown as written in the project notes; on the authoring machine the JDK is Temurin 21.0.13 and `java -version` prints that reality directly. Nothing in this lesson depends on which directory a JDK lives in — only that `javac` and `java` agree.

## Worked example 1: the manual steps underneath every build tool
<!-- bite: fd415aad-f011-4284-a84a-31c720e37cb5 -->

**Step 1** — save as `Receipt.java` and `BuildStepsCheck.java` in one scratch folder and run the four manual steps. These are the exact steps Maven and Gradle automate: compile, run, package, run the package. Predict the total of $\{250, 450, 300\}$ before running.

```java
class Receipt {
    static int total(int[] amounts) {
        int sum = 0;
        for (int amount : amounts) {
            sum += amount;
        }
        return sum;
    }
}
```

```java
public class BuildStepsCheck {
    public static void main(String[] args) {
        int[] prices = {250, 450, 300};
        System.out.println("items=" + prices.length);
        System.out.println("total=" + Receipt.total(prices));
        System.out.println("compile step done, package step next");
    }
}
```

```bash
javac -Xlint:all -d out Receipt.java BuildStepsCheck.java
java -cp out BuildStepsCheck
jar --create --file app.jar --main-class BuildStepsCheck -C out .
java -jar app.jar
```

## Worked example 1: what it printed
<!-- bite: 329ef6ef-1349-47ed-beb8-b3ad7d5a3e8d -->

Both runs — from the compiled classes under `out/` and from the packaged jar — printed the same three lines:

```text
items=3
total=1000
compile step done, package step next
```

One step at a time: $250 + 450 = 700$, then $700 + 300 = \mathbf{1000}$. The `jar` step changed nothing about the output — packaging only bundles the already-compiled classes plus a manifest naming `BuildStepsCheck` as the entry point, which is all `java -jar` needs. That bundle is the artifact every build tool in this lesson ultimately produces.

**Done when** your `java -cp out` run and your `java -jar app.jar` run both print `total=1000`, and you can name which manual step each later tool phase replaces.

## The missing dependency, run (intentional failure)
<!-- bite: 3806997e-5779-42e6-8f3e-019bcc507f4e -->

**Step 2** — the failure shape every build tool exists to prevent. In a clean folder with only this file (no `Receipt` beside it), compiling stops before any output:

```java
public class MissingDepCheck {
    public static void main(String[] args) {
        System.out.println(Receipt.total(new int[] {1}));
    }
}
```

```text
MissingDepCheck.java:3: error: cannot find symbol
        System.out.println(Receipt.total(new int[] {1}));
                           ^
  symbol:   variable Receipt
  location: class MissingDepCheck
1 error
```

This failure was run on purpose and quoted from the real diagnostic (exit $1$, no class file produced). The compiler does not go looking for `Receipt` anywhere — the class must be compiled beside the caller or fetched as a declared dependency onto the classpath. Fetching, version-pinning and classpath-placing that class is precisely the dependency-resolution job in the next bite; by hand, you are the build tool.

## Seeing the build lifecycle pictured
<!-- bite: ed1696ca-6f42-4ab0-9660-59896deb4634 -->

Maven's fixed phases, Gradle's task graph and the manual steps just run, in one picture. The Maven, Gradle and wrapper boxes are **labelled fragments** — models of the tools' documented shapes, not build output, because no build ran here. The bottom box is **measured** from Worked example 1.

![Build lifecycles pictured as labelled fragments beside measured manual steps: Maven runs one fixed validate compile test package install deploy sequence from a pom.xml, Gradle runs a flexible task graph in build.gradle.kts with incremental builds and a cache, the wrapper pins the exact tool version with zero global install, and plain javac compiled the 3 item lesson programme totalling 1000 which jar packaged to run identically](images/java-build-lifecycle.svg)

## Maven vs Gradle
<!-- bite: ba10b98c-03d2-4965-90fa-fbee7ada52f9 -->

Both automate dependency resolution, compilation, testing, and packaging into a runnable `.jar`. They differ in philosophy:

| | Maven | Gradle |
|---|---|---|
| Config file | `pom.xml` (XML) | `build.gradle.kts` (Kotlin DSL) or Groovy |
| Lifecycle | Fixed: validate → compile → test → package → install → deploy | Flexible — real code, loops/conditions allowed |
| Builds | Full rebuild every time | Incremental — only recompiles what changed |
| Caching | None built in | Build cache, even shareable across machines/CI |
| Predictability | Very high — every Maven project builds the same way | Lower — more room for custom behavior |

Maven's rigidity is its strength for large orgs standardizing on one build shape; Gradle's speed (incremental builds + cache) and flexibility (real Kotlin/Groovy) is why it's growing.

## Maven vs Gradle: the lifecycle and task spellings (fragments)
<!-- bite: 63410b12-55f2-4952-b22b-df1dcb3a447a -->

The table's two columns as commands. Everything in this bite is a **labelled fragment** — no Maven or Gradle build ran on the authoring machine (`which mvn gradle` finds neither) — shown at the originals' depth so the shape is readable when you meet it in a real project:

```xml
<!-- pom.xml fragment: one declared dependency, pinned by version -->
<dependency>
    <groupId>org.projectlombok</groupId>
    <artifactId>lombok</artifactId>
    <version>1.18.46</version>
    <scope>provided</scope>
</dependency>
```

```bash
mvn compile     # validate + compile only
mvn test        # validate + compile + run the test phase
mvn package     # ... + build the jar in target/
mvn install     # ... + copy the jar into the local ~/.m2 repository
```

## Maven vs Gradle: the Gradle spellings (fragments)
<!-- bite: 75765168-366f-432a-9252-812d768515c3 -->

Gradle names the same jobs as tasks in its Kotlin DSL — also a labelled fragment:

```kotlin
// build.gradle.kts
dependencies {
    implementation("org.springframework.boot:spring-boot-starter-web")
    compileOnly("org.projectlombok:lombok")
    annotationProcessor("org.projectlombok:lombok")
}
```

```bash
./gradlew build          # compile + test + package
./gradlew bootRun         # start a Spring Boot app
./gradlew run             # run a plain application
./gradlew dependencies    # print the dependency tree
```

Read the Maven column as Worked example 1 with the fetching automated: `compile` is the `javac` step, `package` is the `jar` step, and `install` adds the copy into a local jar cache — the cache Gradle shares even across machines. The Gradle column names the same jobs as composable tasks instead of one fixed sequence.

## Maven vs Gradle: the Gradle wrapper
<!-- bite: d42a23d2-2eef-4cc2-bf24-b105d9fac63b -->

### The Gradle wrapper

`./gradlew` is not Gradle itself — it's the **wrapper**, three committed files (`gradlew`, `gradlew.bat`, `gradle/wrapper/*`) that download and pin the exact Gradle version a project needs on first run. This guarantees every developer and CI runner builds with an identical Gradle version with zero global install. Never assume Gradle is installed globally; always use the wrapper.

**Gotcha — Gradle/JDK version coupling**: Gradle hooks into internal JDK APIs to compile and manage bytecode, so every Gradle version has a maximum supported JDK version. Running an old Gradle wrapper against a brand-new JDK crashes the daemon with a cryptic version-string error. Fix by upgrading the wrapper (`./gradlew wrapper --gradle-version <newer>`) or pointing Gradle at an older, compatible JDK via `org.gradle.java.home` in `gradle.properties`.

The wrapper scripts themselves are never run in this lesson — they are fragments above — but the rule they encode is load-bearing: the version that builds your project is a property of the project, committed beside the source, not of whichever machine happens to run it.

## Maven vs Gradle: Bazel, the monorepo build
<!-- bite: 0943b445-c94d-4354-8198-33b02cffae3f -->

### Bazel — the monorepo build

Beyond Maven and Gradle, **Bazel** (Google's open-sourced build tool, a roadmap.sh node) targets a different problem: very large, **polyglot monorepos**. Its selling points are *hermetic, reproducible* builds (every input is declared, so a build is bit-for-bit identical anywhere) and aggressive **remote caching + remote execution** that scales across a whole engineering org. The cost is steep: `BUILD` files must declare fine-grained dependencies explicitly, and the Java ecosystem's Maven/Gradle conventions don't map onto it cleanly. Reach for Bazel when you have a huge multi-language codebase and build times/reproducibility are an org-wide bottleneck — not for a single-service app, where Maven or Gradle is the right tool.

| | Maven | Gradle | Bazel |
|---|---|---|---|
| Sweet spot | conventional single projects | most projects, fast iteration | huge polyglot monorepos |
| Config | XML | Kotlin/Groovy DSL | Starlark `BUILD` files |
| Reproducibility | good | good | hermetic (strongest) |
| Learning curve | low | medium | high |

## What to commit, what to ignore
<!-- bite: aa145531-f03a-4763-bc72-289030cf9b9a -->

Commit: `build.gradle.kts`, `settings.gradle.kts`, `gradlew`/`gradlew.bat`, `gradle/wrapper/*`, `src/`.
Ignore: `.gradle/` (cache — machine-specific and huge), `build/` (compiled output — Git is for source, not artifacts), any leftover `.mvn/`/`target/` from a prior Maven setup.

Worked example 1's `out/` folder and `app.jar` are the same category as `build/` and `target/`: output a build regenerates, never source a repository should store.

## Project structure — three approaches
<!-- bite: 5a7358fc-b07d-49e8-90cd-81638d2dc556 -->

### Package by technical role (simplest, breaks down at scale)

```text
com.itc/
├── config/       # DB, RabbitMQ setup
├── model/        # data classes
├── repository/   # database ops
├── service/      # business logic
```

Fine up to ~5 domain concepts. Past that you get 30 files in `model/`, 30 in `repository/`, with no signal of which belong together.

## Project structure — three approaches: package by feature
<!-- bite: cc75cbe3-bc62-4b94-83dc-55ea9fcd2e7d -->

### Package by feature (what experienced teams prefer)

```text
com.itc.direct_debit_sandbox/
├── subscriptions/    # everything subscription-related: controller, service, DTOs, models
├── transactions/
├── provision/
```

Rule: **things that change together should live together.** Understanding "how do subscriptions work" means opening one folder instead of jumping across three. Adding a feature touches one folder instead of three.

## Project structure — three approaches: hexagonal
<!-- bite: 3eb36476-2b9c-4b7e-9866-1e4af007d48a -->

### Hexagonal / Ports and Adapters (for real scale)

```text
com.itc/
├── domain/            # pure business logic, zero framework imports
│   ├── model/
│   ├── port/          # interfaces the domain depends on — "I need something that saves transactions"
│   └── service/
├── application/        # orchestrates domain — use cases (producer/consumer, request handling)
└── infrastructure/     # implements the ports — talks to MySQL, RabbitMQ, etc.
```

The rule: **domain never imports infrastructure.** `IdGeneratorService` has no idea MySQL exists; `FileConsumer` depends on the `TransactionStore` interface, not `TransactionRepository` directly. Swapping MySQL for Postgres means writing a new adapter — nothing in `domain/` or `application/` changes. The "ports" are the interfaces in `domain/port/`; the "adapters" are the `infrastructure/` implementations.

## Project structure — three approaches: picking one
<!-- bite: bb8247fc-a22f-46c1-8e3b-3b82857d47e3 -->

| | Package-by-role | Package-by-feature | Hexagonal |
|---|---|---|---|
| Good up to | ~5 concepts | Any size, single team | Any size, needs discipline |
| Swapping a dependency (e.g. DB) touches | Whole `repository/` | The one feature folder | Only `infrastructure/` |
| Can test business logic without a DB | Hard to mock | Depends | Yes — domain has zero DB dependency |

The three layouts are the project notes' own shapes, kept as teaching diagrams — none of them is claimed as a project built in this lesson, which is why there is no "Your project so far" tree here: Worked example 1's two scratch files are the only files this lesson creates.

## Config files and secrets
<!-- bite: 9e4cd811-c24d-4cd7-9aec-c9ec7e5a9e7e -->

```properties
# application.properties — safe to commit
db.url=jdbc:mysql://localhost:3306/itc_db
rabbitmq.host=localhost

# application-local.properties — GITIGNORED
db.user=itc
db.password=itc
```

Never hardcode delays, URLs, or secrets in Java source — put them in properties files so they change without a recompile. Spring loads environment-specific overrides (`application-dev.properties`, etc.) based on `spring.profiles.active`.

## The `.http` request file format
<!-- bite: a3ab3594-5b18-43fa-9677-56b5ea646fd9 -->

IntelliJ and VS Code's REST Client extension both support `.http` files natively — versioned test requests that live in the repo instead of a separate Postman export:

```text
@baseUrl = http://localhost:8080

### Subscribe
POST {{baseUrl}}/subscription/subscribe
Content-Type: application/json

{ "merchantId": "MERCH_12345" }
```

`###` separates requests; the blank line between headers and body is required.

## Gotcha — the Spring Security starter locks everything down
<!-- bite: 47897fab-7c0a-4980-bb8c-ac8c0640bc01 -->

Spring Boot configures itself based on what's on the classpath. Adding `spring-boot-starter-security` with zero extra code instantly puts HTTP Basic Auth on **every endpoint** and prints a random generated password to the console at startup. If the app has its own custom header-based auth, this dependency is not needed — remove it rather than fight it.

## Seen in the wild
<!-- bite: 2db47768-5541-4963-a746-4ef51ce8ba94 -->

- record-id-generator — Gradle build shape and the hexagonal layout's domain/application/infrastructure split in the project notes
- direct-debit-sandbox — package-by-feature layout and the security-starter gotcha, both from the sandbox's own learning notes
- [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot]] — where these build shapes meet a real framework build

## The Java in this lesson
<!-- bite: 5b6e7ae8-ffc4-4700-ad40-252ee2e9e49b -->

1. **Manual steps, run**: `javac -Xlint:all -d out Receipt.java BuildStepsCheck.java` then `java -cp out BuildStepsCheck` printed `items=3`, `total=1000`; `jar --create --file app.jar --main-class BuildStepsCheck -C out .` packaged the same classes and `java -jar app.jar` printed the identical three lines.
2. **Missing dependency, run as intentional failure**: compiling a caller whose `Receipt` class is absent fails with `cannot find symbol` and produces no class file — the dependency fetch a build tool automates.
3. **Maven lifecycle (fragment)**: validate → compile → test → package → install → deploy in `pom.xml` (XML), a fixed sequence where a later phase runs all earlier ones; `install` copies the jar into the local `~/.m2` cache.

## The Java in this lesson: continued
<!-- bite: f53ca64f-fbe1-4b3b-a663-2fab5e94cfed -->

4. **Gradle tasks (fragment)**: a flexible task graph in `build.gradle.kts` (Kotlin DSL) or Groovy with incremental builds and a shareable build cache; `./gradlew build`, `bootRun`, `run` and `dependencies` are the everyday spellings.
5. **Wrapper (fragment)**: `gradlew`, `gradlew.bat` and `gradle/wrapper/*` committed to the repo pin the exact Gradle version with zero global install; old-wrapper-on-new-JDK crashes are fixed by upgrading the wrapper or setting `org.gradle.java.home`.
6. **Layouts and hygiene**: package-by-role (fine to ~5 concepts), package-by-feature (things that change together live together), hexagonal (domain never imports infrastructure); commit build files and `src/`, ignore `.gradle/`, `build/`, `target/` and output folders like Worked example 1's `out/`.

## Common pitfalls and traps
<!-- bite: 2f0fe0e1-0728-42c6-b99e-23f9f02724a9 -->

1. **`Postman` exports instead of versioned requests** — the `.http` file in the repo above replaces the separate export; `###` separates requests and the blank line before the body is required, or the body is parsed as headers.
2. **Committing build output** — `.gradle/`, `build/`, `target/`, `out/` and jars are regenerated by the next build; committing them stores machine-specific bytes as if they were source.
3. **Assuming a global tool install** — `gradle` may not exist on a teammate's machine at all; the wrapper pins the version, so `./gradlew` is the spelling that travels.

## Common pitfalls and traps: continued
<!-- bite: 829abcf0-44e9-4cc1-9c2c-833ed7ff9f67 -->

4. **Old wrapper, new JDK** — Gradle hooks internal JDK APIs, so a wrapper older than the JDK's support range crashes the daemon with a cryptic version error; upgrade the wrapper or point `org.gradle.java.home` at a compatible JDK.
5. **Hardcoded config in source** — URLs, delays and secrets in Java code need a recompile to change and leak into history; properties files (secrets gitignored) change without one.
6. **The security starter surprise** — adding `spring-boot-starter-security` alone locks every endpoint behind generated-password Basic Auth; remove the dependency if the app already has its own auth.
7. **Package-by-role past its scale** — beyond ~5 concepts the role folders become junk drawers; the tell is opening three folders to answer one question about one feature.

## Check your understanding
<!-- bite: b6b1949b-4dec-4997-8395-aee64083206e -->

Try each one before you open the answer.

1. <!-- q: mcq id="0b0f6136" -->
   Running `mvn package` — which phases run before the jar is built?

   - [ ] Only `package`
   - [x] `validate`, `compile` and `test` run first, then `package`
   - [ ] `install` and `deploy` run first, then `package`

   <details><summary>Answer</summary>

   The earlier phases run first. Maven's lifecycle is one fixed sequence — validate, compile, test, package, install, deploy — and reaching a phase means every phase before it has run, which is why `mvn package` also compiles and tests. Worked example 1 shows the same dependency by hand: there is nothing to package until the compile step has produced classes.

   </details>

2. <!-- q: exact id="1ec8654d" answer="6" -->
   Maven's fixed lifecycle in this lesson has how many phases, from validate through deploy? Type the number.

   <details><summary>Answer</summary>

   $6$. One step at a time: count the table's lifecycle — validate ($1$), compile ($2$), test ($3$), package ($4$), install ($5$), deploy ($6$) — $\mathbf{6}$ phases in the one fixed sequence every Maven project shares.

   </details>

3. <!-- q: gap id="a7ba6755" answers="wrapper" -->
   The committed `gradlew` scripts and `gradle/wrapper/*` files are called the ___, and they pin the exact Gradle version so no global install is assumed.

   <details><summary>Answer</summary>

   Wrapper. The three committed files download and pin the project's Gradle version on first run, guaranteeing every developer and CI runner builds with an identical version with zero global install — the reason `./gradlew` is always the spelling to use.

   </details>

4. <!-- q: mcq id="f3f16d4a" -->
   An old Gradle wrapper runs against a brand-new JDK and the daemon crashes with a cryptic version-string error. What is the fix the lesson gives?

   - [ ] Reinstall the JDK globally
   - [x] Upgrade the wrapper (`./gradlew wrapper --gradle-version <newer>`), or point Gradle at a compatible JDK via `org.gradle.java.home`
   - [ ] Delete `build.gradle.kts` so no build runs

   <details><summary>Answer</summary>

   Upgrade the wrapper or redirect it. Every Gradle version has a maximum supported JDK version because Gradle hooks internal JDK APIs; a wrapper outside that range crashes before the build starts. Upgrading the wrapper (or setting `org.gradle.java.home` in `gradle.properties` to a compatible JDK) puts the pair back inside the supported range.

   </details>

5. <!-- q: open id="9ef318e0" -->
   A project is committed with `.gradle/` and `build/` folders included. Why is that wrong, and what is committed instead?

   <details><summary>Answer</summary>

   Model answer: `.gradle/` is machine-specific cache (and huge) and `build/` is compiled output — both are regenerated by the next build, and Git is for source, not artifacts. Commit `build.gradle.kts`, `settings.gradle.kts`, `gradlew`/`gradlew.bat`, `gradle/wrapper/*` and `src/` instead. Worked example 1's `out/` folder and `app.jar` are the same category: output, ignored.

   </details>

6. <!-- q: exact id="59a7c438" answer="1000" -->
   In Worked example 1 the prices are $250$, $450$ and $300$. Type the total the programme prints.

   <details><summary>Answer</summary>

   $1000$. One step at a time: $250 + 450 = 700$; then $700 + 300 = \mathbf{1000}$ — the `total=1000` line both the `java -cp` run and the `java -jar` run printed.

   </details>

## Check your understanding: worked problems
<!-- bite: 9879371e-942a-43a3-a180-f46534918d21 -->

1. <!-- q: exact id="ad1382e8" answer="525" -->
   A receipt programme totals prices $120$, $340$ and $65$ in that order. Type the total.

   <details><summary>Answer</summary>

   $525$. One step at a time: $120 + 340 = 460$; then $460 + 65 = \mathbf{525}$ — the same left-to-right accumulation `Receipt.total` runs, with fresh numbers.

   </details>

2. <!-- q: exact id="d0c3566f" answer="37" -->
   A Gradle project has $40$ source files and $3$ changed since the last incremental build. Type how many files the incremental step recompiles.

   <details><summary>Answer</summary>

   $3$. One step at a time: incremental means only what changed is recompiled, and $3$ files changed; against a full Maven-style rebuild of all $40$, that is $40 - 3 = \mathbf{37}$ recompilations avoided.

   </details>

3. <!-- q: mcq id="6ddb888b" -->
   A team standardizes every service on one identical build shape and wants the least room for custom behaviour. Which tool's philosophy fits, even though it rebuilds in full every time?

   - [ ] Gradle, because its task graph can be conditioned
   - [x] Maven, because its fixed lifecycle makes every project build the same way
   - [ ] Bazel, because its `BUILD` files declare everything

   <details><summary>Answer</summary>

   Maven. Its rigidity is the point for a large org standardizing on one build shape: predictability is very high because every Maven project builds the same way. Gradle's flexibility and incremental speed are the opposite trade, and Bazel's hermetic reproducibility is priced for huge polyglot monorepos, not single services.

   </details>

4. <!-- q: open id="780e5614" -->
   A codebase grows past five domain concepts and the `model/` and `repository/` folders each hold $30$ files with no signal of which belong together. Which layout does the lesson point to, and what is its one rule?

   <details><summary>Answer</summary>

   Model answer: package-by-feature (or hexagonal at real scale). Its rule: things that change together should live together — opening one folder answers "how do subscriptions work" instead of jumping across three role folders. At hexagonal scale the rule sharpens to: domain never imports infrastructure, so swapping the database adapter touches only `infrastructure/`.

   </details>

## Practice, not just theory
<!-- bite: 4b5cfe0a-d9c9-4953-94df-2e83661da011 -->

Reading the lifecycle table is vocabulary. The reps that make it stick:

1. Re-run Worked example 1's manual steps with your own three prices and your own helper class: compile both files with `javac -Xlint:all -d out`, run from `out/`, package with `jar --main-class`, and run the jar.
2. In the clean-folder failure shape, add the missing class's source beside the caller and watch the same compile succeed — dependency present, error gone.
## Practice, not just theory: continued
<!-- bite: 857478ad-4294-4007-9739-4a78b1160be6 -->

3. Write out, by hand and labelled as a fragment exercise, the Maven lifecycle commands (`compile`, `test`, `package`, `install`) and the Gradle wrapper commands (`build`, `bootRun`, `dependencies`) for a project of your own, and annotate each with the manual step from Worked example 1 it replaces. Do not claim a build ran — none did.
4. Lay out one project you know in the three structure shapes on paper: role folders, feature folders, then domain/application/infrastructure — and say in one sentence which you would keep and why.

**Done when** your manual compile-and-jar cycle prints your predicted total from both `java -cp out` and `java -jar`, the clean-folder failure and its fix are both observed, and your fragment annotations name the manual step behind every Maven phase and Gradle task you listed.

## Tradeoffs, limits and extensions
<!-- bite: cbadd7dd-292e-4e87-a01f-6e9d670a0a4b -->

Measured here: the manual compile, run, package and jar-run cycle, and the missing-dependency compile failure — both plain `javac`/`jar` on this machine, no build tool involved. Labelled fragments, never run: every Maven phase and `pom.xml` spelling, every Gradle task and `build.gradle.kts` spelling, the wrapper scripts, and Bazel's hermetic model — because `which mvn gradle` finds neither tool on this PATH and `~/.m2/repository` does not exist here. The tradeoffs are the originals': Maven buys very high predictability with full rebuilds and no built-in cache; Gradle buys incremental speed, a shareable build cache and real-code flexibility at some predictability; Bazel buys the strongest reproducibility and remote execution at the steepest learning curve, aimed at huge polyglot monorepos rather than single services. The layouts keep their original limits too: role folders to ~5 concepts, feature folders at any single-team size, hexagonal at any size that can pay its discipline.

## Before moving on
<!-- bite: 046a198a-21dd-46d1-85bb-3d5ea9193e48 -->

The manual steps are now named: compile, test, package, and the dependency fetch that makes the missing-symbol failure impossible. Every build tool above exists to run those steps without retyping them. What none of them decides is how the objects inside the compiled jar come to hold the collaborators they need — at the moment that is still a `new` expression in somebody's constructor, written by hand, scattered through the code.

**Next:** [[languages/01-java/03-tooling/02-dependency-injection|02 — Dependency Injection]] (section 03 — Tooling). Handing that wiring to something external is the next lesson's whole subject.

## Related
<!-- bite: e880fa3d-ffd1-4814-b78b-dbedc2522f49 -->
- [[languages/01-java/01-language/02-fundamentals|Fundamentals]]
- [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|Spring Boot & Scheduling]]
- [[languages/01-java/06-applied-systems/04-docker-for-java-apps|Docker for Java Apps]]
- [[concepts/02-design-patterns/index|design patterns]] — Ports and Adapters is one of many

## About this lesson
<!-- bite: b258bf67-f52e-4af5-b5db-81c637a5ac47 -->

- **Source:** merged from `record-id-generator-java/learning/02-build-tools-and-architecture.md` and `direct-debit-sandbox-java/learning/07-build-tools-and-project-structure.md`. Project-grounded (SIWES): the Gradle/wrapper shapes, the three layouts, the commit/ignore hygiene, the properties pattern, the `.http` file and the security-starter gotcha are the two projects' own notes, preserved at their original depth.
- **Run status — ran:** `Receipt.java` + `BuildStepsCheck.java` compiled with `javac -Xlint:all -d out` and run as `java -cp out BuildStepsCheck` (`items=3`, `total=1000`), packaged with `jar --create --file app.jar --main-class BuildStepsCheck -C out .` and run as `java -jar app.jar` (identical three lines); the intentional failure `MissingDepCheck` compiled in a clean folder quoted from the real `cannot find symbol` diagnostic (exit $1$). **Fragments, never run:** the `JAVA_HOME`/`update-alternatives` environment spellings, the `pom.xml` fragment and `mvn` lifecycle commands, the `build.gradle.kts` fragment and `./gradlew` commands, the wrapper gotcha fixes (`./gradlew wrapper`, `org.gradle.java.home`), and Bazel — `which mvn gradle` finds neither tool on the authoring machine's PATH and `~/.m2/repository` does not exist there; `javac`/`java` are Temurin 21.0.13. The lifecycle picture's Maven/Gradle/wrapper boxes are asserted as labelled fragments in `scripts/diagrams/java_course.py`; its manual-steps box is asserted from the run above.
- **Level:** Intermediate (tooling foundations). **Covers:** JDK setup and `JAVA_HOME`, Maven's fixed lifecycle and Gradle's task graph as fragments, the wrapper rationale and the Gradle/JDK coupling gotcha, Bazel for monorepos, commit-versus-ignore hygiene, the manual compile/package steps run for real with their missing-dependency failure, the three package layouts, config files and secrets, the `.http` request file, and the Spring Security starter gotcha.
