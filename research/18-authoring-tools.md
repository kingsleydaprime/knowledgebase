---
id: 277de2bf-5aa6-4864-a228-42f3e3360c44
---

# Authoring Tools

An authoring tool is the program you write a document in, and using it well means letting it handle the formatting, numbering and references, so you only write.

## Before you start
<!-- bite: efa36bd1-8f36-40b7-bdf3-22f94df04ca7 -->

Read [[research/16-citations-referencing-and-tools|Citations, Referencing and Tools]] first, and have `paper.docx` built by pandoc, with your figures in `figures/` and your target's template named in `style.md`. You need a word processor: **Microsoft Word**, **LibreOffice Writer** (free) or **Google Docs**. Menu paths below are given for Word and LibreOffice.

After this lesson you will be able to:

1. format a document with styles instead of by hand, and say why that matters;
2. number headings automatically, and add captions and cross-references that renumber themselves;
3. start from a venue's template and move your text into it cleanly;
4. use comments and tracked changes with a reader or co-author;
5. export a PDF that meets a venue's checks: page limit, embedded fonts and sharp figures.

## What authoring tools are
<!-- bite: 695e90e0-ee61-44bf-a508-de80f3662190 -->

Most reports, theses and many papers are written in a **word processor**: Word, LibreOffice Writer or Google Docs. (The other route, LaTeX on Overleaf, met you in the last lesson.) These programs can do far more than type and bold. They can number your headings, figures and tables, keep every "see Figure 2" correct when figures move, build a table of contents, and make a whole document match a template in one go.

Most people use a fraction of this, and format everything by hand. That works for a two-page letter. For a paper, a project report or a SIWES report, it costs hours and leaves mistakes. This lesson is the part of the word processor that does the boring work for you.

## Where we stopped
<!-- bite: 858caf09-b68a-4357-b221-214bf057f21f -->

Your study folder has `paper.docx`, built by pandoc from `paper.md`, with numbered citations and a reference list in your venue's style. It looks plain, and it isn't in the venue's template. In this lesson it becomes `paper-final.docx` in the template, with styles, numbered captions and live cross-references, and then `paper.pdf`, ready to submit.

## Think of it like this
<!-- bite: d0441f60-0a85-4cd2-961b-bf36af8b0548 -->

Think of a school uniform. The school doesn't tell each student, every morning, "blue shirt, grey trousers, black shoes". It defines the uniform once, and everyone wears it. If the school changes the tie colour, it changes one rule, not 800 outfits.

A **style** is a uniform for one kind of text. You define "Heading 1" once (font, size, spacing, numbering), and every heading wears it. Change the definition, and every heading changes.

**Where the analogy stops working.** Students can quietly break uniform rules. In a document, a heading formatted by hand looks right on screen and still breaks the rules underneath: it won't appear in the table of contents, and it won't change when the style does.

## Styles, not direct formatting
<!-- bite: a352101c-5363-4ab7-b95e-d4cd09181165 -->

**Direct formatting** is selecting text and setting bold, size and font by hand. **Styles** name what the text *is* (Heading 1, Caption, Body Text), and the style decides how it looks:

![Direct formatting against styles. Left, direct formatting: each of the seven headings was made bold and 14 point by hand, two of them came out slightly different, and changing the heading font means seven separate edits. Right, styles: every heading has the style Heading 1, defined once; changing that one definition changes all seven, and the table of contents and numbering come for free](images/rs-styles-vs-direct.svg)

With styles you get consistency, one-step changes, automatic numbering, a table of contents and a navigation pane, all for free. **Rule: never format a heading or caption by hand.** Apply its style, and change the style if you don't like it.

## The styles a paper needs
<!-- bite: 85047969-f4fd-4414-9623-730dcaf50ca5 -->

1. **Title** and **Author**, for the top of the first page.
2. **Abstract**, often smaller or in italics, depending on the template.
3. **Heading 1** for sections and **Heading 2** for subsections.
4. **Body Text** (Word calls its default "Normal") for paragraphs.
5. **Caption**, for figure and table captions.
6. **References** (or Bibliography), for the reference list.

A venue's template already defines all of these. Your job is to apply them, not to recreate them.

**To apply a style:** Word: **Home → Styles** gallery. LibreOffice: **Styles** menu, or **F11** for the Styles sidebar.

## Numbered headings
<!-- bite: 83c6ff03-8715-4811-982d-10473064068d -->

Many templates number sections: I. Introduction, II. Related Work (IEEE), or 1, 1.1, 1.2. Don't type the numbers. Link a numbering scheme to the heading styles, and the tool numbers them, and renumbers when you add or move a section:

1. **Word:** select a heading → **Home → Multilevel List** → choose a list linked to Heading 1, Heading 2.
2. **LibreOffice:** **Tools → Heading Numbering…** → set the number format for levels 1 and 2.

