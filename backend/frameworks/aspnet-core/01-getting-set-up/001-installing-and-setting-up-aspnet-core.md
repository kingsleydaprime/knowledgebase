---
id: d9c0eb0b-d1e5-49e0-a987-535e30689945
---

# Installing and Setting Up ASP.NET Core

**Setting up means putting the tools on your machine and proving each one works before you depend on it.**

## Before you start
<!-- bite: ad3ce87f-9af3-40e7-8833-e487e699d151 -->

You should already have:

1. Enough [[languages/07-csharp/index|the C# course]] to read simple C# without the language itself becoming the puzzle.
2. A terminal you can type commands into, and permission to install software on this machine.

After this lesson you will be able to:

1. Install the .NET SDK (software development kit) at the current LTS line and prove `dotnet` runs.
2. Open a folder in your editor and prove `curl` runs.
3. Generate the `mama-put-api` project with `dotnet new webapi`, start it once, and stop it.
4. Prove Docker runs and the PostgreSQL image answers a version check.

This lesson installs and sets up only. It builds no Mama Put endpoint; [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|002 — ASP.NET Core and the Pipeline]] writes the first one.

## What setting up ASP.NET Core is
<!-- bite: b3854867-e6c7-453e-aad1-fe9872b1e949 -->

[[backend/frameworks/aspnet-core/01-getting-set-up/000-introduction|Lesson 000]] told you what ASP.NET Core is and left you with nothing installed. So what do you need on your computer before the first line of Mama Put's code can run? You install the SDK, which compiles and runs C#, generate one project folder for Mama Put, and pull the PostgreSQL image the data lessons will use — and after each piece, a one-command check says "this works" instead of leaving you to discover a missing tool in the middle of [[backend/frameworks/aspnet-core/02-the-core-backend/003-routing|lesson 003]].

Two rules run through this whole lesson. First, **no .NET version number is pinned here**: you install the current LTS (long-term support) line, record the exact version your check prints, and build on that. Second, **no editor is named**: whichever editor you already use for the C# course is the right one here. Where the sibling subjects pin a version (Express pins Node 24 LTS; Spring Boot pins Java 21 LTS), this subject records yours instead of inventing one.

## Think of it like this
<!-- bite: e5866563-ff4e-418a-a759-80f0d5a34a9b -->

Think of opening a new food stall. Before you can cook, the gas must light, the water must run, the counter must be wiped, and the fridge must be cold. You check each one separately, because "the stall is ready" is four facts, not one.

**Where the analogy stops working.** A stall's checks are senses; these checks are commands whose printed answers you record. The record matters: when [[backend/frameworks/aspnet-core/02-the-core-backend/012-data-with-postgres-1|lesson 012]] pins a PostgreSQL image tag and a database, "the version my machine printed in lesson 001" is part of how you know whether something changed.

## Seeing the set-up
<!-- bite: 332bf46d-e4f5-49c6-b821-4534da6c34de -->

The whole lesson as one picture: four pieces, each ending in its own check, before any Mama Put code exists.

![Setting up for ASP.NET Core: the current LTS .NET SDK checked with dotnet --version, an editor and curl checked, the mama-put-api project generated with dotnet new webapi and started once with dotnet run, then Docker and the PostgreSQL image checked — four checked groups in all](../../../images/aspnet1-setup.svg)

## Terms used in this lesson
<!-- bite: eb5926a9-a7cf-49a0-a4f0-997c7799df3f -->

1. **SDK**: This is short for **software development kit**. It is the bundle that compiles C# and runs it: the `dotnet` command comes from the SDK.
2. **LTS**: This is short for **long-term support**. An LTS release gets fixes for years, so it is the safe line to build a course on. This stub pins no number, so "current LTS" means: the LTS line offered when you install, recorded from your own check.
3. **Template**: A ready-made starting project the SDK generates from a name. This subject's template is `dotnet new webapi`.
4. **Project file**: The file, ending in `.csproj`, that names the project and lists what it needs. The template creates exactly one; step 3 records its exact name from your folder.
5. **Editor**: The program you write code in. This lesson assumes you already have one from the C# course and names no editor and no extension.
6. **curl**: A terminal program for making HTTP requests by hand. It is our probe: step 4 asks the running template app a question with it.
7. **Docker**: A program that runs other programs in **containers**, sealed boxes with everything they need packaged inside.
8. **Image**: The packed-up program a container starts from, here the PostgreSQL image. No tag is pinned by this stub, so you record the tag you pull.

## Where we stopped
<!-- bite: c7c25f14-2114-4e72-91b1-a40eb3a3d3fa -->

After [[backend/frameworks/aspnet-core/01-getting-set-up/000-introduction|000 — Introduction to ASP.NET Core]] you could say what the subject builds and what comes next, and you had installed nothing. This lesson changes exactly that: tools installed, one generated project folder standing ready, and the first real code left for [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]].

