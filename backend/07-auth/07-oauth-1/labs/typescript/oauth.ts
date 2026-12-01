import { createHash, generateKeyPairSync, randomBytes, sign, verify, type KeyObject } from "node:crypto";

const b64 = (o: object) => Buffer.from(JSON.stringify(o)).toString("base64url");
const unb64 = (s: string) => JSON.parse(Buffer.from(s, "base64url").toString());
const s256 = (v: string) => createHash("sha256").update(v).digest("base64url");
const random = () => randomBytes(32).toString("base64url");

export type Person = { sub: string; email: string; email_verified: boolean };

// ---- A pretend provider, "Naija ID", so the whole flow runs on one machine.
// In real life `authorize` is the provider's login page and `token` is an HTTPS POST to its token endpoint.
export class FakeProvider {
  readonly issuer = "https://id.naija.example";
  private keys = generateKeyPairSync("ed25519");
  readonly publicKey = this.keys.publicKey;
  private clients = new Map<string, { secret: string; redirectUris: string[] }>();
  private codes = new Map<string, { clientId: string; redirectUri: string; challenge: string; nonce: string; person: Person; used: boolean; exp: number }>();

  register(clientId: string, secret: string, redirectUris: string[]) { this.clients.set(clientId, { secret, redirectUris }); }

  // The person has logged in at the provider and pressed "Allow": send the browser back with a one-time code.
  authorize(url: URL, person: Person, now: number): string {
    const p = url.searchParams, c = this.clients.get(p.get("client_id") ?? "");
    const redirectUri = p.get("redirect_uri") ?? "";
    if (!c || !c.redirectUris.includes(redirectUri)) return "error: redirect_uri is not registered for this app";
    const code = random();
    this.codes.set(code, { clientId: p.get("client_id")!, redirectUri, challenge: p.get("code_challenge") ?? "",
                           nonce: p.get("nonce") ?? "", person, used: false, exp: now + 60_000 });
    const back = new URL(redirectUri);
    back.searchParams.set("code", code);
    back.searchParams.set("state", p.get("state") ?? "");
    return back.toString();
  }

  // The token endpoint: a code works once, within a minute, only with the secret and the verifier that match it.
  token(form: URLSearchParams, now: number): { id_token: string } | { error: string } {
    const row = this.codes.get(form.get("code") ?? ""), c = this.clients.get(form.get("client_id") ?? "");
    if (!row || row.used || row.exp <= now) return { error: "invalid_grant" };
    row.used = true;
    if (!c || c.secret !== form.get("client_secret") || row.clientId !== form.get("client_id")) return { error: "invalid_client" };
    if (row.redirectUri !== form.get("redirect_uri") || row.challenge !== s256(form.get("code_verifier") ?? "")) return { error: "invalid_grant" };
    const iat = Math.floor(now / 1000);
    const head = b64({ alg: "EdDSA", typ: "JWT" });
    const body = b64({ iss: this.issuer, aud: row.clientId, ...row.person, nonce: row.nonce, iat, exp: iat + 300 });
    return { id_token: `${head}.${body}.${sign(null, Buffer.from(`${head}.${body}`), this.keys.privateKey).toString("base64url")}` };
  }
}

// ---- Mama Put's side.
export type Client = { clientId: string; clientSecret: string; redirectUri: string; authUrl: string; issuer: string; publicKey: KeyObject };
export type Pending = { state: string; verifier: string; nonce: string };

// 1. Send the browser to the provider. `pending` goes in a short-lived HttpOnly cookie until the browser comes back.
export function startLogin(cfg: Client): { url: URL; pending: Pending } {
  const pending = { state: random(), verifier: random(), nonce: random() };
  const url = new URL(cfg.authUrl);
  const params = { response_type: "code", client_id: cfg.clientId, redirect_uri: cfg.redirectUri, scope: "openid email",
                   state: pending.state, nonce: pending.nonce, code_challenge: s256(pending.verifier), code_challenge_method: "S256" };
  for (const [k, v] of Object.entries(params)) url.searchParams.set(k, v);
  return { url, pending };
}

// 3. An ID token is believed only if the provider signed it, for this app, recently, in answer to this login.
export function checkIdToken(cfg: Client, idToken: string, nonce: string, now: number): Person | string {
  const [head, body, sig] = idToken.split(".");
  if (unb64(head).alg !== "EdDSA" || !verify(null, Buffer.from(`${head}.${body}`), cfg.publicKey, Buffer.from(sig, "base64url")))
    return "bad signature";
  const c = unb64(body);
  if (c.iss !== cfg.issuer) return "wrong issuer";
  if (c.aud !== cfg.clientId) return "made for another app";
  if (c.exp <= Math.floor(now / 1000)) return "expired";
  if (c.nonce !== nonce) return "not from this login";
  return { sub: c.sub, email: c.email, email_verified: c.email_verified === true };
}

// 2. The browser comes back with a code: check state, swap the code server to server, check the ID token.
export function finishLogin(cfg: Client, provider: FakeProvider, callback: string, pending: Pending | undefined, now: number) {
  const p = new URL(callback).searchParams;
  if (!pending || p.get("state") !== pending.state) return "state doesn't match";
  const res = provider.token(new URLSearchParams({
    grant_type: "authorization_code", code: p.get("code") ?? "", redirect_uri: cfg.redirectUri,
    client_id: cfg.clientId, client_secret: cfg.clientSecret, code_verifier: pending.verifier,
  }), now);
  return "error" in res ? res.error : checkIdToken(cfg, res.id_token, pending.nonce, now);
}