In a template, this is usually set up already. Remove any numbers you typed yourself, or each heading will show two.

## Captions and cross-references
<!-- bite: 3c11d27a-d476-485a-9cbd-231863a7ad91 -->

**Captions:** right-click a figure → **Insert Caption** (both Word and LibreOffice). The tool writes "Figure 1" as a **field**, a number it works out itself, and you type the rest of the caption after it. Table captions work the same way, placed above the table.

**Cross-references:** where your text says "Figure 1 shows…", don't type "1". Insert a reference to the caption:

1. **Word:** **References → Cross-reference** → type **Figure** → choose the figure → insert **Only label and number**.
2. **LibreOffice:** **Insert → Cross-reference** → type **Figure** → choose it → insert as **Category and Number**.

Now if you move Figure 2 above Figure 1, both captions *and* every mention swap. Fields update when you print or export; to update them yourself: **Ctrl+A** then **F9** in Word, or **Tools → Update → Update All** in LibreOffice.

## Tables of contents
<!-- bite: e138bdea-a6e4-4929-b508-97234ac3412b -->

A paper usually has none, but a project report, a SIWES report or a thesis does. With heading styles applied, it's one step:

1. **Word:** **References → Table of Contents**.
2. **LibreOffice:** **Insert → Table of Contents and Index → Table of Contents, Index or Bibliography**.

Right-click it and choose **Update** after any change. A list of figures works the same way, built from the captions. If a heading is missing from the table of contents, it was formatted by hand: give it its style.

## Templates
<!-- bite: be622712-7fa8-45b9-9700-ba4ffdb1f4d1 -->

A **template** is a document with all the styles, page set-up and layout defined, ready for your text: `.dotx` in Word, `.ott` in LibreOffice, or often a plain `.docx` you copy. Venues publish theirs; IEEE's conference template sets two columns, Times New Roman at 10 points, the heading numbering and every style.

**The clean way in:** keep your text's words, not its formatting.

1. Copy one section at a time from `paper.docx`.
2. Paste into the template **as unformatted text**: Word **Paste Special → Unformatted Text** (or **Ctrl+Shift+V**), LibreOffice **Edit → Paste Special → Paste Unformatted Text** (**Ctrl+Alt+Shift+V**).
3. Apply the template's styles to what you pasted.

Pasting formatted text drags pandoc's styles into the template, and the document ends up with two sets of styles fighting.

## Comments and tracked changes
<!-- bite: 73c221c7-e2aa-4509-80e4-5e292d64a7b9 -->

When someone reads your draft, don't let them edit it silently.

1. **Track changes** records every insertion and deletion by name, so you can accept or reject each one: Word **Review → Track Changes**; LibreOffice **Edit → Track Changes → Record**.
2. **Comments** hold questions and suggestions without touching the text: Word **Review → New Comment**; LibreOffice **Insert → Comment**.

Accept or reject every change and resolve every comment before export. A submitted PDF with a co-author's comment still in the margin is a classic first-paper mistake.

## Exporting the PDF
<!-- bite: 43bff531-70dd-434f-a203-547f7aba7cc0 -->

Venues want a **PDF**, and check it:

1. **Page limit**, counting references if the venue says so.
2. **Fonts embedded**, so it looks the same on any computer: Word **Save As → PDF → Options → PDF/A compliant**; LibreOffice **File → Export as PDF**, with **Archive (PDF/A)** ticked.
3. **Figures sharp.** Insert the SVG versions from `figures/` (both Word and LibreOffice accept SVG); zoom in to 400% and check nothing blurs.
4. **No leftover comments or changes.**

IEEE conferences often run your PDF through **IEEE PDF eXpress**, a checker that rejects files with missing fonts.

## Step 1: get the template
<!-- bite: 6e746f22-b3ac-44a0-ab9d-5a021cb629e7 -->

Download your venue's template, named in `style.md`. For the default target, search "IEEE conference template" and get the **Word** version from IEEE's Manuscript Templates for Conference Proceedings page. Save a copy as `paper-final.docx` in your study folder; keep the original untouched.

Read the template's own instructions (they're usually written in the template's text) and note its page limit and any styles it names.

**Done when** `paper-final.docx` opens with the template's layout, and you've found its Title, Heading 1 and Caption styles in the styles list.

## Step 2: move the text in
<!-- bite: ec9aa77b-2d0b-4ef1-9454-c59b080f7f7b -->

Section by section, copy from `paper.docx` and paste into `paper-final.docx` **as unformatted text**, replacing the template's placeholder text. Then apply styles: Title, Author, Abstract, Heading 1 for each section, Body Text for paragraphs, References for the reference list.

Delete any section numbers you typed: the template numbers headings itself.

