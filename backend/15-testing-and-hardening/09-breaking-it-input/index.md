---
id: 90bf3673-40d9-47bd-81e6-b88b36106e13
---

# Breaking It: Input, Forms, Files and Links

**Everything a customer sends is a guess about what your server will accept: an empty form, a review a megabyte long, a "photo" that's a web page, a 20 MB upload, a link that runs a script, an id that isn't a number; a careful server checks the size, the type, the shape and the meaning of each, and answers with a clear 4xx instead of a 500 or, worse, a quiet yes.**

## What input testing is
<!-- bite: 44f5eda5-4979-4d82-83e8-c1354c05e541 -->

Mama Put's review form has a rating, some text, and an optional website link; its photo upload takes a picture of the dish. A developer tests them by filling them in properly. Customers press submit on an empty form, paste a whole essay, upload a PDF named `photo.jpg`, or send a picture straight off a camera at 20 MB. Attackers send exactly the inputs that make a server crash, store something dangerous, or run out of memory.

Each bad input should end one of two ways: a clear **4xx** telling the sender what to fix, or acceptance of something that's genuinely fine. The two bad endings are a **500** (the server didn't expect it) and **a quiet 201** for something it shouldn't have kept. This lesson runs eleven strange inputs against two versions of the same API, one trusting and one careful, and tabulates the results.

## Before you start
<!-- bite: 9524dda5-9f82-4781-85fe-3cc2db0c450b -->

You should have finished [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|Breaking It: Accounts 2]], and know validation from [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]] and uploads from [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads]].

After this lesson you will be able to:

1. Validate each field for presence, type, range and length, and say which status code each failure gets.
2. Limit request body size without reading the whole body into memory.
3. Check a file's type from its bytes, not its name or Content-Type.
4. Accept only safe links, answer bad ids with 404, and return empty lists instead of errors.

## Where we stopped
<!-- bite: 109f3c6c-aa8a-4d35-807b-9e4502637a5a -->

Accounts are tested. Today `input.ts` holds Mama Put's review, photo, dish and order endpoints, built twice: `careful: false` trusts what arrives, `careful: true` checks it.

## Think of it like this
<!-- bite: c37ababb-0913-45f5-acd0-76972ae59d88 -->

The suggestion box at Mama Put's door takes notes from customers. Someone posts an empty note, and the boy who reads them falls off his chair trying to read nothing. Someone posts a whole book, and the box overflows. Someone posts a "photo of their meal" that's actually a letter with instructions to the cashier. Someone writes "visit my stall at [a trick address]".

So the boy gets rules: a note must have a few words and fewer than a page; anything bigger doesn't go in the box; a photo has to actually be a photo, whatever it's labelled; addresses must be real street addresses.

**Where the picture stops working.** A boy can glance at a book and refuse it. A server has to read bytes to know how many there are, so the limit has to be checked while reading, not after.

## Terms used in this lesson
<!-- bite: c352f5b8-fbb1-4567-87d1-e8ae45de5218 -->

1. **Validation**: This is checking each input against rules (present, right type, in range, not too long) before using it.
2. **`400 Bad Request`**: This is the answer for input that breaks the rules, ideally saying which field and why.
3. **`413 Content Too Large`**: This is the answer for a body over the size limit.
4. **`415 Unsupported Media Type`**: This is the answer for a file of a type the endpoint doesn't take.
5. **Magic bytes**: These are the first bytes of a file, which say what format it really is, such as `FF D8 FF` for JPEG.
6. **Empty state**: This is what a list shows when it has nothing in it, such as a new customer's orders.

## Step 1: the API, twice
<!-- bite: 0a33a1d6-9274-4415-9751-d5f1c30c7aa3 -->

Create `input.ts`:

```ts
import { createServer, type IncomingMessage } from "node:http";

const MAX_JSON = 16 * 1024, MAX_PHOTO = 5 * 1024 * 1024, MAX_TEXT = 2000;
// The first bytes of real image files. A file's name and its Content-Type are whatever the sender typed.
const IMAGE = [{ type: "jpeg", magic: [0xff, 0xd8, 0xff] }, { type: "png", magic: [0x89, 0x50, 0x4e, 0x47] }];

class TooLarge extends Error {}
// Read a request body, keeping at most `limit` bytes: past that, the rest is read and thrown away (never held
// in memory) and the request is refused with 413. A server under attack can close the connection instead.
async function readBody(req: IncomingMessage, limit: number) {
  const chunks: Buffer[] = [];
  let size = 0;
  for await (const c of req as AsyncIterable<Buffer>) {
    size += c.length;
    if (size <= limit) chunks.push(c);
  }
  if (size > limit) throw new TooLarge();
  return Buffer.concat(chunks);
}

// Mama Put's review, photo, dish and order endpoints. `careful: false` trusts what arrives, as a first
// version often does; `careful: true` checks each thing before using it.
export function api(careful: boolean) {
  const reviews: unknown[] = [], photos: Buffer[] = [];
  return createServer(async (req, res) => {
    const send = (status: number, body: object) => { res.statusCode = status; res.setHeader("content-type", "application/json"); res.end(JSON.stringify(body)); };
    const url = new URL(req.url!, "http://mama-put");
    try {
      if (url.pathname === "/reviews" && req.method === "POST") {
        const raw = careful ? await readBody(req, MAX_JSON) : await readBody(req, Infinity);
        const r = JSON.parse(raw.toString() || "{}");
        if (careful) {
          const errors: Record<string, string> = {};
          if (!Number.isInteger(r.rating) || r.rating < 1 || r.rating > 5) errors.rating = "a whole number from 1 to 5";
          if (typeof r.text !== "string" || r.text.trim() === "") errors.text = "required";
          else if (r.text.length > MAX_TEXT) errors.text = `at most ${MAX_TEXT} characters`;
          if (r.website !== undefined && !/^https?:\/\//i.test(String(r.website))) errors.website = "must start with http:// or https://";
          if (Object.keys(errors).length) return send(400, { errors });
        }
        reviews.push({ rating: r.rating, text: r.text.trim(), website: r.website });
        return send(201, { saved: reviews.length });
      }
      if (url.pathname === "/photos" && req.method === "POST") {
        const body = await readBody(req, careful ? MAX_PHOTO : Infinity);
        if (careful && !IMAGE.some((i) => i.magic.every((b, k) => body[k] === b))) {
          return send(415, { error: "only JPEG or PNG photos" });
        }
        photos.push(body);
        return send(201, { bytes: body.length });
      }
      const dish = url.pathname.match(/^\/dishes\/([^/]+)$/);
      if (dish) {
        const id = Number(dish[1]);
        if (careful && !Number.isInteger(id)) return send(404, { error: "no such dish" });
        const found = [{ id: 1, name: "jollof" }].find((d) => d.id === id);
        if (!found) return careful ? send(404, { error: "no such dish" }) : send(200, (found as any).name);
        return send(200, found);
      }
      if (url.pathname === "/orders") {
        const mine: unknown[] = [];                                // a brand-new customer has none
        if (!careful && mine.length === 0) return send(404, { error: "not found" });
        return send(200, { orders: mine });
      }
      send(404, { error: "no such route" });
    } catch (e) {
      if (e instanceof TooLarge) return send(413, { error: "too large" });
      send(500, { error: "something went wrong" });
    }
  });
}
```

1. **`readBody`** counts bytes as they arrive and keeps none past the limit, so a 20 MB upload costs 5 MB of memory at most, not 20.
2. **The review checks** say which fields failed and why, all at once, so the form can mark every problem in one go.
3. **The photo check** looks at the first bytes. The name and `Content-Type` are typed by the sender.
4. **`/dishes/abc`** is a dish that doesn't exist, so `404`, not a crash. **`/orders`** for a customer with none is `200` and an empty list.

**Done when** `input.ts` exists.

## Step 2: eleven strange inputs
<!-- bite: 5057de93-be4f-46e8-818c-c12a165779f0 -->

Send each case to both versions and compare the status codes.

<details><summary>What you should see</summary>

1. **Empty form**: trusting `500` (it called `.trim()` on nothing); careful `400` with `rating` and `text` both named.
2. **Only spaces**: trusting `201`, a review of nothing saved; careful `400`.
3. **Rating "five"**: trusting `201`, so averages later become `NaN`; careful `400`.
4. **1 MB of text**: trusting `201`, kept in memory and the database; careful `413`.
5. **3,000 characters**: trusting `201`; careful `400`, over the 2,000-character limit.
6. **`javascript:alert(1)` as the website**: trusting `201`, a link that runs code for whoever clicks it on the review page; careful `400`.
7. **HTML named `photo.jpg`**: trusting `201`, a page that will run its script if it's ever served as HTML; careful `415`.
8. **A real PNG**: both `201`. Checks shouldn't refuse good input.
9. **A 20 MB photo**: trusting `201`, the whole thing in memory; careful `413`, having kept 5 MB at most.
10. **`/dishes/abc`**: trusting `500`; careful `404`.
11. **A new customer's orders**: trusting `404`, so the app shows an error to every new customer; careful `200` with `[]`.

</details>

