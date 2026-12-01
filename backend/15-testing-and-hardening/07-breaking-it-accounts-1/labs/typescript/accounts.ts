import { createHash, randomBytes, scryptSync, timingSafeEqual } from "node:crypto";
import type pg from "pg";

const hashPassword = (pw: string, salt = randomBytes(16)) =>
  `${salt.toString("hex")}:${scryptSync(pw, salt, 32).toString("hex")}`;
const checkPassword = (pw: string, stored: string) => {
  const [salt, hash] = stored.split(":");
  return timingSafeEqual(scryptSync(pw, Buffer.from(salt, "hex"), 32), Buffer.from(hash, "hex"));
};
const DUMMY = hashPassword("not-a-real-password");   // checked when the email is unknown, so timing gives nothing away
const sha = (s: string) => createHash("sha256").update(s).digest("hex");

// ---- Signing up

// The first version: check, then insert. Two requests for one email at the same moment both see "free".
// `gapMs` stands in for the time between the two queries on a busy server.
export async function signUpCheckThenInsert(db: pg.Pool, email: string, pw: string, gapMs = 50) {
  const { rows } = await db.query("SELECT 1 FROM customers WHERE lower(email) = lower($1)", [email]);
  if (rows.length) return "already registered";
  await new Promise((z) => setTimeout(z, gapMs));
  await db.query("INSERT INTO customers (email, password_hash) VALUES ($1, $2)", [email, hashPassword(pw)]);
  return "created";
}
// The fix: let the unique index decide, in one statement.
export async function signUp(db: pg.Pool, email: string, pw: string) {
  const r = await db.query(`INSERT INTO customers (email, password_hash) VALUES ($1, $2)
                            ON CONFLICT (lower(email)) DO NOTHING`, [email, hashPassword(pw)]);
  return r.rowCount === 1 ? "created" : "already registered";
}

// ---- Logging in

const MAX_FAILURES = 5, LOCK_MINUTES = 15;
const LOGIN_FAILED = "wrong email or password";          // the same words whatever was wrong

// After 5 wrong passwords in a row, the account is locked for 15 minutes, even to the right password.
// An unknown email gets the same answer and the same amount of hashing as a wrong password.
export async function logIn(db: pg.Pool, email: string, pw: string, now: Date) {
  const { rows: [c] } = await db.query("SELECT * FROM customers WHERE lower(email) = lower($1)", [email]);
  if (!c) { checkPassword(pw, DUMMY); return { ok: false, message: LOGIN_FAILED }; }
  if (c.locked_until && c.locked_until > now) return { ok: false, message: "too many attempts, try again later" };
  if (checkPassword(pw, c.password_hash)) {
    await db.query("UPDATE customers SET failed_logins = 0, locked_until = NULL WHERE id = $1", [c.id]);
    return { ok: true, message: "welcome" };
  }
  await db.query(`UPDATE customers SET failed_logins = failed_logins + 1,
                    locked_until = CASE WHEN failed_logins + 1 >= $2 THEN $3::timestamptz + interval '${LOCK_MINUTES} minutes' END
                  WHERE id = $1`, [c.id, MAX_FAILURES, now]);
  return { ok: false, message: LOGIN_FAILED };
}

// ---- Reset links

const LINK_MINUTES = 30, LINKS_PER_HOUR = 3;

// Issue a link: at most 3 an hour per account; a new link makes older unused ones stop working; only the
// token's hash is stored. Returns the token to email, or null (and the caller still says "if that email is
// registered, we've sent a link", whether or not it is).
export async function requestReset(db: pg.Pool, email: string, now: Date) {
  const { rows: [c] } = await db.query("SELECT id FROM customers WHERE lower(email) = lower($1)", [email]);
  if (!c) return null;
  const { rows: [{ n }] } = await db.query(
    "SELECT count(*)::int AS n FROM reset_links WHERE customer_id = $1 AND created_at > $2::timestamptz - interval '1 hour'", [c.id, now]);
  if (n >= LINKS_PER_HOUR) return null;
  await db.query("UPDATE reset_links SET used_at = $2 WHERE customer_id = $1 AND used_at IS NULL", [c.id, now]);
  const token = randomBytes(24).toString("base64url");
  await db.query("INSERT INTO reset_links VALUES ($1, $2, $3)", [sha(token), c.id, now]);
  return token;
}

// Use a link to set a new password: only if it exists, is unused and is under 30 minutes old. Marking it used
// and checking it happen in one UPDATE, so two clicks at once can't both succeed.
export async function resetPassword(db: pg.Pool, token: string, newPw: string, now: Date) {
  const { rows } = await db.query(`
    UPDATE reset_links SET used_at = $2
     WHERE token_hash = $1 AND used_at IS NULL AND created_at > $2::timestamptz - interval '${LINK_MINUTES} minutes'
    RETURNING customer_id`, [sha(token), now]);
  if (!rows.length) return "link expired or already used";
  await db.query("UPDATE customers SET password_hash = $2, failed_logins = 0, locked_until = NULL WHERE id = $1",
                 [rows[0].customer_id, hashPassword(newPw)]);
  return "password changed";
}
