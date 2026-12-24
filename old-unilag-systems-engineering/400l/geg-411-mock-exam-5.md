---
id: 19c71d11-98e8-578e-a2ae-a6816d85a1ac
kind: exam
minutes: 120
choose: 4
---

# GEG 411 Mock Exam 5

This is a full practice paper in the format of the 2025/2026 GEG 411 (Technical Communications) exam, with new questions. Take it after Mock 4. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** the paper has two sections. In **Section A** (Questions 1 to 5), answer **Question 1 and any other two**. In **Section B** (Question 6), answer **all 30 objective questions**. Questions 1 to 5 carry 20 marks each, and Section B carries 30. The paper is out of 90 marks. Time allowed: **2 hours**: about 1 hour 30 minutes for Section A and 30 minutes for Section B. Write your Section A answers on paper. The app counts your best four questions, so make sure two of your four are Questions 1 and 6. Worked answers open after you submit; mark your written answers against them honestly.

## Question 1

A health centre in Epe loses power most evenings, and its vaccine fridge gets warm. Your team compared three ways to keep the power on, and scored each from 1 (poor) to 5 (very good). The weights show how much each point matters to the centre.

| Criterion | Weight | Petrol generator | Solar with battery | Inverter charged from the grid |
| :--- | :--- | :--- | :--- | :--- |
| Reliability | 0.40 | 4 | 4 | 2 |
| Low running cost | 0.30 | 1 | 5 | 4 |
| Low purchase cost | 0.20 | 4 | 2 | 4 |
| Low noise | 0.10 | 1 | 5 | 4 |

### (a) Outline of the report
<!-- q: open id="40c03330" marks="8" -->

Outline a technical report on this comparison for the health centre's board. Give the sections in order, with a short note on what each one holds. (8 marks)

<details><summary>Solution</summary>

1 mark for each section with its note, up to 8, in a sensible order:

1. **Title page:** the title, who it is for, who wrote it and the date.
2. **Executive summary:** the question, the answer, the main reason with one number, the main risk and what to do next.
3. **Recommendations:** numbered, each starting with a verb.
4. **Introduction:** the evening power cuts, the vaccine fridge, and what the report covers.
5. **Options:** the three systems compared.
6. **Findings:** the scores and the weighted totals, with the reasons for each score.
7. **Risks and limitations:** for example, that the scores are the team's judgement.
8. **Conclusion:** which option meets the need best.
9. **Appendices:** price quotes, load calculations and test data.

The board wants to decide, so the answer comes first and the detail goes to the back.

**Revise:** [[research/24-technical-reports|Technical Reports]].

</details>

### (b) The decision matrix
<!-- q: open id="e85e4481" marks="6" -->

Work out the weighted total for each option and say which one wins. The board then says purchase cost matters more, and changes its weight to 0.40 and the weight of running cost to 0.10. Does the same option still win? (6 marks)

<details><summary>Solution</summary>

**Formula.** Weighted total = the sum of (weight × score).

**First weights (3 marks, 1 each).**

- Generator: $0.4(4) + 0.3(1) + 0.2(4) + 0.1(1) = 1.6 + 0.3 + 0.8 + 0.1 = \mathbf{2.8}$
- Solar: $0.4(4) + 0.3(5) + 0.2(2) + 0.1(5) = 1.6 + 1.5 + 0.4 + 0.5 = \mathbf{4.0}$
- Inverter: $0.4(2) + 0.3(4) + 0.2(4) + 0.1(4) = 0.8 + 1.2 + 0.8 + 0.4 = \mathbf{3.2}$

Solar with battery wins (1 mark).

**New weights (1 mark).**

- Generator: $1.6 + 0.1 + 1.6 + 0.1 = \mathbf{3.4}$
- Solar: $1.6 + 0.5 + 0.8 + 0.5 = \mathbf{3.4}$
- Inverter: $0.8 + 0.4 + 1.6 + 0.4 = \mathbf{3.2}$

**Meaning (1 mark).** Solar no longer wins alone: it ties with the generator. The answer depends on how much the board cares about the purchase price, and the report must say so.

![Weighted totals for the three options under both sets of weights: solar leads by 4.0 to 3.2 and 2.8 at first, then ties with the generator at 3.4](../../research/images/geg411-m5-matrix.svg)

**Revise:** [[research/24-technical-reports|Technical Reports]].

</details>