## Step 1: install the .NET SDK, current LTS
<!-- bite: f4902538-d7fb-404a-8318-ad84add63bf5 -->

Install the **current LTS** .NET SDK: from Microsoft's .NET downloads for your operating system (Windows, macOS or Linux), or from your operating system's own package source where it carries the SDK. No version number or per-operating-system install command is given here, because those change; the version that counts is the one your machine prints. What does not vary is the check afterwards. In a fresh terminal:

```bash
dotnet --version
# should print a version number: record it exactly, e.g. the line your terminal shows
```

**Done when** `dotnet --version` prints a version instead of "command not found", and you have written that exact version down — your LTS record for this subject.

## Step 2: an editor and curl
<!-- bite: 671b25c7-5cbd-4632-a091-2a200cdd3cb5 -->

Open your editor on an empty folder for a moment and confirm it works, then check curl:

```bash
curl --version
# should print a curl version line (on Windows the same command works in recent terminals)
```

**Done when** your editor opens a folder and `curl --version` prints a version. No editor and no extension are prescribed by this stub; bring the one the C# course already put on your machine.

## Step 3: make the project
<!-- bite: 64fb071a-fefa-478c-bcd6-06eb20bd04b6 -->

Make the project folder, `mama-put-api`, step into it, and generate the project with one template command:

```bash
mkdir mama-put-api
cd mama-put-api
dotnet new webapi
```

The template should create the project inside the folder: one `.csproj` project file and a `Program.cs` program file, and possibly a few more generated files and folders. Do not memorise a generated list from any book — look at what your folder actually holds and record it, because generated file names are template output, and checking them on a current LTS SDK is the first item on this batch's live-check list (see About this lesson). If the command refuses or names a differently shaped project, stop and re-read the error; the fix belongs to your recorded SDK version, not to a guessed flag.

**Done when** the `mama-put-api` folder exists, holds the `.csproj` file and `Program.cs`, and you have listed its contents in your notes.

## Step 4: check that it all runs
<!-- bite: 3ed41bda-fd35-4417-9f02-eaf3d4483089 -->

Run the generated app:

```bash
dotnet run
# should start the template app and print a URL it is listening on; copy that URL exactly
```

In a second terminal, ask it a question with curl, substituting the printed address for the placeholder:

```bash
curl -i http://localhost:<printed-port>/
# should answer with an HTTP status line: the exact template answer is yours to record, not assumed here
```

Then stop the app with Ctrl+C in its terminal. This check proves the whole chain — SDK compiles the template, the server starts, curl reaches it — without depending on what the template's sample answer happens to be on your LTS line. Whatever status and body your run shows, write them down: [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]] replaces the program, and your notes are how you will know the replacement changed only the program.

**Done when** `dotnet run` started the app, curl reached it on the printed URL and got an HTTP answer, and Ctrl+C stopped it cleanly.

## Step 5: Docker and PostgreSQL
<!-- bite: 24b37818-2980-47b4-957a-6bd2a00ec44e -->

Mama Put stores its data in PostgreSQL from [[backend/frameworks/aspnet-core/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1]], running in Docker rather than installed on your laptop. Install Docker now — Docker Desktop on Windows and macOS, your distribution's Docker Engine on Linux — and start it, so the image check below has a running daemon to talk to.

