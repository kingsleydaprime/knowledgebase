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