### (c) The executive summary
<!-- q: open id="739fcb92" marks="6" -->

Write the executive summary for the board, in not more than 120 words. Use the first set of weights, under which solar scores 4.0, the inverter 3.2 and the generator 2.8, and mention that solar only ties with the generator if purchase cost is given double weight. (6 marks)

<details><summary>Solution</summary>

**A model answer:**

> The health centre needs evening power to keep its vaccines cold. Which system should it buy?
>
> We recommend solar panels with a battery. This option scored 4.0 out of 5, ahead of the grid-charged inverter (3.2) and the petrol generator (2.8). It is as reliable as the generator, costs little to run and makes almost no noise.
>
> The main drawback is its high purchase price. If the board gives that price double weight, solar only ties with the generator.
>
> Next step: approve a site survey and ask three suppliers for quotes.

**Marks (1 each):** the question in one sentence; a clear answer; the main reason with a number; the main limit or risk; the next step; plain words within 120 words.

**Revise:** [[research/24-technical-reports|Technical Reports]].

</details>

## Question 2

A laboratory technologist emails all first-year students: "Kindly note that PPE compliance is mandatory w.e.f. the next session in Lab 2." Most students arrive the following Monday without a lab coat or safety glasses. Nobody had replied to the email to ask what it meant.

### (a) The communication process
<!-- q: sketch id="a7a84aab" marks="8" -->

Draw a labelled diagram of the communication process, with its six components, noise and context. Label each of the six components with what it was in this case. (8 marks)

<details><summary>Solution</summary>

**The six components (1 mark each):**

1. **Sender:** the technologist.
2. **Encoding:** turning the rule into words, here with short forms such as "PPE" and "w.e.f."
3. **Message:** wear a lab coat and safety glasses from the next session.
4. **Channel:** the email.
5. **Receiver:** the first-year students.
6. **Feedback:** none came back.

**Noise and context (1 mark each).** Noise is the short forms that new students don't know. Context is the setting: new students in a lab with real dangers.

![The communication process for the lab email: technologist, encoding with short forms, the message, email, first-year students, and a broken feedback arrow, with jargon as noise](../../research/images/geg411-m5-process.svg)

**What to check in your drawing:**

- Sender, encoding, message, channel and receiver are in that order, joined by arrows.
- The feedback arrow goes back from the receiver to the sender.
- Noise points at the path of the message.
- Context surrounds the whole process.
- Every component carries its label from this case.

**Revise:** [[english-writing/28-types-and-goals-of-communication|Types and Goals of Communication]].

</details>

### (b) What went wrong
<!-- q: open id="6351f624" marks="4" -->

State two components at which this message failed, and rewrite the email's sentence so that a new student would understand it. (4 marks)

<details><summary>Solution</summary>

**Two failures (1 mark each):**

- *Encoding:* new students don't know "PPE" or "w.e.f.", so they couldn't decode the message.
- *Feedback:* nobody replied, and the technologist didn't ask for a reply, so the problem stayed hidden until Monday.

**A rewrite (2 marks: 1 for plain words, 1 for saying exactly what to do and when):** "From Monday, wear a lab coat and safety glasses in Lab 2. You can't enter without them. Please reply 'Yes' to show you have read this."

**Revise:** [[english-writing/28-types-and-goals-of-communication|Types and Goals of Communication]], [[english-writing/13-choosing-words|Choosing Words]].

</details>

### (c) One result, four readers
<!-- q: open id="70ab0280" marks="8" -->

Your team tested a new solar street light. It stays on for 11 hours a night, against 7 hours for the old one, and its battery must be cleaned twice a year. Write one or two sentences about it for each of these readers: a lighting engineer, a maintenance technician, the local government chairman, and a resident. (8 marks)

<details><summary>Solution</summary>

2 marks each: 1 for the right content and 1 for the right words.

- **Engineer (expert):** "Mean run time rose from 7 h to 11 h a night under the same solar input. The report gives the battery's discharge curves."
- **Technician:** "Twice a year: 1. switch off the light; 2. clean the battery terminals; 3. switch on and check that the lamp lights."
- **Chairman (executive):** "The new lights stay on four hours longer each night and need only two cleanings a year. We recommend them for the next road."
- **Resident (layperson):** "Your street will now stay bright from evening until early morning."

The fact is the same each time. The depth, the words and the order change with the reader.

