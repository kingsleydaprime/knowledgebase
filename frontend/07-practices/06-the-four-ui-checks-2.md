---
id: 64fead88-053d-4984-b870-29386afa320d
---

# The Four UI Checks 2: Images Off, Other Browsers, and Making Them Automatic

**The four UI checks are four quick tests you do by hand on every page before you call it finished: open it on a small phone, use it with the keyboard only, use it with images turned off, and open it in other browsers.**

## What the last two checks are
<!-- bite: 1765c97b-f46e-41cf-9fa9-28c35c49b0d3 -->

Your page now fits a small phone and works from the keyboard. What happens when the pictures never arrive, or when someone opens it on an iPhone?

Check 3 blocks every picture and looks at what's left: pictures fail on slow networks and data savers, and a screen reader never sees them at all. Check 4 opens the page in Chrome, Firefox and Safari, because each draws pages with its own engine, and a feature one has can be missing or different in another.

Then, because checks done by hand get skipped on a busy day, you turn the four checks into Playwright tests that run on every change.

## Before you start
<!-- bite: 4f12b636-24fd-478c-be53-f03c4640503f -->

You should have finished [[frontend/07-practices/05-the-four-ui-checks-1|The Four UI Checks 1]] and know Playwright from [[frontend/07-practices/04-end-to-end-with-playwright|End-to-End with Playwright]].

After this part you will be able to:

1. Block every picture on a page, and fix what stops making sense.
2. Check a page in the three browser engines, without owning a Mac.
3. Turn the four checks into Playwright tests that run in all three engines.

## Terms used in this part
<!-- bite: b6d7f20c-76a9-46d5-b9c6-0129b7c31433 -->

1. **Alt text**: This is the `alt` attribute on an `<img>`: words that stand in for the picture when it can't be seen.
2. **Background image**: This is a picture set in CSS with `background-image`. It has no alt text.
3. **Rendering engine**: This is the part of a browser that turns HTML and CSS into pixels. Chrome and Edge use Blink, Firefox uses Gecko, and Safari uses WebKit.
4. **Project**: This is, in Playwright, one browser setup the whole test suite runs in.

## Check 3: images turned off
<!-- bite: a919c4b5-93de-4d78-86d4-77d8294ba5c0 -->

The quickest way to block pictures: in Chrome DevTools, open the **Network** tab, right-click the picture's request and choose **Block request URL**, then reload. In Firefox you can turn images off for every site: go to `about:config` and set `permissions.default.image` to `2`.

Put two things on the menu page and block them both: the jollof photo with no `alt`, and a banner with white text on a background picture.

```html
<img src="jollof.jpg">
<p class="banner">Free delivery in Yaba today</p>
```
```css
.banner { background-image: url("pepper.jpg"); color: white; }
```

<details><summary>What you should see</summary>

The photo becomes a broken-image icon, or nothing, and a screen reader reads out the file name, "jollof dot jpg". The banner goes white on white: the text is still there, but nobody can read it.

</details>

**Done when** you've seen both break.

## Fixing check 3
<!-- bite: 79f948d8-7751-4604-8c49-5504b481fcbb -->

![Images turned off: the picture with alt text still says what it was; the banner with white text and no background colour goes blank](../images/fe-images-off.svg)

1. Give every picture that carries meaning an `alt` saying what it shows: `alt="Jollof rice with fried plantain"`. A picture that's only decoration gets an empty one, `alt=""`, so screen readers skip it.
2. Give anything with text on a background picture a background colour the text can be read on: `background-color: #7c2d12;`. It shows while the picture loads, and when it never does.

**Done when** the page still makes sense, and every word is readable, with all pictures blocked.

## Check 4: other browsers
<!-- bite: 2a4b138b-87c8-4d39-b0dc-97133e2703ce -->

Chrome is most people's browser, but not everybody's. Every iPhone browser, Chrome on iPhone included, uses Safari's engine, WebKit. So "works in Chrome" tells you nothing about any iPhone.

Open the page in **Chrome**, **Firefox** and **Safari** (or an iPhone), and do the main task in each. No Mac? Playwright runs WebKit, Safari's engine, on Windows and Linux; the last step sets that up.

**Done when** you've ordered a dish in all three engines: Blink, Gecko and WebKit.

