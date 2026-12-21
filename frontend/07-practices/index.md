# Practices

**Frontend practices are the habits and measurements that keep a frontend fast, tested and usable.**

## What you'll be able to do

By the end of this section you will be able to:

- measure Core Web Vitals and enforce a performance budget in CI;
- test components the way a user uses them, mocking the network instead of your modules;
- write end-to-end tests with Playwright and read its trace viewer;
- run the four UI checks: a small phone, keyboard only, images off and other browsers.

## Lessons

1. [[frontend/07-practices/01-frontend-best-practices|01 — Frontend Best Practices]]
2. [[frontend/07-practices/02-performance|02 — Performance]] — Core Web Vitals and what causes each, network vs CPU, the React-specific four, **and a budget enforced in CI**
3. [[frontend/07-practices/03-testing-a-frontend|03 — Testing a Frontend]] — **test what the user does, not what the component is**; the query priority, waiting properly, **mock the network not your modules**, and what not to test
4. [[frontend/07-practices/04-end-to-end-with-playwright|04 — End-to-End with Playwright]] — **why auto-waiting is the whole design**, locators as descriptions, `await expect` vs `expect(await`, fixtures over `beforeEach`, and the trace viewer
5. [[frontend/07-practices/05-the-four-ui-checks-1|05 — The Four UI Checks 1]]: a 320 px phone and keyboard only, by hand
6. [[frontend/07-practices/06-the-four-ui-checks-2|06 — The Four UI Checks 2]]: images turned off and other browsers, then all four as Playwright tests

## Related
- [[frontend/index|The frontend course]] · [[computer-architecture/13-performance|performance method]]
- [[concepts/01-best-practices/03-testing-fundamentals/index|testing fundamentals]] · [[backend/15-testing-and-hardening/02-testing-a-backend/index|testing a backend]]

## About this section

- **Level:** lesson 01 is beginner; the rest are intermediate.
- **Sources:** web.dev and the Core Web Vitals documentation, the Testing Library and MSW documentation, and the Playwright documentation.
- **Checked:** the two Four UI Checks lessons have not been run yet.