Check Docker, then fetch the PostgreSQL image and ask the image itself for its version. `<postgres-image>` means the reference you chose to pull, written in full — for example the image name with the tag your download used. No tag is pinned by this subject's stub, so the tag you record here is this project's starting point until the data lessons pin one in the open:

```bash
docker run --rm hello-world
# should print the Hello from Docker greeting

docker pull <postgres-image>
docker run --rm <postgres-image> psql --version
# should print a PostgreSQL version line: record the exact version and tag
```

**Done when** `hello-world` prints its greeting and `psql --version` inside the image prints a version, with the exact image reference recorded beside it.

## Worked example 1: counting the checks
<!-- bite: 327aa737-503d-4cc9-846b-7d50c1a229dc -->

Four pieces were promised, and a promise you cannot count is a promise you cannot check. Count the checked groups the way the standard's one-operation-per-line rule counts anything: copy the line, change one thing.

$$\begin{aligned}
\text{checked} &= 0 &&\text{where we stopped} \\
\text{checked} &= 0 + 1 &&\text{step 1: the SDK answered} \\
\text{checked} &= 1 &&\text{one group done} \\
\text{checked} &= 1 + 1 &&\text{step 2: editor and curl answered} \\
\text{checked} &= 2 &&\text{two groups done} \\
\text{checked} &= 2 + 1 &&\text{steps 3 and 4: project made and run} \\
\text{checked} &= 3 &&\text{three groups done} \\
\text{checked} &= 3 + 1 &&\text{step 5: Docker and the image answered} \\
\text{checked} &= \mathbf{4} &&\text{four of four groups} \\
\end{aligned}$$

## Seeing the checks counted
<!-- bite: 8633aba5-fe8c-4ecb-8fc0-e25dfae75f97 -->

The same count as a picture, so the worked example and the steps cannot drift apart: each box is one group changing hands.

![The four setup checks in order: 0 of 4 before anything, then SDK, editor and curl, template project generated and started, and Docker with its PostgreSQL image, reaching 4 of 4 checked groups](../../../images/aspnet1-setup-checks.svg)

## Worked example 2: reading a failed check
<!-- bite: 5886703c-730e-4d20-9939-59a9ea859b78 -->

Predict first, then look. Suppose step 5's first command answers "Cannot connect to the Docker daemon". Which group failed, and what is untouched?

| Group | Checked? | Why |
|---|---|---|
| SDK | yes | step 1 already printed a version |
| Editor and curl | yes | step 2 already printed |
| Project made and run | yes | steps 3 and 4 already completed |
| Docker and image | no | the daemon that runs containers is not running |

So the count after step 5's failure is $3$, not $4$: $4 - 1 = 3$, subtracting exactly the one group that failed. The fix is to start the daemon (open Docker Desktop, or start the service on Linux) and rerun step 5 — the other three groups do not need redoing, because each check was independent by design.

## Common pitfalls and traps
<!-- bite: 12808636-7007-4c53-8d4f-a060a2b1f63e -->

1. **Installing a non-LTS or ancient SDK from a package source.** The check is the version line, not the installer: if `dotnet --version` prints a version you cannot place on the current LTS line, reinstall from Microsoft's downloads before going further. "It installed" is not the Done-when.
2. **Checking in the same terminal you installed into.** A terminal opened before an install may not see the new command. If `dotnet` is "not found", open a fresh terminal and check again before reinstalling anything.
3. **Looking for a prescribed editor or extension.** This stub names only "an editor". Hunting for a named extension pack wastes the lesson; the requirement is a working editor that opens the folder.
4. **Memorising generated file names instead of listing your folder.** Template output is what step 3 is for. Record the `.csproj` name your folder holds; a name copied from another machine is a guess wearing a uniform.
5. **Assuming the template's sample answer.** Step 4 checks that the app starts and answers HTTP at all. The exact sample body belongs to your LTS template; record it, do not recite it.
6. **Pulling the PostgreSQL image with no record of the tag.** An unrecorded floating tag is a pin nobody chose. Write the full image reference beside the version your check printed.

