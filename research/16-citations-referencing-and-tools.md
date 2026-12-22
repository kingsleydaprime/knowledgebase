---
id: 6d6e0a8d-0563-43a9-96a9-13947cefc87a
---

# Citations, Referencing and Tools

A citation is a short pointer in your text to a source you used, and a reference is that source's full details in the list at the end, so any reader can find it.

## Before you start
<!-- bite: cd5fa5bc-c980-4f37-b834-1ca0fb3aa511 -->

Read [[research/15-paper-types-and-writing-styles|Paper Types and Writing Styles]] first, and have `style.md` naming your target's citation style. You need the Zotero library and `my-study` collection from [[research/02-reading-papers|Reading Papers]], and `lit-review.md` with the sources you checked. Plagiarism itself was covered in [[research/10-research-ethics-and-integrity|Research Ethics and Integrity]]; this lesson is the practical side of avoiding it.

After this lesson you will be able to:

1. say when a sentence needs a citation, and cite the original source;
2. paraphrase properly, and know when to quote instead;
3. tell numeric and author-year citation styles apart, and follow the one your venue uses;
4. keep every source in Zotero and export a `.bib` file;
5. let a tool format every citation and the reference list for you, in Markdown with pandoc or in LaTeX.

## What citing is
<!-- bite: 0733708c-0ee6-4d5d-a73d-97a8d525adc1 -->

Every paper stands on others. When you use someone's idea, data, method or words, you say so in two places: a short **citation** where you use it ("[1]" or "(Murphy, 1993)"), and a full **reference** at the end with author, title, where it was published and when.

Citing does three jobs. It gives **credit**, so you're not passing off others' work as yours. It gives **evidence**: a claim with a citation can be checked. And it **places your work** in the field, showing what was known before you and what's new. A reader should be able to follow every citation to its source and find the thing you said was there.

## Where we stopped
<!-- bite: bb5f29b6-c31c-4dba-8ba1-2eb648275311 -->

`paper.md` fits its target's length and sections, and `style.md` names a citation style (IEEE numeric, for the default target). But the citations in `paper.md` are still typed by hand, author and year, as lesson 03 said to do for now. In this lesson every source goes into Zotero, the paper cites them by key, and a tool writes the citations and reference list in exactly the style your venue wants.

## Think of it like this
<!-- bite: 2390f9c0-47cd-4c4d-a4f4-34f66415d9e0 -->

Think of a market receipt. When a trader says "this rice came from Abakaliki mill, bag 23", you can go and check. A citation is that receipt for an idea: it says exactly where something came from, so anyone can trace it.

And just as no trader writes receipts by hand forever, no researcher formats references by hand: a reference manager keeps the records, and prints the receipts in whatever format the venue asks.

**Where the analogy stops working.** A receipt only proves you paid. A citation also makes a promise: that the source really says what you claim it says. So you cite what you've read, not what someone else said a paper says.

## When to cite
<!-- bite: 6b99402b-209b-4be1-8728-58e7ff4fd3b1 -->

Cite whenever a sentence uses something that isn't yours or common knowledge:

1. **A fact or number** you didn't measure: "Lagos gets most of its rain between April and October [2]."
2. **An idea, method or definition** someone else made: "We score forecasts with the hit rate [3]."
3. **Data** you didn't collect, and any **tool** central to the work.
4. **Exact words**, always with quotation marks as well as the citation.

You don't cite **common knowledge** in your field ("rain is measured in millimetres") or **your own new results**. When unsure, cite: a citation too many costs nothing; one missing can cost a lot.

## How to cite well
<!-- bite: 84e18668-8c9b-4e9b-b798-6cce72163d7d -->

1. **Cite the original.** If a textbook says "Murphy showed…", find and cite Murphy, having read the part you're relying on. Citing a source you haven't seen, copied from someone else's reference list, spreads their mistakes.
2. **Cite the claim, not just the name.** Put the citation right after the sentence it supports, not in a heap at the end of the paragraph.
3. **Not too many, not too few.** One or two strong sources per claim beat a string of seven.
4. **Check every reference exists** and says what you claim. Tools, and especially AI tools, invent plausible references; [[research/10-research-ethics-and-integrity|the ethics lesson]] counts an invented reference as misconduct.