## Fixing check 4
<!-- bite: a5fc1a77-de82-4cb7-8558-85c59072769a -->

A common way pages break across browsers: you make a full-screen order panel with `height: 100vh`. On a phone's Safari, `100vh` is the screen height with the address bar hidden, so while the bar is showing, the bottom of the panel, where your "Place order" button is, sits underneath it.

The fix is the newer unit that follows the bar:

```css
.order-panel { height: 100dvh; }   /* dynamic viewport height */
```

Before you use any newer CSS or JavaScript feature, look it up on [MDN](https://developer.mozilla.org) (every page ends with a table of which browsers have it) or on [caniuse.com](https://caniuse.com).

**Done when** you can name one feature you use and say which browsers have it.

## Automating checks 1 and 2
<!-- bite: 124edae3-be79-489e-9eed-026b16538024 -->

Create `tests/ui-checks.spec.ts`. The first two tests are checks 1 and 2 from part 1:

```ts
import { test, expect } from "@playwright/test";

// Check 1: nothing wider than a 320 px phone.
test("fits a 320 px phone", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 640 });
  await page.goto("/");
  const width = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(width).toBeLessThanOrEqual(320);
});

// Check 2: the main task with the keyboard alone.
test("an order can be made with the keyboard", async ({ page }) => {
  await page.goto("/");
  await page.keyboard.press("Tab");       // the first Add button: Jollof rice
  await page.keyboard.press("Enter");
  await expect(page.locator("#total")).toHaveText("₦2,500");
});
```

`scrollWidth` is how wide the page really is, scrolling included, so it's 696 with part 1's picture and at most 320 once fixed.

**Done when** both tests pass on the fixed page.

## Automating check 3
<!-- bite: 71a77067-cef0-46fd-a4fb-7b17cfbd6b29 -->

Add a third test to the same file. `page.route` lets the test stop requests before they leave the browser, so every picture fails, as on a bad network:

```ts
// Check 3: every picture has alt text, and the page still reads with pictures blocked.
test("works with images turned off", async ({ page }) => {
  await page.route(/\.(png|jpe?g|webp|gif|svg)$/, (route) => route.abort());
  await page.goto("/");
  await expect(page.locator("img:not([alt])")).toHaveCount(0);
  await expect(page.getByRole("heading", { name: "Mama Ada's Kitchen" })).toBeVisible();
});
```

A test can find a missing `alt`, but not white text on white: that one still needs your eyes.

**Done when** the test fails with the alt-less photo and passes once it has an `alt`.

## Automating check 4: three engines
<!-- bite: f05a1549-adf4-42e6-9948-186a9f1c28ac -->

Check 4 isn't a test; it's the config. Every test runs once in each project:

```ts
// playwright.config.ts
import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  use: { baseURL: "http://localhost:5500" },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"] } },
    { name: "firefox", use: { ...devices["Desktop Firefox"] } },
    { name: "webkit", use: { ...devices["iPhone 13"] } },
  ],
});
```

`npx playwright test` now runs 3 tests in 3 engines: 3 × 3 = 9 runs. What the tests can't judge is whether the page *looks* right, so keep the ten minutes by hand before anything big ships.

**Done when** the 9 runs pass on the fixed page, and the 320 px test fails if you put the `width="600"` picture back without `max-width`.

## Your turn
<!-- bite: 514beba0-c510-4d23-a8bb-7454a312f69a -->

On your own: take any page you've built, or a website you use often, and do all four checks by hand. Write down what broke in each.

<details><summary>What you should see</summary>

Most real pages fail at least one. The usual finds: a table or a long link that scrolls sideways at 320 px; a menu, dropdown or "close" icon that Tab can't reach, or no visible focus ring; icons with no `alt` or label, so a screen reader says "button" and nothing else; and a layout or a date picker that looks different in Safari. Each fix is usually one or two lines.

</details>

**Done when** you have a list of what failed, one line per problem, and the fix for each.

## Common pitfalls
<!-- bite: 471ecdf8-fb7f-48a8-a027-43f0d1dee5c5 -->

1. **Testing "mobile" by making the window a bit narrower.** Go down to 320 px; that's where things break.
2. **Making clickable things out of `<div>` and `<span>`.** The keyboard can't reach them. Use `<button>` for actions and `<a href>` for going somewhere.
3. **`alt` that repeats the file name, or says "image".** Describe what the picture shows, or use `alt=""` if it's only decoration.
4. **Text on a background picture with no background colour.** It goes unreadable whenever the picture is slow or missing.
5. **Treating Chrome on an iPhone as a different browser.** It uses WebKit, like Safari. Test WebKit.

## Check your understanding
<!-- bite: 4121139e-7930-46d8-8edd-5655650e8a70 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2a9d5e74" -->
   A shop's banner says "50% off today" in white text on a photo of a market. The photo fails to load on a slow network. What does the customer see, and what's the fix?

   - [ ] The photo's alt text; add a better alt
   - [x] White text on a white background; give the banner a dark `background-color` as well
   - [ ] A broken-image icon; use a smaller photo
   - [ ] Nothing changes, because the text is HTML

   <details><summary>Answer</summary>

   A background picture has no alt text, and the text is white on the page's white. A background colour the text can be read on shows whenever the picture doesn't.

   </details>

2. <!-- q: mcq id="7b3e90d2" -->
   A page has a small pepper icon beside every spicy dish, and the word "spicy" is written next to it too. What should the icon's `alt` be?

   - [ ] `alt="pepper.png"`
   - [ ] `alt="image"`
   - [ ] `alt="Spicy"`
   - [x] `alt=""`

   <details><summary>Answer</summary>

   The word "spicy" is already there, so the icon is decoration. `alt=""` makes a screen reader skip it; `alt="Spicy"` would make it say "spicy spicy". If the word weren't there, `alt="Spicy"` would be right.

   </details>

3. <!-- q: mcq id="c3f08b15" -->
   You have a Windows laptop and no iPhone. How do you check the page in Safari's engine?

   - [ ] Chrome's device toolbar set to "iPhone"
   - [ ] You can't without a Mac or an iPhone
   - [x] Run Playwright with its WebKit browser
   - [ ] Open it in Edge

   <details><summary>Answer</summary>

   Chrome's device toolbar changes the size, but it's still Chrome's engine, Blink, and Edge uses Blink too. Playwright's WebKit build runs Safari's engine on Windows and Linux.

   </details>

4. <!-- q: exact id="6d2b8e41" answer="12" -->
   A Playwright config has 3 projects (chromium, firefox, webkit) and the test file has 4 tests. How many test runs does `npx playwright test` make?

   <details><summary>Answer</summary>

   Every test runs once per project: 4 × 3 = **12** runs.

   </details>

## Before moving on
<!-- bite: dedfd8a3-74a9-4b0b-b6cb-03f6631e972e -->

You can now open a page as a small phone, a keyboard, a slow network and another browser would, fix what each one breaks, and make three of the four checks run by themselves in all three engines. That finishes the core frontend subject: the ideas here hold in any framework. The frameworks show the same ideas with real tools.

**Next:** [[frontend/frameworks/react/index|React]]: building the Mama Put pages from components.

---

## Related
<!-- bite: f9ef4b4b-fed1-408f-a0da-01033a1227b2 -->

- [[frontend/07-practices/05-the-four-ui-checks-1|The Four UI Checks 1]]: the small phone and the keyboard.
- [[frontend/05-cross-cutting/01-accessibility|Accessibility]]: alt text and screen readers in depth.
- [[frontend/07-practices/04-end-to-end-with-playwright|End-to-End with Playwright]]: the test runner the last steps use.
- [[frontend/07-practices/index|Practices]]

## About this lesson
<!-- bite: 959508e1-18ca-4ae8-9e6f-4d6064c11f4e -->

- **Not run yet:** the checks and tests here haven't been run in a browser, so what each one shows is worked out from the CSS, not seen. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner to intermediate. Frontend section 07, part 2 of 2 on the four UI checks.
- **Covers:** images blocked, `alt` text and background colours; the three engines and `100vh` against `100dvh`; the four checks as Playwright tests in three engines.
- **Sources:** WCAG 2.2 (1.1.1 non-text content, 1.4.3 contrast); MDN on `alt`, viewport units and browser compatibility; the Playwright documentation.
