---
id: 54914f52-5370-4d30-9c8d-13c242cf7fbc
---

# OAuth 2: Real Providers

**Every provider follows the same authorization code flow, and every one of them differs from it somewhere: a parameter's name, an error sent as success, an address that must be https, a token that isn't the one you keep; one table of settings and a checklist asked before coding turn each difference from a lost day into a line of config.**

## What changes between providers
<!-- bite: 6b1b893c-897c-4924-b2b0-1ae35b6a625f -->

[[backend/07-auth/07-oauth-1/index|OAuth 1]] ran the flow against Naija ID, which follows the standard exactly. Real providers don't quite. This lesson comes from wiring X, LinkedIn, Reddit, Facebook, Instagram and TikTok into one product, a scheduler that posts for its users, and every difference here cost at least a day to find.

The way through is to keep what's the same in code and what differs in a **table**: one entry per provider, with a few optional fields for the ways providers differ. Then a new provider is mostly a new entry.

## Before you start
<!-- bite: b6c5fd84-f5a2-48a7-8dad-9d523878f424 -->

You should have finished [[backend/07-auth/07-oauth-1/index|OAuth 1]]: you have `api/oauth.ts`, and you can say what `state`, PKCE and the nonce do.

After this lesson you will be able to:

1. Drive several providers from one table, with fields for how each differs.
2. Read token responses that report failure with a 200.
3. Plan redirect addresses, token chains and refresh timing per provider.
4. Ask the nine questions before writing code for a new provider.

## Where we stopped
<!-- bite: 10aab6b6-e113-48ea-a49c-26be86103826 -->

Mama Put's customers can sign in with a provider. Now Mama Put wants to post its daily menu to X, TikTok and Facebook for each restaurant that connects an account. Today we add `api/providers.ts`.

## Think of it like this
<!-- bite: 0b4c4b51-a528-4b15-982a-27365b723b5f -->

Mama Put sends a messenger to three offices with the same form. The X office takes it as it is. The TikTok office crosses out "member number" and insists it's called "member key", and only accepts forms delivered by the front gate, never the side gate. The Facebook office gives the messenger a pass that lasts an hour, which can be swapped for one lasting two months, which can be swapped for a pass for the restaurant's own page; and the two-month pass can only be renewed while it still works.

The careful messenger keeps a card for each office with its quirks written down, instead of remembering them.

**Where the picture stops working.** An office tells you when it rejects your form. Some providers say "OK" and hand back an empty envelope, and you only find out a day later when the post doesn't go out.

## Terms used in this lesson
<!-- bite: 60a12cf1-9dbf-4b87-9fdd-6617fe7ed5f8 -->

1. **Provider table**: This is one list of settings per provider (addresses, client id, scopes, quirks) that drives the same code.
2. **Scope**: This is a permission asked for at login, such as `tweet.write`.
3. **Long-lived token**: This is a token that lasts weeks or months, swapped for from a short-lived one.
4. **Page token**: This is Facebook's token for acting as a page rather than a person, derived from a user token.
5. **App review**: This is the provider checking your app before it may use some scopes for anyone but its testers.

## Step 1: one table
<!-- bite: 230dbbed-d85d-4567-b4b9-856c5ead2f72 -->

Create `api/providers.ts`:

```ts
// One table drives every provider. Adding one is a new entry, not new code, except where a provider differs.
export type Provider = {
  name: string; authUrl: string; clientId: string; scopes: string[];
  refreshWindowMs: number;     // how long before expiry to refresh
  clientIdParam?: string;      // TikTok calls it client_key
  configId?: string;           // Meta's Login for Business: a permission set chosen in a dashboard, sent instead of scope
  redirectBase?: string;       // a provider that insists on https gets its own base, so the others keep localhost
};

const DAY = 24 * 3600_000;
export const PROVIDERS: Record<string, Provider> = {
  x:        { name: "x", authUrl: "https://x.com/i/oauth2/authorize", clientId: "x-123", scopes: ["tweet.write", "offline.access"], refreshWindowMs: 60_000 },
  tiktok:   { name: "tiktok", authUrl: "https://www.tiktok.com/v2/auth/authorize/", clientId: "tt-456", scopes: ["video.upload"],
              refreshWindowMs: 60 * 60_000, clientIdParam: "client_key", redirectBase: "https://mamaput-dev.tunnel.example" },
  facebook: { name: "facebook", authUrl: "https://www.facebook.com/v21.0/dialog/oauth", clientId: "fb-789", scopes: [],
              refreshWindowMs: 7 * DAY, configId: "cfg-2024" },
};

export const redirectUriFor = (p: Provider, appUrl: string) => `${p.redirectBase ?? appUrl}/api/v1/accounts/callback/${p.name}`;

export function authUrl(p: Provider, appUrl: string, state: string, challenge: string): string {
  const url = new URL(p.authUrl);
  const params: Record<string, string> = {
    response_type: "code", [p.clientIdParam ?? "client_id"]: p.clientId, redirect_uri: redirectUriFor(p, appUrl),
    state, code_challenge: challenge, code_challenge_method: "S256",
    ...(p.configId ? { config_id: p.configId } : { scope: p.scopes.join(" ") }),
  };
  for (const [k, v] of Object.entries(params)) url.searchParams.set(k, v);
  return url.toString();
}

// Redirect addresses are compared as exact strings, not as "the same URL".
export const sameRedirect = (registered: string, sent: string) => registered === sent;

// Reading a token response. The first way trusts the status code.
export const readTrusting = (status: number, body: any) => (status === 200 ? { ok: true, accessToken: body.access_token } : { ok: false });

// The careful way: some providers answer 200 with an error in the body, and some send { error: { code: "ok" } } on success.
export type Tokens = { ok: true; accessToken: string; refreshToken?: string; expiresAt?: number } | { ok: false; error: string };
export function readTokens(status: number, body: any, now: number): Tokens {
  const err = body?.error;
  if (typeof err === "string") return { ok: false, error: err };
  if (err && typeof err === "object" && err.code !== "ok") return { ok: false, error: String(err.code) };
  if (status !== 200) return { ok: false, error: `HTTP ${status}` };
  if (typeof body?.access_token !== "string" || body.access_token === "") return { ok: false, error: "no access_token in the answer" };
  return { ok: true, accessToken: body.access_token, refreshToken: body.refresh_token,
           expiresAt: typeof body.expires_in === "number" ? now + body.expires_in * 1000 : undefined };
}

// Refresh early enough for each provider. Facebook's long-lived token can only be renewed while it still works.
export const refreshDue = (p: Provider, expiresAt: number, now: number) => expiresAt - now <= p.refreshWindowMs;
```

The client ids are made up, and the secrets aren't here at all: they come from [[backend/08-cross-cutting/03-configuration-and-secrets/index|config]].

**Done when** `api/providers.ts` exists.

## Step 2: three login addresses
<!-- bite: 7993266c-18d3-41ef-af5e-76f7fc94eb74 -->

Build the login URL for each provider and print the names of its parameters. Before you look: which provider has no `client_id`, and which has no `scope`?

<details><summary>What you should see</summary>

TikTok has `client_key` instead of `client_id`, in the login URL and in the token swap. One word, and a generic implementation gets "invalid client" with no hint why. Facebook has `config_id` and no `scope`: apps created through Meta's "use case" setup get Facebook Login for Business, where the permissions live in a configuration in Meta's dashboard. Classic Facebook Login still takes `scope`, so the code supports both and picks by whether a `configId` is set.

</details>

**Done when** you found both.

## Step 3: redirect addresses
<!-- bite: 92f65303-6292-4d63-91e3-1f98ac41e2a6 -->

Print each provider's redirect address, then compare a registered address with five variations.

<details><summary>What you should see</summary>

TikTok's goes to an `https` tunnel; X and Facebook keep `http://localhost:3000`. TikTok's web login requires `https` even in its sandbox, while Meta, X and Reddit accept localhost. Without a per-provider base, pointing the whole app at a tunnel for TikTok would break every other provider's registered address.

The comparison: only the exact string matches. A trailing slash, `http` for `https`, a query string, or different capitals all fail. Most providers also cap how many you can register (TikTok: 10), so don't plan one per developer.

</details>

**Done when** only one of the five variations matched.

## Step 4: an error that says 200
<!-- bite: 14366860-785a-4d0e-8814-a5fe602a90cc -->

A token swap fails, and the provider answers `200 OK` with `{ "error": { "code": "access_token_invalid", … }, "data": {} }`. Feed it to `readTrusting` and to `readTokens`.

<details><summary>What you should see</summary>

`readTrusting` says ok, with an access token of `undefined`. That gets saved, and the failure shows up tomorrow, when the first scheduled post fails with a confusing error far from the cause. `readTokens` stops at once with `access_token_invalid`. It also accepts a success that comes as `{ "error": { "code": "ok" } }`, which is how some TikTok answers look, and still reads a normal `400 invalid_grant`.

The rule for a provider you haven't used before: check the body's shape, not just the status, and refuse an answer with no token in it.

</details>

**Done when** the careful reader refused the 200.

## The token you keep isn't always the one you get
<!-- bite: bc7cdc96-d449-4141-a10a-96daf0cc38cb -->

Tutorials end at "swap the code for an access token". With Facebook, that token is the first link in a chain. Posting goes to a restaurant's Page, not to a person, so:

1. The code gives a **short-lived user token**, about an hour.
2. That is swapped (`fb_exchange_token`) for a **long-lived user token**, about 60 days.
3. That gives a **Page token**, the one Mama Put posts with.