## Check your understanding
<!-- bite: 3ace87ce-9180-4ac2-b3d7-0587d94a0b3e -->

Try each one before you open the answer.

1. <!-- q: mcq id="30f2f81a" -->
   This subject's stub pins no .NET version. What does step 1 tell you to install and record?

   - [x] The current LTS SDK, recording the exact version `dotnet --version` prints
   - [ ] The exact version printed in this lesson's code block
   - [ ] The oldest SDK your operating system offers

   <details><summary>Answer</summary>

   The current LTS line, with your own printed version recorded. The lesson prints no version number on purpose: this subject pins none, so your own record is the pin.

   </details>

2. <!-- q: exact id="e9069241" answer="4" -->
   The stub promises the toolchain, an editor and curl, the project, and Docker with the PostgreSQL image, each with a check. How many checked groups is that, counting editor and curl as one group as step 2 does?

   <details><summary>Answer</summary>

   $4$: toolchain, editor-and-curl, project made and run, Docker-and-image — $1 + 1 + 1 + 1 = 4$.

   </details>

3. <!-- q: gap id="08cf54be" answers="dotnet --version" -->
   After installing, the one-command proof for the SDK is `___`.

   <details><summary>Answer</summary>

   `dotnet --version`. It should print a version; "command not found" in a stale terminal is the trap step 1's pitfall names.

   </details>

4. <!-- q: mcq id="31cc10ff" -->
   `dotnet new webapi` finishes. Which record describes your folder correctly?

   - [x] The `.csproj` name and other generated files your folder actually holds, listed in your notes
   - [ ] The exact generated file list printed in this lesson, memorised
   - [ ] Nothing: generated files are the template's business, never to be looked at

   <details><summary>Answer</summary>

   Your folder's actual contents. Generated names are template output on your LTS SDK, so they are recorded from your machine and queued for live verification, not recited.

   </details>

5. <!-- q: open id="ba4a6d58" -->
   `curl --version` prints a version, but `curl -i` against the printed app URL gets a connection refusal. Which step's check failed, and what do you do before touching any code?

   <details><summary>Answer</summary>

   Step 4's run check: the app may not be running in its own terminal, or the port in your curl is not the printed one. Rerun `dotnet run`, copy the URL it prints this time, and curl that. Code is not the suspect yet; nothing of yours is written yet.

   </details>

6. <!-- q: exact id="0d894fb1" answer="0" -->
   Lesson 001 builds how many Mama Put endpoints of its own?

   <details><summary>Answer</summary>

   $0$. This lesson installs and sets up only; the first Mama Put endpoint is [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]]'s work. The template's sample answer checked in step 4 is the template's, not an endpoint of ours.

   </details>

## Check your understanding: worked problems
<!-- bite: 612c8942-e57e-4057-8f59-2b2d34f03cc2 -->

1. <!-- q: exact id="14bb5114" answer="2" -->
   You finished step 1 (SDK checked) and step 2 (editor and curl checked), then stopped for the day. How many of the 4 checked groups are done?

   <details><summary>Answer</summary>

   $1 + 1 = 2$ groups: SDK, then editor and curl. Two remain: the project and Docker.

   </details>

2. <!-- q: exact id="0128b5c1" answer="3" -->
   A learner's step 5 fails because Docker Desktop is not running, after steps 1 to 4 passed. How many groups are checked at that moment?

   <details><summary>Answer</summary>

   $4 - 1 = 3$: SDK, editor-and-curl, and project are checked; only the Docker group failed.

   </details>

3. <!-- q: exact id="dd21291b" answer="0" -->
   How many version numbers — .NET SDK or PostgreSQL image tag — does lesson 001 itself fix by printing a number in the lesson?

   <details><summary>Answer</summary>

   $0$. The lesson installs the current LTS and records the version and image reference your own checks print; the data lessons pin the image in the open when a migration first needs one.

   </details>

