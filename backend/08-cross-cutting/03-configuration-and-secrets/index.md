---
id: 178cea85-9ab0-4df4-8e0f-f6fcef8fbe64
---

# Configuration and Secrets: Settings Read Once, Keys Never Shown

**Configuration is every setting that changes between your laptop and the server real customers use, such as a database address or a log level; secrets are the private ones, such as passwords and API keys. Read them all once, when the server starts, refuse to start if any is wrong, and never let a secret reach the code, a log or a crash report.**

## What configuration is
<!-- bite: 205acbce-0673-4470-9157-6f836124eb78 -->

Mama Put's API runs in three places: on your laptop, on a test server, and in production. The code is the same in all three, but the database it talks to isn't, nor the payment provider's key, nor how much it logs. Those settings are its **configuration**.

If they're written in the code, you need a different build for each place, and "it works on the test server" proves nothing about production, because production runs a different build. So the same build runs everywhere, and the settings come from outside it, almost always from **environment variables**, which every host, container platform and CI system can set.

A quick test: **could you make this repository public right now without leaking anything?** If not, your secrets are mixed into your code.

## Before you start
<!-- bite: 6965edf8-bd68-41ce-99a4-32b47a49e61a -->

You should have finished [[backend/08-cross-cutting/02-validation-and-dtos-2/index|Validation and DTOs 2]]: you know how to parse untrusted input into a typed value.

After this lesson you will be able to:

1. Parse every setting into a typed config when the server starts, and refuse to start when one is wrong.
2. Say how secrets differ from other settings, and keep them out of the repository and the logs.
3. Say what to do first when a secret leaks.
4. Keep feature flags from piling up.

## Where we stopped
<!-- bite: 15373369-a89c-4358-a843-347a2ab247d5 -->

`api/` parses requests and shapes responses. But each file reads `process.env` wherever it likes. Today we add `api/config.ts`: one place that reads the environment, once.

## Think of it like this
<!-- bite: b21f9c35-ca61-47cb-8bc4-9c6c7ec678b0 -->

Before Mama Put opens, the manager checks the list: gas on, rice delivered, card machine charged, float in the till. If anything is missing, she doesn't open, because finding out at 1 p.m. with a queue of customers that there's no gas is far worse than opening late.

The till's key is different from the rest of the list. Everyone can see "gas: on". Nobody writes the key's hiding place on the list on the wall.

**Where the picture stops working.** The manager notices a missing item herself. The server only checks what you tell it to check, so a setting nobody checks at startup is found by the first customer who needs it.

## Terms used in this lesson
<!-- bite: 44a6f068-2878-4d86-bd7a-df98698a65d7 -->

1. **Configuration**: This is the settings that differ between where the app runs: addresses, limits, log levels, flags.
2. **Environment variable**: This is a named setting the operating system gives a program when it starts, such as `PORT=8080`.
3. **Secret**: This is a setting that gives access to something: a password, an API key, a signing key.
4. **Rotating a secret**: This is replacing it with a new one and turning the old one off.
5. **Feature flag**: This is a setting that turns a piece of the app on or off without a new deploy.

## Config lives outside the code
<!-- bite: ccaa1718-b2a1-4547-9d3d-9062dec57383 -->

The rule comes from the "twelve-factor app" guidelines: **config is everything that differs between places the app runs, and it comes from the environment.** Same build, different settings.

That gives you one artefact. The exact build you tested is the one you ship, so a passing test on the test server means something about production.

## Layering
<!-- bite: 331c32b7-b523-4f09-9b3b-e2b11a3c7015 -->

Nearly every ecosystem settles on the same order, each later layer overriding the earlier:

```text
defaults in code → config file → file for this environment → environment variables → command-line flags
```

Environment variables come late because that's what a host can set without touching your files. Keep the **same keys everywhere**, with different values: a key that only exists in production is a key nobody tested.

## Step 1: one loader
<!-- bite: afd0454f-af02-4580-9923-61e39ef0c51f -->

Create `api/config.ts`:

```ts
export type Env = Record<string, string | undefined>;
export type Config = Readonly<{
  port: number;
  databaseUrl: string;
  logLevel: "debug" | "info" | "warn" | "error";
  paymentSecret: string;
  flags: Readonly<Record<string, boolean>>;
}>;
const LEVELS = ["debug", "info", "warn", "error"] as const;

// Read every setting once, when the server starts, and refuse to start with a list of every problem.
// The rest of the code is handed this Config; nothing else reads the environment.
export function loadConfig(env: Env): Config {
  const problems: string[] = [];
  const port = Number(env.PORT ?? "8080");
  if (!Number.isInteger(port) || port < 1 || port > 65535) problems.push("PORT must be a whole number from 1 to 65535");
  const databaseUrl = env.DATABASE_URL ?? "";
  if (!/^postgres(ql)?:\/\/[^/]+\/\w+/.test(databaseUrl)) problems.push("DATABASE_URL must look like postgres://user:password@host/database");
  const logLevel = env.LOG_LEVEL ?? "info";
  if (!(LEVELS as readonly string[]).includes(logLevel)) problems.push(`LOG_LEVEL must be one of ${LEVELS.join(", ")}`);
  const paymentSecret = env.PAYMENT_SECRET ?? "";
  if (!/^mp_(test|live)_\w{24,}$/.test(paymentSecret)) problems.push("PAYMENT_SECRET must be a secret key, mp_test_… or mp_live_…");
  const flags = Object.fromEntries(Object.entries(env).filter(([k]) => k.startsWith("FLAG_")).map(([k, v]) => [k.slice(5).toLowerCase(), v === "on"]));
  if (problems.length) throw new Error("Refusing to start:\n  " + problems.join("\n  "));
  return Object.freeze({ port, databaseUrl, logLevel: logLevel as Config["logLevel"], paymentSecret, flags: Object.freeze(flags) });
}

// For the startup log line and crash reports: secrets by name, and the password inside a URL, are hidden.
const SECRET_NAME = /SECRET|PASSWORD|TOKEN|KEY/i;
export function redact(values: Record<string, unknown>): Record<string, unknown> {
  return Object.fromEntries(Object.entries(values).map(([k, v]) => [k,
    SECRET_NAME.test(k) ? "[hidden]" :
    typeof v === "string" ? v.replace(/(\/\/[^:/@]+:)[^@]+@/, "$1[hidden]@") :
    v && typeof v === "object" && !Array.isArray(v) ? redact(v as Record<string, unknown>) : v]));
}

// Release flags must have a removal date; list the ones past it, so a check before each deploy can fail.
export type Flag = { name: string; kind: "release" | "ops" | "experiment"; removeBy?: string };
export const overdueFlags = (flags: Flag[], today: string) =>
  flags.filter((f) => f.kind === "release" && (!f.removeBy || f.removeBy < today)).map((f) => f.name);
```

1. **`loadConfig`** is the only code that reads the environment. Everything else is handed the `Config` it returns, typed: `port` is a number, not the text `"8080"`.
2. **It collects every problem** before refusing, as the order parser did, so one failed deploy shows you everything that's wrong.
3. **`Object.freeze`** stops any code changing a setting while the server runs.
4. **`redact`** is for the one log line that says how the server started, and for crash reports.
5. **`overdueFlags`** is for the check before each deploy.

**Done when** `api/config.ts` exists.

## Step 2: fail at the start, not at the first payment
<!-- bite: 45f3506d-b1b3-44ae-a6cb-0722db42c01e -->

Someone deploys with `LOG_LEVEL=verbose` (a typo) and no `PAYMENT_SECRET`. Run a lazy app, which reads the environment in each handler, for three menu requests and a payment. Then call `loadConfig` with the same environment.

<details><summary>What you should see</summary>

The lazy app starts happily and serves the menu three times; the fourth request, the first payment, fails with "PAYMENT_SECRET is not set". In production that's whenever the first customer pays, possibly hours after the deploy, and the deploy looked healthy all that time. `loadConfig` refuses straight away, listing both problems: the log level and the missing key. A server that won't start is caught by the deploy itself, which keeps the old version running.

</details>

![The same broken settings, two ways: the lazy app starts and serves three menu requests, then fails at the first payment; loadConfig refuses to start and lists both problems at once](../../images/bx-config-fail.svg)

**Done when** `loadConfig` refused with two problems.

## Secrets are different from config
<!-- bite: c3fb08f6-3362-43e4-8d19-baba47c1a32f -->

Ordinary config can be logged. Secrets can't.

