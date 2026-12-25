# Course Standard — From Reading to Independent Work

The goal is not to make notes sound academic. It is to make them teach: **explain the idea, show how it works, then help the learner do it without copying.** A sequence of topic summaries is not yet a self-study course.

This is the standard for new and revised **teaching lessons**, not a claim that the whole vault already meets it. Lookup references, interview banks, project journals, and personal reflections keep their own shapes. `[reference]` still means read-from-sources rather than learned through the author's own production experience; a tested example does not erase that distinction.

## Who we write for

Decided 2026-12-22. The reader is a **high school student or a lay man**. The lessons should
turn "a lay man" into "an erudite": start in the language they already understand, and bring in
the jargon one step at a time.

1. **What we assume:** JSS3 maths and English, and nothing technical. The reader can read,
   understand, and do basic maths. Everything after that is taught, including indices and
   logarithms.
2. **A lesson may say "read this first".** An advanced lesson doesn't start from zero. It
   links the exact lessons it needs in "Before you start". Anything above JSS3 that isn't
   linked there must be explained in the lesson itself.
3. **A lesson that introduces a new idea gives its standard definition**, the one an exam
   would accept, in a bold quote: `> **…**`. Simple words come before it, and every hard word
   in it is explained after. Worked and practice lessons don't need one. (This is not the bold
   line under the title, which every lesson has.)
4. **Old lessons are converted subject by subject**, starting with the subjects the author is
   studying now.

Three tests for a finished lesson: could a JSS3 student follow it, given only what it links?
Would its definitions earn the marks in a university exam? Did the reader *do* something?

## University / high-school course feel

A good course note — whether university or high school — does not just list facts. It gives **definitions, comprehensive explanations, worked examples, and the reason something is defined that way.** The reader should finish a section able to explain the concept in their own words and apply it to a new problem, not just recognise the heading.

