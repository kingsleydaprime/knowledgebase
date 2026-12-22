---
id: 34ba67ec-982e-426b-a352-2389fb055789
---

# Peer Review and Rebuttals

Peer review is other experts judging a paper before it's published, and a rebuttal (or response letter) is the author's reply, answering each point the reviewers raised.

## Before you start
<!-- bite: fb2603cd-fda2-48a6-8102-e229c29b4d01 -->

Read [[research/19-venues-and-publication|Venues and the Publication Process]] first, and have your paper submitted or ready in `submission/`. Critical reading from [[research/02-reading-papers|Reading Papers]] and the threats to validity from [[research/07-methodology-and-experiment-design-2|Methodology and Experiment Design 2]] come back here, from the reviewer's side.

After this lesson you will be able to:

1. explain how review works, and what reviewers judge a paper on;
2. read a set of reviews calmly and sort each comment by what it needs;
3. write a response that answers every point, politely, with a change or a reason;
4. say why papers usually get rejected, and check your own paper for it;
5. write a fair, specific review of someone else's paper.

## What peer review is
<!-- bite: 3e626a20-b4f4-4cac-bfb2-f26f119a67b1 -->

When you submit a paper, the editor (for a journal) or the programme chair (for a conference) sends it to two to four **reviewers**: researchers in your area, usually unpaid volunteers. Each reads it and writes a **review**: what the paper claims, what's good, what's wrong, and a recommendation. The editor reads the reviews and decides: accept, revise, or reject.

Review is how a field filters what it builds on. It's slow and imperfect, and it can sting. But a good review is the most careful reading your paper will ever get, for free, from experts. Learning to use it, and to give it, is half of being a researcher.

## Where we stopped
<!-- bite: 09cde5fd-d0d9-421b-b72b-8b9a52b49e12 -->

Your paper is submitted, or ready in `submission/` with a date. Real reviews take weeks or months, so this lesson gives you a **practice set**: five reviewer comments on the weather paper, the kind a real reviewer would make. You'll sort them, answer them in a response letter, and change the paper. Then you'll review a classmate's paper, to see it from the other side.

## Think of it like this
<!-- bite: 1249d4ff-69ce-4484-b299-87bc210d06e9 -->

Think of a tailor's fitting. You put on the new suit, and the tailor pins it: "Sleeve too long. Shoulder pulls here. This seam is fine." Some pins are right, one is a matter of taste, and once the tailor is just wrong about how you'll wear it. You don't argue with the pins, and you don't obey every one blindly: you fix what's right, and explain what isn't.

Reviews are a fitting for your paper.

**Where the analogy stops working.** You can talk to a tailor as they pin. Reviewers usually can't be asked what they meant, so your response must answer what they wrote, as well as what they probably meant.

## How review works
<!-- bite: b1b6512e-3565-4efc-a647-8d3172843624 -->

1. **Who sees whom.** In **single-blind** review, you don't know the reviewers; in **double-blind**, they don't know you either. In **open review** (some venues, such as those on OpenReview) reviews and replies are public.
2. **The criteria**, almost everywhere:
   1. **Soundness:** are the claims supported by the evidence?
   2. **Novelty:** is it new?
   3. **Significance:** does it matter to anyone?
   4. **Clarity:** can a reader follow it?
3. **Scores.** Reviewers give an overall score and a **confidence** in their own judgement.
4. **The decision.** A conference often allows one short **rebuttal** before deciding. A journal decides **accept**, **minor revision**, **major revision** or **reject**; with a revision, you change the paper and send it back with a **response letter**, sometimes for several rounds.

## Why papers get rejected
<!-- bite: 5119d9e5-7611-4ee8-b5c4-638c9dd1d121 -->

Most rejections come from a short list, and most could have been prevented before submission:

1. **Unclear contribution.** The reviewer can't say what's new.
2. **Weak comparison.** No baseline, or a straw-man one.
3. **Overclaiming.** The abstract promises more than the results show.
4. **Too little evidence**: too few trials, days or samples for the claim.
5. **Poor writing** that hides a good idea.
6. **Wrong venue**: out of scope.