![Eleven strange inputs against two versions of the same API: the trusting one crashes on three and quietly accepts seven it shouldn't; the careful one answers each with the right status](../../images/bt-input-table.svg)

**Done when** the careful version gave the expected status for all eleven.

## Step 3: what the table teaches
<!-- bite: 0c160d4a-cbed-4023-9b94-feb530a910a6 -->

Three patterns run through it. The **500s** are inputs the code didn't expect: every 500 a customer can cause is a bug, and they're also how attackers find weak spots. The **quiet 201s** are worse, because nothing looks wrong until the data is used: a `NaN` average, a script on the review page, a full disk. And **limits have to be enforced while reading**, before memory is spent: `JSON.parse` on a 1 GB body is already too late.

Two more rules that don't fit in a lab table: validate on the server even when the frontend validates too, since anyone can send requests without your frontend; and escape output when showing what was stored, as [[cybersecurity/04-web-security/01-input-validation-and-output-encoding/index|Input Validation and Output Encoding]] explains, because validation can't anticipate every context the text will be shown in.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py breaking-it-input/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** you can say which of the eleven would have hurt Mama Put most.

## Step 4: your turn
<!-- bite: ded92387-713d-4f0e-bc87-b3e548dff409 -->

On your own, without the lab: add an "address" field to orders. List the strange inputs you'd test it with, and the rule and status for each.

<details><summary>What you should see</summary>

Missing (`400`, required for delivery); only spaces (`400`); 5,000 characters (`400`, with a sensible maximum such as 300); emoji and Yoruba or Igbo characters with diacritics (`201`: real addresses have them, so don't restrict to ASCII); an address with HTML or a script in it (`201` if it's otherwise fine, stored as text and escaped wherever it's shown, never rejected just for containing `<`); a phone number or email pasted in by mistake (accept, it's not the server's place to guess); an address outside the delivery area (`422` with "we don't deliver there yet", if the rule exists); and the same address sent with different spacing or case (store as typed, compare normalised). Each rule should come from what's true about addresses, not from what's easy to check.

</details>

**Done when** each strange address has a rule and a status.

## Check your understanding
<!-- bite: d0712623-9f7f-49cb-a2be-9e2e800fa0d1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="50934882" -->
   A form posted with no fields makes the server answer `500`. What should it answer?

   - [ ] `200`
   - [x] `400`, naming the missing fields
   - [ ] `404`
   - [ ] `500` is right, the request was wrong

   <details><summary>Answer</summary>

   The sender made a mistake they can fix, so a 4xx that says what's missing. A `500` means the server failed, and every one a customer can cause is a bug.

   </details>

2. <!-- q: mcq id="fafb0a57" -->
   Why check a photo's first bytes rather than its file name or `Content-Type`?

   - [ ] it's faster
   - [x] the name and `Content-Type` are whatever the sender chose; the bytes say what the file really is
   - [ ] browsers don't send a `Content-Type`
   - [ ] file names can't contain dots

   <details><summary>Answer</summary>

   An HTML file called `photo.jpg` with `Content-Type: image/jpeg` is still HTML. Check the magic bytes, and serve uploads with the type you checked.

   </details>

3. <!-- q: exact id="88a2a516" answer="413" -->
   An upload is larger than the endpoint's limit. Which status code should the server answer with?

   <details><summary>Answer</summary>

   `413 Content Too Large`. Check the size while reading, so the server never holds more than the limit.

   </details>

4. <!-- q: mcq id="612ec0f2" -->
   A brand-new customer opens "My orders". What should `GET /orders` return?

   - [ ] `404`, because there are no orders
   - [x] `200` with an empty list
   - [ ] `204` with no body
   - [ ] `500`

   <details><summary>Answer</summary>

   The resource, the customer's list of orders, exists; it's empty. A `404` would make the app show an error to everyone on their first visit.

   </details>

5. <!-- q: open id="a9c55467" -->
   A teammate says: "The frontend already checks the rating is 1 to 5 and the text isn't empty, so the backend doesn't need to." Explain why it does, with an example from this lesson.

   <details><summary>Answer</summary>

   Anyone can send requests to the API without the frontend: with `curl`, a script, an old version of the app, or another client the team builds later. The lab's trusting version accepted a rating of "five", which the frontend would never send, and that broke the average for every customer. Frontend checks are for a quick, friendly message; backend checks are the rules, because the backend is the only part that every request must pass through and the only part the team controls. Keep both, written from the same rule, and test the backend's directly.

   </details>

## Before moving on
<!-- bite: b76c16f1-6bd6-4c04-a61e-7db6270ed332 -->

Inputs are checked. The most expensive strange behaviour involves money: a pay button tapped twice, a page refreshed while paying, a connection that drops after the card was charged. [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|Breaking It: Money and Flaky Networks]] tests those.

## Related
<!-- bite: d91b3d97-41d6-43a7-8adb-76e7f437eb79 -->

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|Validation and DTOs]]: validating at the boundary.
- [[backend/08-cross-cutting/07-file-uploads-1/index|File Uploads]]: storing uploads safely.
- [[cybersecurity/04-web-security/01-input-validation-and-output-encoding/index|Input Validation and Output Encoding]]: the attacker's side.

## About this lesson
<!-- bite: bb8f080d-1b46-4134-9896-e1d0af1b62ad -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 15.
- **Checked (once run):** the lab runs both versions in the test process and asserts the status codes listed in Step 2 for each of the eleven inputs, for the trusting and the careful version. Step 4 is the learner's own and isn't in the lab.