- Define terms before using them, and keep the definition local to the section where it first matters.
- Explain the _why_ behind each definition or rule, not just the _what_. If a definition has a common alternative, say why this one is chosen and when the alternative appears.
- Work every method you can calculate with **3 to 5 full worked examples**, each tracing the mechanism step by step (see [Worked examples](#4-give-complete-worked-examples)). Full means every line of working, not a name-drop.
- Teach the core idea before advanced applications; advanced material is core too and comes later in the sequence (split into more lessons if needed), never labelled optional.
- Acknowledge limitations, edge cases, and common mistakes explicitly rather than burying them in a short "gotchas" line.

This does not mean every note becomes a textbook chapter. A 10-minute pattern note can still be complete if it motivates the pattern, defines the terms, walks through full examples, and gives the learner a task they cannot complete by skimming.

## A subject must do three things at once

Added 2026-12-15 at the author's request. His words: he wants subjects "that good" — beast/chad/boss level, "so professional" — subjects that "cover a lot of topics so it can act as a reference, while still being easy enough to follow (the whole idea of the vault), while still making you an absolute god in the subject… that you can explain to even an ant (an overamplification but you get)". Operationalised, a finished subject keeps **three promises at the same time**:

1. **Reference-complete.** It covers the subject's topics broadly and deeply enough to look anything up in afterwards — including the runtime behaviour and the caveats, taught first-class (JavaScript's event loop is the type specimen: not a sidebar, a centrepiece lesson with traces you can re-run). Breadth is never bought by name-dropping: a topic is either taught with worked examples, or honestly marked as reference-only or as a named gap in the index. A subject that only covers the friendly path is a tutorial, not a reference.
2. **Beginner-followable.** A determined beginner who holds only the stated prerequisites can walk it top to bottom in strict building order without guessing: plain definition first, everyday picture, terms defined before use, one operation per line, every complete example run before it is printed. Depth is never bought by skipping the on-ramp — the advanced material sits in marked extensions and later lessons, reachable in order, never required to survive lesson 03.
3. **Mastery — predict it, explain it, build with it.** The finish line is the learner who can predict an unfamiliar output before running it, explain *why* in plain words simple enough for anyone (the author's "explain to an ant" test, kept in his wording as the standard's shorthand for teach-it-plainly), spot the traps unaided, and build the real thing without copying. Lessons carry the teaching; the subject carries the reps — practice tasks with a Done-when, a project spine carried through every lesson ending in a capstone and a real artifact ([Hands-on by default](#8-hands-on-by-default-the-learner-does-the-thing)), and an interview bank where the subject has one. Where a layer does not exist yet, the index says so plainly (`[reference]`, named gaps) — finished-looking is not finished.

The tension between the three is the craft: coverage tempts density, density loses beginners, and easy wins too cheaply don't survive contact with a real problem. When a lesson must choose, it chooses order — followable first, reference-depth grown in strict building order, mastery proven by reps — and says what it deferred and where it lives.

## What to borrow from data structures

The strongest patterns in [[dsa/02-data-structures/01-arrays|arrays]], [[dsa/02-data-structures/02-dynamic-arrays|dynamic arrays]], and [[dsa/02-data-structures/03-hash-maps|hash maps]] are:

- Motivation before machinery: what problem does this solve?
- Plain-English definitions before a wall of terminology.
- Small diagrams with concrete values, not only abstractions.
- Operations broken into visible steps.
- Tradeoffs and questions that expose misunderstandings.

Borrow the teaching moves, not every heading or claim. The source lessons are inspiration, not a correctness oracle. Constant-time work is not literally instantaneous; memory layout depends on the language and representation; average-case behaviour needs assumptions.

The next improvement is **independent implementation**. A learner should not have to invent the setup, inputs, expected behaviour, and practice task after reading the explanation.

## The learning sequence

### 1. Set a clear starting point

State the prerequisites as things the learner can already do, with a small number of direct links. Define unfamiliar terms locally; do not send the reader through six other notes to understand the opening paragraph.

Give two to four observable outcomes. “Understand BFS” is vague. “Trace its queue, implement it, and explain why the returned path uses the fewest edges” is testable.

Name the artifact: a working function, a proof, a circuit measurement, a query plan, a design with justified tradeoffs. State tools and versions where relevant. Do not promise “zero prior background” for an intermediate lesson.

### 2. Open with the everyday picture, then a problem worth solving

Right after the `## What <thing> is` intro (see [Opening order](#opening-order-what-it-is-comes-first)), every lesson gives **an everyday picture**, in a section called "Think of it like this": the whole idea explained in a few sentences a twelve-year-old could follow, using something from everyday life (a toolbox, a queue at a shop, a library card index). It comes before the definitions and before any code. Then say where the picture stops matching the real mechanism — an analogy left unchecked teaches the wrong edge cases. See [Writing conventions](#the-everyday-picture-comes-first).

After the everyday picture, use one concrete situation and show why the simpler approach is insufficient.

A short motivating example is enough. Three production name-drops are not a substitute for a problem the reader can work through.

### 3. Build the mechanism one step at a time

Introduce terms when they become necessary. Use a small glossary when several new terms arrive together; do not force a glossary onto a lesson with no new vocabulary.

Use one running example where possible:

1. Show its initial state.
2. Perform one operation.
3. Show what changed and what stayed true.
4. Explain why the next step follows.
5. Pause for a prediction before revealing the result.

Define symbols before equations. Write all maths as formatted maths, never as plain text: $P_b$, $n^2$, $x_{\max}$, $\Theta(n \log n)$, not `P_b`, n^2, x_max or Θ(n log n) typed out. That goes for single symbols in a sentence, table cells, headings, quiz options and answers too (EruditeMe renders `$…$` in all of them). Use `$…$`, never `\(…\)`, which neither Quartz nor EruditeMe renders. Image alt text is the one exception, because it can't hold maths. `python3 scripts/plain-maths.py <subject>` lists any plain-text maths left. For code, explain decisions, boundaries, and state transitions rather than commenting `i += 1` as “increment i”. Include the invariant or correctness argument at the level the lesson requires.

### 4. Give complete worked examples

**Every subject: any method the learner can calculate gets 3 to 5 full worked examples, not one.** One example teaches the learner to copy; several, each a different case, teach them the method. This came from the author studying for exams by working problems: one example never made him confident. It applies to every subject with numbers in it (maths, ML, graphics, control, circuits, algorithms, finance), not just the maths subject.

- **Each example is a different case**, with fresh numbers: the plain case first, then the cases where learners slip, such as a negative or falling value, a parameter that changes the answer (K = 1 against K = 3), more dimensions or features, a tie, a rounding half, an edge case or a result below zero.
- **Formula first, then the values.** Wherever a formula is used (worked examples and quiz answers alike), lay it out in this order, never as one bare "plug in and solve" line:
  1. **The formula**, written out.
  2. **What we know**: each parameter and its value. **What we want**: the unknown written as an equation with a question mark, such as $Entropy(S) = ?$.
  3. **Rearrange** if the unknown is not already the subject: one operation per line, with a note saying what to do to both sides next, nothing skipped (see [Show the smallest possible next step: one operation per line](#show-the-smallest-possible-next-step-one-operation-per-line)).
  4. **The formula** again, in the form we will use.
  5. **Put in the values**, then work it to the answer.

  **The equation is always the first line of the working block (his rule, 2026-12-24).** Every block of working starts with the equation itself, such as $\text{Total} = \text{paid} + (\text{running} \times \text{years}) - \text{salvage}$, and the line with the numbers comes under it. This holds even when the formula was written a few lines above, and it holds again for each option, case or repeat (option A and option B each start with it). Long names can be shortened inside the block so the line fits on the screen.

  **Model page (his pick, 2026-12-26):** `engineering-economics/01-introduction-to-engineering-economics.md`. Lay out working the way it does.

  **Check it:** `python3 scripts/check-working.py <files>` lists every block that breaks this rule or the one-operation rule. Run it on each new lesson and mock.

  A value that has its own formula (such as $P_c = \frac{n_c}{n}$ inside entropy) gets the same treatment as its own step. Added 2026-12-06 at the author's request; ML Decision Trees 1–8 were the first lessons converted.
- **Show every line of working.** Put the numbers in a small table when there are several rows (one row per point, distance or term), and bold the answer.
- **Show the data as a table, where it helps.** Use this when an example works on a set of rows that gets split, filtered or grouped (decision trees, Naive Bayes counts, KNN neighbours, joins in databases and the like). It is not needed for an example that only has a few numbers to put into a formula.
  1. Straight after "What we know / What we want", give the whole set as a table, in its own bite: one row per example (Day, the attribute, Class), mixed in a realistic order, not already sorted into groups.
  2. At each step, show the table for the set that step works on (only the rows of $S_1$, then only the rows of $S_2$), and read the counts off it in words: "4 rows: 3 Yes and 1 No".
  3. Before the final formula, a summary table with one row per set (rows, counts, weight, the value found), so every number going into the formula is in front of the learner.
  4. In the question, name each group in words: "$S_1$ (when Windy = Yes, we have 3 Yes, 1 No)", not the shorthand "(Windy = Yes: 3 Yes, 1 No)".

  Added 2026-12-06 at the author's request; ML Decision Trees 2 (information gain, examples 1–3) was the first lesson converted.
- **Each example gets its own picture**, asserted by the subject's diagram script like every other picture ([Diagrams](#diagrams)). If the worked solution is short, the picture goes in the same bite; if not, it gets a "Seeing example N" bite right after the working (his call, 2026-12-21).
- **One example per `##` section.** Title it `Worked example N: <the case>`, so the learner can see which case each one covers.
- **Teach each tool before an example uses it** (strict building order). If the method needs maths from another subject, link to that lesson as a prerequisite in "Before you start" and recap the formula in one short section. Don't use the formula before it has been taught.
- **The quiz follows the examples.** Lessons with a calculable method end with a `## Check your understanding: worked problems` set of calculations, each with fresh numbers (see [Check your understanding](#check-your-understanding)). Up to 10 questions per lesson is fine when they are calculations.
- Pure-theory lessons with nothing to calculate keep one or two full examples (a traced scenario, a design walked through).
- If a lesson can't hold its examples within about 15 minutes, split it into numbered parts ([When a topic is too big for one lesson](#when-a-topic-is-too-big-for-one-lesson)) rather than cutting examples.

For code lessons, the worked examples are runnable programs. Clearly distinguish **runnable example**, **fragment**, **pseudocode**, and **exercise checks**.

A runnable example includes:

- All imports and definitions, a small input fixture, and any required dependencies.
- A filename and exact command, with the working directory explained.
- Expected output or assertions; describe nondeterminism rather than promising an exact order.
- Error and boundary cases relevant to the mechanism.
- Safety boundaries and cleanup for files, databases, cloud resources, or hardware.

Prefer local, bounded experiments without paid services or credentials. Never require destructive operations on a live system. Label simplified teaching models and state what they deliberately omit.

**Fake secrets must look fake (added 2026-12-15, after GitHub blocked a push).** Any API key, token, password or signing secret in a lesson, lab, data file or diagram script is a made-up value that is obviously not a key: `demo-signing-secret`, `mama-put-test-key`, `change-me`. Never use a real provider's key format (`sk_test_…`, `sk_live_…`, `whsec_…`, `ghp_…`, `AKIA…`, `xoxb-…`), not even a provider's own published example key. GitHub's push protection matches the shape, not whether the key is real, so a key-shaped placeholder blocks every push until someone allows it by hand. Where a lesson must show what a real key looks like, describe the prefix in words ("Stripe test keys start with `sk_test_`") and keep the rest out. Real keys never go in the vault at all; they live in a gitignored `.env`.

### 5. Gradually remove the help

Use this progression rather than providing only worked solutions:

| Stage       | What the learner does                             | What the note supplies                               |
| ----------- | ------------------------------------------------- | ---------------------------------------------------- |
| Predict     | Trace the next state or output before running     | A small input and a place to compare the result      |
| Reconstruct | Rebuild the core idea with the worked code closed | A contract or diagram, not another full solution     |
| Modify      | Make one guided change                            | A focused hint and an expected observation           |
| Apply       | Implement a new variation independently           | Inputs, outputs, constraints, edge cases, and checks |
| Explain     | Justify correctness and diagnose a failure        | Questions and a completion checklist                 |

Keep hints and answers **after the attempt**, under a clearly labelled heading or in the existing solutions note. Give conceptual explanations and enough debugging guidance for a stuck learner; withholding the finished exercise implementation is not a reason to withhold feedback.

Do not duplicate a course's existing exercise bank. Link the relevant exercise at the point the learner is ready for it. If the existing exercise jumps too far ahead, add a smaller bridge inside the lesson.

**Exercises inside the lesson, not only at the end** (his call, 2026-12-16). A quiz at the end of a lesson is fine, but every lesson that teaches a calculation or a drawing (network diagrams, critical path, PERT, crashing, resource levelling, any formula) also gets **lesson exercises** in its body: right after a worked example, a fresh problem the learner does before moving on, with the answer hidden under a `<details>` Check. When a course gave class exercises or assignments, they go in here, in the lesson that teaches the method, worked in full under the Check. They must not live only in the question bank. The bank links to them instead.

**Learn it in minutes** (his call, 2026-12-16: "Someone that wants to prepare for an exam in minutes can use my website to learn in minutes and pass… not to have excess information and explanation that is not necessary. Not repeating ideas"). The model is a short exam-prep chat: the method as a list, then examples the learner does, each marked. So: say each idea once, cut explanation that the learner doesn't need to do the question, and teach through examples and exercises more than prose. Real exams hand out tables (the Z table, interest tables…), so don't spend a bite listing table values.

**Every calculation lesson has a one-page quick list** (his call, 2026-12-16). One bite, fitting one screen, that holds the whole method: numbered steps with the formulas, then the shortcuts and traps ("$T = T_e$ gives $0.5$", "'late' means $1 -$ the table value"). It is the lesson's statement of the method, placed where the method is first given, and it replaces any separate "the steps" or "the formulas" bite rather than repeating it. Pilot: planning-and-scheduling PERT 2, "PERT on one page".

### 6. Explain limits without interrupting the first pass

Connect the mechanism to actual use after the core model is clear. Advanced applications and operational tuning come after the first implementation, as later core material, not as an optional section.

Discuss complexity where it is useful, with the input size and assumptions defined. Do not force best/average/worst Big-O tables into a history, design, or hardware lesson. For those topics, cost, evidence, constraints, measurement error, and failure modes may be more appropriate.

Separate illustrative values from measured results. A claimed speedup needs the workload, environment, method, and result; otherwise describe what to measure, not what result the learner must obtain.

### 7. End with a demonstrable finish line

A lesson is finished when the learner can explain the idea, trace an unfamiliar input, produce the artifact independently, and check it against the contract. Reading to the bottom is not the finish line.

Point to the next lesson and explain the dependency. Keep a short recap suitable for later lookup so the expanded teaching material remains useful as a knowledge base.

### 8. Hands-on by default: the learner does the thing

The author learns by doing, so **if a subject can be practised, the learner practises it, and by the end of the subject they have done the real thing**. Reading about research isn't the goal; finishing a small piece of research is. The frameworks already work this way: each framework subject builds one production system, the Mama Put API, a step per lesson. Cybersecurity follows one penetration test from start to finish against a target you own.

How to build a subject this way:

1. **At least one project, often several.** A subject needs a concrete default project the lessons demonstrate, so nobody is stuck choosing. Many subjects are better with more than one: machine learning can forecast sales from a table in one project, sort photos in another and train a game-playing agent in a third; DevOps can ship one app and then run a second system on top of it. Each project covers a run of lessons that belong together, and the subject index lists them all. The learner can swap in their own project as long as it has the same steps.
2. **Pick each project for its field, not out of habit.** Mama Put is the backend frameworks' app on purpose: building the same API in Express, Go, Axum and the rest is what lets you compare frameworks. Other subjects pick a project that fits their own field and feels real: a study for research, a penetration test for cybersecurity, a photo classifier or a game agent for machine learning. Reuse an earlier project only where the link teaches something (machine learning's sales forecast is served to the Mama Put API, so the two subjects meet in production). Nigerian settings are welcome; variety is too.
3. **Every lesson moves its project forward.** After the `## What <thing> is` intro and "Think of it like this", give **"Where we stopped"**: a short bite saying the state of the project. Teach the idea, then walk through it as numbered **"Step N"** sections the reader actually carries out on their own project. A "Your project so far" bite shows what exists now: files, folders, a running program, a document with sections filled in. That bite is the learner's map of the whole project at that point, not just a record of this lesson: it lists **every** file and folder that exists by then, with a line saying what each file is for, so nobody finishes a lesson lost about where things live or what a file from lessons ago contains. Write it as a ` ```text ` tree — branch glyphs (`├──`, `└──`, `│`), the file name first on its line, then `← what it is for` — so EruditeMe can render it as a browsable tree: tapping a file shows its line and jumps to the bite that first shows it. A tree written any other way renders as plain text and does not meet this item. The jump is a labelled best-effort finding aid, never a promise: a file the lesson never prints in full (such as one set as Practice) is only ever "mentioned in" a bite, not presented as shown there.
4. **Every practice section ends with "Done when …"**: a concrete, checkable finish line, so the learner knows they've finished and isn't guessing.
5. **The subject ends with the real artifact**: a running service, a finished report of findings, a written paper. The last lessons say how to share it (deploy, publish, present). For a programming-language subject this shape is explicit (his rule, 2026-12-15): **one project spine runs throughout** — every lesson moves the same project forward (item 3), so each new idea is taught on code the learner already owns — **and the subject ends with a capstone**: a larger build, at the end, that assembles everything taught and leaves the filling-in to the learner (item 6). The spine teaches by guided steps; the capstone proves by independent assembly. A language subject with only topic lessons and a starter-code appendix has neither.
6. **Make the reader do, not watch.** Prefer "write your three research questions now" over "here are three research questions". Give templates and examples, but leave the filling-in to the reader.
7. **Theory and practice, both.** Most subjects are both: theory (definitions, worked calculations, derivations, diagrams, reading) and practice (building at least one project). Many are also university courses with exams, such as machine learning (SSG 535), computer graphics (SSG 511) and mechatronics. The project never replaces the theory: those lessons keep their worked problems, hand calculations and exam-style questions, and the subject keeps its question bank, checkpoints and mock exams ([Testing a whole subject](#testing-a-whole-subject-question-bank-checkpoints-and-mock-exams)). The best lessons join the two: work the method by hand on a tiny example (six days of sales, fit learns 71 and −15), then run it on the project's real data and see the same thing at scale. Where there's nothing to build (pure maths, history), the practice is worked problems and quizzes; but check first, because most subjects have something to build, measure or write.

8. **A tool subject starts with an introduction, then installing and setting up** (his rule, 2026-12-15, replacing the 2026-12-09 rule that lesson 01 was installing with no separate introduction). Every subject that teaches one tool on top of a core subject (a framework such as Express or Actix Web on Backend, a database engine on Databases, a game library or engine on Game Development, a language's toolchain) opens with a short `00-introduction` lesson: what the subject is about and what you'll be learning in it — a plain definition of the tool, why it exists, an everyday picture, **the tool's 3–5 key ideas as a plain map (one or two sentences each, no commands, no internals)**, the route through the subject taken from its index, what you'll have made by the end, and what to have ready before lesson 01. It installs nothing and teaches no first topic; it is orientation, roughly 700–1,200 words, with bites, the usual Before/Think/Check/Before-moving-on shape and a short check-your-understanding, and no worked examples are forced into it. 00 is inserted before 01 with no renumbering of the existing lessons, so links and ids do not move. Subjects not yet given a 00 keep their current opening until their turn (tool subjects first); a subject whose 01 already is its introduction counts as introduced and gets no duplicate 00. Lesson 01 then only gets the tool working: what gets installed and why, steps for Windows, macOS and Linux where they differ, which version, the editor or IDE and its extension, a short tour of any editor, a tiny check that it runs ("Done when"), and the project folder ready for lesson 02. Building the project starts in lesson 02, with the tool's most basic real task (Git: the first commits; a framework: the first route), with only as much explanation as that task needs. Title it "Installing and Setting Up <Tool>" or "Installing <what's needed>". The pattern is the game-development subjects (`game-development/engines/godot/01-installing-and-setting-up-godot.md`). Lesson 01 opens with what is being installed and how you will talk to it, in one or two bites, then the setup; it doesn't repeat what the tool is, or the bold line, from 00 (his call, 2026-12-22). Only a subject without a 00 says what the tool is in 01. If the tool's way of thinking is big (Godot's nodes and signals, React's components, Unreal's Actors), it gets its own lesson after setup, taught on the project. **How the tool works inside** (Git's objects and the `.git` folder, a runtime's event loop, an engine's memory layout) is a lesson of its own placed where it first pays off, after the learner has used the tool enough to have something to explain (Git: after Branching), never before setup. **Why this order (decided 2026-12-19 from research, his call):** Pro Git gives a short "What is Git?" before installing but keeps internals for its last chapter; the Rust Book installs first; Godot's docs give a key-concepts overview, then build; Carroll's minimalism studies found real tasks from the start beat explain-first manuals; concrete-then-abstract sequencing and Schwartz & Bransford's "A Time for Telling" find deep explanation sticks best after hands-on experience; Diátaxis keeps tutorials to minimal explanation. So: key ideas in 00, install in 01, real use from 02, internals when they pay off. If setup itself is too long for one sitting, split the setup ("Installing and Setting Up X 1", "… 2"), not the introduction.

**How the project's code and data are kept** (set up with machine learning section 01, 2026-11-29):

1. **The learner builds the code; the vault supplies only the data** (and, for a subject that has stage snapshots, a downloadable copy of the folder to check against afterwards — 6 below). A learner doesn't clone the vault to learn. They type each file from the lessons. So every dataset a lesson uses must be downloadable: put it in `<subject>/data/` with a `README.md` (`lesson: false`) listing each file, what's in it, how it was made and the lesson that first uses it. In the lesson, give the raw GitHub link (`https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/<subject>/data/<file>`) and a one-line download command. If a script makes the data (preferably with a fixed random seed), keep the script in the lesson too, and regenerate the file whenever the script changes.
2. **Teaching data with a known answer.** For a first project, generated data whose hidden rule the lesson states ("+25 plates at weekends, −15 when it rains") lets the learner check that a model found the truth. Move to real, messy data later in the subject.
3. **Every program shown in full is a lab.** The lesson becomes a folder (`NN-name/index.md`) with the files in `labs/<language>/` and a `lab.json`, so `python3 labs/run.py --drift-only` catches a lesson that no longer shows the code that runs. Python labs run with `uv run --no-project --with <packages>`. Lab names are the lesson folder without its number (`python3 labs/run.py the-ml-toolkit`).
4. **The author's working copy lives in `workspace/<project>/`**, a gitignored folder at the vault root, never in `/tmp` (it's RAM on the author's laptop) or a session scratchpad. Installed environments stay there and are reused by the next session, so nothing is downloaded twice.
5. **Write first, run later** (decided 2026-11-29: running labs while writing took too long). Write the lesson and its lab in full, with the outputs the code should print, but don't stop to run it. Then:
   - put this line first under "About this lesson": `- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".`
   - add the lab to the "Labs not run yet" table in `labs/README.md`, with its command and anything it needs (a broker image, a GPU, a local model);
   - say "should" in that lesson's "What you should see" answers where a number could come out differently.

   **When it's run**, correct whatever the run shows to be wrong (code, numbers, claims, pictures and their diagram script), turn "should print" into what it printed, then **delete the "Not run yet" line and the table row**. Only a lesson without that line counts as checked. The drift check (`python3 labs/run.py --drift-only`) needs no running, so do it every time. Numbers in worked examples and pictures are asserted by the subject's diagram script, as everywhere else.
6. **See the whole folder, then download the stage (agreed 2026-12-12; pilot built for Express lessons 001–005).** Typing is still how the code is learned (1 above) — but a learner who has typed twenty files one at a time must never be lost about the whole: at the end of a lesson they can browse the "Your project so far" tree (3 above), see every file that exists at that point and what it is for, jump to the bite that first shows it, and — where the lesson has stage files — read the file's contents as of that lesson and download the whole folder. A downloadable stage must be real files kept in the vault, never reconstructed from the lesson text (fragments, files only set as Practice, and edits described in prose do not add up to a project that runs): each lesson's delta folder holds the complete new version of every file that lesson creates or changes, project-relative, and a stage is those folders overlaid in reading order (a manifest `remove` list deletes paths a lesson removes). Folder-style lessons keep the deltas beside the lesson in `labs/project/`; flat-file subjects (the frameworks) keep a subject-level `project/<stage>/` per lesson plus a `manifest.json` declaring each delta file `embedded` (printed in full in its lesson) or `assembled` (built from fragments, earlier code, or a Practice spec — the manifest notes say why; a stage includes Practice work only where a later lesson's starting point assumes it). The drift check must catch a delta file the lesson no longer shows in full and a stage that disagrees with its lesson's tree (`python3 labs/run.py --drift-only` for `labs/project/` subjects, 3 above; `python3 scripts/project-snapshots.py` for `project/` subjects), and stages must be run — type-checked and exercised — before they are offered (3 and 5 above), so a download never silently disagrees with its lesson; a run that shows a printed fence wrong is fixed in the lesson and the snapshot together. Never put `.env` or any secret in a stage (ship `.env.example` with placeholders only), and never `node_modules/` or `package-lock.json` (npm regenerates both); the app re-excludes them at serve time regardless. App side (EruditeMe FEATURES §19/§20): the tree panel shows the stage file's contents and a download button, and `GET /api/project-zip` serves the zipped stage — both keyed off the manifest, so adding a stage vault-side needs no app change (widen that subject's tracing pattern in `next.config.ts` when its first stage lands). Pilot: Express chapter 02, lessons 001–005 built and run-checked 2026-12-12, extending stage by stage. Until a lesson has stage files, its tree browser (without contents or download) is its stage view and no lesson may claim a download exists.

Every subject index says what the learner will have made by the end, under "By the end you'll be able to".

## Writing conventions

These are not stylistic preferences; each one exists because its absence made a
lesson harder to read.

### Write it the way the author writes

This one comes first because it matters most. The model is the author's own
university notes, [[computer-graphics/01-introduction-to-computer-graphics|Introduction to Computer Graphics]],
which he wrote himself. Lessons written by AI have been too technical and too
disconnected; his are easy to read because of how one idea leads to the next.
Read that lesson before writing or rewriting any other.

1. **Say what it is, straight away.** The first line after the title is a plain
   definition: "Computer graphics is the field of making a computer create, store,
   change and display pictures on a screen, using programming." Level, contents and
   course position go at the end, in "About this lesson".
2. **Each idea hands off to the next.** End a part by saying why the next part is
   needed: "And this is why graphics cares so much about speed. If the picture cannot
   be redrawn fast enough, the loop breaks… That is what leads us into display
   hardware and refresh rate." Open the next part by recalling the earlier one:
   "Remember the feedback loop from lesson 1? The screen is the computer's half of it."
   A reader should never wonder why a section is there.
3. **Carry one example all the way through.** The architect appears for visual
   problem solving (comprehend, conceive, communicate) and comes back for command-based
   versus interactive computing ("move wall 2 meters left"). One example the reader
   already knows beats three new ones.
4. **Describe the idea first, then give its name.** "The computer does not just carry
   out your orders. It extends what you can do… Augmentation is the name for what
   interactive computing does."
5. **Talk to the reader.** Short sentences, everyday examples (dragging a window,
   typing a command in a terminal) before any hardware or maths, and the author's
   Nigerian English warmth where it fits: "it can make you go like ehn? But it's not
   that deep sha…", "Okay!!!!!", "Remember this one:".
6. **Keep the exam line separate.** When a lesson introduces an idea, its standard
   definition gets its own line, after the plain explanation, as a bold quote:
   `> **…**` (see [Who we write for](#who-we-write-for)).
7. **Aim lower than feels natural.** If a sentence needs a term the reader hasn't met,
   the sentence is too early. Lists and comparison tables are for things to memorise,
   after the idea is understood.
8. **When the author gives his own text, use his exact words.** Only add `##`
   headings (taken from his own phrases, so the platform can cut bites) and fix
   clear typos.
9. **No meta statements, and never "the index says".** EruditeMe does not show the
   subject index, so don't write "the index lists/divides/names…" in teaching text.
   Say the actual fact: the parts, when the checkpoints come, what the question bank
   holds. Also cut lines where the lesson talks about itself ("the aim here is to show
   the whole map", "this introduction only showed the map"). Linking the index under
   Related is fine.
10. **The bold opening line is a statement, and it is said once.** It can be a definition,
   but it doesn't have to be: any true, simple sentence about this lesson's thing works
   (his call, 2026-12-22: "The bold statements don't have to be definitions, they have to
   be statements!"). It is never a question. **No two lessons share a bold line**, and an
   installing lesson doesn't repeat what the introduction said: "Elasticsearch runs
   quietly in the background on your computer, and you talk to it by sending it web
   requests." The section after it (usually "What <thing>
   is") must not open by restating the bold line in other words. Put the best
   wording in the bold line, and start the paragraph with what comes next.
   When sources define the thing differently, the bold line gives what they all agree
   on, with no hedging ("there are many definitions…"); the lesson body then shows each
   source's wording and names the shared core (his call, 2026-12-15).
11. **Other names come first in a definition.** When a thing is also known by another
   name, say so straight after naming it, before anything else: "Activity on node (AON),
   also known as the precedence diagramming method (PDM), is…". This applies to the bold
   line and to every entry in a Terms list (his call, 2026-12-16: "if something is aka as
   something else, when defining it, that should be the first thing").

12. **Write like a primary or secondary school teacher** (his call, 2026-12-22: "You write
   notes as if you're writing to someone knowledgeable"). The reader is meeting this for
   the first time. Use simple words and short sentences. No complex English, no notes
   about how the lesson was made, and no term that hasn't been explained (his example: a
   first line that said "built on Lucene" and "inverted indexes" to someone who knew
   neither).
13. **After a technical definition, relax the reader, then unpack it.** Keep the bold line
   simple if you can. When a technical definition has to appear, the very next paragraph
   opens with something playful: "Yh, I know, what am I looking at?" or "Wait, don't
   arrest me; it's not as complicated as it looks…". Then explain every hard word in it,
   one at a time. Change the joke each time, and use it only where something really
   looks scary. Model: `databases/engines/elasticsearch/00-introduction.md`.

### The everyday picture comes first

*Optional when the lesson already opens the way the rule above describes: a lesson
written like Graphics Systems and Display Hardware doesn't need one.*

Before the terms, before the mechanism, explain the whole idea as if to a
twelve-year-old: three to six sentences, one everyday picture, no jargon. It gives
the reader a hook to hang every later detail on, and it is a test for the writer —
if you cannot write the everyday picture, you do not yet understand the topic well
enough to teach it.

End it with **where the analogy stops working**, in one or two sentences. That
sentence is not optional: it is where the reader learns the real mechanism's
edge, instead of carrying the analogy's.

> **Think of it like this.** You're organising a toolbox. By type: all screwdrivers in
> one drawer, all wrenches in another. By job: a "bike box" holding everything
> for the bike. To fix the bike you open four drawers, or grab one box...
>
> **Where the analogy stops working.** A box on a shelf does nothing until you
> plug it in — in software, every feature must be registered with the app somewhere.

Call the section "Think of it like this" so it is easy to find and skip on a re-read.
Don't call it "the kid version" (renamed 2026-12-02): it reads as talking down to the
reader. The section should simply be simple, and the reader will see that for themselves.
In lesson text, refer to it as "the everyday picture" or by its heading.

### Definitions are a numbered list in plain English

Not a table. A table forces definitions into fragments, and a fragment reads as
though the reader already knows the term. Give each one a full sentence, and give
a synonym its own sentence:

> 1. **Vertex**: This is also known as a **node**. This is a point in a graph
>    that can be connected to other points by edges.

Use a heading that says what it is — "Terms used in graphs" — rather than
"Terminology".

### State a result in words before you write the formula

The sentence comes first, the symbols second. The formula is a compression of the
sentence, and a reader who has not yet got the sentence cannot decompress it:

> The handshaking lemma states that in any undirected graph, the sum of all the
> vertex degrees is exactly twice the total number of edges. It is a fundamental
> principle because each edge connects exactly two vertices.
>
> $$\sum_{v \in V} \deg(v) = 2\lvert E\rvert$$

### Show the smallest possible next step: one operation per line

**Added 2026-12-14 at the author's request.** The author does not like how AI usually writes working: a line appears with an addition, a multiplication and a cancellation already done inside it, and the text only tells the reader that those things "were done". The reader still has to invent the missing lines. That is a jump, and jumps are banned. If the next step is an addition, the lesson shows the addition — as its own line, with everything else copied unchanged.

1. **One operation per line.** Each line differs from the line above it by exactly one thing: one addition or subtraction, one multiplication or division by one quantity, one substitution of one symbol or value, opening one bracket, cancelling one term or factor, collecting one pair of like terms. If two operations are needed, write two lines.
2. **Show the operation; do not narrate it after doing it.** Never write "cancelling gives…", "expanding and simplifying…", "solving gives…", or "substituting and cancelling $b$ gives…" *instead of* the lines. Name the operation in plain words **and** show the line it produces. The words alone do not count.
   - **The note says what to do next (his rule, 2026-12-24).** It sits on the right of the line you are about to change, and the line below shows the result. So the equation carries "put the values in", the line with the numbers carries "multiply", and the last line, the answer, carries no note.
3. **Copy everything else unchanged.** If a line adds $2dy$, every other term appears exactly as it was. The reader checks the step by comparing two neighbouring lines, never by replaying mental arithmetic the writer did and threw away.
4. **Arithmetic is working too, and gets the same treatment.** Substitution is one line, each multiplication is one line, each addition or subtraction is one line:

   Bad — four operations hidden in one sentence:

   > Substituting the values and cancelling gives $p_0 = 2dy - dx$. With $dx = 7$ and $dy = 4$, $p_0 = 1$.

   Good — each line changes exactly one thing:

   $$\begin{aligned}
   p_0 &= 2dy - dx &&\text{put the values in} \\
   p_0 &= 2(4) - 7 &&\text{multiply} \\
   p_0 &= 8 - 7 &&\text{subtract} \\
   p_0 &= 1
   \end{aligned}$$

5. **Brackets and like terms are operations too.** Open one bracket on its own line; collect like terms after that, on the next line. Do not expand, collect and cancel in a single jump from one line to the next.
6. **The cover test decides.** Cover every line below the one you are on, and leave its note showing. A reader who knows only what the lesson has already taught — assume a JSS3 reader, not a graduate — must be able to write that next line exactly. If they would have to guess an intermediate line, the step is too big: split it. If you would write the step on paper for a pupil, write it in the lesson.
7. **More lines is better than bigger steps.** This rule applies to all written working: derivations, rearrangements, substitutions, simplifying, arithmetic, and table updates (show the row before and after, with the one change visible). Never compress the steps to fit a bite: a worked solution stays whole in one bite, even if it scrolls, so nobody has to click on to see the rest of its working (his call, 2026-12-21). If the lesson gets too long, split the lesson into parts ([When a topic is too big for one lesson](#when-a-topic-is-too-big-for-one-lesson)), never the working.

This strengthens "one step per line, saying what to do to both sides, nothing skipped" in worked examples: *one step* means *one operation*, shown.

### Every acronym carries its full meaning, on every use

A reader arriving mid-page from a search, or returning weeks later, must be able
to find out what an acronym means without scrolling back. An expansion given once
at the top of a lesson does not serve them.

**You do not write the expansion by hand.** Write the bare acronym in the
markdown, and the `abbreviations` plugin wraps every occurrence in `<abbr>` at
build time, so hovering shows the full meaning. Writing `API (application
programming interface)` at all ~3,100 acronym occurrences in this vault would add
roughly 167 KB of markup and make the notes unpleasant to edit.

**Your one job is to keep the list current — and a script checks it.** If you use an
acronym that is not in `quartz-plugins/abbreviations/glossary.json`, add it. One entry
makes it work everywhere at once, and it appears on the published [[glossary]] page too.
**This covers notation as well as acronyms**: `p50`, `p95`, `p99` and the like are in the
glossary for the same reason. Before a lesson counts as converted, this must report nothing:

```bash
python3 quartz-plugins/abbreviations/check.py path/to/lesson.md
```

Run with no arguments, it checks every lesson the SWE courses link to, and their companions.

**Two places still spell it out in the prose:**

1. **The definition-list entry** that introduces the term, because there the
   expansion *is* the definition: "**DAG (directed acyclic graph)**: The letters
   stand for those three words. It is a directed graph with no directed cycle..."
2. **Anywhere the expansion carries the argument**, where the words themselves are
   doing explanatory work rather than just naming the thing.

**Where the tooltips do and don't appear.** The plugin runs when the site is built, so the
tooltips exist on the **published site** only. Three places don't get them:

- **Headings** — skipped on purpose, because a tooltip inside a heading breaks the table of contents. Avoid acronyms in headings, or spell them out there.
- **Obsidian, and the raw markdown** — no build step, so `SLO` is just "SLO". `glossary.json` is the lookup.
- **Touch devices** — no hover, which is why the [[glossary]] page exists.

A local AI study partner reading the raw files has the same gap; point it at `glossary.json` (the [[tools/openclaw-study-partner/index|study-partner setup]] does).

### The abstract data type comes before the implementation

For any data structure, describe **what it does** before showing **how it is
built**. List the operations with a plain-English line each, saying what the
operation is for and what it costs:

> `adjacent(v, u)` — Returns `true` if there is an edge between `v` and `u`.
> Use it when you have two specific vertices and want to know whether they are
> joined. Cost depends on the representation: $O(1)$ for an adjacency matrix,
> $O(\deg v)$ for an adjacency list.

Code answers "how". The reader needs "what" and "why" first, and cannot reliably
reconstruct either by reading an implementation.

## The lesson shape

Two folders in this vault reached university quality by slightly different routes, and the standard is the union of both, not a choice between them.

`dsa/02-data-structures/` contributes the **visual teaching**: a physical analogy up front, a plain-English terminology table before any jargon is used, ASCII diagrams carrying real numbers rather than abstract letters, an explicit pitfalls list, and self-assessment questions whose answers are hidden behind `<details>` so the reader must attempt first.

`dsa/04-patterns/` contributes the **bridge to independent work**: a difficulty tag, prerequisites stated as things the reader can already do, observable outcomes, a complete runnable artifact with its exact command and expected output, an independent task with a "done when" condition, and answers placed after the attempt.

A lesson meeting this standard has both halves. Explanation without the bridge produces a reader who recognises the heading; the bridge without the explanation produces a reader who cannot start.

Use meaningful topic-specific headings and drop sections that a given topic genuinely does not need. This is a scaffold, not a form to fill in.

```markdown
# Module N: Topic (the one-phrase hook)

**One plain sentence saying what the thing is.** Then one or two everyday sentences on
where the reader has already met it. No level tag, contents summary, course position
or source up here: a reader opening the lesson wants to know what it is first.

## Before you start

Prerequisites as things you can already do, each with one direct link.
"After this lesson you will be able to:" — two to four observable outcomes.
Study route: which sections to read, where to stop and attempt.

## What <thing> is

The first bite. In plain words, what the lesson's thing is and what's coming,
before any analogy or detail.

## Think of it like this

The whole idea in three to six sentences a twelve-year-old could follow, with one
everyday picture. Then: where the analogy stops working.

## 1. Why this exists (real-world motivation)

One concrete situation. Show why the simpler approach is insufficient.

## Terms used in <topic>

A **numbered list**, not a table. One entry per term, written in full sentences
and plain English. Give the synonym its own sentence. Define every term before
the section that uses it, and never define a term using two other undefined ones.

1. **Term**: This is also known as a **synonym**. This is <what it is, in words a
   beginner already has>. <A concrete example.>

## The abstract data type

Before any code: the operations the structure supports, what each one is *for*,
and what it costs. One line of explanation per operation, in plain English.

## 3..N. How it works — step by step

One running example. Show initial state, perform one operation, show what
changed and what stayed true, explain why the next step follows.
Diagrams carry concrete values. Define symbols before equations.
Pause for a prediction before revealing a result.

## Worked example

Complete setup, exact command and working directory, expected output or
measurement, boundary cases, and any safety limits.

## Common pitfalls and traps

The mistakes this topic actually produces, named explicitly.

## Check your understanding

Every lesson ends with this. 3 to 6 questions, each tagged
<!-- q: TYPE id="…" --> so EruditeMe can make it interactive.
A lesson with a method you can calculate adds a second set,
"## Check your understanding: worked problems", of calculations on fresh numbers.
See "End-of-lesson questions" below for the format.

## Flashcards

Optional. 4 to 8 memory cards after the last quiz section. Not a bite; an optional
step after the lesson. See "Flashcards" below for the format.

## Practice — independent task

Inputs, expected behaviour, edge cases, and an explicit "Done when".
Link the course's existing exercise bank instead of duplicating it.

## Tradeoffs, limits and extensions

Assumptions, failure modes, and the deeper material, placed after the entry path rather than mixed into it.

## Before moving on

Demonstrable completion criteria, a short recap for later lookup, and the
next lesson with the dependency named.

## Related

## About this lesson

**Level**, what the lesson covers, where it sits in the course and what to read in
which order, and its sources. Bookkeeping goes last, as in a subject index.
Don't give this lesson's own number ("Lesson 30, part 1 of 2"): EruditeMe counts lessons
itself and shows its number at the top. Write "Part 1 of 2". Elsewhere, write another
lesson's number as a link, `[[path|lesson 02]]`, so the app can show the right one.
```

For a mathematics lesson, substitute a worked derivation and an independent proof or problem for the runnable code. For hardware and physics, substitute a safe bounded setup, a diagram, a predicted measurement with its uncertainty, and what a disagreeing result would mean. The learning sequence stays the same; Python is not a universal requirement.

## End-of-lesson questions

Every lesson ends with questions you answer, not just read. The section is `## Check your understanding`, placed after `## Common pitfalls and traps` and before `## Practice — independent task`, as in the lesson shape above. If a lesson has no Practice or Tradeoffs section, the quiz comes just before `## Before moving on`. EruditeMe turns it into an interactive quiz, showing one question per screen. On the Quartz site it stays a normal numbered list with hidden answers.

There are seven kinds of question:

1. **Multiple choice (`mcq`).** You pick from 2 to 6 options. If more than one option is right, the app says "choose all that apply".
2. **Fixed answer (`exact`).** You type a number or a word, and it is marked right or wrong straight away.
3. **Fill in the gaps (`gap`).** A sentence with one or more blanks written `___`. You type a word into each blank.
4. **Theory (`open`).** You write your answer in your own words, then compare it with the model answer.
5. **Draw on paper (`sketch`).** You draw the graph or shape on paper, then compare it with the answer picture and a short "What to check" list, and mark yourself.
6. **Pixel grid (`grid`).** You click the cells a raster algorithm would light, such as a Bresenham line, a circle octant or the pixels that survive clipping, and the app checks the set.
7. **Points on axes (`points`).** You tap to place points on numbered axes, such as a transformed triangle's corners, clipped end points or de Casteljau points, and each must land within a small distance of the right spot.

Each question is one numbered item. Its first line starts with a marker after `N. `. The question follows, indented, and it can run over several lines, with code or maths in it. The `<details>` block always comes last. It holds the explanation, and for an `open` question it is the model answer.

```markdown
## Check your understanding
<!-- bite: … -->

Try each one before you open the answer.

1. <!-- q: mcq id="3f9a1c27" -->
   K = 3. The three nearest neighbours are setosa, versicolor, versicolor. What does KNN predict?

   - [ ] setosa
   - [x] versicolor
   - [ ] virginica

   <details><summary>Answer</summary>

   Versicolor. Classification is a majority vote, and two of the three are versicolor.

   </details>

2. <!-- q: exact id="b2e04d91" answer="0.5" accept="1/2|half" tolerance="0.01" -->
   …

3. <!-- q: open id="7c1d5e08" -->
   Why is KNN called a lazy learner?

   <details><summary>Answer</summary>

   Model answer…

   </details>
```

The rules:

- **`id`** is 8 hex characters, unique within the lesson. Never change it once the lesson is published, because your saved answers hang on it. Generate one with `python3 -c "import secrets; print(secrets.token_hex(4))"`.
- **`mcq` options** are one task list (`- [ ]` / `- [x]`) between the question and `<details>`. Each option fits on one line. Several `[x]` make the question multi-select.
- **`exact`** compares your answer without caring about capitals, spaces, a full stop at the end, or `−` versus `-`. So `(3, 2)` matches `(3,2)`, and you don't need spacing variants in `accept=`. If both sides are numbers, they are compared as numbers, so 10 and 10.0 match. The app does no maths on fractions or percentages, so list forms like `3/4` or `75%` in `accept=`. `accept="a|b"` lists other answers that also count.
- **Rounded answers use `sigfigs`.** Engineering answers are often given to different numbers of decimal places or significant figures, so for any answer that isn't a whole number or an exact short decimal, write `answer=` at full precision and add `sigfigs="N"`, the fewest significant figures the learner must give. A number is accepted when it has at least N significant figures and is correctly rounded, meaning it is within half a unit of its own last digit from the true value. For example, with `answer="0.909091" sigfigs="2"`, the answers 0.91, 0.909 and 0.9091 pass. 0.9 fails because it has too few figures, and 0.90 fails because it is rounded wrong. Leading zeros don't count as significant figures. Trailing zeros in a whole number can be read either way, so "120" counts as 2 or 3 figures, and it passes if either reading passes. `sigfigs` is a whole number from 1 to 15. On a `gap` it applies to every numeric blank. An answer typed exactly as listed in `answer=` or `accept=` always passes, so `-0.5` in `accept=` passes even with `sigfigs="2"`. The app tells the learner how many figures to give, so don't put that in the question.
- **`tolerance="0.01"`** allows a fixed error instead. If both `sigfigs` and `tolerance` are set, passing either is enough. With neither, a number must be exactly equal, which is right for whole-number answers like 50 or 256.
- **`gap`** writes each blank as `___` (three underscores) in the question. `answers=` gives one answer per blank, in order, separated by `;`. Use `|` inside one blank for other answers that also count: `answers="binary;multiclass|multi-class"`. Each blank is marked like an `exact` answer.
- **`sketch`** has no answer attribute. Its `<details>` holds the answer picture (`![…](images/name.svg)`) and a "What to check" list of the things a correct drawing must show.
- **`grid`** takes `cols` and `rows` (keep cols at 14 or fewer so it fits a phone), `answer` as space-separated `x,y` cells with the origin at the bottom-left, optional `given` cells that start lit and are locked (they must be in `answer`), optional `line="x0,y0 x1,y1"` for a faint guide, and `axes="true"` to number the rows and columns. The lit set must equal `answer` exactly. Compute `answer` with the same code that draws the lesson's diagrams, never by hand.
- **`points`** takes `xmin`, `xmax`, `ymin`, `ymax` (both axes use the same scale, so keep the ranges close to the shape), `step` for grid lines (at most 50 per axis), optional `snap`, `answer` as space-separated `x,y` points (1 to 12, all inside the axes), optional `labels="A',B',C'"` to make the points be placed and marked in that order, `tolerance` in data units (default half the step), optional `ghost` points drawn faintly for reference (such as the shape before a transform), and `polygon="true"` to join the points into a closed shape. If `snap` is set, every answer point must be within `tolerance` of a snap point. Compute the answers with code.
- **Attribute values** always go in double quotes.
- **A question with no marker** counts as `open`, so older lessons still work.
- **A question the app can't mark** also becomes `open`, and EruditeMe shows an author warning. That covers an `mcq` with no `[x]` or outside 2 to 6 options, an `exact` with no `answer=`, a `gap` whose blank count doesn't match its answers, and a missing or duplicate `id`. A blank is exactly three underscores; four or more is not a blank.
- **Every question stands on its own.** EruditeMe shows one question per screen, so a question can't lean on the lesson's tables, an earlier question ("Same data…"), or memory of a worked example. Put every value the learner needs in the question itself: a small markdown table for a dataset, the numbers for a calculation, or the picture (`![…](…svg)`) for "use this tree". Prefer fresh numbers to the lesson's own example, so the learner applies the method instead of recalling the answer.
- **Mix the kinds.** Use `mcq`, `exact` and `gap` for facts, terms and calculations, and `open` for "why" and "explain" questions.
- **Lessons with a method you can calculate must have calculation questions**, in every subject: a `## Check your understanding: worked problems` set where the learner works the method on fresh numbers (a distance, a prediction from a small data table, a score, a probability) and types the result. Recall questions alone don't count. These come on top of the usual quiz, up to about 10 questions per lesson in total.
- **More than 6 questions** get split into two `##` sections, each with its own bite marker, so each quiz takes about 3 to 4 minutes. The second heading is `## Check your understanding:` followed by a subtitle, for example `## Check your understanding: worked problems` for the calculation set in maths-heavy lessons. The colon matters: "Check your understanding of X" is not read as a quiz.
- **Pick `sigfigs` so a wrong value can't round to a right-looking one.** For 0.985 at 2 figures, "1.0" would pass, so ask for 3.

## Flashcards

Flashcards are cards you use to test your memory. You read the front, try to remember the answer, then flip the card to check. A lesson can end with a few of them. They are optional: a lesson without a `## Flashcards` section simply has no cards. The quiz asks you to use the method; flashcards ask you to remember the lesson's terms, formulas and reasons. In the first version you just flip the cards. There are no points, no streak credit and no marking.

**Flashcards is not a bite; it's an optional step after the lesson.** EruditeMe skips the section when it builds bites, so it never counts towards bite totals, course progress or plan pace. Instead the app shows the cards as an optional "Flashcards" step after "Lesson done", and in the full lesson. On the Quartz site they stay a numbered list with hidden answers.

```markdown
## Flashcards
<!-- bite: … -->

1. <!-- card: id="3fa2c9d1" --> What does an index trade for faster reads?

   <details><summary>Answer</summary>

   Slower writes and extra storage: every insert or update must also update the index.

   </details>

2. <!-- card: id="9b07e4a2" --> State the formula for the mean of $n$ numbers.

   <details><summary>Answer</summary>

   $\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i$: add them all up, then divide by how many there are.

   </details>
```

The rules:

- **The heading is exactly `## Flashcards`.** A lesson has at most one, and the heading takes no subtitle.
- **Where it goes.** Put it after the lesson's last "Check your understanding…" section (after `## Check your understanding: worked problems` if the lesson has one) and before Practice or `## Before moving on`. If a lesson has no quiz, put it just before `## Before moving on`.
- **The bite line stays.** `scripts/lesson-ids.py --assign` gives the section a `<!-- bite: … -->` line like any other `##` section. Leave it there; the app ignores it.
- **Each card is one numbered item.** It starts with `N. <!-- card: id="…" -->`, then the front. The back goes in `<details><summary>Answer</summary> … </details>`, the same as an `open` question. Each card has exactly one `<details>`, and it comes last.
- **`id` is required.** It is 8 hex characters, made with the same command as question ids (`python3 -c "import secrets; print(secrets.token_hex(4))"`). It must be unique within the lesson, across both question ids and card ids. Never change it once the lesson is published, because spaced review will remember each card by its id. A card with a missing or duplicate id gets an author warning in EruditeMe. A card with no `<details>` answer also gets a warning, and the app leaves it out.
- **4 to 8 cards per lesson.** That takes about 2 minutes.
- **Short fronts, short backs.** The front is one line: a term to define, a formula to state, or a "why…?". The back is 1 to 3 lines. Maths and pictures are allowed, as everywhere else, and each card fits one screen.
- **Cards test memory; the quiz tests using the method.** Good sources are the lesson's "Terms used" list, its formulas, and the reasons it gives. Don't repeat a quiz question as a card.
- **Every card stands on its own,** like a quiz question. Never write "the example above" or "the same data".

## Diagrams

**Every lesson is illustrated, and every equation is shown as well as written.** The author learns by seeing what he's solving, so pictures aren't decoration here: a lesson without them, or an equation with no picture of what its symbols are, isn't finished. The rule:

1. **Every lesson has pictures**, not just the maths-heavy ones: at least one for the main idea, and one wherever the reader would otherwise draw it themselves (pixel grids, trees, curves, regions, systems, before-and-after transforms).
2. **Every equation block points at a picture** of what it describes, in the same bite or the one right next to it (a "Seeing …" bite just after the equation works well): the system with its symbols labelled, the geometry with its angles and lengths marked, the graph of the function, the vectors drawn as arrows. If you can't draw what an equation is about, explain that in words before the equation.
3. **Every worked example is drawn at its key steps**, not only at the end, so the reader can match each line of working to a picture.
4. **When a lesson is reviewed and has an equation without its picture, adding the picture is part of the fix.**

Keep the vault light and the pictures exact:

- **Generate them from code, never by hand or with an image model.** A subject's diagrams come from its scripts in `scripts/diagrams/` (one per subject, or one per part of a big subject, such as `dsa_structures.py` and `dsa_graphs.py`). Each script runs the same algorithm the lesson teaches, and **asserts the lesson's numbers before it draws**, so a picture can never disagree with the worked example. If the assert fails, the lesson text is wrong: fix the lesson, don't draw the wrong thing. Rerun the script after changing it.
- **Draw a structure step by step when the lesson builds it up.** A tree after each insert, a heap after each push, a distance table after each round: one small picture per step, placed at that step, with the change in that step outlined in orange.
- **No drawings made of text characters.** A picture typed with `│ ─ ╱ ■ →` inside a code block shows as code in the app and on phones. Draw it in the subject's diagram script instead. Pipelines and flows become Graphviz flowcharts (`flowchart()` in `scripts/diagrams/svgkit.py`). Pseudocode and formulas stay as code.
- **SVG, not PNG.** A diagram is a few kilobytes of text and stays sharp at any size. Each one draws its own light background, so it reads in dark mode too.
- **Store them in `<subject>/images/`** and embed them with plain markdown on their own line: `![Alt text that says what the picture shows](../images/name.svg)`. The path is relative to the lesson file, so a lesson one folder deeper (or a folder lesson's `index.md`) needs one more `../`. Name files in lowercase with dashes; a subject with several scripts gives each script its own name prefix, like `ds-` and `graph-`. The alt text is one full sentence describing the picture with its key values, for screen readers and for anyone the image fails to load for. It has no square brackets `[ ]` (use round ones) and no line breaks, because both break the link.
- **Look at every picture before placing it.** Render it with `magick -density 70 name.svg name.png` and check for overlapping labels, cut-off text and cramped layouts.
- **Drawing questions.** Where drawing is the skill (trees, heaps, graphs, recursion trees, timelines, architectures), the lesson's worked-problems quiz gets a `sketch` question with fresh data. Its answer picture comes from the same script.
- **Every model gets the picture of what it models.** When a lesson writes equations for a physical system or a geometry, show the thing the symbols belong to, with each symbol labelled on it: the mechanical system next to its equation of motion, the arm with its link lengths and joint angles next to its kinematics, the block diagram next to its transfer function. A learner who can't see what $l_2$ or $\theta_3$ is can follow the algebra but can't tell what they're solving.
- **Show a conversion as a picture at each stage.** When a lesson turns one representation into another (a mechanical system into its network and then its analogous circuit, a block diagram reduced step by step, a scene before and after a transform), draw every stage side by side or in order, with matching elements in the same colour, so the learner sees which part became which.
- **Some subjects are mostly diagrams.** In control (block diagrams, signal-flow graphs, root locus, Bode plots), computer graphics (transforms, clipping, rasterising), mechatronics (system models, analogous circuits, manipulators), circuits, data structures and AI search (trees, graphs, game trees), drawing *is* the skill. Their lessons carry a picture for nearly every worked step, and their quizzes, checkpoints and mock exams carry drawing questions in proportion to the real exam, including "with the aid of a diagram, explain…" questions. See "Every drawing gets a picture and a checklist" under [Testing a whole subject](#testing-a-whole-subject-question-bank-checkpoints-and-mock-exams).
- **Inside the bite, or its own bite, depending on fit.** If the picture explains that bite and the bite still fits on one screen with it, put it inside, with a sentence saying what to look at. If adding it would make the bite scroll (for example after a full worked table), give it its own small `##` bite right after, such as "Seeing the shallow line on the grid". One picture per bite either way.

## Companion lessons in other languages

A lesson teaches in **one** language — TypeScript for software-engineering topics, Python for data and maths, C for operating systems — so it stays readable. Its **companion** shows the same idea in the vault's other languages: TypeScript/JavaScript, Python, Go, Java, Rust, C, C++ and C#. [[LANGUAGE-COVERAGE|Language coverage]] tracks which lessons have one.

- **Name and place.** A lesson with labs or a companion is a **folder**: its text in `index.md`, the companion in `in-other-languages.md` beside it, and its labs in `labs/<language>/` — for example `backend/04-structuring-a-backend/07-dependency-injection-1/`. A lesson with neither stays a single file. The companion's first lines say `A companion to [[<lesson path>/index|…]]` — that's how the tracker finds it.
- **One section per language, the same shape each time:** the idiomatic way to do it, what the language *changes* about the idea, and one verified example. Write what's different, not a line-by-line translation — if a section would only translate syntax, keep it to a few sentences.
- **Only where the language makes sense.** C and C++ get a section when the idea exists there (memory, concurrency, boundaries, error handling). A web-framework idea in C, or pandas in Rust, gets one sentence saying what's used instead, or nothing.
- **Every example runs.** Each language's code lives in a lab beside the lesson (`<lesson folder>/labs/<language>/`) and is checked by `python3 labs/run.py`. Lab folders aren't published on the site, so link the lab's path to its folder on GitHub: [`<lesson folder>/labs/<language>/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/<lesson folder>/labs/<language>). C# labs run in the .NET SDK container.
- **The full lesson shape still applies** — a short everyday picture, terms, checks and a practice task — but the main lesson holds the explanation; the companion assumes it's been read.

## Subjects, lessons, bites, courses and study plans

The vault and the EruditeMe platform use these five words, and each one means one thing.

1. **Subject**: A subject is a top-level folder such as `backend/` or `computer-graphics/`. It holds everything about one field, deep and complete, in reading order. It is never on a clock. A **subject group** is a folder whose `index.md` has `subject_group: true` in its frontmatter, such as `languages/`, `backend/frameworks/` or `frontend/frameworks/`. It is not a subject itself, and each folder inside it with its own `index.md` is a subject, numbered or not (`languages/01-java/` is the subject "Java", `frontend/frameworks/gsap/` is "GSAP"). A group can sit inside a subject; the outer subject (Frontend, Backend) then leaves out the lessons that belong to the inner ones. `subject: false` in a child's frontmatter holds it back, for example until it has at least three lessons. A subject about a tool is **named after the tool**, with the language in brackets: "Spring Boot (Java Backend)", not "Java Backend". Each tool gets its own subject ("FastAPI (Python Backend)", "Django (Python Backend)"), and each one teaches the whole of its parent subject in that tool's own way rather than sharing a folder with its rivals. Nothing moves on disk.
2. **Lesson**: A lesson is one file or folder inside a subject, such as `computer-graphics/03-line-drawing-and-antialiasing-1.md`. It takes 10–15 minutes and follows the lesson shape above. Lessons are only ever edited in the vault. A file counts as a lesson when its name (or, for a folder lesson, its folder's name) starts with a two- or three-digit number and it holds no numbered files of its own. **Big subjects use part folders with three-digit running numbers:** a subject that could pass 99 lessons (every backend framework since 2026-12-10) puts its lessons in two-digit part folders and numbers them `001`–`999` straight through the subject, never restarting per part, e.g. `backend/frameworks/express/04-who-can-do-what/025-authentication-1.md`. The index links each lesson directly and names each part with a `###` heading, which EruditeMe shows as the section. Part folders need no index of their own. Section indexes, companions, labs, interview banks, question banks and solutions don't count, and `lesson: false` in the frontmatter leaves out anything else. `scripts/lesson-ids.py` applies this rule and gives every lesson an `id`.

**Optional lessons** (added 2026-12-12, at the author's request; definition narrowed 2026-12-22, his words: "The rule for optional is when there's an alternative… In a project we use postgres, but an alternative is mongo… we write pure sql, we could also use prisma, then it is optional"): a lesson is optional only when it is **an alternative** to what the main sequence does (another database, an ORM in place of raw SQL), taken as a detour that rejoins the main sequence after the lesson it forks from. By-hand practice, extra topics and advanced material are not alternatives: they are core and get whole numbers, even when no later lesson depends on them. An optional lesson gets a **letter suffix on the number** — `014a-…`, `014b-…` after lesson 014, before 015. It counts as a lesson like any other (its own id, bites and quiz), its title in the index starts `014a — Optional: …`, and the subject index lists it under an "Optional" heading at the point it forks, so the reading order shows the detour and the way back. The main sequence keeps its numbers: inserting an optional lesson never renumbers anything, because prose across the vault refers to lesson numbers in words and a shift would silently falsify them. A run of optional lessons on one topic (Prisma 1 and 2, say) takes consecutive letters. The first users are the ORM detours in the backend frameworks. **Do You Need an ORM?** is the signpost in front of them, not an alternative, so it is a core lesson in all 21 frameworks, right after Data with PostgreSQL 3 (2026-12-22): **014** in most, **015** in NestJS, Node, Spring Boot, ASP.NET Core and Boost.Beast, **016** in Drogon and **017** in Sockets and epoll, whose lists have extra lessons before it. The ORM lessons themselves are the optional track after it (`014a`–`014d` in Express, net/http, FastAPI, Flask and Axum, `015a`–`015d` in NestJS and Spring Boot): the main track teaches raw SQL, and each optional lesson swaps one data-access choice in behind the same repository interfaces. **The rule applies in every backend framework subject, in one of two shapes** (decided 2026-12-12): nobody meets an ORM before writing SQL by hand and seeing the SQL an ORM generates. In driver-first subjects (Express, NestJS, FastAPI, Flask, Axum, Actix, the Go subjects) the raw-SQL arc is the main track and the ORM is the optional suffix track after it (NestJS's pg lessons are 012–014, its ORM track 015a–015d). In batteries-included subjects where the ORM is the framework's identity (Django, Spring Boot, ASP.NET Core, Drogon) the ORM continues in the main track after the underneath arc (pg, JDBC, Dapper, libpq), with the alternatives and the raw escape hatch as the optional detour. Subjects that share a language arc (Chi and Gin with net/http, Node with Express) link to it rather than duplicating it.
3. **Bite**: A bite is a piece of a lesson that takes about a minute, usually one `##` section with its quiz questions. The platform cuts lessons into bites when it builds, so bites exist only on the platform. A finished bite is what counts towards a streak. A bite should fit on one screen without scrolling. Only go longer when the idea really can't be understood in less. When a `##` section runs past a screen, split it into more `##` sections (for example, one per example pair, one per sub-type), and open each new section with a sentence that says what it is. [Fitting a bite on one screen](#fitting-a-bite-on-one-screen) says how, and what may stay long. Text above a lesson's first `##` and anything under "Before you start" never reaches the app as a bite, so content the learner must see (like a list of the types) needs its own `##` section. The first bite is the intro: a `## What <thing> is` section (right after "Before you start") that says in plain words what the lesson's thing is and what's coming, before any detail. The line under the `# Title` is one bold statement about the lesson's thing, never a question (rule 10). The app shows it in the green bar on top of the first bite. It can be a definition, but it doesn't have to be (his call, 2026-12-22; from 2026-12-15 until then it always had to be a definition). The question hand-off, the way he writes, opens the `## What <thing> is` paragraph instead: recall what the last lesson gave us, then ask about the new thing ("Supervised learning needs someone to write the answers down. But what if nobody did?"). The paragraph then carries on from the bold line without restating it. Inside a lesson, each new term gets the same treatment: its own beat, opened with a question ("Another word always thrown around is deep learning. But what is that?"). When a term taught in an earlier lesson comes back and the reader may have forgotten it, remind them once, where it first matters: "And now we see "entropy" again. In [[Decision Trees 1]] we explained what it was, but just to remind you: entropy is …" (one or two sentences, linking the lesson). Only where it helps, and never twice for the same term in one lesson. His own course wording (definitions, tables) stays word for word: the question goes before it, not in place of it. Run `python3 scripts/long-bites.py <subject>` to list bites that probably scroll and lessons without an intro bite. In a subject or section index, each lesson link shows the lesson's file number, like `[[backend/frameworks/net-http/02-the-core-backend/003-routing|003 — Routing]]`, because EruditeMe takes the lesson title it shows from that link text. Number only links to this subject's own lessons, not links to other subjects.
4. **Course**: A course is a short, ordered list of lessons picked from any subjects, with one promise: "after this, you can do X". It holds no lessons of its own, only links to them, so one lesson can sit in many courses. For example, "Structure a Backend Properly" links six lessons from `backend/` and `concepts/`. A course has no dates and no owner.
5. **Study plan**: A study plan is one person putting one or more courses on their own calendar, with a pace, start date and reason. For example, "4 bites a day, weekdays, from Monday, to explain backend structure in interviews". Study plans are personal: in the vault they live in `learning/`, and on the platform they are a per-user setting.

**Guides and practicals** (his call, 2026-12-24: "Build your own shit should be more like guides… they show you what you should cover… But I think the actual building of these things should be subjects"). `build-your-own-shit/` holds guides: what your version must do, in what order, for any language, with no full code. `practicals/` is a subject group, and each subject in it builds one thing in one language step by step, named `<thing>-in-<language>` (`practicals/dynamically-typed-programming-language-in-go/`). Building the same thing in several languages is wanted, not a duplicate: each version teaches what its own language changes. The reader doesn't have to try the guide first. A build gets its folder only when its lessons are being written, so there are no empty ones. Each guide links to its builds and each build to its guide. Pictures shared by several versions go in `practicals/images/`.

**Stub lessons.** A lesson that is planned but not written yet is a stub: a numbered lesson file whose frontmatter has `status: stub` (and no `kind:`), with only its `# Title`, one bold line "**Not written yet. This lesson will cover …**" and `## About this lesson` saying where it was planned from. It sits at its proper place in the reading order and is listed in the index like any lesson. EruditeMe shows it greyed as "Coming soon": not openable, no bites, left out of progress, pace and streak. Links to it show as plain text. To write it, fill in the lesson and delete the `status: stub` line; its id carries over. `lesson-order.py` and `long-bites.py` skip stubs.

**Guide pages.** A page with `kind: guide` (like the courses in `old-unilag-systems-engineering/`) only lists links to lessons in other subjects. It gets a page id but no bites or quiz, and EruditeMe shows it in its reading view as "Guide · links to lessons".

Older text in the vault says "course index" where it means a **subject** index, and SWE 101–103 are study plans with their courses built in. Both get renamed as files are revised.

## Opening order: what it is comes first

**His rule, 2026-12-15:** a lesson says what its thing is before it says what the thing is like. Every lesson opens in this order:

1. `# Title`, then one bold statement about the thing (see Bite above). The question hand-off opens the `## What <thing> is` section.
2. `## Before you start`: prerequisites and outcomes. It never becomes a bite.
3. **`## What <thing> is`**: the first bite. In plain words, what the lesson's thing is and what's coming.
4. **`## Think of it like this`**: the everyday picture, and where it stops matching.
5. **`## Where we stopped`**, in a hands-on lesson: the state of the project.
6. The teaching, the Step N sections and the rest of the lesson shape.

Never put the analogy, the project state or a terms list before the "What … is" bite.

**The lead is one thing only (his call, 2026-12-15).** The text between `# Title` and the first `##` is the bold one-sentence statement, nothing more (the question hand-off goes in the `## What <thing> is` bite). EruditeMe shows it in the green bar on top of the first bite, so a second paragraph there swells the bar. Everything else about the thing goes in the `## What <thing> is` bite.

**Don't describe the lesson to the reader.** No sentences about the page itself: "This opening lesson installs and runs nothing", "This short lesson is only a map", "This introduction is orientation only", "This introduction routes you through the list honestly", "Lesson 01 is distinct from this introduction". They state the obvious and push the teaching down. Say what the thing *is*, and let the route and "Before you start" show what the lesson does. `python3 scripts/long-bites.py <subject>` prints each lesson's first bite, so a lesson that opens with anything else is easy to find.

## Fitting a bite on one screen

A bite should fit on one phone screen. `python3 scripts/long-bites.py <subject>` lists the bites that probably scroll (LONG), the borderline ones (BORDER), and lessons with too much text above the first `##` (INTRO). When a bite is too long, split it like this:

1. **Cut where the idea pauses.** Good places are a `###` subsection (promote it to `##`), one example or one case. Never cut a worked solution into "continued" bites. Each new section opens with one plain sentence saying what it is.
2. **The bite marker stays with the first part.** The `<!-- bite: … -->` line stays under the heading of the part that keeps the section's opening, so nobody loses progress. New sections get no marker until you run `python3 scripts/lesson-ids.py --assign`, which adds one to each.
3. **Keep the numbering readable.** If the lesson numbers its sections, the later parts keep the same number with a subtitle: `## 3. How it works`, then `## 3. How it works: the delete case`. Don't renumber the rest of the lesson.
4. **Never cut inside** a code block, a table, a derivation or a worked step. A long list of separate items, like a glossary or a list of pitfalls, can be split between items, and the numbering carries on (the second part starts at 7.).
5. **A single code block or table longer than a screen** gets a bite of its own, with one lead-in sentence.
6. **Keep the teaching.** Splitting only adds headings and opening sentences. Every sentence, number and picture stays, in the same order.

Some bites are allowed to stay long:

- **Quiz sections** ("Check your understanding…"). The app shows them as one question per screen.
- **A worked solution** (his call, 2026-12-21). Its working stays in one bite however long it runs, so nobody has to click on to see the rest. Its picture goes in the same bite if the working is short, or in a "Seeing …" bite right after if not.
- **A complete runnable lab program.** It stays whole in one bite, so the program reads as one piece. Its expected output can go in its own bite after it, such as `## Implementation: what it prints`. A lab made of several files can have one bite per file.

## When a topic is too big for one lesson

This is a rule for the whole vault. A topic usually makes one lesson, but when a topic is too big to learn in one 10–15 minute sitting (10–15 bites), split it into numbered parts: **Regression 1, Regression 2, Regression 3**. Don't squeeze it into one long lesson, and don't cut the explanation to make it fit.

1. **When to split: the bite rule (his rule, 2026-12-16).** A lesson has **5 to 19 bites**; aim for 10–15. At **20 bites or more**, split it. Only `##` sections that teach count, so "Before you start", "Before moving on", "Related", "About this lesson", "Flashcards" and the quiz bites ("Check your understanding", "Check your understanding: worked problems") are left out: a quiz can be skipped (his rule, 2026-12-17). **The exception:** if an idea can't be moved to another lesson without breaking it (a derivation or worked example that only makes sense whole), keep it together even past 19, so it can be understood. `python3 scripts/bite-count.py <folder>` lists every lesson over 19. Why 19: a bite takes about a minute, so 19 bites is the most one sitting can hold. Why 20 is where the split happens: 20 is the first count that splits into two parts of at least 5 (15 + 5, or 10 + 10). The minimum of 5 applies to parts made by splitting, so a split never leaves a scrap of 1–4 bites. A short lesson that stands on its own is not merged or padded to reach 5. Also split a lesson under 20 bites if it runs well past 15 minutes some other way: a worked example long enough to need its own sitting, or a hand calculation with many steps. Split before you write if you can already see the topic is that big.
2. **Where to cut** (his call, 2026-12-21). Cut where the topic naturally pauses, at any position, as long as every part has 5–19 bites and one job a learner can finish. 21 bites can become 16 + 5 or 15 + 6; 26 can become 13 + 13 or 19 + 7, whichever lands on a pause. Something too big for two parts becomes three or more (45 bites → 15 + 15 + 15). A long worked example can be its own part ("Decision Trees 3: Play Tennis, Choosing the Root Node", then "Decision Trees 4: Play Tennis, Growing the Branches"). Never cut a derivation or a worked example in the middle of a step.
3. **How to name it.** The topic name, the part number, then a colon and what this part does: `# Decision Trees 5: Gini Impurity and the Weekend Root Node`. Files follow the folder's numbering with the part in the name: `12-decision-trees-5.md`. Every part is a full lesson with its own id, "Before you start", checks and "About this lesson", which says "Part 5 of 8 on decision trees".
4. **How the parts connect.** Each part's "Before you start" names the part before it, and its "Before moving on" hands off to the next with the reason it is needed, the same way each idea hands off to the next inside a lesson. The subject or section index lists every part, with one plain line each.
5. **Keep ids and links.** When an existing lesson is split, the old lesson's `id` goes to the part that keeps most of its content, its sections keep their bite ids, and every link to the old path is updated across the vault in the same change.
6. **Tool subjects: flag during batches, split once at the end (his decision, 2026-12-15).** In a framework or other tool subject that follows a shared numbered list (Express's 97 lessons, the 59-slot React/Next list and the like), the limit is **about 3,300 words** per lesson, because these lessons carry a lot of code (2,400–2,900 words is about 15 minutes). While the subject is still being written in batches, a lesson over the limit is **flagged and left whole**: record its word count in the subject's BUILD-PLAN thread under "Left for his call", and don't split or renumber, because every split shifts the numbers after it. When **every batch of that subject is written**, do **one split-and-renumber pass** over the whole subject, using rules 2–5 above, and renumber once at the end. Express and net/http were done this way. Agents writing batches are told this in their instructions; it isn't a choice to make per batch.

[[machine-learning/06-classical-ml/index|Classical ML]] is the first section built this way: KNN 1–4, Learning Vector Quantization 1–2, Decision Trees 1–8, Naive Bayes 1–4, Bayesian Networks 1–2, Linear Models 1–2, Kernel Machines 1–2, Clustering 1–3, Pattern Recognition 1–3 and Parametric and Non-Parametric Classifiers 1–4. Its long lessons were split in one pass on 2026-12-04, after worked examples were added.

## The course around the lessons

A course index should specify the starting knowledge, dependency-aware reading order, practical stopping points, and a cumulative project or assessment. Mark as optional only lessons that are an alternative to a core lesson (see "Optional lessons"). Numbered filenames alone do not establish prerequisites.

**Strict building order (his rule, 2026-12-01).** Put a subject's lessons in the order where no lesson uses an idea that hasn't been taught yet: basics first ("I don't learn how to do a curve without learning a circle"). Each lesson's `Before you start` names only earlier lessons (or another subject's lesson, linked), and each `Before moving on` ends with **Next:** and the reason the next lesson is needed, so one idea hands off to the next. When the text is fine and only the order is wrong, reorder and renumber rather than rewrite; fix links vault-wide and keep checkpoints covering what comes before them. Computer graphics was the first subject done this way.

### A course index opens with what the subject is

Someone opening a course for the first time has to know what the subject *is* before anything else. Write the index for that reader, not for someone who already knows the field.

1. **Start with one plain sentence that says what the subject is,** in words a beginner already knows. "Computer graphics is drawing pictures on a computer screen with the help of programming." Then two or three sentences on where the reader has already met it in everyday life.
2. **No unexplained terms above the reading list.** "Rasterisation, shading and ray tracing" means nothing yet. Say what the reader will be able to *do*, in plain words, and let the lessons introduce the names.
3. **Each lesson in the reading list gets one plain line** saying what it teaches. Keep jargon out of the line, or explain it there.
4. **Beginner material comes first** in the list, even if it was written later. Say clearly where to start.
5. **Bold sparingly.** When half the page is bold, nothing stands out.
6. **Bookkeeping goes in an "About this course" section at the very end:** word counts, when it was written or extended, the source it was built from, and what's missing. A reader studying the subject doesn't need it first.
7. **Leave out why the course was chosen or how it fits the vault's plans.** "The weakest fit of the five domains in this batch" is a note to the author, not to a learner. Links to related courses go in a short "Related" list, with one plain line each.
8. **Number the lesson links in reading lists** as `NN — Title`, using the lesson's file number (or its folder's number): `[[dsa/02-data-structures/01-arrays|01 — Arrays]]`. EruditeMe shows that link text as the lesson's title, so give each lesson **one** title in every index it appears in, and keep maths code like `$\Omega(n\log n)$` out of it. Links inside a sentence ("see the arrays lesson") keep their wording. Question-bank indexes such as `interview/` and `neetcode-150/` keep their own labels.

The SSG 511 study notes are the model for tone: plain definitions, everyday examples, one idea at a time. [[computer-graphics/index|Computer Graphics]] is the first index rewritten this way.

Revision should preserve useful existing detail, links, and file locations. Fix inaccurate explanations while rewriting, but do not expand the task into unrelated topics. If a lesson becomes too big for one sitting, split it into numbered parts (see [When a topic is too big for one lesson](#when-a-topic-is-too-big-for-one-lesson)) and update every link to it.

## Testing a whole subject: question bank, checkpoints and mock exams

The quiz at the end of each lesson tests one lesson. A subject also tests you across lessons, in three ways:

1. **A question bank** holds extra practice questions for every section, each with a worked solution. You can open it any time and pick any question. It keeps growing.
2. **Checkpoint exams** are 1-hour papers after the sections that end nearest to 25%, 50% and 75% of the subject. Each one covers everything so far, not just the last section.
3. **Mock exams** are 3 to 5 full papers at the end of the subject, each 2 to 3 hours long. They test the subject: the whole of it, in a good university format, not any one course's paper.

All three are pages inside the subject folder.

**Course mock exams are separate (his call, 2026-12-20).** A mock in a course's exam format belongs to that course, not to a subject, whether it is a real past paper or one we write in that format. Every complete past paper we hold becomes a mock, newest first, and then we add 1 or 2 of our own, best 2, to cover the topics those papers missed (his call, 2026-12-24). If only part of a paper is held, its questions stay in the question bank. Where no complete paper is held, we write 3 of our own, in the course's format as far as it is known. Either way it belongs to the course because a course's paper can span several subjects and carries the course's code. It lives beside the course's guide page, as `<guide subject>/<level>/<course code>-mock-exam-N.md` (for example `old-unilag-systems-engineering/500l/ssg-535-mock-exam-1.md`), is listed on that course page under "Whole papers and mock exams" (the `PAPERS` map in `scripts/old_unilag_subtopics.py`), and the subject's `## Test yourself` points to the course page in one line. A course mock keeps the same paper shape and `kind: exam`. Moving a paper never changes its `id`, because attempts are stored against it. They don't need a number in their file name. A field at the top, `kind`, tells EruditeMe what each one is. `scripts/lesson-ids.py` gives each one a page id but no bite ids, because a paper is one item on the platform, not a set of bites. The artificial-intelligence subject was the first to get all three: `question-bank.md`, `checkpoint-1.md` and `mock-exam-1.md`.

### The question bank

A question bank is one page, `<subject>/question-bank.md`, with `kind: reference` at the top:

```markdown
---
id: <uuid>            # lesson-ids.py --assign adds it
kind: reference
---

# <Subject> Question Bank

What it is, how to use it, and where the questions come from.

## 01. <Section name>

One sentence on what the section covers.

### <Short question name> (SSG 503, 2015/16)

→ [[link to the lesson that teaches the method]]

**The question, in bold.**

<details><summary>Solution</summary>

The worked solution.

</details>
```

- **One `##` per section**, in the subject's order, and a `###` per question. The `##` headings are plain headings on the page, not bites.
- **Label where a question came from** in its heading: the paper and year for a past-paper question. Leave the label off for a question written from the lessons.
- **Questions come from four places:**
  - new questions written from the lessons;
  - past papers;
  - other universities' open course materials and textbook exercises, reworded with new numbers and credited in "About this question bank", never copied word for word, because the vault is public;
  - questions written for a checkpoint or mock that didn't make the final paper.
- **EruditeMe shows it as a "reference" row** in the subject list. It has no bites, earns no points and doesn't count towards the streak. The `<details>` solutions show as closed blocks you tap to open.

### Checkpoints and mock exams

A checkpoint is `<subject>/checkpoint-N.md`, a subject mock exam is `<subject>/mock-exam-N.md`, and a course mock exam is `<guide subject>/<level>/<course code>-mock-exam-N.md`. All three use the same paper shape:

```markdown
---
id: <uuid>
kind: checkpoint      # or: exam
minutes: 60           # the time limit
choose: 4             # optional: "answer any four"
---

# <Subject> Checkpoint 1: <Section name>

What it covers and when to take it, then the instructions: how many
questions to answer, the total marks, the time allowed.

## Question 1
<!-- q: mcq id="d5f74fd5" marks="2" -->

A question that needs no parts.

- [ ] option
- [x] option

<details><summary>Solution</summary>

The worked answer.

**Revise:** [[the lesson to go back to]].

</details>

## Question 2

Text and data shared by every part, such as a table, go here,
above the first part.

### (a) <Short name of the part>
<!-- q: exact id="f0531cbb" marks="2" answer="265" -->

The part's question.

<details><summary>Solution</summary> … </details>

## About this checkpoint

Where the questions came from, and the script that checks the numbers.
```

The rules:

- **One `##` per question.** A question with parts has a `### (a)`, `### (b)` … for each part, and each part has its own marker and solution. Text above the first part (a table, a map, a scenario) is shown above all the parts, so any data used by more than one part goes there, never inside one part's text where a later part has to say "the same table". Data only one part uses stays in that part.
- **The markers are the lesson quiz markers** (`mcq`, `exact`, `gap`, `open`, `sketch`, `grid`, `points`, with the same attributes), plus `marks="N"`. A `##` with no marker in it, such as "About this paper", isn't a question.
- **Pick the type by how the marks are earned.** `mcq`, `exact` and `gap` are marked by the app, so use them for facts, terms and single-number answers. A long calculation where the working earns most of the marks is an `open` question. Its worked answer gives the marks for each step, for example "Step 2: H(X) (3 marks)", so you can mark yourself, because an all-or-nothing auto-mark would throw away the method marks. A drawing (a search tree, a game tree, a graph) is a `sketch`, with the answer picture and a "What to check" list.
- **Every drawing gets a picture and a checklist.** The app can't mark a drawing, so the learner compares theirs with the answer. That only works if the solution has the **answer picture**, drawn by a diagram script, and a **"What to check in your drawing"** list: the specific things a correct drawing must show (the boxes, labels, values and arrows that earn the marks), so a rough hand drawing with every point still gets full marks. This applies to `sketch` questions and to `open` questions that ask for a diagram ("with the aid of a diagram, explain…"); those also keep the written model answer. In diagram-heavy subjects (see [Diagrams](#diagrams)), a paper has drawing questions in about the same proportion as the real exam.
- **Every solution ends with a `**Revise:**` line** linking the lesson to go back to. The links sit inside the solution, not above the question, so they don't give hints during the paper.
- **Every question stands on its own**, as in lesson quizzes: put all the data in the question, and use fresh examples rather than the lessons' own.
- **What the EruditeMe parser needs.**
  - The marker, with an 8-hex `id` and a whole-number `marks` from 1 to 100, goes on the first non-blank line under its `###` (or under the `##` for a question with no parts). A `###` with no marker is left out of the paper.
  - `minutes` is between 5 and 600.
  - `choose` is less than the number of questions.
  - **Never change a paper's frontmatter `id`.** Attempts and scores are stored against it, so a new id cuts everyone off from their past scores.
- **Every number is asserted by a script** before it goes in a paper, as with diagrams. The artificial-intelligence subject's scripts are `scripts/diagrams/ai_checkpoints.py` and `scripts/diagrams/ai_question_bank.py`.

**Checkpoints:**

- **When:** after the sections that end nearest to 25%, 50% and 75% of the subject's lessons. Count the lessons in each section to find the points. If the subject is still growing, use the sections that exist and add checkpoints as new sections arrive.
- **Length:** 1 hour, about 15 to 25 questions and 50 to 70 marks. Most should be marked by the app; add a few short `open` and `sketch` questions for the skills that need writing or drawing.
- **Coverage:** everything so far, leaning towards the newest section, with at least one question on every lesson in it.
- **Where it's linked:** as a bullet straight after its section's numbered lesson list in the subject index, so it shows at that point in the lesson list: `- [[<subject>/checkpoint-1|Checkpoint 1: Foundations]]: a 1-hour test on everything in section 01.`

**Mock exams:**

- **How many:** 3 to 5 per subject. A course has as many as its past papers give, plus our 1 or 2.
- **Format:** a subject mock is a 2- to 3-hour paper that looks like a good university exam on the subject. A course mock follows the course's exam format exactly: the number of questions, "answer any N", marks per question and the time allowed. Every complete past paper held is a mock, newest first, followed by 1 or 2 of ours in the same style (best 2); where none is held, all 3 are ours.
- **Coverage:** the whole subject, mixing calculation, drawing and theory questions as the real exam does.
- **Where it's linked:** a subject mock is a bullet in a `## Test yourself` section of the subject index, after the section lists, together with the question bank and a line about the checkpoints. A course mock is listed on its course page, and `## Test yourself` has one line pointing there.
- **On EruditeMe (his call, 2026-12-23):** a course made from a course page shows its mocks after the last lesson, then its question banks. A course mock is never linked from the guide's own `index.md`, because the app then lists it beside the courses.
- **Checkpoints on a course page:** add a subject's checkpoint to the course's `PAPERS` list when the course covers at least 80% of the lessons it tests (leave out the `00` introduction when counting). The app puts it after the last lesson it tests. Below 80% it would ask about things the course never taught, so that course needs its own checkpoints.

**How EruditeMe runs a paper** (built 2026-11-26; the full rules are in EruditeMe's SPEC.md):

- **In the subject list:** a paper is one row with a paper icon, at the spot where the index links it. The question bank is a row with a book icon, labelled "Practice · no timer, no points".
- **While you sit it:** a countdown runs from `minutes`, and your answers save as you go. You can pause a checkpoint but not a mock exam. A paper handed in more than 2 minutes after time runs out is flagged "over time".
- **Marking:** the worked answers appear only after you hand in. Questions the app marks (`mcq`, `exact`, `gap`, `grid`, `points`) get full marks or 0. You mark your `open` and `sketch` answers yourself, from 0 up to their marks. With `choose`, your best N questions count.
- **Points and streak:** handing in counts as a day for the streak. Your first marked attempt earns 50 points for a mock exam or 25 for a checkpoint. You can retake a paper, and your best score is kept.

## Interviews: interview banks and mock interviews

An interview question is asked out loud, and you answer it in your own words. No single answer is right, but a good interviewer listens for certain points. So an interview question carries a **checklist** of those points. You answer, then tick the points you hit, and the ticks are your score. After the main question comes **one follow-up question**, the way a real interviewer pushes on your answer.

A subject can have exams, interviews, or both. Pick by what the learner is preparing for:

1. **University subjects** (AI, ML, mechatronics, computer graphics and the like) have exams: a question bank, checkpoints and mock exams, as above.
2. **Engineering subjects** (backend, frontend, databases, DevOps, architecture and the like) have interviews: an interview bank, and mock interviews in place of checkpoints and mock exams.
3. **Subjects tested both ways** (DSA, for example) have both.

Nothing in the subject index records the choice. The subject shows whichever papers it has.

### The interview bank

An interview bank is one page, `<subject>/interview/index.md` or a few pages in that folder, each with `kind: interview-bank` at the top. Every question in it has an `interview` marker. You can open the bank any time, answer any question, and the checklist appears straight after you answer. Practice from the bank has no timer.

```markdown
---
id: <uuid>
kind: interview-bank
---

# <Subject> Interview Questions: <Theme>

What the page covers, in a plain sentence or two.

## <Group name, such as "Production debugging">

### <Short question name>
<!-- q: interview id="a1b2c3d4" level="intermediate" hot="1" -->

The question, worded the way an interviewer would ask it.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- One point the interviewer listens for, in a full sentence.
- Another point.
- Another point.

**Follow-up:** The follow-up question, worded as a question?

**Detail worth adding:** The answer to the follow-up: what shows you understand it rather than having memorised it.

**Revise:** [[the lesson to go back to]].

</details>
```

The rules:

- **The marker:** `<!-- q: interview id="…" level="…" hot="…" -->` goes on the first non-blank line under the question's `###`.
  - `id` is 8 hex characters, unique in the page. Never change it once it's published.
  - `level` is `beginner`, `intermediate` or `advanced`: how much the question assumes you already know.
  - `hot` is `0`, `1` or `2`: how often the question comes up. `2` means build your preparation around it.
  - A question has no `marks`. The app counts them: one mark per checklist point, plus one for the follow-up.
- **The heading is just the question's name.** No `Q1.`, no `[Beginner]` and no 🔥: the marker carries the level and how often it's asked, and the app shows its own badge.
- **"Strong answer covers" is a bullet list, one point per bullet,** usually 3 to 7 points. Each bullet is one thing you could say or leave out, so a tick means something. A paragraph can't be ticked, so the app shows prose as a single point.
- **Every question has exactly one `**Follow-up:**`, written as a question.** "Detail worth adding" is the answer to it. You answer the main question, lock it, and the follow-up appears.
- **`**Revise:**` ends the answer**, inside `<details>`, as in papers.
- **"Correct" in practice** means ticking at least 70% of the checklist points.
- **Check it:** `python3 scripts/check-interviews.py <subject>` checks the page ids, the markers, the four labels and the 3–7 bullets. Backend's two pages (`backend/interview/`) were the first in this format.

### Mock interviews

A mock interview is a paper with `format: interview` added to its frontmatter. Every question in it uses the `interview` marker.

- **A screen** is `kind: checkpoint`, about 30 minutes and 5 to 8 questions. It goes where a checkpoint would go in the subject index.
- **A full loop** is `kind: exam`, 60 to 120 minutes. It mixes the screen, a deep dive into one area, a system design question and "tell me about a project you built". It goes in `## Test yourself`.
- **Pace:** an optional `pace="4"` on a marker gives a per-question hint in minutes. Only the round timer is enforced.
- **While you sit it:** you go forward only, and each answer locks when you move on. The follow-up appears after you lock the main answer. The checklists appear at the end, when you mark yourself, as in a real interview with no feedback mid-loop.
- **Points and streak** are the same as for papers: 25 for your first marked screen, 50 for your first full loop.
- A mock may reuse a bank question with the same `id`. Ids only need to be unique within one page.

### Interviews for private projects

The project notes in the private repo use the same interview banks and mock interviews, and EruditeMe shows them only under `/private`. Every bank and mock there needs a frontmatter `id` (a uuid), because the app stores attempts against that id and never against the path, which holds client and employer names. Private attempts get points and streak credit like public ones. A deep-dive mock across several projects is written by hand as one paper.

## Review checklist

- [ ] The prerequisites and outcomes are explicit and realistic.
- [ ] A JSS3 student could follow it with only the lessons linked in "Before you start". A new idea has its standard definition in a bold quote, with every hard word explained.
- [ ] Every command block can be copied and run whole. Commands meant for different times ("stop it tonight", "start it tomorrow") are in separate blocks.
- [ ] The lesson has 5–19 bites and fits one 10–15 minute sitting (`scripts/bite-count.py`); a bigger topic is split into numbered parts (Topic 1, Topic 2…) that each hand off to the next.
- [ ] A course index opens with a plain sentence saying what the subject is, and keeps word counts and build history at the end.
- [ ] The lesson reads like the author's own notes ("Write it the way the author writes"): each part ends by leading into the next, one example runs through, ideas come before their names.
- [ ] A lesson opens with a plain sentence saying what the thing is. Its level, contents summary, course position and sources are in "About this lesson" at the end.
- [ ] An everyday picture opens the lesson, and says where its analogy stops working.
- [ ] Definitions are a numbered list in plain full sentences, not a table.
- [ ] Every result is stated in words before its formula appears.
- [ ] Every acronym and notation such as `p99` is in `glossary.json` — `check.py` reports nothing for the lesson.
- [ ] For a data structure, the abstract data type and its operations come before any code.
- [ ] The running example teaches the steps between intuition and formalism.
- [ ] The learner can execute the worked example without guessing missing setup.
- [ ] At least one task requires prediction and one requires independent work.
- [ ] Checks cover meaningful boundaries and explain what success means.
- [ ] Hints/answers are separate from the attempt; existing practice is linked locally.
- [ ] Claims distinguish the model, implementation details, assumptions, and evidence.
- [ ] Experiments are safe, bounded, and labelled with any unverified requirements.
- [ ] Core and advanced material have a clear reading route.
- [ ] Existing useful links still resolve; runnable examples were checked where possible.
- [ ] The first bite is a `## What <thing> is` intro, then "Think of it like this", then (in a hands-on lesson) "Where we stopped" — never the analogy or the project state first; and the line under the title is one **bold statement**, never a question, not shared with any other lesson; the question that hands off from the last lesson opens the `## What <thing> is` paragraph, which must not restate the bold line (rule 10). The words are simple enough for a school pupil, and any technical definition is followed by a playful line and unpacked (rules 12 and 13).
- [ ] Every bite fits one screen (`python3 scripts/long-bites.py <subject>`), apart from quizzes and whole lab programs.
- [ ] Every new `##` section has a bite id (`python3 scripts/lesson-ids.py --assign`, then `python3 scripts/lesson-ids.py` reports 0 problems).
- [ ] Every method the learner can calculate has 3 to 5 worked examples, each a different case with every line of working and its own asserted picture.
- [ ] Every line of working changes exactly one operation from the line above it, shown on the page — never an addition, multiplication and cancellation done invisibly and only narrated afterwards ("Show the smallest possible next step: one operation per line"; the cover test passes).
- [ ] Every block of working starts with the equation, and each note on the right says what to do next, so the answer line has none.
- [ ] The lesson ends with a tagged quiz whose questions each stand on their own, and a lesson with a calculable method has a worked-problems set of calculations.
- [ ] All maths is formatted, not plain text like `P_b` or n^2 (`python3 scripts/plain-maths.py <subject>` reports 0).
- [ ] The lesson has pictures, and every equation block has a picture of what it describes (the system, geometry, graph or vectors, with its symbols labelled).
- [ ] No drawings made of text characters; every picture comes from a diagram script and its alt text has no square brackets.
- [ ] The lesson's link in its index reads `NN — Title`.

For a whole subject, once its lessons are written:

- [ ] It has a `question-bank.md` (`kind: reference`) with a `##` for every section.
- [ ] It has checkpoints after the sections nearest 25%, 50% and 75%, each linked as a bullet after its section's lesson list.
- [ ] It has 3 to 5 subject mock exams that test the whole subject, linked in `## Test yourself`. Exam-format mocks for a course (real past papers or ones we write in that format) sit with the course, and `## Test yourself` points to them.
- [ ] Every paper question has `marks=`, a solution ending in a **Revise:** link, and numbers asserted by a script. Every question that asks for a drawing has the answer picture and a "What to check" list.
- [ ] `python3 scripts/check-papers.py <subject>` reports 0 problems. It checks the markers, unique ids, `minutes`, `choose`, and that "out of N marks" and "all N questions" in the instructions match the paper.
- [ ] `python3 scripts/lesson-ids.py` reports 0 problems.

**Validation is not the same as learning success.** Executed examples establish that the supplied artifacts behave as checked. A real closed-book study attempt establishes whether the explanation provides enough support. Record where the learner gets stuck before repeating the format across a whole domain.

## First pilots and rollout

- [[languages/06-python/06-iterators-generators-and-comprehensions|Python iterators and generators]] — tracing suspended state, then implementing a lazy variation.
- [[databases/09-storage-and-page-layout-1|Database page layout]] — tracing byte offsets, then implementing compaction with stable slots.

These are revised pilots, not a declaration that either full course is converted. [[BUILD-PLAN|The build plan]] tracks the remaining work.