## Quote or paraphrase?
<!-- bite: ffdb922c-be75-4e67-9669-a4c6c378babf -->

Most of the time, **paraphrase**: say the idea in your own words and sentence structure, and cite it. Quote only when the exact words matter (a definition, a famous phrase), keep quotes short, and put them in quotation marks.

## Quote or paraphrase: an example
<!-- bite: 74ee4bd9-07c0-4ddb-9a75-2012f0e4d7f6 -->

Here's a passage and three ways to use it:

> *An example source passage, made up for this lesson and cited as [5]:* "A forecast has no intrinsic value. It acquires value through its ability to influence the decisions made by users of the forecast."

1. **Plagiarism (patchwriting):** "A forecast has no value in itself; it gets value through its ability to influence users' decisions." Same structure, a few words swapped, so it's still the author's sentence, even with a citation.
2. **Quote:** As the author puts it, "a forecast has no intrinsic value" [5].
3. **Paraphrase:** A forecast is only worth something if it changes what someone decides to do [5].

**A test for your paraphrase:** close the source, write the idea from memory, then compare. If your sentence follows theirs word by word, start again.

## Two families of citation style
<!-- bite: 20b869f2-05a7-4380-9b9a-637fffaa3c98 -->

There are dozens of citation styles, but most belong to two families:

![One source, Murphy 1993, What is a good forecast?, in two citation styles. IEEE, numeric: the text says [1], and the reference list is numbered in order of first citation, with the initials first, the title in quotation marks, and the year at the end. APA, author-year: the text says (Murphy, 1993), the list is alphabetical by surname, and the year comes straight after the name. The facts are the same; only the order and punctuation change, which is why a reference manager should do it for you](images/rs-two-styles.svg)

1. **Numeric** (IEEE, Vancouver): a number in brackets in the text; the list is numbered in order of first citation. Common in engineering and computer science.
2. **Author-year** (APA, Harvard, Chicago author-date): the author and year in the text; the list is alphabetical. Common in the sciences and social sciences.

The facts are the same in both. Only order and punctuation change, and that's exactly the work a tool should do.

## Reference managers
<!-- bite: 9e90ff40-1cf5-45ce-9adf-acd824e1738e -->

A **reference manager** keeps one record per source (author, title, venue, year, pages, DOI), stores the PDF and your notes, and prints citations in any style.

1. **Zotero** is free and open source, works on every system, and its browser connector saves a paper's details with one click. This subject uses it.
2. **Mendeley** and **EndNote** do similar jobs; many universities pay for EndNote.

The one rule: **a source goes into the manager when you first read it**, not the night before submission. A **DOI** (Digital Object Identifier, a permanent ID like `10.1175/…`) is the most reliable way to add one, because Zotero fetches every detail from it.

## BibTeX files and keys
<!-- bite: 19714133-1ffe-45fe-acf6-87472c37477e -->

A `.bib` file is a plain-text list of references, one entry per source, each with a **citation key**: the short name you use to cite it.

Zotero writes this file for you. LaTeX reads it with BibTeX or BibLaTeX, and pandoc reads it too.

## Two entries from refs.bib
<!-- bite: dadd9728-0bf5-4dba-9f2d-54d65b557b8c -->

Here are two entries for the weather study's related work. The key is the word after `@article{` or `@book{`:

```bibtex
@article{murphy1993,
  author  = {Murphy, Allan H.},
  title   = {What Is a Good Forecast? {An} Essay on the Nature of Goodness in Weather Forecasting},
  journal = {Weather and Forecasting},
  volume  = {8},
  number  = {2},
  pages   = {281--293},
  year    = {1993}
}

@book{jolliffe2012,
  editor    = {Jolliffe, Ian T. and Stephenson, David B.},
  title     = {Forecast Verification: A Practitioner's Guide in Atmospheric Science},
  edition   = {2},
  publisher = {Wiley-Blackwell},
  year      = {2012}
}
```

## From your notes to a formatted paper
<!-- bite: 3b0ab786-f0c7-49a7-b937-6d843d8b24d2 -->