| | Config | Secret |
|---|---|---|
| Examples | `LOG_LEVEL`, `PORT` | database password, payment key, signing key |
| In the repository? | defaults are fine | **never** |
| In logs and crash reports? | fine | **never** |
| Must you be able to change it quickly? | rarely | **yes** |

Commit a `.env.example` file with the keys and no values, so a new developer knows what to set, and put `.env` in `.gitignore` on the first day.

## When a secret leaks
<!-- bite: 94f50045-95ba-4ee6-b92f-c8eba9de7c5e -->

**Deleting the commit doesn't fix a leaked secret.** Bots scan public GitHub for keys within seconds of a push, and anyone who cloned or forked the repository still has it. So:

1. **Rotate first**: make a new key, switch the app to it, turn the old one off.
2. **Then clean up**: remove it from history, and look in the provider's logs for anyone who used it in between.

Rotation has to be possible without rebuilding the app, or it won't happen when it should. In production, keep secrets in a secret store (a vault or your cloud's secrets manager) that injects them at start, as in [[devops/06-secret-management/index|Secret management]]. And never pass a secret as a command-line argument: on a shared machine, `ps` shows every program's arguments to every user.

## Step 3: the startup log line
<!-- bite: b0506304-2e77-4576-8276-0aea9ba2c7b0 -->

Log the loaded config through `redact`.

<details><summary>What you should see</summary>

`port`, `logLevel` and the flags as they are, `paymentSecret` as `[hidden]`, and the database URL as `postgres://mama:[hidden]@db.internal/mamaput`, with the password gone and the host kept, which is the part you need when debugging. The URL is the easy one to miss: its name has no "password" in it, but its value does. Crash reporters that capture the whole environment need the same filter, by name and by value.

</details>

**Done when** neither `hunter2` nor `mp_live_` appears in the line.

## Feature flags
<!-- bite: dcf02370-f15e-4100-9478-0661e39db374 -->

A flag is a setting with a short life. It lets you deploy code switched off and turn it on later, for some customers first. There are a few kinds:

1. **Release flags** ship new code switched off and are turned on gradually. **Delete them once the rollout is done.**
2. **Ops flags**, or kill switches, turn off something expensive when the system is struggling. They live on, on purpose.
3. **Experiment flags** split customers between two versions to compare them.

## Flags that never die
<!-- bite: 8ed3571d-da63-4b31-9f64-d8b7b6a10a81 -->

The danger with flags is that they never get removed. Each on/off flag doubles the number of ways the code can run: 10 flags is 1,024 combinations, and you test perhaps three.

![On/off flags and the combinations they make: 1 flag, 2; 5 flags, 32; 10 flags, 1,024](../../images/bx-flags.svg)

## Step 4: flags past their date
<!-- bite: fbf6fa0b-1331-4fc4-899c-44908fed9461 -->

On 1 December 2026, check four flags: `new_checkout` (release, remove by 15 November), `promo_banner` (release, remove by 31 January), `jollof_ai` (release, no date) and `kill_recommendations` (ops).

<details><summary>What you should see</summary>

`new_checkout` and `jollof_ai` are overdue: one is past its date, and one never had a date, which counts as overdue. Run this check before every deploy and fail the deploy when the list isn't empty, so a flag's removal date is a promise someone keeps.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py configuration-and-secrets/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** the two overdue flags were listed.

## What to avoid
<!-- bite: 6cadd73a-250d-4d4b-aa49-e0c9ced81733 -->

1. **Reading the environment all over the code**: you find a missing setting when a rare code path runs.
2. **Config stored in a database the app needs config to reach**: it can't start without knowing where to look.
3. **Different keys in different environments**: the production-only key is the untested one.
4. **A service limping on with half its config**: worse than one that didn't start.

## Your turn
<!-- bite: 56eb8b88-193b-4b93-a071-2059b8cb08d1 -->

On your own, without the lab: Mama Put adds an SMS provider, with `SMS_API_KEY`, and a `MAX_PLATES_PER_ORDER` setting (default 20, at most 50). Add both to `loadConfig`, say what the startup log shows for each, and say what happens when `MAX_PLATES_PER_ORDER=lots`.

<details><summary>What you should see</summary>

