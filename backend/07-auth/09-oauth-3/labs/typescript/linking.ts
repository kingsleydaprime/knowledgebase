export type User = { id: number; email: string; passwordHash: string | null; passwordChangedAt: Date | null };
export type Profile = { provider: string; sub: string; email: string; email_verified?: boolean };

// users, plus one row per linked sign-in: accounts(user_id, provider, provider_account_id),
// with UNIQUE (provider, provider_account_id). The Map's key plays that unique index.
export class Db {
  users: User[] = [];
  accounts = new Map<string, number>();
  addUser(email: string, passwordHash: string | null = null): User {
    const u = { id: this.users.length + 1, email: email.toLowerCase(), passwordHash, passwordChangedAt: null };
    this.users.push(u);
    return u;
  }
  link(userId: number, provider: string, sub: string) {
    const key = `${provider}:${sub}`;
    if (this.accounts.has(key)) throw new Error(`duplicate key: ${key} is already linked`);
    this.accounts.set(key, userId);
  }
  byAccount = (provider: string, sub: string) => this.users.find((u) => u.id === this.accounts.get(`${provider}:${sub}`));
  byEmail = (email: string) => this.users.find((u) => u.email === email.toLowerCase());
}

// The trusting way: one OR lookup, and an email counts unless the provider says false.
export function signInTrusting(db: Db, p: Profile): User | string {
  if (p.email_verified === false) return "email not verified";
  const matches = db.users.filter((u) => u.email === p.email.toLowerCase() || db.accounts.get(`${p.provider}:${p.sub}`) === u.id);
  if (matches.length) return matches[matches.length - 1];   // with two rows, a database returns whichever it likes
  const u = db.addUser(p.email);
  db.link(u.id, p.provider, p.sub);
  return u;
}

// The careful way: the provider's id first, then a verified email, then a new user.
export function signIn(db: Db, p: Profile): User | string {
  const known = db.byAccount(p.provider, p.sub);
  if (known) return known;
  const existing = db.byEmail(p.email);
  if (existing && p.email_verified !== true) return "this email has an account: sign in to it, then connect this provider";
  const u = existing ?? db.addUser(p.email);
  db.link(u.id, p.provider, p.sub);
  return u;
}

// Forgot password. The trusting way skips accounts with no password and still says the link was sent.
export function forgotTrusting(db: Db, email: string) {
  const u = db.byEmail(email);
  return { message: "if that address has an account, we've sent a link", sentTo: u?.passwordHash ? u.email : null };
}
// The careful way: a provider-only account gets a "set a password" link; the provider already proved the mailbox.
export function forgot(db: Db, email: string) {
  const u = db.byEmail(email);
  return { message: "if that address has an account, we've sent a link", sentTo: u?.email ?? null,
           kind: u ? (u.passwordHash ? "reset" : "set") : null };
}

// Setting a password asks for the current one only when there is one.
export function setPassword(u: User, current: string | undefined, newHash: string, now: Date, check: (pw: string, h: string) => boolean) {
  if (u.passwordHash && (current === undefined || !check(current, u.passwordHash))) return "current password is wrong";
  u.passwordHash = newHash;
  u.passwordChangedAt = now;
  return "changed";
}

// A token issued before the last password change is refused. `iat` is whole seconds; the stored time has milliseconds.
export const tokenOkMs = (u: User, iat: number) => !u.passwordChangedAt || iat * 1000 >= u.passwordChangedAt.getTime();
export const tokenOk = (u: User, iat: number) => !u.passwordChangedAt || iat >= Math.floor(u.passwordChangedAt.getTime() / 1000);