**Revise:** [[engineering-design-and-prototyping/37-technical-communication-and-audience-analysis|Technical Communication and Audience Analysis]].

</details>

## Question 3

### (a) One source, two styles
<!-- q: open id="1964b5a2" marks="8" -->

Explain the difference between a citation and a reference. Then give the in-text citation and the reference-list entry, in both IEEE and APA style, for this book, which is the first source you cite: *Water Systems for Small Towns*, second edition, by Amina Bello and Chidi Okafor, published by Eko Press, Lagos, in 2021. (The book is invented for this question.) (8 marks)

<details><summary>Solution</summary>

**The difference (2 marks).** A citation is the short marker in your text, at the point where you use the source. A reference is the full entry in the list at the end.

**IEEE (3 marks: 1 for the citation, 2 for the entry).**

- In the text: [1]
- In the list: [1] A. Bello and C. Okafor, *Water Systems for Small Towns*, 2nd ed. Lagos, Nigeria: Eko Press, 2021.

**APA (3 marks: 1 for the citation, 2 for the entry).**

- In the text: (Bello & Okafor, 2021)
- In the list: Bello, A., & Okafor, C. (2021). *Water systems for small towns* (2nd ed.). Eko Press.

IEEE puts the initials first and numbers the entry. APA puts the surname first and the year straight after the names.

**Revise:** [[research/16-citations-referencing-and-tools|Citations, Referencing and Tools]], [[research/17-referencing-styles-plagiarism-and-endnote|Referencing Styles, Plagiarism and EndNote]].

</details>

### (b) Is it plagiarism?
<!-- q: open id="067b21fa" marks="6" -->

A source says: "Most pipes in the town leak because they were laid too close to the surface, where heavy lorries crush them." Say whether each student below has plagiarised, and why.

- **Student 1:** "Most pipes in the town leak since they were put too near the surface, where big lorries crush them [4]."
- **Student 2:** "Heavy traffic is the main cause of leaks, because the pipes are not buried deep enough [4]."
- **Student 3:** "Heavy traffic is the main cause of leaks, because the pipes are not buried deep enough." (6 marks)

<details><summary>Solution</summary>

2 marks each: 1 for the verdict and 1 for the reason.

- **Student 1: yes.** This is patchwriting. The sentence is the author's own, with a few words swapped. A citation doesn't make copied wording yours.
- **Student 2: no.** The idea is in new words and a new sentence shape, and the source is cited. This is a proper paraphrase.
- **Student 3: yes.** The words are new, but the idea is borrowed and no source is given.

**Revise:** [[research/16-citations-referencing-and-tools|Citations, Referencing and Tools]], [[research/17-referencing-styles-plagiarism-and-endnote|Referencing Styles, Plagiarism and EndNote]].

</details>

### (c) EndNote
<!-- q: open id="6ff519b9" marks="6" -->

Outline the steps to bring a reference from Google Scholar into EndNote. Then name the steps for references that came from another reference manager. (6 marks)

<details><summary>Solution</summary>

**From Google Scholar (3 marks):**

1. In Google Scholar's Settings, under Bibliography manager, choose to show links to import citations into EndNote, and save.
2. Under the search result, click **Import into EndNote**. A small `.enw` file downloads.
3. Open the file, then check the authors, year and journal in EndNote and correct any errors.

**From another reference manager (3 marks):**

1. Export the references from it as RIS or BibTeX.
2. In EndNote, choose File, Import, File, and pick the import option that matches the format.
3. Choose what to do with duplicates, import, and check the fields.

**Revise:** [[research/17-referencing-styles-plagiarism-and-endnote|Referencing Styles, Plagiarism and EndNote]].

</details>

## Question 4

At 8:00 a.m. on Monday 7 September, the course registration website of Lagoon University (an invented school) stops working. It is the last week to register. About 9,000 students can't log in. Engineers find a full storage disk at 9:30 a.m., and no student record is lost. They expect the site back by 4:00 p.m. A rumour spreads that all registrations have been deleted. At 11:00 a.m. the university posts: "We are aware of some challenges with the portal. Kindly bear with us."

### (a) Stakeholders
<!-- q: open id="04db2eac" marks="6" -->

Name four stakeholders in this crisis and rank them, with a reason for each place. (6 marks)

<details><summary>Solution</summary>

1 mark for each of four stakeholders with a sensible reason, and 2 marks for an order that follows urgency and impact. One good order:

1. **Students:** they can't register, the deadline is close, and the rumour frightens them.
2. **Course advisers and faculty officers:** students go to them first, so they need the right facts at once.
3. **University management:** they must decide whether to extend the deadline.
4. **Parents and the public:** they hear the rumour and need one clear, true message.

Another order earns full marks if the reasons support it.

**Revise:** [[english-writing/31-crisis-and-public-communication|Crisis and Public Communication]].

</details>

### (b) The post
<!-- q: open id="497cf4f5" marks="4" -->

Give one strength and three weaknesses of the university's post. (4 marks)

<details><summary>Solution</summary>

**A strength (1 mark, any one):** it admits there is a problem; it is polite; it is short.

**Weaknesses (1 mark each, any three):**

- It is vague: "some challenges" doesn't say what is wrong or who is affected.
- It gives no time when the site should be back.
- It doesn't answer the rumour that registrations were deleted.
- It doesn't apologise.
- It gives no time for the next update and no way to get help.
- It came three hours after the site went down.

**Revise:** [[english-writing/31-crisis-and-public-communication|Crisis and Public Communication]].

</details>

### (c) A press release
<!-- q: open id="b0039687" marks="10" -->

Write a press release for 12 noon, in not more than 200 words. The university has decided to move the registration deadline from Friday 11 September to Friday 18 September. (10 marks)

<details><summary>Solution</summary>

**A model answer:**

> **FOR IMMEDIATE RELEASE**
>
> **Registration site to return by 4 p.m.; deadline moved to 18 September**
>
> LAGOS, 7 September. Lagoon University's course registration website stopped working at 8:00 a.m. today because a storage disk was full. About 9,000 students could not log in.
>
> Every student record is safe, and completed registrations still stand. Our engineers found the fault at 9:30 a.m. and expect the site back by 4:00 p.m. today.
>
> What students should do: wait until 4:00 p.m., then log in as usual. The deadline has moved from Friday 11 September to Friday 18 September. For help, call 0800 000 0000.
>
> "We are sorry for the worry this has caused at such an important time," said the Registrar. "No student will lose a place because of this fault."
>
> Next update: 2:00 p.m. today, on the university's website and social media pages.
>
> About Lagoon University: a teaching and research university in Lagos.
>
> Media contact: Press Office, 0800 000 0001.
>
> ###

**Marks (1 each):** FOR IMMEDIATE RELEASE; a headline with the news and the fix; city, date and a lead that says who, what, when and why; the impact; the rumour corrected with a fact; what is being done, with times; what students should do; an apology and a quote; the time of the next update; the "about" lines, contact and end mark.

**Revise:** [[english-writing/31-crisis-and-public-communication|Crisis and Public Communication]].

</details>

## Question 5

A student group wants to set up a solar phone-charging kiosk on campus. It costs ₦3,600,000 to build. It should bring in ₦1,500,000 a year and cost ₦300,000 a year to run.

### (a) The feasibility study
<!-- q: open id="cc541004" marks="10" -->

What is a feasibility study? Name the five facets (sides) it looks at, and give one question to ask about the kiosk under each. (10 marks)

<details><summary>Solution</summary>

**What it is (2 marks: 1 for the investigation, 1 for the decision).** A feasibility study is a detailed investigation carried out before money is spent, to decide whether a project is practical and worth doing.

**The five facets (8 marks: 5 for the names, 3 for suitable questions).**

| Facet | A question about the kiosk |
| :--- | :--- |
| Market | How many students will pay to charge a phone each day? |
| Technical | Can the panels charge enough phones on a cloudy day? |
| Financial | How long will it take to earn back the ₦3,600,000? |
| Economic | Is it good for the campus as a whole, for example by creating student jobs? |
| Ecological | How will the old batteries be disposed of safely? |

**Revise:** [[engineering-economics/36-capital-budgeting-2|Capital Budgeting 2]], [[engineering-design-and-prototyping/37-technical-communication-and-audience-analysis|Technical Communication and Audience Analysis]].

</details>

### (b) Earning the money back
<!-- q: open id="6f257568" marks="4" -->

The payback period is the time a project takes to earn back what it cost. Find the kiosk's payback period, and give one thing it doesn't tell you. (4 marks)

<details><summary>Solution</summary>