**Done when** the navigation pane (Word **View → Navigation Pane**; LibreOffice **F5**, the Navigator) lists every section, and clicking into any paragraph shows a style name, not "Default" with hand-set formatting.

## Step 3: figures, captions and cross-references
<!-- bite: bbb801d2-0fd9-4062-ad06-54796cbaec40 -->

1. Insert `figures/fig1-hit-rate.svg` and `figures/fig2-temp-error.svg` where the text first mentions them, sized to one column.
2. Give each an **Insert Caption** caption, and paste your caption text from lesson 13 after the number. Give Table 1 its caption above.
3. Replace every typed "Figure 1", "Figure 2" and "Table 1" in the text with a **cross-reference**.

**Test it:** cut Figure 2 and paste it above Figure 1, update fields, and check every number swapped. Then undo.

**Done when** the test renumbered both captions and every mention, and no figure number in the text is typed by hand.

## Step 4: a tracked read-through
<!-- bite: 601511d7-628f-42c8-aecf-b5f4be77369d -->

Turn on **Track Changes** and give `paper-final.docx` to one reader, ideally someone who knows your target venue, or a lecturer. Ask them to comment on anything unclear and to edit freely.

Go through every change: accept or reject it. Answer and resolve every comment. If a change affects the argument, make it in `paper.md` too, so your source stays current.

**Done when** the document has no tracked changes and no comments left (Word **Review → Reviewing Pane** shows none; LibreOffice **Edit → Track Changes → Manage** is empty).

## Step 5: export and check the PDF
<!-- bite: a0a64189-d6ae-44e2-b596-44791868a945 -->

Export `paper.pdf` with fonts embedded (PDF/A). Then check it against `style.md`:

```bash
pdfinfo paper.pdf | grep Pages        # page count within the limit?
pdffonts paper.pdf                    # every font says "yes" under emb
```

(`pdfinfo` and `pdffonts` come with poppler: `sudo dnf install poppler-utils`, `sudo apt install poppler-utils`, `brew install poppler`. Without them, look in your PDF reader under **File → Properties → Fonts**.) Zoom into each figure at 400%.

**Done when** the page count is within the limit, every font is embedded, the figures stay sharp, and the PDF has no comments or tracked changes in it.

## Your project so far
<!-- bite: debb1aaa-b7a6-4d95-813e-09ac4aa76d5f -->

```text
my-study/
├── ...               (journal, logs, plan, data, scripts and figures, as before)
├── style.md
├── refs.bib
├── ieee.csl
├── paper.md
├── paper.docx
├── paper-final.docx  ← NEW: the paper in the venue's template, styled, captioned, cross-referenced
└── paper.pdf         ← NEW: the submission file, fonts embedded, within the page limit
```

**Done when** `paper-final.docx` uses the template's styles throughout, its captions and cross-references renumber themselves, one reader's tracked changes and comments are all resolved, and `paper.pdf` passes the page, font and figure checks. The paper is written: part C is about getting it out.

## Terms used in this lesson
<!-- bite: 504315e7-e5f0-4837-9f2a-97e49d53efe1 -->

1. **Direct formatting** is setting fonts, sizes and bold on selected text by hand.
2. A **style** is a named set of formatting for one kind of text, such as Heading 1 or Caption, defined once and applied everywhere.
3. A **template** is a document with the styles and page layout already defined, ready for your text.
4. A **field** is a value the word processor works out itself, such as a caption number or a cross-reference, and updates when the document changes.
5. A **cross-reference** is a field in the text that points to a caption or heading, so its number stays correct.
6. **Track changes** records every edit by name, so each can be accepted or rejected.
7. **PDF/A** is a PDF format for archiving that embeds all fonts, so the file looks the same everywhere.

## Common pitfalls and traps
<!-- bite: ff1dd1b9-ea4e-4278-b07d-71729eba5c07 -->

1. **Formatting headings by hand**: they look right and break the table of contents and numbering.
2. **Typing figure numbers**: they go wrong the moment a figure moves.
3. **Pasting formatted text into a template**, dragging in conflicting styles.
4. **Typed heading numbers on top of the template's own**, giving "I. 1. Introduction".
5. **Submitting with comments or tracked changes** still in the file.
6. **Small PNG figures** that blur when printed.

## Check your understanding
<!-- bite: 3ae22984-d680-4730-82aa-a7ae59900b78 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6e1d8b37" -->
   A SIWES report has 12 section headings, each made bold and 14 point by hand. The faculty asks for 13 point headings instead. What's the quickest reliable fix?

   - [ ] Reformat all 12 headings by hand
   - [x] Apply the Heading 1 style to all 12, then set Heading 1 to 13 point once
   - [ ] Select all the text and set it to 13 point
   - [ ] Export to PDF and edit the PDF

   <details><summary>Answer</summary>

   Apply the style once to each heading, and from then on one change to the style updates all 12. It also puts them into the table of contents and navigation pane.

   </details>

