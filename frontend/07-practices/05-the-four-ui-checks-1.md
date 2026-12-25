---
id: f87cb06f-c0b9-45f6-9aa5-f87b1944287d
---

# The Four UI Checks 1: a Small Phone and the Keyboard

**The four UI checks are four quick tests you do by hand on every page before you call it finished: open it on a small phone, use it with the keyboard only, use it with images turned off, and open it in other browsers.**

## What the four UI checks are
<!-- bite: d460e2f8-85b2-4098-8111-c6a237d396c9 -->

Your page works on your laptop, in your browser, with your mouse and your fast internet. Who else is going to open it?

Somebody on a cheap phone with a small screen. Somebody who can't use a mouse, so they use the keyboard. Somebody on a slow network where pictures fail to load. Somebody on an iPhone, whose Safari draws some things differently from your Chrome.

Each of them breaks a different part of a page, and you won't see any of it from your own laptop. So before you call a page finished, you put yourself in each of their shoes for a minute. All four checks take about ten minutes together. This part does the first two on the Mama Ada's Kitchen menu page from [[frontend/01-foundations/00-your-first-web-page|Your First Web Page]]: you break the page the way real pages break, see it, and fix it.

## Seeing the four checks
<!-- bite: c4b7db44-cf84-4554-9f25-e9fd75f26d40 -->