Here's the whole pipeline you'll set up:

![How references get into the paper: the sources checked in lit-review.md go into Zotero, one record each; Zotero exports refs.bib; paper.md cites them with keys like [@murphy1993]; pandoc with citeproc and the IEEE style file turns the keys into numbered citations and builds the reference list in paper.docx](images/rs-citation-pipeline.svg)

In `paper.md` you write `[@murphy1993]` where you cite. **pandoc**, a free document converter, reads the `.bib` file and a **CSL** (Citation Style Language) file that describes the style, then writes `[1]` in the text and the full, numbered reference list at the end. Change the CSL file and the whole paper switches style in one command.

**If your venue wants LaTeX:** use its LaTeX template on **Overleaf** (an online LaTeX editor), upload `refs.bib`, and write `\cite{murphy1993}`. The same keys work.

## Step 1: every source in Zotero
<!-- bite: c961d156-cf09-4917-8ded-7d56a17f1438 -->

Open `lit-review.md` and Zotero's `my-study` collection side by side. For every source the paper cites:

1. If it's missing, add it: Zotero's **magic wand** button ("Add Item by Identifier") takes a DOI or ISBN and fills in everything.
2. If it's there, check the record: authors spelled right, year, venue, volume, pages. Records saved from web pages are often incomplete.
3. Remove anything the paper no longer cites.

**Done when** the number of items in `my-study` equals the number of sources `paper.md` cites, and every record has author, title, venue and year.

## Step 2: export refs.bib
<!-- bite: 1798c4ed-db88-4752-84b7-b780c8bb7233 -->

In Zotero: right-click `my-study` → **Export Collection…** → format **BibTeX** → save as `refs.bib` in your study folder. Open it and look at the keys (the word after `@article{`). Zotero's default keys look like `murphy_what_1993`.

For keys that don't change when you edit a record, install the free **Better BibTeX** add-on for Zotero; it can also keep `refs.bib` updated automatically.

**Done when** `refs.bib` has one entry per source, and you've written each key next to its source in `lit-review.md`.

## Step 3: cite by key
<!-- bite: 2a954744-71a1-4ddb-8658-e761fd8ba0ad -->

In `paper.md`, replace every hand-typed citation with its key in square brackets:

```markdown
Forecast quality has several sides, and accuracy is only one [@murphy1993].
We score rain forecasts with the hit rate [@jolliffe2012, ch. 3].
```

Then under `## References`, replace the hand-typed list with an empty block where pandoc will put the list:

```markdown
## References

::: {#refs}
:::
```

**Citation audit:** read every sentence of Introduction, Related work and Discussion, and ask: is this a fact, idea or number that isn't mine or common knowledge? If yes and it has no key, add one, or cut the claim.

**Done when** `grep -c "@" paper.md` counts your citations, and no sentence in your audit was left without a source.

## Step 4: let the tool format it
<!-- bite: 09643c28-c5a4-4bf4-a429-5d20989b4c51 -->

Install pandoc (pandoc.org, or `sudo dnf install pandoc`, `sudo apt install pandoc`, `brew install pandoc`), download your style's CSL file, and build the paper:

```bash
curl -o ieee.csl https://raw.githubusercontent.com/citation-style-language/styles/master/ieee.csl
pandoc paper.md --citeproc --bibliography refs.bib --csl ieee.csl -o paper.docx
```

Open `paper.docx`. The citations should read `[1]`, `[2]` in order of first use, and the References section should list each source in IEEE format. For an author-year venue, swap in `apa.csl` and run it again.

**Done when** `paper.docx` opens with numbered citations, a complete reference list in your venue's style, and no `@` keys left showing (a key pandoc can't find is printed as-is, with a warning in the terminal).

## Step 5: the paraphrase check
<!-- bite: 1d86e318-3f52-4f8d-93ac-feb900c7a64a -->

For each place your paper uses someone else's idea:

1. Open the source at the page you relied on, and check it says what your sentence claims.
2. Put your sentence beside theirs. If the structure and most of the words match, rewrite it from memory, or quote it.
3. Make sure every exact phrase of theirs is in quotation marks.

