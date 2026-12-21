---
id: 374801bc-7fec-4c49-9f05-7a37163dffd6
kind: reference
---

# MATLAB — Interview Prep

Question bank from [[languages/11-matlab/index|the MATLAB course]]. **MATLAB interviews test where code runs, what a whole-table operator really does, and whether you label a model as a model**. Saying which values you worked out and which a real run produced is half of what this round tests.

Format: the question, what a **strong answer covers**, and the **detail worth adding** that separates memorised from understood. The marker on each question carries its level and how often it comes up.

## Files
1. [[languages/11-matlab/interview/01-environment-and-mfiles|01 — Environment and M-Files]] — $10$ questions: the five desktop places, a fresh tour trace, semicolon echo suppression, `ans` overwriting, `clear` against `clc`, script against function workspaces, the two-output bracket, help by name against help by job, comments as help text, names that must match files
2. [[languages/11-matlab/interview/02-matrices-and-programming|02 — Matrices and Programming]] — $11$ questions: column-major linear indexing on fresh numbers, `end`-relative indexing, colon generation including the empty shape, logical counts, matrix product against element-wise, transpose against conjugate transpose, `for` and `while` traces, one-branch conditions, counting from $1$, growing arrays counted
3. [[languages/11-matlab/interview/03-visualisation-toolboxes-and-symbolic|03 — Visualisation, Toolboxes and Symbolic]] — $10$ questions: computed plot data and the crossing between $x = 3$ and $x = 4$, `hold` against replace and panel numbering, toolbox presence, the carried convolution trace with a fresh kernel, transfer values and poles, image fragments over a computed cut, round trips exact against rounded with the $\frac{1}{300}$ loss, fresh symbolic expand–differentiate–solve traces, and the numeric-versus-symbolic honesty line

## The three answers that matter most

If you prepare nothing else:

1. **"Column-major or across the top row? Predict $D(3)$."** (02, Column-major linear indexing) — $[7\ 4\ 2\ 11\ 9\ 3]$ against the across-the-top guess is the subject's signature surprise in one answer, and the follow-up about where $9$ lives separates tracing from reciting.
2. **"Matrix `*` against element-wise `.*` — which rule, which sizes?"** (02, Matrix product against element-wise) — the fresh product $\begin{bmatrix} 4 & 10 \\ 13 & 22 \end{bmatrix}$ against paired positions is the classic MATLAB slip, asked the way an interviewer asks it.
3. **"Why labelled modelled, not MATLAB output — even though your fractions are exact?"** (03, The numeric-versus-symbolic honesty line) — provenance under pressure: exactness is not a run, and saying so unprompted is this subject's whole modelled discipline in one sentence.

## Where the rest lives

| Round | Where it lives |
|---|---|
| Data science depth | [[data-science/index|Data Science]] — tables, statistics and visualisation in Python, where loose ends from file 03's plotting questions belong |
| Machine learning round | [[machine-learning/interview/index|Machine Learning interview prep]] — the exam-bank form of the neighbouring subject |
| Python round | [[languages/06-python/interview/index|Python interview prep]] — the data-model round, and the language this subject's models were computed in |
| The capstone build | [[languages/11-matlab/08-capstone-1-logwatch-mt-parse-and-aggregate|08 — Capstone 1: Logwatch-MT]], [[languages/11-matlab/09-capstone-2-logwatch-mt-report-and-interchange|09 — Capstone 2: Logwatch-MT]], [[languages/11-matlab/10-capstone-3-logwatch-mt-fit-and-plot|10 — Capstone 3: Logwatch-MT]] — the spoken counts above, assembled into one programme |
| Language projects | [[languages/projects|Languages — Projects]] — where a real MATLAB or Octave run of these fragments would graduate into a build |
| Every interview bank | [[INTERVIEW|Interview Prep]] |

## About this bank

- **Checked:** no MATLAB, Octave, numpy or sympy was available, so every programme is a labelled fragment, written but not run, and every value is a worked trace checked by the subject's diagram script.

## Related
- [[languages/11-matlab/index|MATLAB course]]
- [[languages/08-swift/interview/index|Swift interview prep]] — another bank whose answers are worked out rather than run
- [[languages/01-java/interview/index|Java interview prep]] — a bank whose code was run