![The four UI checks: a 320 px phone catches things too wide, keyboard only catches things you can't reach, images off catches missing alt text and unreadable text, other browsers catch features one browser lacks](../images/fe-four-checks.svg)

Each check looks for one kind of bug. This part covers the first two; [[frontend/07-practices/06-the-four-ui-checks-2|part 2]] covers the other two and turns all four into tests.

## Before you start
<!-- bite: c81e8b4b-b7e0-4cd3-86d2-e5f7e1a8d95a -->

You should have built the menu page in [[frontend/01-foundations/00-your-first-web-page|Your First Web Page]], and know what [[frontend/05-cross-cutting/01-accessibility|Accessibility]] means.

After this part you will be able to:

1. Check a page at 320 px wide and fix anything too wide.
2. Use a page with the keyboard only, and fix what it can't reach or can't show.

## Think of it like this
<!-- bite: 3bfc78fe-658f-4df9-9e17-100c20cf46f5 -->

Before a danfo leaves the park, the driver doesn't just start the engine and go. He walks round it once: tyres, lights, the door that sometimes won't close, the side mirror. It takes two minutes, and it catches the things that would stop him on Third Mainland Bridge.

The four checks are that walk round your page. Each one looks at one thing that commonly fails, quickly, every time.

**Where the picture stops working.** The driver's checks are the same every day. A page changes with every feature you add, so a page that passed yesterday can fail today. That's why part 2 makes the checks automatic.

## Terms used in this part
<!-- bite: eab8a9c1-7c67-4d91-9bfc-5b8d18e3e7b5 -->

1. **Viewport**: This is the part of the browser window the page is drawn in. On a phone it's the whole screen.
2. **CSS pixel**: This is the unit page widths are measured in. Most phones are 360 to 430 CSS pixels wide, and the smallest still in use are 320.
3. **Horizontal scroll**: This is when the page is wider than the screen, so you have to drag sideways to see all of it.
4. **Focus**: This is the element the keyboard is acting on right now. Tab moves focus to the next thing you can use; Enter or Space uses it.
5. **Focus ring**: This is the outline the browser draws around the element that has focus, so you can see where you are.

## Check 1: a small phone
<!-- bite: 509ca629-4a20-40b6-851b-d0a7bc96106d -->

Say you add a photo of the jollof to the card, straight from your camera roll:

```html
<img src="jollof.jpg" width="600">
```

On your laptop it looks lovely. Now open DevTools (F12), turn on the device toolbar (Ctrl+Shift+M, or the phone icon), and type **320** as the width.

<details><summary>What you should see</summary>

The page scrolls sideways, and the Add buttons have gone off the right edge.

</details>

**Done when** you've seen the sideways scroll at 320 px.

## Seeing check 1
<!-- bite: 490a4577-f9f7-429e-89d3-0b23664dbc5d -->

Why 600 px is too wide: on a 320 px screen, the body has 24 px of padding on each side and the card has 24 px more, so the room inside the card is

320 − 2 × 24 − 2 × 24 = 224 px.

The picture is 600 px, so it forces the page to 600 + 96 = 696 px, and 696 − 320 = 376 px of it sits off the right edge.

![A 600 px picture on a 320 px phone: the page becomes 696 px wide and 376 px of it sits off the right edge](../images/fe-narrow-phone.svg)

## Fixing check 1
<!-- bite: ad45b4da-c08e-422c-a0c9-2f097cec45de -->

The fix is one rule: a picture may shrink to fit its box, but never grow past it.

```css
img { max-width: 100%; height: auto; }
```

`max-width: 100%` caps the picture at the 224 px it has room for, and `height: auto` keeps its shape. Then drag the width slowly from 320 up to about 1,400 and watch for anything that overlaps, gets cut off or jumps. Long words, wide tables and fixed `width:` values are the usual causes.

**Done when** the page at 320 px wide has no sideways scrolling and every button is on screen.

## Check 2: keyboard only
<!-- bite: edd4791f-2461-4135-a573-c9eee6df985e -->

Put your mouse aside. Click once in the address bar, then press **Tab** again and again. Use **Enter** or **Space** to press a button. Try to order jollof and plantain.

With the page from [[frontend/01-foundations/00-your-first-web-page|lesson 00]], it works: each "Add" is a real `<button>`, and the browser lets Tab reach buttons, links and form fields by itself. You can see where you are because the browser draws a focus ring round each button in turn.

**Done when** you've ordered two dishes without touching the mouse.

## Breaking check 2
<!-- bite: 2706e37b-5f73-461d-95e2-fff1848f4e0a -->

Now break it the way many pages do. Add a "Remove" that's a `<span>` with a click handler, and hide the focus ring because someone thought it looked ugly:

```html
<span class="remove" onclick="removeLast()">Remove</span>
```
```css
button:focus { outline: none; }
```

Do the keyboard check again.

<details><summary>What you should see</summary>

Tab visits the three Add buttons and skips Remove completely: a `<span>` isn't something you can use, so the browser never gives it focus. And with the outline gone, you can't see which Add button you're on, so you're pressing Enter blind.

</details>

## Fixing check 2
<!-- bite: 9280c043-42b6-43ac-add7-c3fd816092d3 -->

![Pressing Tab: the browser visits the three Add buttons, then skips the Remove made from a span](../images/fe-tab-order.svg)

1. Make Remove a real button: `<button class="remove">Remove</button>`. Tab reaches it, and Enter and Space work by themselves.
2. Never remove the focus ring without putting a visible one back. `:focus-visible` shows it for keyboard users only:

```css
button:focus-visible { outline: 3px solid #f59e0b; outline-offset: 2px; }
```

**Done when** you can order two dishes and remove one with the keyboard alone, and you can always see where you are.

## Check your understanding
<!-- bite: 676ec05c-b964-44b4-ad56-cf9896f5de39 -->

Try each one before you open the answer.

1. <!-- q: exact id="4e7c19a2" answer="236" -->
   A page has `body { padding: 20px }` and a card with `padding: 22px`. On a 320 px phone, how many pixels wide can a picture inside the card be before the page scrolls sideways?

   <details><summary>Answer</summary>

   320 − 2 × 20 − 2 × 22 = 320 − 40 − 44 = **236 px**. Anything wider than that pushes the page past the screen.

   </details>

2. <!-- q: exact id="9c41a7e3" answer="480" -->
   A table 800 px wide sits on a page with 0 padding. On a 320 px phone, how many pixels of it are off screen?

   <details><summary>Answer</summary>

   800 − 320 = **480 px**. Wrap a wide table in a box with `overflow-x: auto`, so only the table scrolls and the rest of the page stays still.

   </details>

3. <!-- q: mcq id="b81f3d60" -->
   A "Close" icon on a pop-up is made with `<div class="close" onclick="hide()">✕</div>`. What does the keyboard-only check find?

   - [ ] Nothing: Tab reaches anything with a click handler
   - [x] Tab never reaches it, so keyboard users can't close the pop-up
   - [ ] It works, but only with Space, not Enter
   - [ ] It only fails in Safari

   <details><summary>Answer</summary>

   A `<div>` can't take focus, so Tab skips it, and a keyboard user is stuck behind the pop-up. Make it `<button aria-label="Close">✕</button>`: a button gets focus and works with Enter and Space by itself, and the label gives a screen reader a word to say instead of "✕".

   </details>

4. <!-- q: mcq id="5f0e2c87" -->
   A designer asks you to remove the blue outline that appears round buttons when they're clicked. What do you do?

   - [ ] `button:focus { outline: none; }`, because it's only decoration
   - [x] Use `:focus-visible` for your own outline, so mouse clicks don't show it but keyboard users still see where they are
   - [ ] Remove it only on the home page
   - [ ] Make the outline white

   <details><summary>Answer</summary>

   The outline is how a keyboard user knows where they are. Browsers show `:focus-visible` when the keyboard moved focus, and usually not on a mouse click, so styling that keeps both people happy.

   </details>

## Before moving on
<!-- bite: dbef0a09-7554-48d8-8db6-6cc66b872a77 -->

You can open a page at 320 px wide and fix anything too wide, and use it with the keyboard alone, reaching every button and seeing where you are. Two checks are left: what happens when pictures don't load, and whether other browsers draw the page the same.

**Next:** [[frontend/07-practices/06-the-four-ui-checks-2|The Four UI Checks 2: Images Off, Other Browsers, and Making Them Automatic]]: blocked pictures, alt text, Safari's engine, and Playwright tests for all four.

---

## Related
<!-- bite: ff871158-a8ae-473b-97c7-62f9462a01ea -->

- [[frontend/05-cross-cutting/01-accessibility|Accessibility]]: keyboard use and focus in depth, and screen readers.
- [[frontend/04-styling/01-css-architecture|CSS Architecture]]: where rules like `img { max-width: 100% }` live.
- [[backend/15-testing-and-hardening/index|Testing and Hardening]]: the backend's list of things to break, which sends these four here.
- [[frontend/07-practices/index|Practices]]

## About this lesson
<!-- bite: 9fedd60f-669e-4a79-a7ad-8244e7eb641d -->

- **Not run yet:** the checks here haven't been done in a browser, so what each one shows is worked out from the CSS, not seen. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Frontend section 07, part 1 of 2 on the four UI checks.
- **Covers:** the 320 px check and `max-width: 100%`; keyboard-only use, real buttons and `:focus-visible`.
- **Checked:** every width in the small-phone picture (224, 696 and 376 px) is worked out and asserted by `scripts/diagrams/frontend_checks.py`.
- **Sources:** WCAG 2.2 (1.4.10 reflow at 320 CSS pixels, 2.1.1 keyboard, 2.4.7 focus visible); MDN on `:focus-visible`.