4. <!-- q: open id="0531812e" -->
   A classmate insists the lesson must contain a .NET version number and a `postgres:` tag, "like the other subjects". In two or three sentences, what do you answer?

   <details><summary>Answer</summary>

   Some other subjects pin versions; this one pins none, so you install the current LTS and records the printed version and the pulled image reference instead of inventing numbers. When the data lessons need a fixed image, they will pin it in the open, the way Express and Spring Boot pinned theirs.

   </details>

## Practice — independent task
<!-- bite: 0f1120d3-f497-452e-90a5-fa76436325f9 -->

Close every terminal and your editor. Then, from cold, redo the four checks without looking at the steps: both version commands, open the folder, start the app and curl the printed URL, stop it, and the Docker image version. Fix anything that moved since your first pass.

**Done when** all four groups check again from cold, and your notes hold three records — the exact SDK version, the project folder's actual file list, and the full PostgreSQL image reference with its printed version — with zero Mama Put code written.

## Your project so far
<!-- bite: f9e6314b-8115-4012-8182-a0208bb6ec91 -->

```text
mama-put-api/
├── <project>.csproj     ← the one project file dotnet new webapi created (record its exact name)
├── Program.cs           ← the template program; lesson 002 replaces it with Mama Put's first app
└── appsettings.json     ← template configuration, untouched in this batch
```

Plus whatever other files your LTS template added — listed in your step 3 notes, and reconciled against this tree on the first live run. On your computer: the current-LTS .NET SDK (exact version recorded), your editor, curl, and Docker with the PostgreSQL image.

## Tradeoffs, limits and extensions
<!-- bite: e0c1e93a-8791-414c-9b20-d68d38fb037d -->

Recording your own LTS version instead of printing a pinned one costs uniformity: two learners may sit on different LTS patches, and a template difference between them is discovered at step 3, not prevented. The alternative — this author inventing a version number no local SDK confirmed — would be uniform and wrong. The data lessons repay the debt by pinning the PostgreSQL image in the open when the first migration needs one.

## Before moving on
<!-- bite: 77c44afa-05c7-48e5-8f9d-b4da2a42d3d4 -->

**Done when** `dotnet --version` printed a recorded version, curl printed a version, the template app started and answered HTTP on its printed URL, and the PostgreSQL image printed its version — the count at $4$ of $4$.

**Next:** [[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|002 — ASP.NET Core and the Pipeline]]. The kitchen is ready, and the template's program is about to be replaced by one endpoint of ours, so you can see the two phases every ASP.NET Core program is built from.

## Related
<!-- bite: f708938c-a7ae-4afb-b7cc-56b05bb8f5ea -->

- [[backend/frameworks/aspnet-core/01-getting-set-up/000-introduction|000 — Introduction to ASP.NET Core]] — what this subject is and what to have ready
- [[languages/07-csharp/index|the C# course]] — the language the toolchain compiles
- [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|Installing and Setting Up Express]] — the same four-check shape with Node 24 LTS pinned, for contrast

## About this lesson
<!-- bite: 641dce43-da38-47f3-9524-338072472d26 -->

- **Not run yet:** the lab hasn't been run — no .NET SDK exists on the authoring machine (`dotnet --version`: command not found), and nothing was installed, pulled or restored while writing, so the install sources, template output, printed URL, greeting and version lines here are what they should print, not what they printed. The first check for every shape is LIVE entry 167 in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`, checks first: SDK and template verification, then the first compile.
- **Level:** Beginner. Part of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: installing and setting up only, project folder ready for 002.
- **Pin handling, stated plainly:** the stub and index pin no .NET version, no editor, no template flag beyond `dotnet new webapi`, and no PostgreSQL image tag, so this lesson pins none either. It installs "the current LTS" and records three things from the learner's own machine: the SDK version line, the generated folder contents, and the pulled image reference. The numbers it does assert — 4 checked groups — are modelled in `scripts/diagrams/aspnet_batch1.py`, asserted before drawing.
- **Sources:** this lesson's stub and the subject index (the four checked pieces, the `mama-put-api` name, the `dotnet new webapi` template named in the index's honest note), [[backend/frameworks/aspnet-core/01-getting-set-up/000-introduction|lesson 000]], and the Express and Spring Boot 001 shapes for the check-per-piece structure.
