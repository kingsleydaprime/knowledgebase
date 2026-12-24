---
id: f90ae436-8ef3-4a4c-a5d9-6820e129d144
---

# Why Companies Change Languages

**Companies move a program to a new language when the old one is costing them more than the move will.**

## Before you start
<!-- bite: 0237ca73-6cdc-430c-8c40-a46aab6f90a0 -->

You need to know what a program and a programming language are: [[programming-fundamentals/02-languages-and-the-translation-problem|Languages and the Translation Problem]]. The maths is adding and dividing.

After this lesson you will be able to:

- work out how much faster a program really gets when its code gets faster;
- say which kinds of work suit Rust, and which suit Go, PHP or Python;
- explain why four real companies moved, and what each one gained;
- say when changing language is the wrong fix.

## What changing languages is
<!-- bite: c60aa8a6-8267-46d5-b44e-64a7035d7612 -->

You hear it all the time: this company moved from Python to Rust, that one from PHP to Go. It can sound as if the old language was bad and the new one is good. Usually it isn't that at all.

Every language is good at some things and pays for them somewhere else. PHP lets a small team build a website quickly. Rust makes a program fast and careful with memory, but takes longer to learn and write. When a company's problem changes, the best trade can change with it.

> **A language migration is the process of replacing a program written in one language with a program that does the same job in another language.**

Don't let the word scare you. **Migration** just means moving. **Does the same job** is the important part: the users should see the same app before and after.

## Think of it like this
<!-- bite: 06b70abc-fbaf-4f75-ae3e-d5f06c3219fe -->

You deliver food on a bicycle. It's cheap, anybody can ride it, and for one street it's perfect. Then you start delivering to the whole of Lagos, and you buy a motorcycle.

The bicycle didn't become bad. Your work changed. And if your real delay is that the kitchen takes an hour to cook, the motorcycle won't save you: the food will still be late.

Where the picture stops working: you can buy a motorcycle in a day. A program has to be written again, tested again, and swapped in while people are still using it.

## Terms used in this lesson
<!-- bite: b8beb278-e1f4-4e42-83b1-a545e2040fcc -->

1. **Request**: This is one message from a user's phone or browser asking a server for something, such as "show me the menu".
2. **Response time**: This is also known as **latency**. It is how long the user waits for the answer. We measure it in milliseconds (ms), and 1,000 ms make one second.
3. **Service**: This is a program that runs all the time and answers requests. A big app is often several services working together.
4. **Memory**: This is the space where a running program keeps what it is working on.
5. **Garbage collector**: This is also known as the **GC**. It is a helper inside some languages, such as Go, Java and Python, that finds memory the program has finished with and frees it.
6. **Proxy**: This is a program that stands in front of other programs, receives every request, and passes each one to the right place.

## Where the time goes
<!-- bite: 52148f20-b372-425f-9352-b4971820320f -->

Before you make a program faster, ask what it is doing while the user waits. There are only two answers:

- **Waiting** for something else, such as a database, a disk or another company's server.
- **Running its own code**, such as resizing a photo or adding up numbers.

A faster language only helps the second one. The database doesn't care which language asked the question. And most ordinary backends (log in, save an order, show a list) spend most of their time waiting. That is why Rust isn't the first choice for them.

So how much do you gain? We can work it out.

## How much faster it really gets
<!-- bite: 44772e6a-2ebb-4773-9ea1-a00c7f0e4d28 -->

The new time is the part you didn't touch, plus the part you improved after the improvement.

$$T_{new} = U + \frac{P}{s}$$

- $T_{new}$ is the new response time.
- $U$ is the time of the **unchanged** part.
- $P$ is the old time of the part you improved.
- $s$ is how many **times faster** that part became.

This idea has a name: **Amdahl's law**.

> **Amdahl's law states that the overall improvement from speeding up one part of a system is limited by the fraction of the time that part was used.**

In plain words: making a small part much faster is still a small win. The next three examples show it, with bars in place of the symbols.

## Worked example 1: a menu request, mostly waiting
<!-- bite: 76811159-6422-4541-b6e9-0d439a53ac76 -->

A request for a menu takes 100 ms: 90 ms waiting for the database and 10 ms of our own code. We rewrite the code and it becomes 10 times faster. How long does the request take now?

**The formula:**

$$T_{new} = U + \frac{P}{s}$$

**What we know:** $U = 90$ ms (the waiting), $P = 10$ ms (the code), $s = 10$.

**What we want:** $T_{new} = ?$

**Put in the values:**

$$T_{new} = 90 + \frac{10}{10}$$

$$T_{new} = 90 + 1$$

$$T_{new} = \mathbf{91 \text{ ms}}$$

All that work, and the user waits 9 ms less. Nobody will notice.

![The menu request before and after its code is made ten times faster: 100 ms becomes 91 ms, because 90 ms of it was waiting](images/se-faster-code-menu.svg)