**Done when** every borrowed idea has been checked against its source, and no sentence follows a source's wording without quotation marks.

## Your project so far
<!-- bite: 6bef405b-06e1-45c0-976c-376fe372ed35 -->

```text
my-study/
├── journal.md
├── reading-log.md
├── lit-review.md     ← + each source's citation key
├── plan.md
├── data-raw.csv
├── corrections.md
├── data.csv
├── analyse.py
├── figures.py
├── figures/
├── results.md
├── credits.md
├── style.md
├── refs.bib          ← NEW: exported from Zotero, one entry per source
├── ieee.csl          ← NEW: the citation style, from style.md
├── paper.md          ← cites by key: [@murphy1993]
└── paper.docx        ← NEW: built by pandoc, numbered citations and reference list
```

**Done when** every source is in Zotero, `refs.bib` and the CSL file are in the folder, `paper.md` cites only by key, and pandoc builds `paper.docx` with a correct reference list.

## Terms used in this lesson
<!-- bite: fdd6d14b-b4f8-442f-b012-0ae7c374f18e -->

1. A **citation** is the short pointer in the text, such as [1] or (Murphy, 1993); a **reference** is the source's full details in the list at the end.
2. **Paraphrasing** is restating an idea in your own words and structure, with a citation; **patchwriting** is swapping a few words in someone's sentence, which is still plagiarism.
3. **Common knowledge** is what anyone in your field knows without looking it up; it needs no citation.
4. A **reference manager** (Zotero, Mendeley, EndNote) keeps your sources and formats citations in any style.
5. A **DOI** (Digital Object Identifier) is a permanent ID for a paper, which tools use to fetch its details.
6. A **citation key** is the short name you cite a source by, like `murphy1993`, stored in a **`.bib` file**.
7. A **CSL** (Citation Style Language) file describes a citation style, so tools like pandoc and Zotero can print it.

## Common pitfalls and traps
<!-- bite: e5d6fcbb-900f-48e8-aee3-fc50f2e42b95 -->

1. **Citing what you haven't read**, copied from someone else's reference list.
2. **Typing references by hand**, then changing style the night before the deadline.
3. **Patchwriting**: a few words swapped and a citation added.
4. **A citation dump**: "[3]–[11]" after a vague sentence.
5. **Incomplete records**: Zotero entries saved from a web page with no year or venue.
6. **Trusting generated references**: always check a reference exists before citing it.

## Check your understanding
<!-- bite: 50b7882b-9b85-422f-85ba-4a3fe5aadffa -->

Try each one before you open the answer.

1. <!-- q: mcq id="2d7f51c8" -->
   Which sentence needs a citation?

   - [ ] "We collected forecasts from three apps every evening at 8 pm."
   - [x] "Persistence forecasts are hard to beat for next-day rain in the tropics."
   - [ ] "Rain is measured in millimetres."
   - [ ] "App B was right on 22 of 28 days."

   <details><summary>Answer</summary>

   The second is a claim about the field that you didn't establish yourself, so it needs a source. The first and last are your own method and result; the third is common knowledge.

   </details>

2. <!-- q: mcq id="b4a9e036" -->
   A source says: "Solar dryers reduce post-harvest losses by protecting crops from rain, dust and insects." Which use of it is plagiarism?

   - [ ] Solar dryers cut losses after harvest because the crop is shielded from weather and pests [4].
   - [x] Solar dryers lower post-harvest losses by shielding crops from rain, dust and insects [4].
   - [ ] One study puts it simply: solar dryers protect crops "from rain, dust and insects" [4].
   - [ ] Shielding the crop is the main way solar dryers reduce losses [4].

   <details><summary>Answer</summary>

   The second is patchwriting: the source's sentence with two words swapped. A citation doesn't fix it. The others restate the idea in new words, or quote the exact words in quotation marks.

   </details>

3. <!-- q: mcq id="7e3c09a1" -->
   In IEEE style, how is the reference list ordered?

   - [ ] Alphabetically by first author's surname
   - [ ] By year, newest first
   - [x] By number, in the order each source is first cited in the text
   - [ ] By journal name

   <details><summary>Answer</summary>

   IEEE is numeric: the first source cited is [1], the next new one [2], and the list follows those numbers. Author-year styles such as APA are alphabetical.

   </details>