**Money kept each year (1 mark).** Income − running cost $= 1{,}500{,}000 - 300{,}000 = \mathbf{₦1{,}200{,}000}$.

**Formula (1 mark).**

$$\text{payback period} = \frac{\text{cost to build}}{\text{money kept each year}}$$

**Put in the values (1 mark).**

$$\frac{3{,}600{,}000}{1{,}200{,}000} = \mathbf{3\ \text{years}}$$

**What it leaves out (1 mark, any one).** It ignores what happens after year 3, such as how long the kiosk lasts. It ignores the fact that money later is worth less than money now. It also ignores risk.

**Revise:** [[engineering-economics/36-capital-budgeting-2|Capital Budgeting 2]].

</details>

### (c) The proposal
<!-- q: open id="bbfdb039" marks="6" -->

The group will now write a proposal to the Dean. Give two ways a proposal differs from a technical report, and outline four sections the proposal must have. (6 marks)

<details><summary>Solution</summary>

**Two differences (1 mark each):**

- A report looks back at what was done. A proposal looks forward to what will be done.
- A report informs. A proposal must also persuade, and it ends by asking for approval or money.

**Four sections (1 mark each with a note, any four):**

1. **Executive summary:** the problem, the kiosk, its benefits, its cost and the request.
2. **Introduction:** why students need it, the objectives and the scope.
3. **Technical approach:** the panels, battery and charging points, and how they will be installed.
4. **Plan and timeline:** the stages, with dates.
5. **Team:** who does what.
6. **Risks:** theft, rain or low use, and how each is reduced.
7. **Budget:** labour, materials and running costs, with the total.
8. **Conclusion:** a summary and a call to action.

**Revise:** [[research/27-technical-proposals|Technical Proposals]].

</details>

## Question 6

**Section B: objective questions.** Answer all 30. Each carries 1 mark, and only one option is correct.

### (1) The purpose of technical communication
<!-- q: mcq id="289f0fb9" marks="1" -->

What should a reader be able to do after reading a good technical document?

- [ ] Admire the writer's vocabulary
- [ ] Guess what the writer meant
- [ ] Repeat it word for word
- [x] Understand the information and act on it

<details><summary>Solution</summary>

Technical communication exists to help a reader do something, such as use a product or make a decision.

**Revise:** [[engineering-design-and-prototyping/37-technical-communication-and-audience-analysis|Technical Communication and Audience Analysis]].

</details>

### (2) A gatekeeper
<!-- q: mcq id="a34fa1a3" marks="1" -->

A company lawyer must approve a user manual before it is printed. In audience analysis, the lawyer is a

- [x] gatekeeper
- [ ] secondary reader
- [ ] layperson
- [ ] primary reader

<details><summary>Solution</summary>

A gatekeeper approves the document before it reaches the people it was written for.

**Revise:** [[engineering-design-and-prototyping/37-technical-communication-and-audience-analysis|Technical Communication and Audience Analysis]].

</details>

### (3) Confidential news
<!-- q: mcq id="d84bcde7" marks="1" -->

Which channel suits a confidential message about one worker's pay?

- [ ] A notice board
- [x] A private meeting or a private email
- [ ] A public post
- [ ] The staff group chat

<details><summary>Solution</summary>

A confidential message needs a secure, private channel.

**Revise:** [[english-writing/28-types-and-goals-of-communication|Types and Goals of Communication]].

</details>

### (4) The order of writing
<!-- q: mcq id="1df70947" marks="1" -->

Which order do the steps of the writing process follow?

- [ ] Draft, plan, proofread, revise, edit
- [ ] Edit, draft, plan, revise, proofread
- [x] Plan, draft, revise, edit, proofread
- [ ] Plan, proofread, draft, edit, revise

<details><summary>Solution</summary>

You work from big to small: the plan and structure first, then the sentences, then the typing errors.

**Revise:** [[english-writing/26-pre-writing|Pre-Writing and the Writing Process]].

</details>

### (5) Revising
<!-- q: mcq id="7439c235" marks="1" -->

Moving the recommendation from page 6 to page 1 is an example of

- [ ] formatting
- [x] revising
- [ ] brainstorming
- [ ] proofreading

<details><summary>Solution</summary>

Revising changes the whole document: its order, its gaps and its sections.

**Revise:** [[english-writing/26-pre-writing|Pre-Writing and the Writing Process]].

</details>