Every one of these has a lesson earlier in this subject. Before submitting, read your own paper as a reviewer looking for exactly these six.

## Reading your reviews
<!-- bite: 33b35412-454e-4a4c-b4e4-6cc3fca8b79d -->

The first read of a review hurts, even for experienced researchers. Rejection is the usual outcome at selective venues, and reviewers write bluntly. So:

1. **Read once, then wait a day** before replying. Nothing good is written angry.
2. **Assume good faith.** A reviewer who misunderstood is telling you where your paper was unclear.
3. **Separate the signal.** Most comments are fair; a few are wrong; some are preferences.
4. **Sort every comment** into one of four kinds:
   1. **Must fix**: a real error or a missing piece.
   2. **Should clarify**: the reviewer misread something the paper could say better.
   3. **Can't do**: fair, but needs new data you can't get now; say so, and add it as a limitation.
   4. **Disagree**: wrong or out of scope; reply politely, with a reason.

## Practice reviews of the weather paper
<!-- bite: a1d7c2c4-d6eb-4248-a4c4-37cd434e7289 -->

Here are five comments of the kind real reviewers make. They're written for this lesson, as practice:

1. **R1:** "28 days at one site cannot support the abstract's claim that app B is 'the most accurate free app in Lagos'."
2. **R2:** "The authors test three apps against the baseline with no correction for multiple comparisons."
3. **R3:** "Why is 50% chosen as the threshold for 'the app says rain'? A different threshold might change the ranking."
4. **R4:** "The gauge was read at 7 am. Rain that fell overnight could be counted on the wrong day."
5. **R5:** "The authors should build a neural network to predict rain more accurately than these apps."

Before reading on, sort each into must fix, should clarify, can't do or disagree.

## Sorting the practice reviews
<!-- bite: 2a4f02b4-8329-4e05-ae92-9656328f057d -->

1. **R1, must fix.** It's right: the claim overreaches. Narrow it: "at one site in Yaba, over 28 days in June 2026".
2. **R2, must fix.** Also right. With three tests, the Bonferroni line is $0.05 / 3 \approx 0.017$. App B's $p \approx 0.09$ wasn't significant at 0.05 anyway, so the conclusion doesn't change, but the paper should say so.
3. **R3, should clarify, plus a small addition.** The 50% threshold was fixed in `plan.md` *before* any data came in, which protects against picking the threshold that wins. Say that. Rerunning `analyse.py` at 40% and 60% and reporting whatever it shows is a cheap, honest extra.
4. **R4, should clarify.** The paper's Limitations section already discusses it ([[research/12-scientific-writing-craft|lesson 12]]'s reverse outline had that paragraph). Point the reviewer to it, and make it easier to find.
5. **R5, disagree.** Building a forecaster is a different paper. Thank them, and say the study evaluates apps people actually use.

## Writing the response
<!-- bite: 7ee30d87-343f-42fb-9a6a-cc23c3f8ac5c -->

A response letter, or rebuttal, has a fixed shape: quote each comment, reply, and say exactly what changed and where.

