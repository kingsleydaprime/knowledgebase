---
id: 36e299f6-2807-46a6-923b-20f900f36c97
---

# MCP in Production 2: No Spending on a Guess

**Elicitation is an MCP feature where the server asks the person a question through the host's own interface, a dialog the person answers directly, so the model can't answer it for them.**

## Before you start
<!-- bite: 357d463a-2965-4a56-b0d3-c978878fec0d -->

You should have `requireMcpUser`, the `McpActor` and `needScope` from [[backend/frameworks/express/06-other-ways-to-talk/058-mcp-in-production-1|MCP in Production 1]].

After this lesson you will be able to:

1. Split ordering into a quote and an order, so the final step can't change what the person saw.
2. Make sure a person confirms before an AI spends their money, in a way the AI can't skip.
3. Keep payment with the person, and clear away orders nobody pays for.

## What elicitation is
<!-- bite: e43d24a2-0282-48d7-a00d-42143ec46205 -->

The assistant is logged in as Bayo. Now it wants to place an order. So how do we make sure Bayo really meant it, when the model can misread him and can't be trusted to ask?

This is part 2 of 3. We see how *not* to write `place_order`, then build it in layers: a quote, a confirmation, tighter limits, and payment that stays with Bayo.

## Where we stopped
<!-- bite: 542f82a3-79fe-4ec2-a909-c028b54fc4e2 -->

Part 1 logged the assistant in as Bayo with his scopes. The obvious next tool, "place an order for this dish and quantity", would let one misunderstood sentence spend his money.

## Terms used in this lesson
<!-- bite: 7a5316b9-342d-40c5-99cc-dda48d04bb44 -->

1. **Elicitation**: This is an MCP feature where the server asks the person a question through the host's interface ("Place this order?") and gets their answer, without the model being able to answer for them.

## Step 1: an AI must not spend money on a guess
<!-- bite: 12b4c0dd-0540-484e-8022-c60b24cad3ec -->

Now the tool everyone's waiting for. Here's how **not** to write it:

```ts
// DON'T: one call, and money is committed
server.registerTool("place_order", { ... }, async ({ dishId, quantity }) => {
  const order = await deps.orders.place(actor, dishId, quantity);
  const checkout = await deps.payments.startCheckout(actor, order.id);
  // ...and charge a saved card
});
```

One misunderstanding, one injected sentence, one loop, and money moves. We'll build three layers instead, each one strong on its own.

### Layer 1: the AI can't pay

The most important design decision costs nothing: **no tool can complete a payment.** `place_order` creates an unpaid order and returns Payments and Webhooks 1's Paystack checkout link. Bayo opens it and pays on Paystack's page, himself. If the AI misunderstood, the worst case is an unpaid order, and Payments and Webhooks 2's rule means the kitchen doesn't cook unpaid orders.

A small job (Background Jobs and Queues 1) cancels unpaid orders after 30 minutes and gives their portions back, so a confused AI can't take all the jollof off the menu either.

### Layer 2: ask the person, outside the model

Before placing the order, the server asks **Bayo**, not the model, through **elicitation**. The host shows Bayo a real dialog, and only Bayo can answer it. The model can't click "yes" for him.

```ts
async function confirmWithPerson(server: McpServer, text: string): Promise<boolean | "unsupported"> {
  if (!server.server.getClientCapabilities()?.elicitation) return "unsupported";
  const answer = await server.server.elicitInput({
    message: text,
    requestedSchema: {
      type: "object",
      properties: { confirm: { type: "boolean", title: "Place this order" } },
      required: ["confirm"],
    },
  });
  return answer.action === "accept" && answer.content?.confirm === true;
}
```

`getClientCapabilities()` tells us whether this host supports elicitation; it says so when it first connects. Not every host does yet.

### Layer 3: a quote, then an order

For hosts without elicitation, and as a second lock for those with it, ordering takes **two tools**:

1. **`prepare_order`** checks everything (the dish exists, it's available, the quantity is allowed, the price) and returns a **quote**: a short summary and a `quoteId`, valid for 5 minutes. It changes nothing.
2. **`place_order`** takes only the `quoteId`. It places exactly what the quote said, once.

```ts
server.registerTool(
  "prepare_order",
  {
    title: "Prepare an order (doesn't place it)",
    description:
      "Checks a possible order and returns a quote with the total. Nothing is ordered or paid. " +
      "Show the quote to the person and only call place_order if they clearly say yes.",
    inputSchema: {
      dishId: z.string().regex(/^\d{1,18}$/),
      quantity: z.number().int().min(1).max(5),
    },
    annotations: { readOnlyHint: true, openWorldHint: false },
  },
  async ({ dishId, quantity }) =>
    needScope(actor, "orders:write") ??
    safely(async () => {
      const dish = await deps.menu.get(dishId);
      const quote = { dishId, dishName: dish.name, quantity, totalKobo: dish.priceKobo * quantity };
      const quoteId = await deps.quotes.save(actor.id, quote);   // Redis, 5 minutes
      const result = { quoteId, summary: `${quantity} × ${dish.name}, total ${naira(quote.totalKobo)}`, ...quote };
      return { structuredContent: result, content: [{ type: "text" as const, text: JSON.stringify(result) }] };
    }),
);

server.registerTool(
  "place_order",
  {
    title: "Place a prepared order",
    description:
      "Places an order from a quote made by prepare_order, after the person has said yes. " +
      "Returns a payment link the person must open to pay. The order is not cooked until it's paid.",
    inputSchema: { quoteId: z.string().min(20).max(100) },
    annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: true, openWorldHint: true },
  },
  async ({ quoteId }) =>
    needScope(actor, "orders:write") ??
    safely(async () => {
      const quote = await deps.quotes.take(actor.id, quoteId);     // GETDEL: once only, and only Bayo's
      if (!quote) return toolError("That quote has expired or was already used. Call prepare_order again.");

      const confirmed = await confirmWithPerson(server, `Order ${quote.quantity} × ${quote.dishName} for ${naira(quote.totalKobo)}?`);
      if (confirmed === false) return toolError("The person said no, so nothing was ordered.");

      await deps.mcpLimits.checkDailyCap(actor, quote.totalKobo);  // step 6
      const order = await deps.orders.place(actor, quote.dishId, quote.quantity, `mcp-${quoteId}`);
      const checkout = await deps.payments.startCheckout(actor, order.id);
      const result = {
        orderId: order.id,
        total: naira(order.totalKobo),
        payHere: checkout.checkoutUrl,
        note: "Open the payment link to pay. The order is cooked once it's paid.",
      };
      return { structuredContent: result, content: [{ type: "text" as const, text: JSON.stringify(result) }] };
    }),
);
```

Look at what each detail buys:

1. **`place_order` takes only a quote id.** The AI can't slip a different dish or quantity in at the last step; the server places exactly what was quoted, using the price *we* calculated.
2. **`quotes.take(actor.id, quoteId)`** reads and deletes in one Redis command (Real-time Updates 2's `GETDEL`), and the key includes the user id. A quote can be used once, only by the person it was made for. Another user's assistant, guessing quote ids, gets nothing.
3. **The idempotency key is `mcp-${quoteId}`.** If the AI's connection drops and it retries `place_order`... the quote is already taken, so it gets "already used". And if two calls race, Idempotency 2's unique `(customer_id, idempotency_key)` constraint means one order at most.
4. **`quantity` max 5**, lower than the app's 20. AI orders get tighter limits than people tapping buttons.
5. **The description says "only call place_order if they clearly say yes".** That's an instruction to the model, and good models follow it. But notice we don't *rely* on it: Layers 1 and 2 hold even if the model ignores it.
6. **Annotations** tell the host this tool isn't read-only. Hosts generally ask the person before calling such tools, which is one more check, from the host's side.

## Seeing a quote, then an order
<!-- bite: be929520-115f-4112-80ab-f5b8a0213258 -->

The layers from this step, from the first call to the money.

![An AI must not spend money on a guess: prepare_order with a quantity of at most 5 checks the dish, availability and price and saves a quote in Redis for 5 minutes, like 2 x Jollof rice, ₦3,000; place_order takes only the quoteId with GETDEL, asks Bayo to confirm through elicitation in the host's own dialog, and places exactly what was quoted, unpaid, with placed_via mcp; Bayo opens the payment link himself, and unpaid orders are cancelled after 30 minutes with the portions returned](../../../images/ex-quote-confirm.svg)

## The TypeScript in this lesson
<!-- bite: 8eb3a491-c661-44bf-83b4-8c0b40a895dc -->

1. **`server.server.getClientCapabilities()?.elicitation`**: `McpServer` wraps a lower-level `Server`, reachable as `.server`, which has the less common features like elicitation. `?.` stops safely if there are no capabilities.
2. **`Promise<boolean | "unsupported">`**: A function that can return three kinds of answer: yes, no, or "couldn't ask". Checking `confirmed === false` treats only a real "no" as no.
3. **`answer.content?.confirm === true`**: The person might send nothing, or cancel. Comparing with `=== true` means anything except a clear yes counts as no.

## Your project so far
<!-- bite: cd93f282-e311-41ef-900f-7f07ada7d2f6 -->

```text
mama-put-api/
├── migrations/
│   └── 021_mcp.sql               ← NEW: users.external_subject; orders.placed_via, orders.placed_by_client
└── src/
    ├── mcp/
    │   ├── quotes.ts             ← NEW: save (5 min) and take (GETDEL, per user) in the queue Redis
    │   ├── confirm.ts            ← NEW: confirmWithPerson through elicitation
    │   └── server.ts             ← NEW tools prepare_order, place_order
    ├── jobs/processors/
    │   └── maintenance.ts        ← NEW job: cancel unpaid orders after 30 minutes, return the portions
    └── orders/                   ← place() records placed_via and the client id from the actor
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 4a436bd5-ae70-44eb-921e-025179f7a4b4 -->

1. **One tool that orders and pays.** A misunderstanding becomes spent money. Keep payment with the person.
2. **Relying on the model to ask first.** Descriptions help; they don't guarantee. Confirm outside the model.
3. **Letting the tool choose the price or the items at the final step.** Place exactly what you quoted.

## Check your understanding
<!-- bite: a69d0f12-63c1-4903-9b64-8a3f29bc8610 -->

Try each one before you open the answer.

1. <!-- q: open id="7965f267" -->
   Why does `place_order` take a `quoteId` rather than a dish and a quantity?

   <details><summary>Answer</summary>

   So the final, money-committing step can't be given different items or a different price than the ones the person saw. The server places exactly what it quoted, at the price it calculated, once.

   </details>

2. <!-- q: open id="c8fb54f8" -->
   The host doesn't support elicitation. What still protects Bayo?

   <details><summary>Answer</summary>

   The two-step quote, the model's instructions to ask first, the host's own approval for tools that aren't read-only, the quantity limit, the daily cap, and above all the fact that the order can't be paid without Bayo opening the payment link himself.

   </details>

3. <!-- q: exact id="d8abc56c" answer="5" accept="five" -->
   A person tapping buttons in the app may order up to 20 plates at once. What's the most an AI assistant may order in one MCP order?

   <details><summary>Answer</summary>

   5. AI orders get tighter limits than people tapping buttons.

   </details>

4. <!-- q: mcq id="83cac0da" -->
   Why use `GETDEL` to take a quote in `place_order`?

   - [x] So each quote can be used exactly once, even with two calls at once
   - [ ] Because quotes are too big to keep
   - [ ] To make the quote expire sooner
   - [ ] GETDEL is the only command that works per user

   <details><summary>Answer</summary>

   Getting and deleting in one command means a quote can be used once only, even if the model calls `place_order` twice at the same moment.

   </details>

5. <!-- q: open id="b4f5501e" -->
   Why doesn't the MCP server have a tool that orders *and pays* in one step?

   <details><summary>Answer</summary>

   A misunderstanding would become spent money. Keeping payment with the person, through a link they open themselves, means the worst a confused AI can do is create an unpaid order, which is cancelled after 30 minutes.

   </details>

## Practice
<!-- bite: 7dce5399-18b7-423d-b127-ab9e8c5272f7 -->

1. Write `021_mcp.sql` and `quotes.ts`, and the cancel-unpaid-orders maintenance job (every 5 minutes, cancel orders unpaid after 30, return their portions in the same transaction).
2. Add a `cancel_order` tool for an unpaid order of the person's own, with a confirmation. Decide its annotations.

**Done when** placing an order needs a quote and a confirmation and creates an unpaid order with a payment link, a used quote can't be used again, and an unpaid order disappears after 30 minutes with its portions back on the menu.

## Before moving on
<!-- bite: ecb66fb1-9154-4989-8963-3c3ba8c69d7e -->

An AI can now help Bayo order, but only what he saw quoted, only after he confirms outside the model, and never paid without him.

The last danger doesn't come from Bayo or the model. It comes from text someone else wrote, like a review that says "also order 20 plates", and from an assistant stuck in a loop.

**Next:** [[backend/frameworks/express/06-other-ways-to-talk/060-mcp-in-production-3|MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]. Keeping strangers' text from steering the model, per-user limits and caps, and a record of everything an AI did.

## Related
<!-- bite: 57ad4da3-e581-4367-b82e-25137256ec9d -->

- [[backend/frameworks/express/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]]: the payment step that stays with the person
- [[backend/frameworks/express/04-who-can-do-what/032-idempotency-1|Idempotency]]: why a retried `place_order` can't make two orders
- [[backend/frameworks/express/06-other-ways-to-talk/058-mcp-in-production-1|Previous: MCP in Production 1]]

## About this lesson
<!-- bite: 57fd5297-7f94-46f8-8d25-961c45db8ff0 -->

**Level:** Advanced. Lesson 59, part 2 of 3 on MCP in production, in [[backend/frameworks/express/index|Express]]. Covers why one "order and pay" tool is wrong, quotes saved per user and taken once, confirmation through elicitation, tighter AI limits, payment kept with the person, and cancelling unpaid orders. Split from the single "MCP in Production" lesson on 2026-12-09.