`SMS_API_KEY` is required and checked for its shape (not empty, the provider's prefix), and `redact` hides it by name because it contains `KEY`. `MAX_PLATES_PER_ORDER` defaults to 20 when missing, is parsed with `Number`, and must be a whole number from 1 to 50; `lots` gives `NaN`, so the server refuses to start with "MAX_PLATES_PER_ORDER must be a whole number from 1 to 50". The startup log shows `maxPlatesPerOrder: 20` and `smsApiKey: "[hidden]"`. The order parser then takes the limit from the config instead of the 20 written into it.

</details>

**Done when** your loader refuses `lots` and logs the key as hidden.

## Check your understanding
<!-- bite: fcb6ee28-fc55-49c3-bfe1-893dd1bb5711 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b20a8a58" -->
   Why load and check all configuration when the server starts?

   - [ ] it makes requests faster
   - [x] a wrong setting stops the deploy straight away, instead of failing the first request that needs it, hours later
   - [ ] environment variables can only be read at startup
   - [ ] to save memory

   <details><summary>Answer</summary>

   A server that refuses to start is caught by the deploy. A server that starts with a missing key is caught by a customer.

   </details>

2. <!-- q: mcq id="12fff184" -->
   A secret key was pushed to a public repository an hour ago. What do you do first?

   - [ ] delete the commit and force-push
   - [ ] make the repository private
   - [x] rotate the key: make a new one, switch to it, and turn the old one off
   - [ ] add the file to `.gitignore`

   <details><summary>Answer</summary>

   It's been copied already. Only turning the old key off stops it being used. Cleaning up history comes after.

   </details>

3. <!-- q: exact id="6c1e3f81" answer="64" -->
   A codebase has 6 on/off feature flags. How many combinations can it run in?

   <details><summary>Answer</summary>

   $2^6 = 64$.

   </details>

4. <!-- q: mcq id="30c569bc" -->
   Which line is safe to write to the startup log?

   - [ ] `DATABASE_URL=postgres://mama:hunter2@db.internal/mamaput`
   - [x] `DATABASE_URL=postgres://mama:[hidden]@db.internal/mamaput`
   - [ ] `PAYMENT_SECRET=mp_live_…` in full, so you can check it's the right one
   - [ ] the whole environment, so nothing is missing

   <details><summary>Answer</summary>

   The host and database help with debugging; the password doesn't. To check which key is loaded, log a fingerprint, such as its last 4 characters, never the key.

   </details>

5. <!-- q: open id="12fc8e7e" -->
   A teammate keeps `config.production.json`, with the database password, in the repository, "because the repository is private". Give two problems with that, and what to do instead.

   <details><summary>Answer</summary>

   Everyone with access to the repository, now and later, including every laptop it's cloned to and every CI system and tool connected to it, has the production password; and private repositories get made public, forked or leaked. Changing the password also needs a commit and a new build. Instead, keep only the keys in the repository (`.env.example`), keep the values in a secret store or the host's environment, load them with `loadConfig` at startup, and rotate the password now, since it's been in the repository's history.

   </details>

## Before moving on
<!-- bite: c43c8e6f-c4a6-4594-974c-8b7ff68a0b4b -->

The server now starts only when its settings are right. Things will still go wrong while it runs: a missing order, a database that doesn't answer, a bug. [[backend/08-cross-cutting/04-error-handling/index|Error Handling]] sends all of them out through one place.

## Related
<!-- bite: 9cae96b4-a0ed-425a-ab0e-9daaaf297637 -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs 1]]: the same parsing, applied to requests.
- [[devops/06-secret-management/index|Secret management]]: vaults and secret stores.
- [[devops/05-ci-cd/05-contexts-secrets-and-environments|Secrets in CI]]: settings for each environment in a pipeline.
- [[backend/frameworks/cross-language-recipes|Cross-language recipes]]: checking the environment at startup in six stacks.

## About this lesson
<!-- bite: d0c2338f-5d9c-4e9d-9346-c1c27e4ef8ab -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 08.
- **Checked (once run):** the lab asserts: with `LOG_LEVEL=verbose` and no payment key, the lazy app serves three menu requests and fails the payment, while `loadConfig` refuses with both problems; a good environment gives `port` 8080 as a number, the two flags, and a config that can't be changed; the redacted log line has no `hunter2` and no `mp_live_`, and keeps `postgres://mama:[hidden]@db.internal/mamaput`; on 2026-12-01 `new_checkout` and `jollof_ai` are overdue. The keys in the lab are made up.
- **History:** rewritten to the course standard on 2026-12-01 from the August 2026 note "Configuration and Secrets".
