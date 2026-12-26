---
id: 1de89b9e-6a05-4934-b34b-59eaede7efb8
---

# Capstone 1: Parsing and Aggregating Logwatch

**Logwatch takes a web-server log fixture, parses each line into host, path and status vectors, and aggregates them into counts that a later simulation and fit can use.**

## Before you start
<!-- bite: 6c8de632-4958-4548-b001-9e0fa1a740f7 -->

You should be able to build and subset a data frame from [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]], and condition on a group from [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]]. This capstone puts those pieces together into one programme.

After this lesson you will be able to:

1. Read one log line and name its host, path and status fields.
2. Say how the $24$ fixture lines become three length-$24$ vectors and one data frame.
3. Aggregate by host, by path, by status and by status class, and check the totals agree.
4. Compute the fixture success rate and success rates inside each host.

Nothing here was run on the authoring machine: there is no R there (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R line below is written-not-run. Every count is computed in pure Python in `scripts/diagrams/r_course.py`, where the fixture is generated deterministically in the script.

## What parsing and aggregating logwatch is
<!-- bite: ab9b7368-6cb6-4af8-9c8f-0fe4ff4ff118 -->

[[languages/12-r/08-modelling-real-data-1|Lesson 08]] fitted a line to one small frame. But what happens when the data arrive as text lines nobody has counted yet? Logwatch starts there: $24$ log lines are the raw material, parsing turns each line into fields, vectors hold the fields column by column, and aggregation counts them by host, by path and by status class. The counts are the capstone's foundation — the simulation in [[languages/12-r/11-capstone-2-simulating-the-success-rate|lesson 11]] needs a success rate, and only an honest count can supply one.

## Think of it like this
<!-- bite: 49ec6a74-afff-4f9b-b89d-a93dbbc628fc -->

Think of a gatekeeper's tally book at a school gate. Each line is one pupil passing through: who it was, where they came from, whether they got in. Copying the book page into three neat columns — names, origins, admitted or not — lets you count admissions per class without rereading every page.

**Where the analogy stops working.** A tally book is written by a person who already decided the columns. A log line arrives as one text chain, and the columns have to be recovered from its spaces and quotes. That recovery is parsing, and it is where a sloppy reader loses the status entirely.

## Where we stopped
<!-- bite: 1277b01d-8d37-4361-aefc-548496df61a7 -->

The lessons so far built named pieces: vectors and frames in [[languages/12-r/02-vectors-and-data-frames|lesson 02]], draw vectors in [[languages/12-r/04-sampling-from-distributions-1|lesson 04]], conditioning in [[languages/12-r/06-probability-ideas-in-r-1|lesson 06]], and the fitted frame `week_frame` in [[languages/12-r/08-modelling-real-data-1|lesson 08]]. This capstone picks those names up and assembles them into one programme, logwatch-r. The assembly begins with a fixture — $24$ log lines generated in the diagram script, so every count below can be re-verified. The R lines are still fragments to fill in; that filling is the Practice, at the end.

## Terms used in this lesson
<!-- bite: b7cb40b7-2a66-44ca-84ff-7cfadd9ccd49 -->

1. **Log line**: One text line recording one request: host first, then the request in quotes, then a status code and a size. Example shape only — the fixture itself is Step 1.
2. **Host**: The computer named at the start of the line, here ada, bola or chidi.
3. **Path**: The requested address inside the quotes, here `/index.html`, `/scores.csv`, `/report.csv` or `/old-page`.
4. **Status**: The whole number after the quoted request, here $200$, $301$, $404$ or $500$.

## Terms used in this lesson: counting the fields
<!-- bite: 03c6cb17-8e3f-4430-afcc-eda3d9b18f8f -->

5. **Parse**: Recover fields from one text line by its spaces and quotes: host from the front, path from inside the quotes, status from after them.
6. **Aggregate**: Count grouped values: how many lines per host, per path, per status class.
7. **Status class**: The family a status belongs to, named by its first digit: $200$ is class 2xx, $404$ is class 4xx. Success in this capstone means class 2xx.
8. **Fixture**: A small fixed input made for teaching, here $24$ log lines whose counts are known in advance and asserted in the model.

## Step 1: the fixture, first twelve lines
<!-- bite: 94935365-d476-493b-80a4-4e51119011b5 -->

The fixture is a teaching file, `logwatch.log`, generated deterministically in the script: hosts cycle ada, bola, chidi; paths cycle through four addresses; sizes cycle $512, 1024, 768, 2048$. Its first $12$ lines:

```text
ada - - [16/Dec/2026:09:00:00 +0100] "GET /index.html HTTP/1.1" 200 512
bola - - [16/Dec/2026:09:01:00 +0100] "GET /scores.csv HTTP/1.1" 200 1024
chidi - - [16/Dec/2026:09:02:00 +0100] "GET /report.csv HTTP/1.1" 200 768
ada - - [16/Dec/2026:09:03:00 +0100] "GET /old-page HTTP/1.1" 200 2048
bola - - [16/Dec/2026:09:04:00 +0100] "GET /index.html HTTP/1.1" 404 512
chidi - - [16/Dec/2026:09:05:00 +0100] "GET /scores.csv HTTP/1.1" 200 1024
ada - - [16/Dec/2026:09:06:00 +0100] "GET /report.csv HTTP/1.1" 200 768
bola - - [16/Dec/2026:09:07:00 +0100] "GET /old-page HTTP/1.1" 301 2048
chidi - - [16/Dec/2026:09:08:00 +0100] "GET /index.html HTTP/1.1" 200 512
ada - - [16/Dec/2026:09:09:00 +0100] "GET /scores.csv HTTP/1.1" 404 1024
bola - - [16/Dec/2026:09:10:00 +0100] "GET /report.csv HTTP/1.1" 200 768
chidi - - [16/Dec/2026:09:11:00 +0100] "GET /old-page HTTP/1.1" 200 2048
```

**Done when** you can point at one line and name its host, its path and its status without counting characters.

## Step 1: the fixture, the remaining twelve lines
<!-- bite: 104ff0ab-ee20-4047-aba2-e5a17db73c1e -->

The same file continues to $24$ lines. Lines $13$ to $24$:

```text
ada - - [16/Dec/2026:09:12:00 +0100] "GET /index.html HTTP/1.1" 200 512
bola - - [16/Dec/2026:09:13:00 +0100] "GET /scores.csv HTTP/1.1" 500 1024
chidi - - [16/Dec/2026:09:14:00 +0100] "GET /report.csv HTTP/1.1" 404 768
ada - - [16/Dec/2026:09:15:00 +0100] "GET /old-page HTTP/1.1" 200 2048
bola - - [16/Dec/2026:09:16:00 +0100] "GET /index.html HTTP/1.1" 200 512
chidi - - [16/Dec/2026:09:17:00 +0100] "GET /scores.csv HTTP/1.1" 200 1024
ada - - [16/Dec/2026:09:18:00 +0100] "GET /report.csv HTTP/1.1" 301 768
bola - - [16/Dec/2026:09:19:00 +0100] "GET /old-page HTTP/1.1" 200 2048
chidi - - [16/Dec/2026:09:20:00 +0100] "GET /index.html HTTP/1.1" 200 512
ada - - [16/Dec/2026:09:21:00 +0100] "GET /scores.csv HTTP/1.1" 200 1024
bola - - [16/Dec/2026:09:22:00 +0100] "GET /report.csv HTTP/1.1" 200 768
chidi - - [16/Dec/2026:09:23:00 +0100] "GET /old-page HTTP/1.1" 200 2048
```

The fixture is the whole input. Nothing is drawn from it yet, and no count below is trusted until the parse step produces fields to count.

**Done when** you can say the file holds $24$ lines and what cycles from line to line.

## Step 2: parse each line into three vectors
<!-- bite: d6823666-566b-4f76-ab80-3c3631880e3e -->

Parsing reads each line the same way: the first word (up to the first space) is the host; inside the quotes, the second word is the path; the first word after the closing quote is the status. Run over all $24$ lines, that gives three length-$24$ vectors — [[languages/12-r/02-vectors-and-data-frames|lesson 02]]'s columns, filled from text instead of typed by hand. The Python model below does exactly that split and asserts the recovered rows equal the fixture rows it generated.

In R the same assembly is spelled as fragments over the parsed vectors. The spec you fill in the Practice is: one host entry, one path entry and one status entry per line, in file order, with the first entries as shown:

```r
host <- c("ada", "bola", "chidi", "ada")        # fragment: fill all 24, in file order
path <- c("/index.html", "/scores.csv",
          "/report.csv", "/old-page")          # fragment: fill all 24, in file order
status <- c(200, 200, 200, 200)                 # fragment: fill all 24, in file order
```

**Done when** you can state the three fields of any line, their vector lengths after parsing, and why order must match the file.

## Seeing the capstone pipeline
<!-- bite: 7cc22a2f-a4b9-4f1f-bf30-8a5ec087dc0d -->

The whole capstone on one line, before the finer counting bites:

![Logwatch capstone pipeline modelled from computed values, not R output: a 24 line log fixture parses to host, path and status vectors in a 24 row data frame, aggregates by host, path and status class to 18 successes out of 24, then feeds a seeded simulation and an exact fit](images/r-logwatch-pipeline.svg)

## Step 3: aggregate — counts that must agree with each other
<!-- bite: a5cb922c-ea80-4322-b919-906f67ad50d6 -->

Counting the parsed fields by each grouping gives four tables, all asserted in the model:

| Grouping | Counts |
|---|---|
| By host | ada $8$, bola $8$, chidi $8$ |
| By path | each of the four paths $6$ |
| By status | $200$: $18$, $301$: $2$, $404$: $3$, $500$: $1$ |
| By status class | 2xx: $18$, 3xx: $2$, 4xx: $3$, 5xx: $1$ |

Every grouping sums to $24$ — the first honesty check. Success, meaning class 2xx, is $18$ of $24$:

$$\frac{18}{24} = \frac{3}{4}$$

**Done when** you can reproduce all four count sets from the fixture and say why each must sum to $24$.

## Step 4: one frame, subset the way lesson 02 taught
<!-- bite: 97209549-14bf-434b-a292-07d637d9c757 -->

The three vectors become one frame, `log_frame`, by [[languages/12-r/02-vectors-and-data-frames|lesson 02]]'s equal-length rule. From there the old shapes run again on log data: take the status column whole, take one row by position, and keep only the rows whose status is class 2xx — that keep-test is what [[languages/12-r/06-probability-ideas-in-r-1|lesson 06]] called conditioning, now on fixture rows instead of rain.

```r
log_frame <- data.frame(host = host, path = path, status = status)
# fragment: 24 rows; the success subset should keep 18 rows
log_frame$status >= 200 & log_frame$status < 300
# fragment: should be TRUE exactly on the 18 class-2xx rows
```

**Done when** you can predict how many rows the success subset keeps, and why the frame's columns must all have length $24$.

## Worked build 1: parsing three lines, field by field
<!-- bite: 4116ae56-b6eb-4d44-9993-63ea2bce7d61 -->

Line $5$ is `bola - - [...] "GET /index.html HTTP/1.1" 404 512`. Front token: host bola. Inside quotes: method GET, path `/index.html`, version. After the closing quote: status $404$, then size $512$, which this capstone ignores. So line $5$ contributes host bola, path `/index.html`, status $404$ — class 4xx, not a success. The model asserts this row among its $24$ parsed rows.

**Done when** you can parse line $14$ the same way and name its class: host bola, path `/scores.csv`, status $500$, class 5xx.

## Worked build 2: counting by class without recounting by hand
<!-- bite: 73925c25-4d92-4780-bf05-6926ea28d7cd -->

Read the status column down the fixture and tally by first digit. The $200$s appear on lines $1, 2, 3, 4, 6, 7, 9, 11, 12, 13, 16, 17, 18, 20, 21, 22, 23, 24$ — count them in fours: $4$, then $8$, then $12$, then $16$, then $18$. The rest: $301$ twice, $404$ three times, $500$ once. Sum check: $18 + 2 + 3 + 1 = 24$, matching the by-host and by-path totals. Three independent groupings agreeing is the count's own verification.

**Done when** you can tally the classes from the status list and show the sum returning $24$.

## Worked build 3: success inside each host
<!-- bite: ae14dcc0-1bdd-406d-9808-f5288b2f89da -->

Conditioning from [[languages/12-r/06-probability-ideas-in-r-1|lesson 06]], applied to fixture rows. Inside ada's $8$ rows, $6$ are class 2xx, so the success rate for ada is:

$$\begin{aligned}
P(\text{success} \mid \text{ada}) &= \frac{\text{successes}}{\text{rows}} &&\text{put the values in}\\
&= \frac{6}{8} &&\text{cancel 2 top and bottom}\\
&= \frac{3}{4}
\end{aligned}$$

— modelled on this fixture. Bola has $5$ successes in $8$ rows, $\frac{5}{8}$. Chidi has $7$ in $8$, $\frac{7}{8}$. The overall $\frac{18}{24} = \frac{3}{4}$ sits between them, weighted equally because each host contributes $8$ rows.

**Done when** you can compute all three host-conditional rates from the host-by-class table and say which host the fixture favours most.

## The R in this lesson
<!-- bite: 8bd2151f-31fd-4874-aaa7-833e06f32c8d -->

1. **Fields**: host, path and status recovered per line by spaces and quotes — modelled in Python here, spelled as vector fragments you fill in the Practice.
2. **Vectors**: three length-$24$ vectors in file order, [[languages/12-r/02-vectors-and-data-frames|lesson 02]]'s column shapes.
3. **Frame**: `log_frame <- data.frame(host = host, path = path, status = status)` — fragment holding the parsed columns.
4. **Aggregate**: counts by host, path, status and class, each asserted to sum to $24$ in the model.
5. **Success test**: class 2xx by the status range $200$ to $299$, keeping $18$ of $24$ rows.

## Common pitfalls and traps
<!-- bite: e6307778-cbc6-4ea0-9d20-285ebbc8f238 -->

1. **Parsing by position in the whole line.** The date field contains a space, so counting words from the front reaches the status at different places. The quotes are the anchor: path inside them, status just after them.
2. **Counting classes from the wrong digit.** Class is the status's first digit only: $301$ is a redirect class, not a success, however close to $200$ it looks.
3. **Trusting one grouping.** By-host, by-path and by-class totals must each return $24$. A grouping that sums elsewhere has dropped or double-counted rows.
4. **Calling the fixture real traffic.** These $24$ lines are generated teaching data with known counts. Real logs bring ragged lines the fixture never shows.
5. **Treating modelled counts as R output.** The frame and aggregates above are fragments; the counts are Python-modelled. Say "should keep $18$ rows", not "R kept $18$ rows".

## Check your understanding
<!-- bite: 9ae13553-ffd5-404f-a397-3ef1501543d1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="83af081f" -->
   A line ends `"GET /old-page HTTP/1.1" 301 2048`. What is its status class?

   - [ ] 2xx, because $301$ is close to $200$
   - [x] 3xx, the first digit of $301$
   - [ ] 5xx, because the size $2048$ is large

   <details><summary>Answer</summary>

   3xx. Class reads the status's first digit; the size after it plays no part.

   </details>

2. <!-- q: exact id="1f6869ae" answer="18" -->
   In the $24$-line fixture, how many lines have status $200$?

   <details><summary>Answer</summary>

   $18$ — the by-status count for $200$, matching class 2xx exactly in this fixture.

   </details>

3. <!-- q: gap id="c59368ab" answers="path" -->
   In a log line, the requested address sits inside the quotes: that field is the ___.

   <details><summary>Answer</summary>

   Path. Host sits at the front, status after the closing quote; the middle field inside the quotes is the path.

   </details>

4. <!-- q: mcq id="25db5ed9" -->
   After parsing all $24$ lines, what lengths should the host, path and status vectors have?

   - [x] $24$ each, one entry per line in file order
   - [ ] $8$, $6$ and $4$, one per distinct value
   - [ ] $24$, $24$ and $18$, dropping non-success statuses

   <details><summary>Answer</summary>

   $24$ each. Distinct-value counts belong to aggregation; parsing keeps every line, successes and failures alike, in order.

   </details>

5. <!-- q: open id="9940365b" -->
   Why must the by-host, by-path and by-class totals each sum to $24$ before any of them is believed?

   <details><summary>Answer</summary>

   Model answer: each grouping recounts the same $24$ parsed rows a different way. Agreement across independent groupings is the verification; a total elsewhere means rows were dropped or double-counted in the parse or the tally.

   </details>

6. <!-- q: exact id="4ce09c80" answer="0.75" accept="3/4|75%" -->
   Inside ada's $8$ fixture rows, $6$ are class 2xx. What is the modelled success rate for ada?

   <details><summary>Answer</summary>

   $0.75$ — $\frac{6}{8} = \frac{3}{4}$ on this fixture.

   </details>

## Check your understanding: worked problems
<!-- bite: e496424c-7870-4d7d-a8e7-8a8d6fb63816 -->

1. <!-- q: exact id="e1a3fd4e" answer="5xx" -->
   A fresh line reads `dara - - [...] "GET /new HTTP/1.1" 503 128`. What status class is it?

   <details><summary>Answer</summary>

   5xx. The status token after the quotes is $503$; its first digit names the class.

   </details>

2. <!-- q: exact id="15de2c1e" answer="6" -->
   Ten parsed rows have statuses $200, 404, 200, 301, 200, 500, 200, 404, 200, 200$. How many are class 2xx?

   <details><summary>Answer</summary>

   $6$ — count the $200$s: positions $1, 3, 5, 7, 9, 10$.

   </details>

3. <!-- q: exact id="0c41c9a0" answer="0.6" accept="3/5|60%" -->
   A host has $10$ fixture rows, $6$ of them class 2xx. What is its success rate on this data?

   <details><summary>Answer</summary>

   $0.6$ — $\frac{6}{10} = \frac{3}{5}$.

   </details>

4. <!-- q: exact id="dada9ff2" answer="0.7" accept="7/10|70%" -->
   A fixture has $20$ lines and $14$ successes. What is the overall success rate?

   <details><summary>Answer</summary>

   $0.7$ — $\frac{14}{20} = \frac{7}{10}$.

   </details>

## Practice — independent task
<!-- bite: 5e5bc702-c849-4562-b495-a38ad2dd927d -->

Assemble logwatch-r part one yourself, from the spec in this lesson:

1. Fill the host, path and status vectors with all $24$ fixture entries in file order, build `log_frame`, and write the fragment that keeps the class-2xx rows. Predict each aggregate before computing it.
2. Produce the four count tables — by host, by path, by status, by class — and the three host-conditional success rates. No code is supplied beyond the fragments: the filling is yours.

**Done when** your tables land on ada, bola and chidi at $8$ each, each path at $6$, statuses $18, 2, 3, 1$, classes $18, 2, 3, 1$, and conditional rates $\frac{3}{4}, \frac{5}{8}, \frac{7}{8}$ — with every grouping summing to $24$.

## Tradeoffs, limits and extensions
<!-- bite: 9cc830ee-79da-4233-b546-0432de66be47 -->

Parsing by quotes is robust to the date's spaces, which is exactly the fixture's trap, and it costs nothing here. Real logs add ragged lines, escaped quotes and missing fields, where the same anchor idea needs error handling this capstone does not pretend to teach. Aggregation by counting is exact on a fixture and merely descriptive on traffic: the rates in Worked build 3 describe these $24$ lines, and [[languages/12-r/11-capstone-2-simulating-the-success-rate|lesson 11]] is careful about what simulating from $\frac{3}{4}$ does and does not add.

## Before moving on
<!-- bite: 7a2c2c53-cdf6-4d90-b77c-b101b7dc9042 -->

The fixture's $24$ lines parse into three length-$24$ vectors and one frame; aggregates by host, path, status and class each sum to $24$; success is $\frac{18}{24} = \frac{3}{4}$ overall, and $\frac{3}{4}$, $\frac{5}{8}$, $\frac{7}{8}$ inside ada, bola and chidi. The counts are modelled and asserted, the R spellings are fragments awaiting a first real run.

**Next:** [[languages/12-r/11-capstone-2-simulating-the-success-rate|11 — Capstone 2: Simulating the Success Rate]] — because a fixture rate of $\frac{3}{4}$ asks a new question: if requests succeeded independently with that probability, how would a long simulated run of successes settle, checkpoint by checkpoint?

## Related
<!-- bite: ba00cb45-51fb-49d7-8799-2307cfdb4d5b -->

- [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]] — the vectors and frames parsed here
- [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]] — conditioning, reused on host rows
- [[languages/index|Languages]] — the other language subjects, R among them

## About this lesson
<!-- bite: 2a4ff172-60d4-43aa-b961-2adac8efad4c -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so `log_frame` and every aggregate fragment above are written-not-run — what they should return, never recorded R behaviour. The fixture is generated deterministically in pure Python in `scripts/diagrams/r_course.py` and parsed there: $24$ rows, by host $8, 8, 8$, by path $6$ each, by status $200$: $18$, $301$: $2$, $404$: $3$, $500$: $1$, by class $18, 2, 3, 1$, success $\frac{3}{4}$, host-conditional $\frac{3}{4}, \frac{5}{8}, \frac{7}{8}$ — asserted there before drawing, and the pipeline picture is labelled modelled-not-R-plot. Extraction in this subject means the lesson fences' modelled traces re-verified by re-running those script models; no R extraction run is claimed without an interpreter. A LIVE-style queue entry puts the first real R run of [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/12-capstone-3-fitting-and-reporting-logwatch|lesson 12]] first among its risks: install R, record `Rscript --version`, run everything.
- **Level:** Beginner. Capstone lesson 1 of 3 in [[languages/12-r/index|R]]: parsing and aggregating the logwatch fixture.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