2. <!-- q: mcq id="a07c4e92" -->
   A heading is missing from the report's automatic table of contents. What's the likely cause?

   - [ ] The table of contents is full
   - [x] The heading was formatted by hand instead of given a heading style
   - [ ] The heading is too long
   - [ ] The document needs saving as PDF first

   <details><summary>Answer</summary>

   A table of contents is built from heading styles. A heading formatted by hand looks like one but isn't, so it's left out. Apply the style, then update the table.

   </details>

3. <!-- q: mcq id="3f9b2d58" -->
   A report's text says "as shown in Figure 4", typed by hand. A new figure is added before it. What happens?

   - [ ] Word renumbers the text automatically
   - [x] The caption becomes Figure 5 (if it's a caption field), but the typed "Figure 4" in the text stays wrong
   - [ ] Both stay as Figure 4
   - [ ] The figure is deleted

   <details><summary>Answer</summary>

   Caption numbers are fields, so they update; typed text doesn't. That's why mentions should be cross-references.

   </details>

4. <!-- q: mcq id="d8e5a1f6" -->
   What's the safest way to move text from a draft into a venue's template?

   - [ ] Paste normally, keeping the draft's formatting
   - [x] Paste as unformatted text, then apply the template's styles
   - [ ] Retype everything
   - [ ] Copy the template's styles into the draft

   <details><summary>Answer</summary>

   Unformatted text brings only the words, so the template's styles stay in charge. A normal paste drags the draft's styles in with it.

   </details>

5. <!-- q: gap id="5c2a7e0d" answers="pdf/a|pdfa|pdf a" -->
   To make sure every font travels inside the file, export the paper as ___ (a PDF format for archiving).

   <details><summary>Answer</summary>

   PDF/A. It embeds all fonts, so the paper looks the same on the reviewer's computer, and checkers like IEEE PDF eXpress accept it.

   </details>

6. <!-- q: open id="1b6f4c83" -->
   Your co-author edited your paper and sent it back. You can see the new text, but not what they deleted or why. What should you both have done, and what do you do before submitting?

   <details><summary>Answer</summary>

   They should have edited with Track Changes on, and put questions in comments. Then every insertion and deletion shows with their name, and you accept or reject each. Before submitting, resolve every change and comment, so none are left in the file or the PDF.

   </details>

## Before moving on
<!-- bite: fa4a29ba-cad2-45d0-9c0f-6f760b2d3485 -->

You're done when you can format with styles, number headings, add captions and cross-references that renumber themselves, move text into a template cleanly, work with tracked changes and comments, and export a PDF that passes a venue's checks. Your paper exists as `paper.pdf`, in the venue's template.

Recap: name what text is with a style, and let the style decide how it looks. Let the tool number headings, figures and tables, and point to them with cross-references. Start from the venue's template, paste unformatted, apply its styles. Edit with tracked changes, resolve everything, and export a PDF/A with sharp figures, within the page limit.

**Next:** [[research/19-venues-and-publication|Venues and the Publication Process]]. Your paper is written and formatted. Part C is about getting it out: choosing where to submit, and what happens after you press the button.

## Related
<!-- bite: 46b63a9c-e6c6-45db-83ee-3d93b8ee7221 -->

- [[research/16-citations-referencing-and-tools|Citations, Referencing and Tools]]: the citations and reference list that came with `paper.docx`.
- [[research/14-figures-tables-and-presenting-data-2|Figures, Tables and Presenting Data 2]]: the figures and captions you placed here.
- [[research/15-paper-types-and-writing-styles|Paper Types and Writing Styles]]: the style sheet that named your template.
- [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]]: GEG 411, the course this lesson's topic comes from.

## About this lesson
<!-- bite: 4dee8852-45f8-4894-a0d5-ca5453cf0c38 -->

**Level:** beginner to intermediate. Lesson 18 of the research subject, the last of part B (writing it up). It covers styles against direct formatting, the styles a paper needs, numbered headings, captions and cross-references, tables of contents, templates and clean pasting, comments and tracked changes, and exporting a PDF that passes a venue's checks. It moves the running study forward: `paper.docx` becomes `paper-final.docx` in the venue's template, and then `paper.pdf`.

**Sources:** planned from the GEG 411 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide (office suites for writing reports: styles, captions, references and templates); Microsoft Word and LibreOffice Writer help for the menu paths; IEEE's conference template and PDF eXpress guidance. Written to the course standard on 2026-12-08; the picture comes from `scripts/diagrams/research.py`. The skills here carry over directly to project reports, SIWES reports and theses.
