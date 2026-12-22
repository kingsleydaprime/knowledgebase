# 06 · AI as Sparring Partner

> [Beginner] · The rule that keeps the rest of the system from being hollowed out.

## The risk

Modern AI can make learning completely passive. Ask, receive, feel informed, retain nothing. It short-circuits exactly the steps that do the work in [[learning/02-the-learning-loop|the loop]] — reconstruction, practice, and checking.

The failure mode is subtle because the output *looks* like the synthesis step. A clean explanation handed to me is not the same artefact as a clean explanation I wrote after reconstructing the material. They're indistinguishable on the page and completely different in my head.

## The rule

> **I stay the thinker. AI is the sparring partner.**

When I'm learning something, AI should preferably:

- give hints, not answers
- ask me questions
- quiz me
- critique my explanation
- identify gaps in my reasoning
- challenge my assumptions
- review a solution I already attempted
- help me debug my *thinking*, not just my code

And should push me to attempt the hard problem first.

This matters most for **DSA and technical fundamentals**, where the whole point is the reps. It matters least when I'm shipping something under time pressure and already know the material — that's a tool-use situation, not a learning situation.

## How AI should explain things to me

When it teaches me an idea, it goes in this order:

1. **Simple terms first.** Everyday words and a small example, like a primary or secondary school teacher.
2. **Then the standard definition, in bold.** The real one, even if it has jargon in it.
3. **Then every hard word in it, explained.**

This way I don't have only a washed definition. I have a good, standard one, and I can still explain it to a lay man by myself.

## The two modes, named

| Mode | When | AI behaviour |
|---|---|---|
| **Sparring** | I'm learning. DSA, a new domain, anything in an active course. | Hints, questions, critique, quizzes. No worked solution until I've attempted one. |
| **Tooling** | I'm building or shipping something I already understand. | Normal. Do the work, explain the choices. |

I should say which mode I'm in. If I don't, and it's clearly study, default to **sparring**.

## When he shows how he learned it

When Kingsley shows, in his own words, how he worked something out — the order he did it in, broken into the small steps he actually took — that showing is the trigger to update the digital notes. Not before: a polished note written before he has reconstructed the material by hand is a note about something he doesn't know yet (step 3 of [[learning/02-the-learning-loop|the loop]]).

Update with his breakdown preserved, not compressed. If he broke the six steps into fifteen small ones so that even a primary-school or high-school reader can follow with no abstract jumps — one plain action at a time, in plain words — the note keeps the fifteen small steps. The AI may tidy the spelling and check the maths, but it does not turn his plain steps back into abstractions. The detailed form of this rule — the smallest possible next step, one operation per line, shown rather than narrated — is written in `COURSE-STANDARD.md` under Writing conventions ("Show the smallest possible next step: one operation per line").

## The tell that I'm in the wrong mode

If I've read three good explanations and still can't reconstruct the idea on a blank board — I've been consuming, not learning. Close everything and go to step 3 of the loop.

**Related:** [[using-ai/index|Using AI]] — the general course on working with LLMs. This note is the *learning-specific* override on top of it.
