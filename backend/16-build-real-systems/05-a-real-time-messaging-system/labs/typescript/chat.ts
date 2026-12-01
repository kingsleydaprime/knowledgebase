import pg from "pg";

export type Message = { chat: number; seq: number; sender: string; body: string };

// Store a message and announce it. The chat row's lock gives each message the next number, so a chat's
// messages are numbered 1, 2, 3 with no gaps, in the order they were stored. A phone that resends a message
// (its first try timed out) gets back the number the first try was given, and nothing is stored twice.
// NOTIFY inside the transaction is delivered only if it commits, and listeners hear in commit order.
export async function store(db: pg.Pool, chat: number, sender: string, clientId: string, body: string) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows: [row] } = await c.query("SELECT last_seq FROM chats WHERE id = $1 FOR UPDATE", [chat]);
    if (!row) throw new Error(`no chat ${chat}`);
    const again = await c.query("SELECT seq FROM messages WHERE chat = $1 AND sender = $2 AND client_id = $3", [chat, sender, clientId]);
    if (again.rows.length) { await c.query("COMMIT"); return again.rows[0].seq as number; }
    const seq = row.last_seq + 1;
    await c.query("UPDATE chats SET last_seq = $2 WHERE id = $1", [chat, seq]);
    await c.query("INSERT INTO messages (chat, seq, sender, client_id, body) VALUES ($1, $2, $3, $4, $5)", [chat, seq, sender, clientId, body]);
    await c.query("SELECT pg_notify('chat', $1)", [JSON.stringify({ chat, seq, sender, body })]);
    await c.query("COMMIT");
    return seq as number;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

export async function history(db: pg.Pool, chat: number, after: number): Promise<Message[]> {
  const r = await db.query("SELECT chat, seq, sender, body FROM messages WHERE chat = $1 AND seq > $2 ORDER BY seq LIMIT 500", [chat, after]);
  return r.rows;
}

// A phone remembers the number of the last message it showed. It ignores repeats, and holds back a message
// that arrives ahead of a missing one until the gap is filled, so the chat is always shown in order.
export function phone(user: string) {
  let last = 0;
  const shown: Message[] = [];
  const early = new Map<number, Message>();
  return {
    user, shown,
    get last() { return last; },
    receive(m: Message) {
      if (m.seq <= last) return;
      early.set(m.seq, m);
      while (early.has(last + 1)) { shown.push(early.get(last + 1)!); early.delete(++last); }
    },
  };
}
export type Phone = ReturnType<typeof phone>;

// One app server holding its phones' connections, by chat. With `shared`, it listens on PostgreSQL's 'chat'
// channel, so a message sent through any server reaches phones on every server; without it, a server can
// only pass a message to phones connected to itself.
export async function server(db: pg.Pool, shared = true) {
  const phones = new Map<number, Set<Phone>>();
  const deliver = (m: Message) => { for (const p of phones.get(m.chat) ?? []) p.receive(m); };
  const listener = new pg.Client();
  if (shared) {
    await listener.connect();
    listener.on("notification", (n) => deliver(JSON.parse(n.payload!)));
    await listener.query("LISTEN chat");
  }
  return {
    // Join first, then send what the phone missed: a message stored in between arrives both ways, and the
    // phone keeps one copy. Joining second would lose it.
    async connect(p: Phone, chat: number) {
      if (!phones.has(chat)) phones.set(chat, new Set());
      phones.get(chat)!.add(p);
      for (const m of await history(db, chat, p.last)) p.receive(m);
    },
    disconnect(p: Phone, chat: number) { phones.get(chat)?.delete(p); },
    async send(chat: number, sender: string, clientId: string, body: string) {
      const seq = await store(db, chat, sender, clientId, body);
      if (!shared) deliver({ chat, seq, sender, body });
      return seq;
    },
    async stop() { if (shared) await listener.end(); },
  };
}