![How a response letter is laid out, with three rows from the practice reviews of the weather paper. Each row has the reviewer's comment quoted, your reply, and the exact change made to the paper. Reviewer 1 says 28 days at one site cannot support the most accurate app in Lagos; the reply agrees and the abstract and conclusion now name the site and month. Reviewer 2 says there was no correction for three tests; the reply agrees and adds the Bonferroni line, 0.05 divided by 3, about 0.017, which leaves p about 0.09 not significant. Reviewer 5 asks for a neural network; the reply politely says it is out of scope and names it as future work](images/rs-response-letter.svg)

## The rules of a good response
<!-- bite: d7a4cdbe-5519-465e-af6a-cf141666f84d -->

1. **Thank the reviewers** once, briefly, at the start. Not in every reply.
2. **Answer every comment**, even the small ones. An ignored comment looks like a dodge.
3. **Concede what's fair**, quickly and without grovelling: "Agreed; we have narrowed the claim."
4. **Disagree with evidence, not tone**: "We respectfully disagree: the 50% threshold was fixed before data collection (Section 3)."
5. **Point to the change**: section, paragraph, or quoted new text.
6. **A conference rebuttal is short**, often 500 words or one page: answer the comments that could change the decision first.

## Revise and resubmit
<!-- bite: 352cf055-e051-4582-ae7a-79ef4111f0ad -->

A journal's **major revision** is good news: the editor wants the paper, if you fix it. Work through it systematically:

1. Number every comment from every reviewer in a table: comment, kind, what you'll do, done.
2. Make the changes in `paper.md` (your source), rebuild, and move it into the template.
3. Write the response letter from the table, in the shape above.
4. Some journals also want a version with the changes highlighted, or tracked: [[research/18-authoring-tools|lesson 18]]'s track changes does it.
5. Check nothing new crept in: a fix in the Results often needs a matching fix in the abstract.

## Being a good reviewer
<!-- bite: 78846f7c-1fd2-4423-9e05-96cd8f6156df -->

Sooner or later you'll review someone else's paper, and doing it is the fastest way to write better papers yourself. A good review is:

1. **Fair**: it judges the paper that was written, not the one you'd have written.
2. **Specific**: "Table 2 has no baseline" helps; "the experiments are weak" doesn't.
3. **Constructive**: each problem comes with what would fix it.
4. **Kind in tone**, firm in substance. Write what you'd say to the author's face.
5. **On time**, and **confidential**: you don't share or use unpublished ideas.

A simple shape: a two-sentence summary of what the paper claims; its strengths; major concerns (could change the decision); minor issues (typos, clarity); and a recommendation with your confidence.

## The system's flaws
<!-- bite: 3cd42e14-e040-443b-a674-46b7f6ac0e28 -->

Peer review is the best filter we have, and it's flawed:

1. **Noise.** The same paper can get very different scores from different reviewers; experiments at big conferences have shown many decisions would flip with a different set of reviewers.
2. **Overload.** Good reviewers are busy, and some reviews are rushed.
3. **Bias**: towards famous names (which double-blind tries to remove), towards fashionable topics, against negative results.
4. **Slowness**, in journals especially.

Reforms include open review, publishing the reviews with the paper, and registered reports (a study's plan reviewed *before* the data is collected). Knowing the flaws helps you keep one rejection in proportion: it's evidence about your paper, not a verdict on you.

## Step 1: sort the practice reviews
<!-- bite: 719843f8-afa1-4b04-849c-ca7e7cbb40d1 -->

Make `reviews.md` and paste in the five practice comments (R1–R5). Next to each, write its kind (must fix, should clarify, can't do, disagree) and one line on what you'll do, *before* comparing with [Sorting the practice reviews](#sorting-the-practice-reviews).

If you have real reviews by now, sort those instead.

**Done when** every comment has a kind and an action, and you've compared your sorting with the lesson's and can explain any difference.

## Step 2: change the paper
<!-- bite: 433c10c0-231d-4d6c-9c39-344383597265 -->

Make every change your sorting calls for, in `paper.md`:

1. **R1:** narrow the claim in the abstract and conclusion to the site and month.
2. **R2:** add the multiple-comparisons sentence to Results.
3. **R3:** say the threshold was fixed in advance; rerun `analyse.py` with `RAIN_CHANCE` set to 40, then 60, and report what it shows in one or two sentences.
4. **R4:** make the limitation about the 7 am reading easy to find.

Rebuild `paper.docx` with pandoc, and carry the changes into `paper-final.docx`.

**Done when** each must-fix and should-clarify comment has a matching change in the paper, and the abstract still agrees with the Results.

## Step 3: write the response letter
<!-- bite: 458fd131-bd21-48fb-96fc-44a546a32726 -->

Write `response.md`: a one-line thank-you, then one block per comment:

```markdown
**R2.** "The authors test three apps against the baseline with no correction
for multiple comparisons."

**Response.** Agreed. With three tests, the Bonferroni threshold is
0.05 / 3 ≈ 0.017. App B's p ≈ 0.09 was not significant at 0.05, so the
conclusion is unchanged, and Section 4 now says so.

**Change.** Section 4, second paragraph: new sentence on the correction.
```

**Done when** all five comments have a response and either a change (with its location) or a reason, and an outside reader finds no reply rude or defensive.

## Step 4: review someone else's paper
<!-- bite: 28236e75-a784-4811-8cd5-fc8a4d3e6484 -->

Swap papers with a classmate (or take a short paper from a recent workshop in your area). Write `review.md` in the reviewer's shape:

```markdown
## Summary (what the paper claims, in two sentences)
## Strengths
## Major concerns (each with what would fix it)
## Minor issues
## Recommendation and confidence
```

Use the six reasons papers get rejected as your checklist.

**Done when** every concern in your review is specific and says what would fix it, and you've noted, in `journal.md`, one thing reviewing taught you about your own paper.

## Your project so far
<!-- bite: 9d031b3a-3350-4536-b35a-23360ade39b1 -->

```text
my-study/
├── ...               (journal, logs, plan, data, scripts, figures, paper files, as before)
├── journal.md        ← + one lesson from reviewing someone else's paper
├── reviews.md        ← NEW: every reviewer comment, sorted, with an action
├── response.md       ← NEW: the response letter, one reply per comment
├── review.md         ← NEW: your review of a classmate's paper
├── paper.md          ← revised: narrower claim, multiple-test note, threshold check
└── submission/       ← updated files for the revised submission
```

**Done when** every comment is sorted and answered, the paper carries the changes, and your review of another paper is specific and constructive.

## Terms used in this lesson
<!-- bite: 7b5027cc-ca53-424f-aa25-bba05654ae54 -->

1. **Peer review** is experts judging a paper before publication; **reviewers** do the judging, an **editor** or **programme chair** decides.
2. A **rebuttal** is a conference's short author reply to reviews before the decision; a **response letter** is a journal author's reply with a revised paper.
3. **Major revision** and **minor revision** are journal decisions asking for changes before acceptance.
4. **Soundness, novelty, significance and clarity** are the four usual review criteria.
5. **Open review** makes the reviews (and sometimes reviewers' names) public.
6. A **registered report** is a study whose plan is peer-reviewed before the data is collected.

## Common pitfalls and traps
<!-- bite: 5dc13613-8ebc-435d-8f0b-a78b57721e82 -->

1. **Replying angry**, the day the reviews arrive.
2. **Ignoring a comment** you don't like.
3. **Promising** a change in the response and not making it in the paper.
4. **Arguing tone instead of evidence**: "the reviewer clearly didn't read the paper".
5. **Over-conceding**: agreeing to a wrong comment and damaging the paper to please a reviewer.
6. **As a reviewer, being vague**: "needs more experiments" with no word on which.

## Check your understanding
<!-- bite: ad635082-982e-40f3-b441-0abf504ff92e -->

Try each one before you open the answer.

1. <!-- q: mcq id="8d3b6f0e" -->
   A reviewer writes: "The paper never says how many farms were in the study." It does, in Section 3, paragraph 4. What kind of comment is this, and what do you do?

   - [ ] Disagree: tell the reviewer to read more carefully
   - [x] Should clarify: the number was easy to miss, so state it earlier (say, in the abstract and the start of Section 3) and point the reviewer to it
   - [ ] Must fix: collect more farms
   - [ ] Ignore it: the reviewer is wrong

   <details><summary>Answer</summary>

   If a careful expert missed it, others will too. Make it easier to find, and reply politely with where it now is.

   </details>

2. <!-- q: mcq id="f2a7c95b" -->
   Which reply to a reviewer is best?

   - [ ] "The reviewer has clearly misunderstood our work."
   - [ ] "We thank the reviewer for this extremely insightful and valuable comment, which we deeply appreciate."
   - [x] "Agreed. We have added the open-air baseline to Table 2 (Section 4, last paragraph)."
   - [ ] "This is beyond the scope of our paper." (with no reason)

   <details><summary>Answer</summary>

   The third concedes briefly and points to the exact change. The first is defensive, the second is grovelling, and the fourth dismisses without a reason.

   </details>

3. <!-- q: mcq id="05e9b1c4" -->
   A paper's abstract says its solar dryer "eliminates post-harvest losses", but the results show losses fell from 30% to 12% in one village. Which rejection reason does this risk?

   - [ ] Wrong venue
   - [x] Overclaiming
   - [ ] No baseline
   - [ ] Poor writing

   <details><summary>Answer</summary>

   "Eliminates" promises more than a fall to 12% in one village shows. Narrow the claim: "cut losses from 30% to 12% in one village over one season".

   </details>

4. <!-- q: exact id="b7d40e2a" answer="0.0125" -->
   A paper runs four significance tests and uses the Bonferroni correction with a 0.05 level. What threshold should each p-value be compared with?

   <details><summary>Answer</summary>

   $0.05 / 4 = 0.0125$. Each test must come in below 0.0125 to count as significant.

   </details>

5. <!-- q: mcq id="6c1f8a37" -->
   Which comment from a reviewer is most useful to the author?

   - [ ] "The evaluation is weak."
   - [ ] "I didn't enjoy this paper."
   - [x] "Table 2 compares the new pump only with a 1990s model; adding a current market model would show whether the gain is real."
   - [ ] "Needs more work."

   <details><summary>Answer</summary>

   It's specific (which table, what's missing) and constructive (what would fix it). The others give the author nothing to act on.

   </details>

6. <!-- q: open id="2e8b5d16" -->
   A reviewer asks you to add a full year of data. You only have one month, and can't collect more before the deadline. How do you respond?

   <details><summary>Answer</summary>

   Acknowledge that a longer study would be stronger, explain honestly that a year of data isn't possible within this revision, and make it a stated limitation and future work in the paper (narrowing any claim that depended on it). For example: "We agree a full year would capture both seasons. This study covers June only; we now say so in the abstract and list a year-long study as future work (Section 6)."

   </details>

## Before moving on
<!-- bite: 9fc8a956-826e-45db-9cf6-cb152f263c3e -->

You're done when you can explain how review works and its four criteria, sort comments into must fix, should clarify, can't do and disagree, write a response that answers every point with a change or a reason, check your own paper for the common rejection reasons, and write a specific, constructive review.

Recap: reviewers judge soundness, novelty, significance and clarity. Read reviews once, wait, then sort every comment. Concede what's fair, clarify what was missed, state limits you can't fix, and disagree with evidence. Answer every comment and point to the change. When you review, be fair, specific, constructive and kind.

**Next:** [[research/21-presenting-and-defending|Presenting and Defending]]. Your paper has survived review. Last step: standing up and telling people about it, in a talk, on a poster, or in a defence.

## Related
<!-- bite: bb4c31db-efd4-4e0a-8bcc-b51ba89caaf2 -->

- [[research/02-reading-papers|Reading Papers]]: critical reading, the reviewer's main skill.
- [[research/07-methodology-and-experiment-design-2|Methodology and Experiment Design 2]]: where most rejections are prevented.
- [[research/09-analyzing-and-interpreting-results-2|Analysing and Interpreting Results 2]]: the multiple-comparisons correction behind R2.
- [[research/19-venues-and-publication|Venues and the Publication Process]]: where the reviews come from.

## About this lesson
<!-- bite: 990ac580-1d2a-4aeb-9cbf-72d00cf2ab83 -->

**Level:** intermediate. Lesson 20 of the research subject, part C (getting it out). It covers how peer review works and its criteria, why papers get rejected, reading reviews, five practice reviews of the weather paper sorted and answered, the response letter, revise and resubmit, being a good reviewer, and the system's flaws. It moves the running study forward: `reviews.md` sorts the comments, the paper is revised, `response.md` answers every point, and `review.md` reviews someone else's paper.

**Sources:** standard conference and journal review practice (reviewer guidelines from IEEE, ACM and NeurIPS); the NeurIPS 2014 and 2021 consistency experiments on review noise; the Center for Open Science on registered reports. The five practice reviews are written for this lesson. Written to the course standard on 2026-12-08; the picture comes from `scripts/diagrams/research.py`, which asserts the Bonferroni number.