## Worked example 2: a photo request, mostly code
<!-- bite: 110ebe2e-ed51-45c6-9240-608fd53d76eb -->

Another request makes a photo smaller. It also takes 100 ms, but only 10 ms is waiting. The other 90 ms is our own code. We make the code 10 times faster again.

**The formula:**

$$T_{new} = U + \frac{P}{s}$$

**What we know:** $U = 10$ ms (the waiting), $P = 90$ ms (the code), $s = 10$.

**What we want:** $T_{new} = ?$

**Put in the values:**

$$T_{new} = 10 + \frac{90}{10}$$

$$T_{new} = 10 + 9$$

$$T_{new} = \mathbf{19 \text{ ms}}$$

Same rewrite, same 10 times, and now the request is about 5 times faster. **This is where Rust shines**: when the program's own work is the slow part.

![The photo request before and after its code is made ten times faster: 100 ms becomes 19 ms, because 90 ms of it was our own code](images/se-faster-code-photo.svg)

## Your turn: a report request
<!-- bite: 061c1409-15f1-456d-ac67-22a4ffd75815 -->

A request takes 200 ms: 150 ms waiting and 50 ms of code. A rewrite makes the code 5 times faster. What is the new time?

<details><summary>Check</summary>

$U = 150$, $P = 50$, $s = 5$.

$$T_{new} = 150 + \frac{50}{5}$$

$$T_{new} = 150 + 10$$

$$T_{new} = \mathbf{160 \text{ ms}}$$

The code got 5 times faster, but the request only went from 200 ms to 160 ms.

</details>

## Worked example 3: fixing the waiting instead
<!-- bite: 41ea351c-ca68-4ea5-b6af-90064df1aadd -->

Go back to the menu request: 90 ms waiting, 10 ms of code. This time we keep the language and make the database find the menu 10 times faster, for example by adding an [[databases/12-b-trees-and-indexes-1/index|index]].

**The formula:**

$$T_{new} = U + \frac{P}{s}$$

**What we know:** now the code is the unchanged part, so $U = 10$ ms. The waiting is what we improved, so $P = 90$ ms, and $s = 10$.

**What we want:** $T_{new} = ?$

**Put in the values:**

$$T_{new} = 10 + \frac{90}{10}$$

$$T_{new} = 10 + 9$$

$$T_{new} = \mathbf{19 \text{ ms}}$$

One small change to the database beat the whole rewrite in example 1. So measure first, then decide.

![The menu request before and after its waiting is made ten times faster: 100 ms becomes 19 ms with the same language](images/se-faster-waiting-menu.svg)

## When pauses are the problem
<!-- bite: 76d1dcc9-fa30-4d0f-a573-e1f589ba47ea -->

Speed isn't the only reason to move. Sometimes a program is fast nearly all the time, then freezes for a moment.

Remember the garbage collector from the terms list? It has to do its cleaning while the program runs, and that can slow requests down for a moment. Most apps never notice. A chat app with millions of people might.

![A made-up graph of response time: with a garbage collector there is a tall spike every so often, and without one the line stays low](images/se-gc-pauses.svg)

## When pauses are the problem: Discord
<!-- bite: a96ed9cc-c589-412e-9566-8ebbfd536a36 -->

Rust has no garbage collector. It works out when to free each piece of memory before the program ever runs, through [[languages/03-rust/03-ownership|ownership]].

**Discord** is the famous example. One of its Go services was fast, but had large delays every few minutes, and the team traced them to Go's garbage collector. They wrote it again in Rust and the spikes went away.

## When safety and cost are the problem
<!-- bite: 84ef5c24-64f1-49a4-bad7-5c18d80b0490 -->

**Cloudflare** passes a huge share of the internet's traffic through its proxies. It used NGINX, a famous proxy written in C. C is fast, but one memory mistake can crash the program or let an attacker in.

Cloudflare wrote its own proxy, Pingora, in Rust: about as fast as C, with those mistakes caught before the program runs. It reported using about 70% less processor time and 67% less memory for the same traffic. Part of that came from a better design, not only from the language: the new proxy could share its open connections, so it opened far fewer.

When you run thousands of servers, using a third of the memory is a lot of money. When you run one small server, it's almost nothing.

## Leaving PHP
<!-- bite: 70e645f9-e7f1-486e-95fa-9d077b797310 -->

**Muzz**, a dating app, moved from PHP to **Go**. Its engineers were spending too much time keeping the old system running. On the first service they moved, the typical response time fell by about 57%.

**Appwrite**, a backend platform, started moving from PHP to **Rust** in 2026 to be faster and cheaper to run. In its own early test, one Rust service handled 2.6 times as many requests per second and used 33 times less memory. That was one test on one computer, and most of Appwrite was still PHP at the time.