4. <!-- q: mcq id="c5f8a2b9" -->
   Your venue switches from IEEE to APA a week before the deadline. With the pandoc set-up from this lesson, what do you change?

   - [ ] Retype every citation and the reference list
   - [x] Download `apa.csl` and rebuild with `--csl apa.csl`
   - [ ] Re-export every source from Zotero
   - [ ] Change every key in `paper.md`

   <details><summary>Answer</summary>

   Only the style file. The keys, `refs.bib` and the text stay the same; pandoc reformats every citation and the whole list.

   </details>

5. <!-- q: gap id="8a1d4e6c" answers="doi" -->
   The permanent identifier that lets Zotero fetch a paper's details automatically is its ___ (three letters).

   <details><summary>Answer</summary>

   Its DOI, Digital Object Identifier. Paste it into Zotero's "Add Item by Identifier".

   </details>

6. <!-- q: open id="e6b0c37d" -->
   A classmate cites a 1974 paper they found in the reference list of a 2020 review, without reading the 1974 paper. What's the risk, and what should they do?

   <details><summary>Answer</summary>

   The review may have summarised the 1974 paper wrongly, or the reference may have errors, and the classmate would repeat them while claiming to have read the source. They should get and read the 1974 paper (at least the part they rely on), or cite the review for what the review says.

   </details>

## Before moving on
<!-- bite: 8c16afe4-33e1-44e4-94a6-35a6873cc197 -->

You're done when you can say when a sentence needs a citation, paraphrase without patchwriting, tell numeric from author-year styles, and build a paper whose citations and reference list are formatted by a tool. Your `paper.docx` is built from `paper.md` and `refs.bib`, in your venue's style.

Recap: cite every fact, idea, method, dataset and exact phrase that isn't yours or common knowledge, citing the original you've read. Paraphrase in your own words and structure, quote sparingly. Keep every source in Zotero from the day you read it, export `refs.bib`, cite by key, and let pandoc (or LaTeX) format everything in the venue's style.

**Next:** [[research/17-referencing-styles-plagiarism-and-endnote|Referencing Styles, Plagiarism and EndNote]]. You can cite in one style with Zotero. Next you meet the styles other disciplines use, the red flags of plagiarism, and EndNote, the reference manager many departments still expect.

## Related
<!-- bite: 6b0ca242-77b4-4436-9e52-3f0a2b467d03 -->

- [[research/10-research-ethics-and-integrity|Research Ethics and Integrity]]: plagiarism and invented references as misconduct.
- [[research/02-reading-papers|Reading Papers]]: where your Zotero library started.
- [[research/03-finding-a-problem-and-literature-review|Finding a Problem and the Literature Review]]: the sources you're citing.
- [[research/15-paper-types-and-writing-styles|Paper Types and Writing Styles]]: the style sheet that names your citation style.
- [[research/17-referencing-styles-plagiarism-and-endnote|Referencing Styles, Plagiarism and EndNote]]: styles by discipline, plagiarism red flags and EndNote imports (GEG 411).

## About this lesson
<!-- bite: 9d4fce93-727a-4d17-8e81-4a417ddc6880 -->

**Level:** intermediate. Lesson 16 of the research subject, part B (writing it up). It covers when to cite, citing well, quoting and paraphrasing with a worked example, numeric and author-year styles, reference managers, BibTeX keys, and the pandoc and LaTeX pipelines. It moves the running study forward: every source goes into Zotero, `refs.bib` is exported, `paper.md` cites by key, and pandoc builds `paper.docx` in the venue's style.

**Sources:** the IEEE Reference Guide and the APA Publication Manual (7th edition) for the two styles; the Zotero, pandoc and Citation Style Language documentation for the tools; Murphy (1993) and Jolliffe and Stephenson (2012) are real forecast-verification references, used as the study's example sources. The quoted passage in "Quote or paraphrase?" is written for this lesson to illustrate the idea, not taken from a source. Written to the course standard on 2026-12-08; the pictures come from `scripts/diagrams/research.py`, which checks that both styles carry the same facts.