### (6) A first look at an article
<!-- q: mcq id="6adc633d" marks="1" -->

In an article review, what does the first pass (5 to 10 minutes) decide?

- [ ] How to repeat the experiment
- [x] Whether the article is worth reading further
- [ ] Whether every calculation is correct
- [ ] Which font the journal uses

<details><summary>Solution</summary>

The first pass covers the title, abstract, introduction, headings and conclusion. Most articles stop there.

**Revise:** [[research/02-reading-papers|Reading Papers]].

</details>

### (7) Weighing an article
<!-- q: mcq id="e6716f6d" marks="1" -->

Which question is part of reviewing an article critically?

- [ ] Is the title in capital letters?
- [ ] Is the author famous?
- [x] Does the evidence support the claim?
- [ ] Is the article long?

<details><summary>Solution</summary>

A review tests the claim against the evidence, not the author's name or the article's length.

**Revise:** [[research/02-reading-papers|Reading Papers]].

</details>

### (8) Following citations backward
<!-- q: mcq id="c65c400d" marks="1" -->

During a library search you find a very useful article. What does "following its citations backward" mean?

- [x] Looking up the older works in its reference list
- [ ] Deleting its old references
- [ ] Reading it from the last page to the first
- [ ] Finding newer articles that cite it

<details><summary>Solution</summary>

An article's list points back to older work. Articles that cite it are newer, so they lead forward.

**Revise:** [[research/02-reading-papers|Reading Papers]], [[research/03-finding-a-problem-and-literature-review|Finding a Problem and the Literature Review]].

</details>

### (9) "Cited by"
<!-- q: mcq id="61e585ce" marks="1" -->

In Google Scholar, the "Cited by" link under an article shows

- [x] later works that cite the article
- [ ] the author's other jobs
- [ ] the works in the article's own list
- [ ] the article's spelling errors

<details><summary>Solution</summary>

It leads forward in time, to newer work built on the article.

**Revise:** [[research/02-reading-papers|Reading Papers]].

</details>

### (10) Using a wiki
<!-- q: mcq id="6a50ffca" marks="1" -->

What is the best way to use a wiki page in an academic report?

- [ ] Copy it, because it is free
- [ ] Cite it as the main source for every fact
- [ ] Trust it, because nobody can edit it
- [x] Read it for a first idea, then find and cite the original sources

<details><summary>Solution</summary>

Many wikis can be edited by anyone, so a fact there needs checking. The page's own source list is a good place to start, and you should cite the original source.

**Revise:** [[research/16-citations-referencing-and-tools|Citations, Referencing and Tools]], [[research/03-finding-a-problem-and-literature-review|Finding a Problem and the Literature Review]].

</details>

### (11) Bent data
<!-- q: mcq id="4e332be6" marks="1" -->

A student changes two test results so that the graph looks smoother. This is

- [ ] paraphrasing
- [ ] fabrication
- [ ] an honest mistake
- [x] falsification

<details><summary>Solution</summary>

Falsification changes real data. Fabrication makes up data that never existed.

**Revise:** [[research/10-research-ethics-and-integrity|Research Ethics and Integrity]].

</details>

### (12) An author
<!-- q: mcq id="634a5ac9" marks="1" -->

Who should be named as an author of an article?

- [ ] The head of department, out of respect
- [ ] Anyone who asks politely
- [x] Someone who made a real contribution to the work
- [ ] A famous person, to attract readers

<details><summary>Solution</summary>

Adding someone who did nothing is called gift authorship, and it is improper.

**Revise:** [[research/10-research-ethics-and-integrity|Research Ethics and Integrity]].

</details>

### (13) A map of the field
<!-- q: mcq id="9b5fef68" marks="1" -->

Which type of publication gathers and organises other people's work on a topic, with no new experiment?

- [ ] A theory paper
- [ ] A datasheet
- [ ] An empirical paper
- [x] A survey (review) paper

<details><summary>Solution</summary>

Its contribution is the map: it groups the work and names the open problems.

**Revise:** [[research/15-paper-types-and-writing-styles|Paper Types and Writing Styles]].

</details>

### (14) An essay
<!-- q: mcq id="8c7ad380" marks="1" -->

What should the introduction of an essay do?

- [ ] Repeat the conclusion word for word
- [ ] Give the detailed results tables
- [ ] List the references in full
- [x] Give the topic and state the main argument

<details><summary>Solution</summary>