Notice that Appwrite said PHP had served it well. PHP got the company to the point where a rewrite was worth paying for.

## Python on top, Rust underneath
<!-- bite: 9d357bb8-b3c5-48ad-b16e-3429f0ac19a0 -->

When people say "they moved from Python to Rust", the Python often stays.

Python is easy to write but slow at heavy work. So a team keeps Python as the part people type, and writes only the heavy part in Rust. **Polars** (for tables of data) and **Pydantic** (for checking data) both work this way. You write Python, and Rust does the lifting.

It's the photo example again: find the part where the code itself is slow, and move only that.

## Choosing for a new project
<!-- bite: e52f32c4-3ad0-43a9-a033-f3bde821bd3a -->

| Your main need | A good first choice | Why |
|---|---|---|
| A normal website or app backend, small team | PHP, Python or TypeScript | Quick to build, with ready-made parts |
| Network services with many users | Go | Fast enough, simple, quick to learn |
| No pauses, little memory, or heavy work | Rust | Full control, with memory mistakes caught early |
| Data and AI | Python, with Rust or C++ underneath | The libraries are there |

A new language isn't always the fastest one, either. When Microsoft rewrote the **TypeScript** compiler, it chose **Go** over Rust. The old code was full of objects that point back at each other, which is easy with a garbage collector and awkward in Rust, so Go let the team carry the design across. Full builds became roughly 8 to 12 times faster.

## How a company moves safely
<!-- bite: 77448546-b00c-4653-b1e5-50c4563e8988 -->

Nobody sensible switches off the old app and prays. They move one service at a time:

1. **Measure**, and pick the one part that hurts most.
2. **Write that part again** in the new language.
3. **Put a proxy in front**, so the new service gets its own requests and the old app gets the rest.
4. **Compare** the two, and send traffic back to the old one if something is wrong.
5. **Repeat** only if the first move was worth it.

![Users send requests to a proxy, which sends the photos address to a new Rust service and every other address to the old PHP app](images/se-one-service-at-a-time.svg)

## How a company moves safely: the name for it
<!-- bite: 4a5ed9a7-fd23-41a0-8414-56b2307af409 -->

Moving piece by piece has a proper name, and it sounds worse than it is.

> **The strangler fig pattern is a way of replacing a system gradually, by routing one part at a time to its new version until nothing is left of the old one.**

Yes, strangler. The name comes from a fig plant that grows around a tree until it has taken the tree's place. Very dramatic, but the plan itself is the gentle one.

## Common pitfalls and traps
<!-- bite: 48fa9d21-5326-4f33-b71f-39445c2954cc -->

1. **Rewriting before measuring.** If the time is spent waiting, you will do months of work for 9 ms.
2. **Thanking the language for everything.** A rewrite also removes old mistakes. Part of the gain is the second attempt, not the language.
3. **Copying a giant.** Cloudflare's problem is probably not yours.
4. **Believing only the success stories.** Teams that gained nothing rarely write a blog post about it.
5. **Forgetting the people.** Somebody has to learn the new language, and somebody has to be hired who knows it.

## Check your understanding
<!-- bite: 28e69b3c-d060-493c-bc13-a210d3279680 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e28b5a3e" -->
   An app's requests spend almost all their time waiting for the database. What should the team try first?

   - [ ] Rewrite the app in Rust
   - [ ] Rewrite the app in Go
   - [x] Make the database queries faster
   - [ ] Buy a faster processor for the app's server

   <details><summary>Answer</summary>

   Make the queries faster. A faster language or processor only speeds up the app's own code, which is a tiny part of the time here.

   </details>

2. <!-- q: mcq id="0d7b33e2" -->
   Which jobs suit Rust well? Choose all that apply.

   - [x] A proxy carrying a huge amount of traffic
   - [x] A program that must never pause
   - [ ] A small shop's website that must be ready next week
   - [x] A library that does heavy number work for Python

   <details><summary>Answer</summary>

   The proxy, the program that must never pause, and the heavy library. The shop's website needs to be built quickly, and speed isn't its problem.

   </details>

3. <!-- q: gap id="445f10a3" answers="garbage collector|gc" -->
   Discord's Go service had large delays every few minutes. The team traced them to Go's ___, which Rust doesn't have.

   <details><summary>Answer</summary>

   Garbage collector. Rust decides when to free memory before the program runs.

   </details>

4. <!-- q: open id="8d9ef74e" -->
   A friend says, "Appwrite is leaving PHP, so PHP is a bad language." What would you tell them?

   <details><summary>Answer</summary>

   Model answer: PHP let Appwrite build its product and grow. Now that it serves many users, speed and running cost matter more, so a different trade makes sense. A small team starting today has the first problem, not the second, and PHP may still be the right choice for it.

   </details>

