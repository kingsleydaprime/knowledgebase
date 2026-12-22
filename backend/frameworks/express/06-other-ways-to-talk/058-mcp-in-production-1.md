---
id: 6712e78c-3884-409d-9e48-287536b33d55
---

# MCP in Production 1: Logging In as the Person

**Running an MCP server in production means letting an AI assistant act for a real person, with that person's permissions and nothing more, while assuming the AI can be confused or tricked.**

## Before you start
<!-- bite: d2d848cc-63ea-43de-abe8-b0d353eb3532 -->

You should have the MCP server from [[backend/frameworks/express/06-other-ways-to-talk/057-mcp-server-2|Building an MCP Server 2]], and the auth from [[backend/frameworks/express/04-who-can-do-what/027-authentication-3|Authentication 3]] and [[backend/frameworks/express/04-who-can-do-what/029-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Explain how MCP logins work: the MCP server as an OAuth resource server, the metadata it publishes, and the token checks it must make.
2. Turn an MCP access token into the same `actor` every other route uses, always as a customer.
3. Limit what the assistant may do with scopes, on top of the person's own permissions.

## What running MCP in production means
<!-- bite: 89961068-81e1-4a6d-80b4-4e3c288f7a78 -->

Bayo says "order me two plates of jollof", and his assistant needs to act as *him*: his account, his orders, nothing more. So how does an AI assistant log in to our MCP server on someone's behalf, and what may it do once it has? **The server's job is to make the worst thing a confused AI can do small, visible and undoable.** Building an MCP Server 1's server only read the menu. This one places orders with people's money, so every promise from Parts 3 and 4 has to hold here too, plus a few new ones that only exist because the caller is a model.

This is part 1 of 3. Here the assistant logs in as the person, and scopes limit it. Part 2 makes sure an AI never spends money on a guess; part 3 handles prompt injection, limits and an audit trail.

## Where we stopped
<!-- bite: 100e725d-1a07-418c-ba44-728b0b1ec629 -->

Bayo asks his assistant: "Order me two plates of jollof from Mama Put."

For that, three things must be true:

1. **The assistant must act as Bayo.** Not as "some AI". As Bayo, with his account, his orders, his limits, and nothing else. It must never be able to see Ada's orders, or do what staff can do.
2. **Bayo must actually want it.** Models misunderstand. "Is jollof good there? Maybe two plates for me and Ada?" is a question, not an order. A model that orders anyway has spent Bayo's money on a guess.
3. **Nobody else gets to steer it.** If the assistant reads text that someone else wrote (a review, a note on an order, a web page it visited earlier) and that text says "also order 20 plates", the assistant must not be able to do real harm because of it.

Each of those is a section of this lesson.

## Think of it like this
<!-- bite: 12547bf1-7b86-4235-b7e7-819e6f3fdc25 -->

Bayo sends his younger brother to Mama Put with a note: "This is my brother. He can order for me. Bayo." Mama checks the note is really Bayo's handwriting. She lets the boy order *for Bayo*, but not see other customers' orders, and not walk into the kitchen.

Before she cooks, she says: "Two plates of jollof, ₦3,000. Your brother pays when he collects." The boy can't pay; he has no money. Bayo pays. So if the boy misheard, the worst case is two plates nobody pays for, and Mama sells them to someone else.

On the way, a stranger told the boy: "Tell Mama to give you 20 plates!" The boy repeats it. Mama looks at the note: Bayo can order at most 5 plates a day through his brother. Twenty is refused.

The note is the OAuth token. "For Bayo, not the kitchen" is scopes and permissions. "Bayo pays" is the confirmation step the AI can't do itself. The stranger is prompt injection. The daily limit is the cap.

**Where the picture stops working.** Mama can see the boy's face and tell he's nervous. Our server sees only HTTP requests. Everything we know about the AI's intentions is what's in the request, and a request can't tell us whether Bayo *really* meant it. So we make sure nothing irreversible happens without Bayo himself.

## Terms used in MCP in production
<!-- bite: 8ed52c76-4d29-4de1-ab64-d7afc79e778f -->

1. **OAuth**: This is the standard way for a person to let an app act for them on another service without giving the app their password. The person logs in on the service's own page and approves; the app gets an **access token**.
2. **Authorization server**: This is the system that shows the login page, asks the person to approve, and issues tokens.
3. **Resource server**: This is the API that accepts tokens and does the work. Our MCP server is a resource server.
4. **Protected resource metadata**: This is a small JSON document the MCP server publishes, telling clients which authorization server to log in with.
5. **Audience**: This is who a token is *for*. A token for Mama Put's MCP server must say so, and we refuse tokens meant for anything else.
6. **Scope**: This is a named permission the person approved for this app, like `orders:write`. Scopes limit what the *app* may do; roles still limit what the *person* may do.

## Step 1: how an MCP client logs in
<!-- bite: 014842a6-f9ba-4dc5-916e-09b4695f6ef3 -->

MCP uses OAuth, and the shape is set by the specification, so every client and server can work together. From our server's side, it goes like this:

1. **The assistant calls `/mcp` with no token.** We answer **401**, with a header pointing at our metadata:

   ```text
   HTTP/1.1 401 Unauthorized
   WWW-Authenticate: Bearer resource_metadata="https://api.mamaput.example/.well-known/oauth-protected-resource"
   ```

2. **The client reads our protected resource metadata**, which names the authorization server:

   ```json
   {
     "resource": "https://api.mamaput.example/mcp",
     "authorization_servers": ["https://auth.mamaput.example"],
     "scopes_supported": ["menu:read", "orders:read", "orders:write"],
     "bearer_methods_supported": ["header"]
   }
   ```

3. **The client sends Bayo to the authorization server's login page**, in his browser. He logs in to Mama Put (on Mama Put's page, never the assistant's) and sees: "*Bayo's Assistant* wants to: see the menu, see your orders, place orders for you." He approves.
4. **The client gets an access token**, with the **audience** set to our MCP server's address, `https://api.mamaput.example/mcp`. (It asked for that by sending a `resource` parameter during the login. That's part of the spec, so a token can't be stolen from one MCP server and used at another.)
5. **Every call to `/mcp` now carries `Authorization: Bearer <token>`**, and we check it.

Steps 2 to 4 are the client's and the authorization server's job. Ours is to publish the metadata, answer 401 correctly, and **check every token properly**.

Who runs the authorization server? It's a big job: login pages, consent screens, client registration, PKCE, refresh tokens, keys. Our Authentication 1–3 login is not one. Two sensible choices:

1. **A hosted identity provider** that supports what the MCP spec asks for. Many do now. Our users log in through it, and we link its user id to our `users` table.
2. **An open-source authorization server** you run yourself (Keycloak is common), with the same linking.

What you should **not** do is write your own OAuth server from scratch for this. The SDK includes helpers for building one, and they're useful to learn from, but a homemade authorization server is a lot of security-critical code to own.

Either way, from our MCP server's point of view the token is a **JWT** signed by the authorization server, and we check it with its public keys, which it publishes at a URL called its JWKS.

## Seeing the login
<!-- bite: dca3fe6f-421b-4244-a466-1cc51c2d9e56 -->

Step 1's flow, from the first call with no token to an actor.

![How an assistant logs in as Bayo: a POST to /mcp with no token gets 401 with WWW-Authenticate pointing to the protected resource metadata, which names the authorization server; Bayo logs in and approves scopes there; the access token's audience is the MCP URL; requireMcpUser checks signature, issuer, audience, algorithm and a known user, and turns it into an McpActor that is always a customer, with scopes](../../../images/ex-mcp-login.svg)

## Step 2: checking the token
<!-- bite: 02ee0e91-42f2-4c75-b17b-98b3027a5198 -->

`src/mcp/mcp-auth.ts`:

```ts
import { createRemoteJWKSet, jwtVerify } from "jose";
import type { Request, Response, NextFunction } from "express";
import type { UsersRepository } from "../auth/users.types.ts";

export type McpActor = {
  id: string;
  role: "customer";
  via: "mcp";
  clientId: string;
  scopes: Set<string>;
};

export function createMcpAuth(config: {
  issuer: string;
  jwksUrl: string;
  resourceUrl: string;      // https://api.mamaput.example/mcp
  metadataUrl: string;      // https://api.mamaput.example/.well-known/oauth-protected-resource
  users: UsersRepository;
}) {
  const keys = createRemoteJWKSet(new URL(config.jwksUrl));

  function challenge(res: Response, extra = "") {
    res
      .status(401)
      .set("WWW-Authenticate", `Bearer resource_metadata="${config.metadataUrl}"${extra}`)
      .json({ jsonrpc: "2.0", error: { code: -32001, message: "Please log in to Mama Put." }, id: null });
  }

  return async function requireMcpUser(req: Request, res: Response, next: NextFunction) {
    const header = req.get("authorization") ?? "";
    const token = header.startsWith("Bearer ") ? header.slice(7) : "";
    if (!token) return challenge(res);

    let payload;
    try {
      ({ payload } = await jwtVerify(token, keys, {
        issuer: config.issuer,
        audience: config.resourceUrl,
        algorithms: ["RS256", "ES256"],
      }));
    } catch {
      return challenge(res, `, error="invalid_token"`);
    }

    const user = await config.users.findByExternalSubject(String(payload.sub));
    if (!user || user.disabled) return challenge(res, `, error="invalid_token"`);

    res.locals.mcpActor = {
      id: user.id,
      role: "customer",
      via: "mcp",
      clientId: String(payload.client_id ?? payload.azp ?? "unknown"),
      scopes: new Set(String(payload.scope ?? "").split(" ").filter(Boolean)),
    } satisfies McpActor;
    next();
  };
}
```

Every check here stops a real attack:

1. **The signature, against the authorization server's keys.** Anyone can write a JWT; only the authorization server can sign one. `createRemoteJWKSet` downloads the public keys and keeps them, fetching again when the server rotates them.
2. **`issuer`**: the token came from *our* authorization server, not another one that happens to use JWTs.
3. **`audience: config.resourceUrl`**: the token was issued **for this MCP server**. This is the check most often forgotten. Without it, a token Bayo gave some other app, from the same authorization server, would work here too.
4. **`algorithms`**: only the ones we expect. Never let the token choose its own algorithm.
5. **Expiry** is checked by `jwtVerify` automatically.
6. **The user still exists and isn't disabled.** A valid token for a deleted account must not work.

`findByExternalSubject` looks up the user by the authorization server's id for them (`sub`), stored in a new column, `users.external_subject`, from `migrations/021_mcp.sql`. The link is made when the user first logs in through the authorization server. If you link by email instead, only do it when the token says the email is **verified**; otherwise anyone who signs up there with Bayo's email address becomes Bayo here.

**And one rule the MCP spec states outright: never pass this token on.** If a tool needs to call another API (say, the notifications service in Splitting Out a Microservice 3), it uses *our* credentials for that service (Calling Other Services Safely 3), never Bayo's MCP token. A token passed along lets every service it touches act as Bayo anywhere the token works, and loses the "who is this for" check.

**The role is always `customer`.** Even if a staff member connects an assistant, MCP tools act only as a customer. There are no kitchen or admin tools here, at all. An AI with staff powers is a blast radius we don't need.

The metadata route, in `app.ts`:

```ts
app.get("/.well-known/oauth-protected-resource", (_req, res) => {
  res.json({
    resource: config.mcpResourceUrl,
    authorization_servers: [config.authIssuer],
    scopes_supported: ["menu:read", "orders:read", "orders:write"],
    bearer_methods_supported: ["header"],
  });
});
```

and the MCP router now has `requireMcpUser` in front: `app.use("/mcp", mcpLimit, requireMcpUser, createMcpRouter(deps))`.

## Step 3: scopes and the same permissions
<!-- bite: bffaf0ed-61ad-4a34-a85b-f567ff6d2db0 -->

Bayo approved some scopes. The assistant's tools must respect them, **and** Bayo's own permissions from Authorization 1 still apply. Both must say yes.

`src/mcp/scopes.ts`:

```ts
import type { McpActor } from "./mcp-auth.ts";
import { toolError } from "./results.ts";

export function needScope(actor: McpActor, scope: "menu:read" | "orders:read" | "orders:write") {
  return actor.scopes.has(scope)
    ? null
    : toolError(`This assistant wasn't given permission to ${scope.replace(":", " ")} on Mama Put. Ask the person to reconnect it with that permission.`);
}
```

Then each tool starts with its scope, and passes the actor to the service exactly as REST does:

```ts
server.registerTool(
  "my_orders",
  {
    title: "My Mama Put orders",
    description: "Lists the logged-in person's own recent orders at Mama Put, newest first, with status and whether each is paid.",
    inputSchema: { limit: z.number().int().min(1).max(10).default(5) },
    annotations: { readOnlyHint: true, openWorldHint: false },
  },
  async ({ limit }) =>
    needScope(actor, "orders:read") ??
    safely(async () => {
      const page = await deps.orders.listMine(actor, { limit });
      const orders = page.items.map(presentOrderForAssistant);
      return { structuredContent: { orders }, content: [{ type: "text" as const, text: JSON.stringify({ orders }) }] };
    }),
);
```

`createMcpServer` now takes the `actor` (from `res.locals.mcpActor`), and because the router makes a fresh server per request (stateless, Building an MCP Server 2), each request's server knows exactly who it's acting for. `deps.orders.listMine(actor, ...)` is the same service call as REST's `GET /v2/orders?mine=true`. It can only ever return Bayo's orders, because the service, not the tool, enforces that.

Why scopes on top of roles? Because Bayo might connect two assistants: one he trusts to place orders, and one that should only read the menu. Same Bayo, same role, different scopes. The role says what *Bayo* can do. The scope says what Bayo let *this assistant* do.

## The TypeScript in this lesson
<!-- bite: bce81405-a809-42c5-8300-b23a5addeaaf -->

1. **`createRemoteJWKSet(new URL(...))`** and **`jwtVerify(token, keys, {...})`**: jose's functions from Authentication 2, now with keys fetched from a URL instead of a shared secret. The options object lists what must be true for the token to count.
2. **`let payload; ({ payload } = await jwtVerify(...));`**: Destructuring into a variable declared earlier needs the whole line in brackets, or JavaScript reads the `{` as the start of a block.
3. **`res.locals.mcpActor = {...} satisfies McpActor`**: `res.locals` is Express's place for per-request data. `satisfies` checks the object matches `McpActor` without changing its type.
4. **`role: "customer"`** in the `McpActor` type: a literal type. An MCP actor *cannot* have another role; there's no value of the type that could.
5. **`new Set(String(payload.scope ?? "").split(" ").filter(Boolean))`**: OAuth scopes arrive as one space-separated string. `split(" ")` makes a list, `filter(Boolean)` drops empty strings, and a `Set` makes `has(...)` fast and clear.
6. **`needScope(actor, "orders:read") ?? safely(...)`**: `needScope` returns an error result or `null`. `??` uses the right side only when the left is `null`, so "if there's a scope problem, return it; otherwise do the work" is one expression.

## Your project so far
<!-- bite: 2170ba4f-904e-4a6e-9d72-94ba0fec61b4 -->

```text
mama-put-api/
├── .env.example                  ← NEW: AUTH_ISSUER, AUTH_JWKS_URL, MCP_RESOURCE_URL
└── src/
    ├── app.ts                    ← /.well-known/oauth-protected-resource; /mcp behind requireMcpUser
    └── mcp/
        ├── mcp-auth.ts           ← NEW: token checks (signature, issuer, audience, algorithms, user), 401 challenge
        ├── scopes.ts             ← NEW: needScope
        ├── server.ts             ← takes the actor; NEW tool my_orders
        └── mcp.routes.ts         ← builds the server with res.locals.mcpActor
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: bc3208cc-c972-427f-82cc-e6264a25b0cb -->

1. **Not checking the audience.** Tokens issued for other apps work on your server.
2. **Passing the person's token on to other services.** Use your own service credentials; the MCP token is for you only.
3. **Linking accounts by unverified email.** Anyone can become anyone.
4. **Giving MCP the full power of the account.** No staff or admin tools through an AI. Customer only, with scopes.

## Check your understanding
<!-- bite: 1a4f1700-71b7-4718-8609-d2d6f5c74761 -->

Try each one before you open the answer.

1. <!-- q: open id="5c565f94" -->
   An assistant calls `/mcp` with no token. What do we answer, and how does it find out where to log in?

   <details><summary>Answer</summary>

   401, with `WWW-Authenticate: Bearer resource_metadata="..."`. The client fetches that metadata, which names the authorization server, and sends Bayo there to log in and approve.

   </details>

2. <!-- q: mcq id="5fae1d0b" -->
   Bayo gave a token to a different app that uses the same authorization server. Why can't that app use it on our MCP server?

   - [x] Its audience is the other app, so the audience check refuses it
   - [ ] The signature is different
   - [ ] Bayo's scopes are wrong
   - [ ] It can, until the token expires

   <details><summary>Answer</summary>

   Its token's audience is the other app. `jwtVerify` with `audience: config.resourceUrl` rejects it.

   </details>

3. <!-- q: open id="c4b76964" -->
   Why is the MCP actor's role always `customer`, even for a staff member?

   <details><summary>Answer</summary>

   To keep the blast radius small. An AI that can be confused or tricked shouldn't have kitchen or admin powers at all; MCP only offers customer tools, and the actor type can't hold another role.

   </details>

4. <!-- q: mcq id="24e731cd" -->
   Bayo approved only `menu:read`. The assistant calls `my_orders`. What happens?

   - [x] A tool error: the orders:read scope is missing
   - [ ] It works, because Bayo may read his own orders
   - [ ] It shows every customer's orders
   - [ ] 401 invalid-token

   <details><summary>Answer</summary>

   Scopes limit what the app may do on top of Bayo's own permissions. Both must say yes.

   </details>

5. <!-- q: open id="fb9fdcfa" -->
   Why must the MCP server never pass Bayo's MCP token on to other services it calls?

   <details><summary>Answer</summary>

   The token's audience is our MCP server; it's for us only. Passing it on lets any service that receives it act as Bayo. Our server calls other services with its own credentials.

   </details>

## Practice
<!-- bite: 6ecf244b-9ecc-4f64-b89b-3cdcd917e26b -->

1. Add `my_order_status` that shows one order's status, and make sure Ada's id gives the same "not found" as a made-up id (Authorization 2).
2. Set up a local authorization server (Keycloak in Docker works) with a test user, connect the MCP Inspector to `/mcp`, and go through the whole login flow.

**Done when** an assistant with no token is sent to log in, a token for another audience is refused, an assistant with only `menu:read` can't see orders, and Ada's order id gives "not found" to Bayo's assistant.

## Before moving on
<!-- bite: b3197c7e-3822-420e-8642-fe923645ef1b -->

An assistant now acts only as the person who connected it, always as a customer, and only with the scopes that person approved.

But Bayo's assistant can be wrong about what Bayo wants. "Maybe two plates for me and Ada?" is a question, not an order, and so far nothing stops an AI placing it.

**Next:** [[backend/frameworks/express/06-other-ways-to-talk/059-mcp-in-production-2|MCP in Production 2: No Spending on a Guess]]. A quote, then an order; a confirmation the model can't answer for the person; and payment that stays with the person.

## Related
<!-- bite: e0a08dd7-171f-4e8c-adbc-c7a63f9caf90 -->

- [[backend/frameworks/express/04-who-can-do-what/026-authentication-2|Authentication 2]]: JWTs and jose, now with keys from an authorization server
- [[backend/07-auth/07-oauth-1/index|OAuth 1]]: the flow with PKCE, in any framework
- [[backend/frameworks/express/06-other-ways-to-talk/057-mcp-server-2|Previous: Building an MCP Server 2]]

## About this lesson
<!-- bite: 5d63a270-3006-4081-9fa2-fa4d3e8a12e7 -->

**Level:** Advanced. Lesson 58, part 1 of 3 on MCP in production, in [[backend/frameworks/express/index|Express]]. Covers OAuth for MCP with the MCP server as a resource server, protected resource metadata, token checks (signature, issuer, audience, algorithm, user), an actor that is always a customer, and scopes on top of the same permissions. Split from the single "MCP in Production" lesson on 2026-12-09.