An essay argues one main point. The introduction states it, the body supports it, and the conclusion ties it up.

**Revise:** [[research/15-paper-types-and-writing-styles|Paper Types and Writing Styles]].

</details>

### (15) A book as a source
<!-- q: mcq id="2f7bf5f8" marks="1" -->

You need a full, settled explanation of a well-known method. Which source is usually the best start?

- [ ] An advert
- [x] A textbook
- [ ] A conference poster
- [ ] A news headline

<details><summary>Solution</summary>

A book collects knowledge that is already settled. New results appear first in conference papers and journal articles.

**Revise:** [[research/15-paper-types-and-writing-styles|Paper Types and Writing Styles]].

</details>

### (16) The medical style
<!-- q: mcq id="5a3e6fc8" marks="1" -->

Which referencing style would a medical journal most likely ask for?

- [ ] MLA
- [ ] Turabian
- [ ] IEEE
- [x] Vancouver

<details><summary>Solution</summary>

Vancouver is a numbered style used in medicine and pharmacology.

**Revise:** [[research/17-referencing-styles-plagiarism-and-endnote|Referencing Styles, Plagiarism and EndNote]].

</details>

### (17) A red flag
<!-- q: mcq id="bb90cb74" marks="1" -->

Which of these is a red flag for plagiarism in a report?

- [ ] The abstract is short
- [ ] Every figure has a number
- [x] The writing style changes suddenly between sections
- [ ] The references match the citations

<details><summary>Solution</summary>

A sudden change of style, spelling or font suggests that some passages came from another writer.

**Revise:** [[research/17-referencing-styles-plagiarism-and-endnote|Referencing Styles, Plagiarism and EndNote]].

</details>

### (18) Styles in a word processor
<!-- q: mcq id="642eeda9" marks="1" -->

Why should you use the Heading 1 style in Microsoft Word or OpenOffice, not bold text made by hand?

- [x] The program can then build the table of contents
- [ ] The file can then no longer be edited
- [ ] It makes the report shorter
- [ ] It corrects the grammar

<details><summary>Solution</summary>

The program knows a styled line is a heading, so it can number it and list it with its page.

**Revise:** [[research/18-authoring-tools|Authoring Tools]].

</details>

### (19) Editing with others
<!-- q: mcq id="f75a9435" marks="1" -->

Your partner will edit your report in Word, and you want to see every change. Which feature should be on?

- [x] Track Changes
- [ ] Page Break
- [ ] Mail Merge
- [ ] Word Count

<details><summary>Solution</summary>

Track Changes records each insertion and deletion, so you can accept or reject it.

**Revise:** [[research/18-authoring-tools|Authoring Tools]].

</details>

### (20) Where the calculations go
<!-- q: mcq id="281c4ea5" marks="1" -->

In a design report, where do ten pages of detailed calculations belong?

- [ ] In the summary
- [ ] In the introduction
- [ ] On the title page
- [x] In an appendix

<details><summary>Solution</summary>

An appendix keeps them for anyone who wants to check, without interrupting the main text.

**Revise:** [[engineering-design-and-prototyping/36-technical-communication|Technical Communication]].

</details>

### (21) A strong recommendation
<!-- q: mcq id="18d131e2" marks="1" -->

Which is the strongest recommendation for a report?

- [ ] Pumps are very important
- [x] Replace pump 2 before 1 May
- [ ] Pump 2 could perhaps be considered
- [ ] Something should be done soon

<details><summary>Solution</summary>

It says what to do and when, so the reader can act on it.

**Revise:** [[research/24-technical-reports|Technical Reports]].

</details>

### (22) An objective
<!-- q: mcq id="17bc92aa" marks="1" -->

Which is a well-written objective for a final-year project?

- [ ] Water is life
- [x] To measure the flow rate at five taps for 14 days
- [ ] To try our best with the taps
- [ ] To know more about water

<details><summary>Solution</summary>

An objective starts with an action verb and can be checked at the end.

**Revise:** [[research/26-project-and-final-year-reports|Project and Final-Year Reports]].

</details>

### (23) Credibility
<!-- q: mcq id="7478ba61" marks="1" -->

A proposal lists the team's past projects and qualifications. Which kind of persuasion is this?

- [ ] Pathos
- [ ] Logos
- [x] Ethos
- [ ] Hypophora

<details><summary>Solution</summary>