5. <!-- q: open id="f4461ee4" -->
   Why does a company put a proxy in front of the old and new services during a move?

   <details><summary>Answer</summary>

   Model answer: so it can move one part at a time. The proxy sends some requests to the new service and the rest to the old app, users keep the same address, and if the new service goes wrong the traffic can be sent straight back.

   </details>

## Check your understanding: worked problems
<!-- bite: 18bc4c04-27dc-4a5c-944c-b8220e877ba6 -->

1. <!-- q: exact id="a73687d9" answer="30" accept="30ms|30 ms" -->
   A request takes 80 ms: 20 ms waiting and 60 ms of code. The code becomes 6 times faster. What is the new response time, in ms?

   <details><summary>Answer</summary>

   $$T_{new} = U + \frac{P}{s}$$

   $U = 20$, $P = 60$, $s = 6$.

   $$T_{new} = 20 + \frac{60}{6}$$

   $$T_{new} = 20 + 10$$

   $$T_{new} = \mathbf{30 \text{ ms}}$$

   </details>

2. <!-- q: exact id="c879db30" answer="80" accept="80ms|80 ms" -->
   A request takes 200 ms: 160 ms waiting for a database and 40 ms of code. The code stays the same, and the waiting becomes 4 times faster. What is the new response time, in ms?

   <details><summary>Answer</summary>

   $$T_{new} = U + \frac{P}{s}$$

   The code is unchanged, so $U = 40$. The waiting improved, so $P = 160$ and $s = 4$.

   $$T_{new} = 40 + \frac{160}{4}$$

   $$T_{new} = 40 + 40$$

   $$T_{new} = \mathbf{80 \text{ ms}}$$

   </details>

3. <!-- q: exact id="763ab163" answer="100" accept="100ms|100 ms" -->
   A request takes 120 ms: 100 ms waiting and 20 ms of code. However fast the code becomes, the response time can never go below how many ms?

   <details><summary>Answer</summary>

   **100 ms.** Even if the code took no time at all, the 100 ms of waiting is still there: $T_{new} = 100 + 0$.

   </details>

## Practice — independent task
<!-- bite: 83b88b31-fc3f-4e1f-8834-a0ad923d998d -->

Pick an app you have built or use every day. On paper:

1. Choose one request it makes and list what happens between the tap and the answer.
2. Mark each step **waiting** or **code**, with a guess in ms.
3. Work out the new time if the code became 10 times faster, then if the waiting did.
4. Write two sentences: would you change the language, and why?

**Done when** you have both new times worked out line by line, and your two sentences follow from the numbers.

## Before moving on
<!-- bite: 8578c8b8-4770-4f83-b5b6-da4c47e60e47 -->

You're ready when you can explain, without looking, why the same rewrite saved 9 ms in one request and 81 ms in another.

**The short version:** a faster language only speeds up your own code. Rust shines when the code is the slow part, when pauses hurt, or when memory mistakes are dangerous. Go suits ordinary services with many users. Measure first, and move one part at a time.

**Next:** choose a language and learn it properly. [[languages/index|Languages]] says what each one is for.

## Related
<!-- bite: 11366e6f-c139-4c16-a141-babfd014beac -->

- [[languages/03-rust/18-performance-and-zero-cost|Performance and Zero-Cost Abstractions]]: how Rust gets its speed, measured.
- [[languages/02-go/13-performance-and-runtime|Go: Performance and the Runtime]]: how Go's garbage collector works.
- [[backend/frameworks/index|Backend: frameworks]]: the web frameworks for each language.
- [[build-your-own-shit/04-your-own-language|Build Your Own Language]]: how a language is itself a program.

## About this lesson
<!-- bite: d0c970c3-7465-4ee5-9020-72e3ac19d179 -->

**Level:** Beginner. **Covers:** when a faster language helps, Amdahl's law, and why real companies moved. The times in the worked examples are made up to show the method, and the pause graph is a sketch, not a measurement.

**Sources**, checked December 2026. The companies' figures are their own:

- [Discord: Why Discord is switching from Go to Rust](https://discord.com/blog/why-discord-is-switching-from-go-to-rust)
- [Cloudflare: How we built Pingora](https://blog.cloudflare.com/how-we-built-pingora-the-proxy-that-connects-cloudflare-to-the-internet/)
- [Muzz: Swipe Right on Go](https://engineering.muzz.com/swipe-right-on-go-why-we-ghosted-php)
- [Appwrite is moving from PHP to Rust](https://appwrite.io/blog/post/appwrite-is-moving-from-php-to-rust)
- [The Register on TypeScript 7.0](https://www.theregister.com/devops/speedier-type-checks-in-typescript-70-as-first-stable-go-release-ships/5268828) and [The New Stack on why Go was chosen](https://thenewstack.io/microsoft-TypeScript-devs-explain-why-they-chose-go-over-rust-c/)