The catch: a Page token lasts as long as the user token it came from. Derive it from the one-hour token and posting stops in an hour. Instagram works the same way, ending at a Page linked to an Instagram account.

Facebook also has no refresh token at all. The sensible thing is to keep the long-lived user token in the `refresh_token` column, since it's what makes new Page tokens without asking the user again, with a comment saying so.

![Facebook's token chain: the authorization code becomes a short-lived user token (about 1 hour), which becomes a long-lived user token (about 60 days), which gives the Page token that is stored and used to post; a Page token made from the short-lived token dies in an hour](../../images/bau-token-chain.svg)

## Step 5: refreshing in time
<!-- bite: daabc873-226b-4009-9b5a-b7799312f45e -->

Refresh differs per provider: X, Reddit and TikTok use the standard `refresh_token` grant; LinkedIn uses it but doesn't always send a new refresh token, so keep the old one; Facebook has no refresh grant, and `fb_exchange_token` only works **before** the long-lived token expires. Once it's dead, only the user can fix it, by connecting again.

Check `refreshDue` for Facebook tokens expiring in 6 and 8 days, and X tokens expiring in 30 minutes and 30 seconds.

<details><summary>What you should see</summary>

Refresh now, not yet, not yet, refresh now. Facebook's window is a week, so a job that's down for a few days, or a token that fails to refresh once, still has time to recover. X's is a minute, because its tokens are short and its refresh works at any time.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py oauth-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** all four answers matched.

## Permissions behind several doors
<!-- bite: cf952b8a-f5c1-4d40-8869-0088057de98f -->

With Meta, a permission must be added to the **use case**, then chosen in the **login configuration**, and only then is it asked for at login. Miss one and the token silently lacks it: no error anywhere.

Grants are fixed when the user consents. Changing the dashboard does nothing to tokens already issued, so after any permission change, disconnect and reconnect, or you'll decide a correct fix didn't work. Treat "what the dashboard says" and "what the token carries" as two facts, and check the second directly: `GET /me/permissions` lists what the token really has.

## Posting isn't instant either
<!-- bite: 92e435a6-cacf-455f-93b4-81bbd121477b -->

These aren't OAuth, but they decide the design, so they belong in the same planning:

1. **Some platforms fetch your media by URL.** Instagram and TikTok don't take uploaded bytes; they download from an address you give. A public HTTPS file host is a requirement, not a deployment detail, and TikTok also wants the domain verified.
2. **Video posting is asynchronous.** Instagram's container and TikTok's `video/init/` answer success before the video is processed. Publish an Instagram container too early and you get "media ID is not available", which looks like a permissions problem. Poll the status (`FINISHED`, `PUBLISH_COMPLETE`) before saying it worked.
3. **Some things are no longer possible.** No app can post to a personal Facebook profile through the Graph API, at any tier. Check the feature still exists before designing it.

## Plans that aren't code
<!-- bite: 10964c40-94f7-4a72-a748-c17947a2c5d2 -->

1. **App review is the slowest part.** Meta's review and TikTok's audit each take 2 to 4 weeks with several rounds. Until approved, only listed testers can connect. Submit as soon as a test version works, and let review run while you build.
2. **Sandboxes have their own keys.** TikTok's sandbox has a separate client key and secret, and only listed users can log in. Expect to swap keys at launch.
3. **Some scopes are two products.** TikTok's `video.upload` puts posts in the user's drafts and needs no audit; `video.publish` posts live and does. Build both behind a flag, and ship the one you're allowed to use now.
4. **API versions expire.** Meta retires each Graph API version about two years after release. Keep the version in one setting, not in five URLs, and read the changelog before raising it.

## The checklist
<!-- bite: 03763ee7-b601-423b-b689-7658777317ed -->

Before writing code for a new provider, answer these. It takes about an hour and saves days:

1. Can it do what you need at all, such as posting to a personal profile, or a text-only post on a video platform?
2. Does the redirect address need https? A verified domain?
3. Is it `client_id`, or something else?
4. Are errors sent as non-2xx, or as 200 with a body field?
5. Is the token you receive the one you use, or the start of a chain?
6. How does refresh work, and must it happen before expiry?
7. Is posting synchronous, or does it need polling?
8. What does review need, and how long does it take?
9. Is there a sandbox, with separate keys?

## Your turn
<!-- bite: 63efa2d0-faa2-4987-86de-83e333ac0e34 -->

On your own, without the lab: answer the nine questions for a provider you'd like to connect, from its documentation, and write its entry in `PROVIDERS`. Then add any field the table doesn't have yet.

<details><summary>What you should see</summary>

For LinkedIn, as an example: it can post for a person (`w_member_social`) and, with review, for a company page; https is required for production addresses but localhost works while developing; it's `client_id`; errors come as non-2xx with a JSON body; the access token is the one you use, lasting 60 days; the refresh token is standard but a refresh may not return a new one, so keep the old one (a new field such as `keepsOldRefreshToken: true`); posting a text update is synchronous, images need an upload step first; marketing scopes need review; there's no separate sandbox. Your entry adds `name`, `authUrl`, `clientId`, `scopes` and a refresh window of a day or so.

</details>

**Done when** your entry and your answers to the nine questions agree.

## Check your understanding
<!-- bite: 10329775-6ae3-4601-bc4c-4d13297d6523 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2f7c8e19" -->
   A token swap answers `200 OK` with `{"error": {"code": "invalid_code"}}` and no `access_token`. Code that only checks the status saves what?

   - [ ] an error message
   - [x] `undefined` as the access token, and the failure shows up later
   - [ ] nothing, because the request throws
   - [ ] a valid token

   <details><summary>Answer</summary>

   A 200 looks like success, so the trusting code reads `access_token`, gets `undefined`, and saves it.

   </details>

2. <!-- q: exact id="c6d1a074" answer="4" -->
   An app registered the redirect address `https://chop.example/cb/tiktok`. Which of these match: `https://chop.example/cb/tiktok/`, `http://chop.example/cb/tiktok`, `https://chop.example/cb/tiktok?x=1`, `https://Chop.example/cb/tiktok`, `https://chop.example/cb/tiktok`? How many of the five do **not** match?

   <details><summary>Answer</summary>

   4. Only the last is the exact string. A trailing slash, http, a query string and capitals each make a different string.

   </details>

3. <!-- q: mcq id="81b4e3d6" -->
   A Facebook Page token was made from the short-lived user token. What happens?

   - [ ] it lasts 60 days
   - [x] it stops working when the short-lived token does, in about an hour
   - [ ] it never expires
   - [ ] it can't be made that way

   <details><summary>Answer</summary>

   A Page token lasts as long as the user token it came from, so swapping for the long-lived token first is what keeps posting working.

   </details>

4. <!-- q: mcq id="5ea92c70" -->
   Why refresh Facebook's long-lived token a week before it expires instead of a minute before?

   - [ ] Facebook charges less
   - [ ] it makes the token last longer
   - [x] it can only be renewed while it still works, so a week gives time to recover from a failed or missed refresh
   - [ ] the standard says so

   <details><summary>Answer</summary>

   A dead Facebook token can't be refreshed; only the user can reconnect. A wide window turns a failed job into a retry instead of an email to every restaurant.

   </details>

5. <!-- q: open id="d03e7f52" -->
   You add a permission in Meta's dashboard, reconnect nothing, and posting still fails with a permissions error. Explain why, and how to find out what the token really has.

   <details><summary>Answer</summary>

   Grants are fixed when the user consents, so tokens issued before the change don't have the new permission; and with Meta the permission must also be added to the use case and selected in the login configuration, or it's never asked for. Disconnect and reconnect the account to get a new token, then call `GET /me/permissions` to see what the token actually carries, instead of trusting the dashboard.

   </details>

## Before moving on
<!-- bite: fbbff18b-2ff1-4068-9b1f-107634c31b1f -->

Restaurants can connect their accounts, and customers can sign in with a provider. But Ada signed up with a password last month, and today she taps "Continue with Google". [[backend/07-auth/09-oauth-3/index|OAuth 3]] decides whether that's one account or two, without letting anyone take hers.

## Related
<!-- bite: 4f615875-e0eb-4e6c-8ecc-0b2de78e4867 -->

- [[devops/02-networking-and-web/03-local-https-tunnels|Local HTTPS tunnels]]: for TikTok's https-only addresses.
- [[devops/08-cloud/03-object-storage-and-direct-uploads|Object storage and direct uploads]]: for platforms that fetch media by URL.
- [[devops/06-secret-management/index|Secret management]]: storing provider tokens at rest.

## About this lesson
<!-- bite: 310481aa-2ca1-4d5e-a677-c81a7bf4532e -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** advanced. Backend section 07, the second of three lessons on OAuth.
- **Checked (once run):** the lab asserts: TikTok's login URL has `client_key` and no `client_id`, Facebook's has `config_id` and no `scope`, X's scope is `tweet.write offline.access`; TikTok's redirect address is https and X's is localhost; of five variations only the exact address matches; a 200 with an error body is ok with an `undefined` token to the trusting reader and an error to the careful one; `{ code: "ok" }` with a token is a success expiring a day later; refresh is due for Facebook at 6 days, not 8, and for X at 30 seconds, not 30 minutes. Provider behaviour (TikTok's https rule and 10-address cap, Facebook's chain and refresh, review times) is from the August 2026 integration work, not from the lab, and providers change it; check their documentation.
- **History:** written on 2026-12-01 from sections 2 to 6 of the August 2026 note "OAuth Provider Integrations".
