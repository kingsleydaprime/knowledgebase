---
id: c321e9fc-5f6a-43d9-9f62-a7f9875fd661
---

# Introduction to AI Automation

**AI automation is getting tasks that span several apps to run by themselves, when something happens or on a schedule, instead of a person clicking through every step.**

## Before you start
<!-- bite: 3e3ac104-5a85-47d8-a25a-ed86b008e257 -->

Knowing [[backend/03-api-engineering/01-rest-resources-1/index|what an API is]] helps, because workflows spend their time asking one service to do something in another. Docker belongs much later, beside the self-hosting lesson, so it is not needed before [[ai-automation/01-what-workflow-automation-is|lesson 01]].

Have one tedious, repeated task in mind if you can: something moving between forms, spreadsheets, inboxes and chat. You do not need to solve it here. A real candidate makes the route easier to judge.

By the end of this lesson you can:

- say in your own words what this subject is for;
- name the route from core ideas to self-hosting;
- say what you will have built by the end;
- know what to have ready before [[ai-automation/01-what-workflow-automation-is|lesson 01]], and what can wait.

## What workflow automation is
<!-- bite: 44528a9e-d7c1-4598-a735-bd044b04f36d -->

The subject exists because useful work is scattered across tools never designed to talk to each other. A customer fills in a form here, the record belongs in a spreadsheet there, a welcome message belongs in an inbox, and the team expects news in its chat. Doing that by hand is easy once and painful every day.

The tool this course builds with is n8n, which lets you draw the steps as connected boxes and let data flow between them. Platforms earn their keep not by making one step possible, but by handling everything around the steps: logins, a memory of what ran, retries, and telling someone when a workflow stops.

AI adds a different kind of step. Messy human text can now be sorted, extracted from or drafted against inside the workflow. That is also the risk: an AI step reads text supplied by other people, so it gets as little access as possible and is checked where consequences matter.

Beside its neighbours, this subject is the practical middle ground. [[using-ai/index|Using AI]] is about chatting with AI well, without code. [[ai-engineering/index|AI Engineering]] goes deeper into building AI features in code. This subject uses AI inside workflows that ordinary processes can run, while keeping the human steps that should stay human.

## Think of it like this
<!-- bite: 3ba92a1a-e489-48df-8c33-ee62ff6b1383 -->

Think of a relay team inside one workplace. One person receives a form, passes a tidy note to the next desk, that desk records it, another sends the acknowledgement, and a fourth posts the news where the team will see it. Each person does one station well rather than carrying the whole job.

An automation workflow is that relay drawn as connected steps across apps, with software doing the carrying.

The analogy stops at reliability. Colleagues notice a duplicated message or a missing item; apps do not. A service can be down, a login can expire, the same message can arrive twice, and an AI step can follow misleading instructions hidden in text it reads. Much of this subject is the unglamorous machinery around each step: saved logins, history, retries, alerts, and giving each step only the access it needs.

## What you'll learn in this subject
<!-- bite: a4ff350b-0adf-408c-91ac-e2996c0ec709 -->

Read in order, from the shared model to connecting services, adding AI carefully, surviving failure, and running your own server:

- **What Workflow Automation Is** — triggers and actions, when a platform beats scripts, and what AI changed.
- **n8n Core Concepts** — boxes, runs, saved logins, and how data flows between boxes.
- **Connecting APIs and Webhooks** — logging in, fetching in pages, staying within limits, and handling repeated messages.
- **AI and Agent Workflows** — AI inside a workflow from safest to riskiest, fixed-format answers, and protection against hidden instructions.
- **Error Handling and Retries** — kinds of failure, sensible retries, and alerts when a workflow quietly stops.
- **Self-Hosting n8n** — your own server, the key that must never be lost, and when not to.

By the end you will be able to decide when a task deserves a platform, build workflows connecting apps, add AI steps safely, survive failures with alerts, and run your own n8n server if that is right.

## Check your understanding
<!-- bite: d22f2b09-891a-45f3-8f14-c1b6b718683c -->

Try each one before you open the answer.

1. <!-- q: mcq id="07b65510" -->
   What does an automation platform mainly sell you?
   - [x] The machinery around each step: logins, history, retries and alerts
   - [ ] A guarantee that every service will always agree with every other
   - [ ] An AI step that removes the need for any human judgement
   - [ ] A way to avoid deciding whether a task should be automated

   <details><summary>Answer</summary>

   The machinery around each step. Calling another service is rarely the hard part; keeping logins, remembering runs, retrying failures and alerting someone is where platforms earn their keep.

   </details>

2. <!-- q: open id="c8542b22" -->
   In your own words, why does the route care about alerting for a workflow that did not run, rather than only about workflows that failed?

   <details><summary>Answer</summary>

   Model answer: a workflow whose trigger never fires produces no error at all, so the work simply never happens and nobody knows. An alert for absence is the only way to notice.

   </details>

3. <!-- q: gap id="3928818f" answers="trigger" -->
   A workflow begins when a ___ fires, and then carries out one or more actions.

   <details><summary>Answer</summary>

   Trigger. Something happening, or a scheduled time arriving, starts a run; the steps after it are the actions.

   </details>

## Before moving on
<!-- bite: bbd99ce9-5544-4289-89bc-b41dac67008d -->

This subject is about making multi-app tasks run by themselves with n8n, adding AI steps where messy text needs judgement, and making the relay dependable enough to leave alone.

**Done when** you can summarise in your own words what AI automation is for, name the route from core model to self-hosting, and say what you will have built. Have ready before [[ai-automation/01-what-workflow-automation-is|lesson 01]]: one real repetitive task, and a basic sense of what an API is.

**Next:** [[ai-automation/01-what-workflow-automation-is|What Workflow Automation Is]] — triggers and actions, and the point where a platform beats a pile of scripts.

## Related
<!-- bite: c0ee9c57-6da5-4f90-91fe-508e7dc3d31d -->

- [[ai-automation/index|AI Automation]] — the subject index, with the reading order and key ideas.
- [[ai-automation/01-what-workflow-automation-is|What Workflow Automation Is]] — [[ai-automation/01-what-workflow-automation-is|lesson 01]], where triggers and actions are taught properly.

## About this lesson
<!-- bite: 2d05f3d3-a4b0-4608-961c-d0c25819403a -->

**Level:** Beginner. **Covers:** what this subject is about, where it sits beside using AI as a chat tool and building AI features in code, and the route to self-hosting. **Sources:** the AI Automation subject index and [[ai-automation/01-what-workflow-automation-is|lesson 01]].