Ethos shows why the reader can trust you. Logos uses evidence and logic, and pathos appeals to what people care about.

**Revise:** [[research/27-technical-proposals|Technical Proposals]].

</details>

### (24) The memo heading
<!-- q: mcq id="4c854145" marks="1" -->

Which lines make up the heading of a memo?

- [ ] Dear, Yours faithfully, Signature
- [x] To, From, Date, Subject
- [ ] Abstract, Keywords, Method
- [ ] Author, Year, Publisher

<details><summary>Solution</summary>

A memo has no greeting or sign-off, because the heading already says who is writing to whom.

**Revise:** [[english-writing/19-memos-netiquette-agendas-and-minutes|Memos, Netiquette, Agendas and Minutes]].

</details>

### (25) Action items
<!-- q: mcq id="c68ff896" marks="1" -->

What should an action item in the minutes of a meeting contain?

- [ ] The next meeting's menu
- [ ] The chairman's opinion of each member
- [x] Who will do what, and by when
- [ ] Every word that was said

<details><summary>Solution</summary>

Minutes record decisions and actions, so each action needs a name, a task and a date.

**Revise:** [[english-writing/19-memos-netiquette-agendas-and-minutes|Memos, Netiquette, Agendas and Minutes]].

</details>

### (26) A hard question
<!-- q: mcq id="1204e743" marks="1" -->

After your presentation, someone asks a question you can't answer. What should you do?

- [ ] Pretend you didn't hear
- [x] Say you don't know, and offer to find out
- [ ] Make up an answer quickly
- [ ] Tell them it was a bad question

<details><summary>Solution</summary>

An honest "I don't know" keeps the audience's trust. A guess that turns out wrong loses it.

**Revise:** [[english-writing/30-public-speaking|Public Speaking]].

</details>

### (27) One voice
<!-- q: mcq id="76354aa8" marks="1" -->

In a crisis, why should an organisation use one spokesperson?

- [ ] So that the news comes out slowly
- [ ] So that nobody else has to work
- [x] So that every message says the same thing
- [ ] So that bad news stays secret

<details><summary>Solution</summary>

If different people give different facts, the public stops believing all of them.

**Revise:** [[english-writing/31-crisis-and-public-communication|Crisis and Public Communication]].

</details>

### (28) Adobe Acrobat
<!-- q: mcq id="746bc70e" marks="1" -->

What is Adobe Acrobat mainly used for?

- [x] Making and reading PDF files
- [ ] Editing photographs
- [ ] Recording sound
- [ ] Writing computer programs

<details><summary>Solution</summary>

Acrobat is the PDF program. A PDF looks the same on any computer, so it suits finished documents.

**Revise:** [[computer-graphics/39-adobe-graphics-packages|Adobe Graphics Packages]].

</details>

### (29) Adobe Illustrator
<!-- q: mcq id="7233ebfd" marks="1" -->

Your team needs a logo that stays sharp on a business card and on a large banner. Which program suits the job?

- [x] Adobe Illustrator
- [ ] Adobe Acrobat
- [ ] Notepad
- [ ] Adobe Photoshop

<details><summary>Solution</summary>

Illustrator draws vector pictures, stored as lines and curves, so they stay sharp at any size.

**Revise:** [[computer-graphics/39-adobe-graphics-packages|Adobe Graphics Packages]].

</details>

### (30) Macromedia
<!-- q: mcq id="9523e5f6" marks="1" -->

Macromedia was the company behind which two programs, before Adobe bought it in 2005?

- [ ] Word and Excel
- [ ] Photoshop and Acrobat
- [x] Flash and Dreamweaver
- [ ] Zotero and EndNote

<details><summary>Solution</summary>

Flash made animations for web pages, and Dreamweaver built websites. Adobe stopped supporting Flash Player at the end of 2020.

**Revise:** [[computer-graphics/39-adobe-graphics-packages|Adobe Graphics Packages]].

</details>

## About this mock exam

The questions are ours, in the format of the 2025/2026 paper: a compulsory Question 1, any two of four others, and 30 objective questions. The 2-hour total is our estimate, because the paper gives a time only for Section A. Every topic in the GEG 411 outline is tested at least once. The health centre, the kiosk, the university and the book are invented, with example prices and scores. Every number, word limit and picture is checked by `scripts/diagrams/geg411_mocks.py` (`checks_mock5`).
