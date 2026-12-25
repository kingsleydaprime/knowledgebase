---
id: de6a8880-e6bb-4802-a34c-2166cf0ad72d
---

# Introduction to Backend

**Backend is the part of an app that runs on a server, out of sight: it stores the data, applies the rules, and answers requests from the app you see.**

## Before you start
<!-- bite: 5f9ddb09-fb99-4f25-a4fa-a789ff5a9284 -->

You should be able to write basic code. [[programming-fundamentals/index|Programming Fundamentals]] teaches that starting point. Knowing a little about [[networking/index|how the internet works]] helps, and so does [[databases/03-your-first-sql-1|your first database queries]], but neither is needed before this lesson.

By the end of this lesson you can:

- say in your own words what a backend is for;
- name the route through the core sections of this subject, from foundations to building real systems;
- say what you will have done by the end: explain a request from end to end and design a backend that stays easy to change;
- say what to have ready before [[backend/01-foundations/01-what-a-backend-is/index|lesson 01]]: only basic code reading before the first lesson itself.

## What a backend is
<!-- bite: b9f02aea-d7e7-45f3-ac56-a097078a8a32 -->

When you press a button in an app, the screen you tap is the frontend. The app sends a message over the internet to the backend. The backend checks that it is really you, checks the rules, updates the data, and sends back an answer. The frontend then shows you that answer.

The backend exists because some things cannot be trusted to the user's device. Anyone can tamper with an app on their own phone, so the rules that matter must be checked on a server you control.

Separate framework subjects also sit below this core subject, in their own folder, and each one teaches this same course in one chosen tool. They are a later choice, after the core ideas here, not part of the route named below.

## Think of it like this
<!-- bite: 02001614-cedf-4511-90f4-aca10d4ea9d8 -->

Think of a restaurant. The dining room is what customers see and touch: the menus, the tables, the plates. The kitchen is where the food actually gets made, where the ingredients are stored, and where the rules live, such as what is sold out and what cannot be served after a certain time.

You could redecorate the dining room completely and the kitchen would not change. A diner can ask for anything, but the kitchen decides what is actually true and what actually happens. That hidden kitchen is the backend.

**Where the analogy stops working.** A diner cannot walk into the kitchen. On the internet, anyone can skip the screen entirely and send requests straight to your backend, with whatever they like written on them. That is why this subject checks everything that matters on the server.

## What you'll learn in this subject
<!-- bite: 5f1b7266-4428-472b-a2e1-8162c50d06f4 -->

The core lessons, in order:

- **Foundations** and **Networking and Protocols:** how a request is received, how it travels, and how connections stay reliable and secure.
- **API Engineering** and **Structuring a Backend:** designing the requests your backend accepts, then organising its code so it stays easy to change. The structuring section is the heart of the course.
- **Database Internals** and **Data Modelling:** using a database safely from your code, and shaping stored data.
- **Auth** and **Things Every Feature Needs:** logging in, permissions, checking input, handling errors, and limiting abuse.
- **Caching** and **Messaging and Async:** keeping popular answers ready, and moving slow work out of the request.
- **System Design** and **Microservices:** growing to many users, then splitting one program into services only when the cost is worth it.
- **Cloud and Infrastructure** and **Production Engineering:** running the backend for real, and seeing how it behaves.
- **Testing and Hardening** and **Build Real Systems:** testing a backend and checking how it copes with heavy use, then putting the whole subject together.

By the end you will be able to explain how a request travels and what happens until the response goes back, design an application programming interface, use a database safely, handle logging in and permissions, and test how a backend copes with heavy use.

Read the core sections in order. Section 04, on structuring a backend, is the heart of the course, and it makes more sense once the earlier sections on requests, protocols and the application programming interface are in place.

## Check your understanding
<!-- bite: 886a87df-8a8d-40b8-9f1e-674f51d41998 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b35a91e6" -->
   Which job belongs to the backend rather than the screen?
   - [x] Checking the rules and updating the stored data before answering
   - [ ] Drawing the button the person taps
   - [ ] Showing the colour of a page

   <details><summary>Answer</summary>

   The first one. The screen shows and sends. The backend stores data, applies the rules, and answers requests.

   </details>

2. <!-- q: open id="aa753a42" -->
   Why must the rules that matter be checked on the server, not only on the user's device?

   <details><summary>Answer</summary>

   Model answer: because you do not control the client. Anyone can change or replace the app and send requests directly, so a check that exists only on the user's device can be bypassed.

   </details>

3. <!-- q: gap id="1f125f5b" answers="core" -->
   The core subject has ___ backend sections, from foundations to building real systems, while the framework subjects below are separate choices.

   <details><summary>Answer</summary>

   Core.

   </details>

## Before moving on
<!-- bite: d03e8657-25bb-454a-8f21-b30599324304 -->

**Done when** you can say, in your own words and without looking: what a backend is for, why the server must check the rules, and the main groups on the core route through this subject.

**Next:** [[backend/01-foundations/01-what-a-backend-is/index|01 — What a Backend Is]]. It names the four jobs every backend does, and the one rule behind them, before any machinery is built.

## Related
<!-- bite: c9b78209-3782-4301-9963-7d16fa5afab1 -->

- [[backend/index|Backend index]] — what the subject is, what you will be able to do, and where to start.
- [[backend/01-foundations/01-what-a-backend-is/index|01 — What a Backend Is]] — the first lesson: the backend's four jobs, and the one rule behind them.

## About this lesson
<!-- bite: 2bec728d-1ccf-4602-af4e-4185d916a106 -->

**Level:** Beginner. **Covers:** what the core backend subject is, what it is for, and its route through sections 01 to 16. **Sources:** the backend subject index and its first core lesson, What a Backend Is.
