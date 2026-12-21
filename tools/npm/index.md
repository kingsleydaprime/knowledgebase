# npm

## What this npm subject is

**This subject covers npm's configuration layer: where your dependencies come from, and how you prove you are allowed to have them.**

You don't need lessons to run `npm install`. The hard part sits underneath it: the `.npmrc` files that pick a registry and carry credentials. You can ignore that layer until a project pulls from a private registry, and then it becomes most of the problem.

## By the end you'll be able to

- say which registry `npm install` will use, and why, across global, user and project `.npmrc` files;
- point each package scope at its own registry;
- keep tokens in the environment instead of the repository or a Docker image;
- tell a 401 from a 403 from a 404 and check the right thing first.

## Lessons

0. [[00-introduction|00 — Introduction]] — what npm is, the settings layer this subject covers instead of everyday use, and the two lessons in order
1. [[01-registries-and-the-npmrc-file|01 — Registries and the `.npmrc` File]] — what a registry is and why `npm install lodash` has to choose one; the precedence order across global, user and project `.npmrc` files and how they **merge per key**; what "the project" actually means (the local prefix, not the nearest `.npmrc` — the monorepo trap); scoped registries routing one project to several servers; and `${VAR}` substitution, which is what makes the file safe to commit.
2. [[02-authentication-and-private-packages|02 — Authentication and Private Packages]] — tokens and where they should live; the four causes of a 401 in order of likelihood; GitHub Packages' three rules; publishing safely with `--dry-run`; keeping credentials out of Docker layers; and Git URLs as dependencies, with what they cost.

## The one thing to take away

**Configuration belongs in the repository; credentials belong in the environment.** A project `.npmrc` naming `${NODE_AUTH_TOKEN}` is identical on a laptop and in CI — the file says *which* variable, the environment supplies the value. Every recurring npm auth problem is a variation on that separation breaking down:

1. The variable is not set in CI → the literal `${NODE_AUTH_TOKEN}` is used → **401**.
2. The token is committed → the separation is gone → **revoke it, immediately**.
3. `COPY .npmrc` in a Dockerfile → the credential ships inside the image.
4. `npm login` on a laptop → a credential that exists in exactly one place and cannot be reproduced.

## Reading the error before debugging it

| Status | Usually means | Check first |
| :--- | :--- | :--- |
| **404** | wrong registry | the scope mapping — `@acme:registry=` |
| **401** | no credential sent, or invalid | is the environment variable set? |
| **403** | valid credential, insufficient permission | the token's scopes — `read:` vs `write:packages` |

## The labs

[[01-registries-and-the-npmrc-file|Lesson 01]] has a lab that **points `HOME` at a sandbox so your real `~/.npmrc` is never touched**, contacts no registry, and deletes itself afterwards. It shows, from a live npm:

- config files **merging per key**: a project file overrides the registry while the user file's `save-exact` survives;
- `npm config list` naming the losing value and what beat it;
- the **local prefix** rule: project config still applies from a subdirectory with no `.npmrc` of its own;
- three scopes resolving to three different registries;
- `${VAR}` expanding when set and **staying a literal when unset**, which is the CI 401 in miniature;
- npm **refusing to print a token back**, by design.

[[02-authentication-and-private-packages|Lesson 02]] has no lab, because a real one would need real credentials. It has a **read-only checklist** instead, which publishes nothing and prints no secrets.

## About this subject

- **Level:** intermediate. You should already have used `npm install` in a project.
- **Checked:** the lesson 01 lab was run twice and the outputs diffed to confirm they match.

## Related

- [[devops/06-secret-management/01-secret-management|Secret Management]] — the general problem this is one instance of
- [[devops/05-ci-cd/13-pipeline-security|Pipeline Security]] — credentials in a pipeline
- [[git/index|Git]] — Git dependencies authenticate through Git, not through npm
- [[devops/01-linux/10-environment-variables|Environment Variables]] — what `${VAR}` substitution rests on
- [[tools/index|tools/]] — the parent folder
