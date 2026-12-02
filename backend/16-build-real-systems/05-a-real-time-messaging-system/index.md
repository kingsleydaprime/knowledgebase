---
id: ef34638c-00c5-4447-b718-bfeb95ca77b2
---

# A Real-Time Messaging System: Live Order Chat Across Servers

**A real-time messaging system delivers each message to everyone in a conversation within a moment, over connections that stay open; done properly, every message is stored before it's announced, numbered so every phone shows the same order, stored once even when a phone resends it, and replayed to a phone that was offline.**

## What the system must do
<!-- bite: 9a2f2a3f-699f-43b2-b272-0f2ff7fa03a0 -->

Mama Put wants a chat on each order, so Ada can tell her rider "the gate is on the left" and he can answer "I'm outside". Phones keep a WebSocket open to one of Mama Put's two app servers, and the load balancer chooses which. So Ada might be on server 1 and her rider, Tunde, on server 2.

**Must do**: deliver each message to everyone in the chat, show it in the same order on every phone, and keep the chat for the order's history. **Must be**: fast (under a second end to end), correct when a phone resends because it didn't hear back, and complete for a rider whose signal drops under a bridge. **Scale**: a few chats per order, thousands of orders a day, a few hundred chats open at once at lunch.

This lesson builds the core on PostgreSQL alone: tables for the messages, and its `LISTEN`/`NOTIFY` to pass them between servers. The sockets themselves are the ones you built in section 2.

## Before you start
<!-- bite: 8e3c60fc-a39b-4cd1-a8d0-047b9c5f41cd -->

You should have finished [[backend/16-build-real-systems/04-a-distributed-job-scheduler/index|A Distributed Job Scheduler]]. This lesson uses [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4]]'s sequence numbers and catching up, and [[backend/02-networking-and-protocols/14-real-time-5/index|Real-time 5]]'s pub/sub between servers.

After this lesson you will be able to:

1. Explain why two servers need something between them to deliver a chat.
2. Give a chat's messages one order with no gaps, using a row lock.
3. Store a resent message once, using the phone's own id for it.
4. Replay what a phone missed when it reconnects, without losing or repeating a message.

## Where we stopped
<!-- bite: 26493f14-52c0-4d77-8347-8ef8a5db2887 -->

The scheduler runs Mama Put's timed jobs. Today `chat.sql` holds chats and their messages, and `chat.ts` has `store` and `history` for the database, `phone` for what a phone does with what it receives, and `server` for an app server that holds phones' connections.

## Think of it like this
<!-- bite: bbfcb8b4-77e0-4dcb-a9fa-f31a73401fd9 -->

Mama Put's restaurant has two halls with a waiter in each. Ada, in Hall A, sends a note to Tunde, in Hall B. If the Hall A waiter only reads notes aloud in Hall A, Tunde never hears it.

So every note goes in a numbered book at the counter first, and the counter rings a bell that both waiters hear. Each waiter reads the new note to the people in their hall it's for. Tunde writes down the last number he heard. When he steps outside and comes back, he says "I last heard 3", and the waiter reads him 4 to 8 from the book.

**Where the picture stops working.** The bell is heard by every waiter in every hall, even halls where nobody's in that chat. With two servers that's fine; with fifty, each would hear about every message in Mama Put, which is the first thing that fails at scale.

## Terms used in this lesson
<!-- bite: b2ac2676-ff79-40d2-829a-36c869763868 -->

1. **Fan-out**: This is one message being delivered to every connection that should get it.
2. **Sequence number**: This is a message's number within its chat: 1, 2, 3, with no gaps, given by the database.
3. **Client id**: This is the id a phone gives a message before sending it, so if it sends it again, the server knows it's the same one.
4. **`LISTEN` and `NOTIFY`**: These are PostgreSQL's own pub/sub: a connection that has run `LISTEN chat` hears every `NOTIFY` on `chat`.
5. **Catch-up**: This is a reconnecting phone getting the messages after the last number it saw.

## The design
<!-- bite: a5ea2340-3e60-4775-86a5-c75bad1e0324 -->

![Live chat across two servers: Ada's phone on server 1 sends a message; server 1 stores it in PostgreSQL with the chat's next number and NOTIFY; both servers are listening and pass it to their phones in that chat; a reconnecting phone asks for messages after the last number it saw](../../images/br-chat.svg)

The database is both the record and the bell. Storing a message and announcing it happen in one transaction, so a server never hears about a message that wasn't stored. Each server passes what it hears to its own phones in that chat. The phone keeps the last number it showed, which makes repeats harmless and gaps visible.

## Step 1: tables
<!-- bite: dbb5e759-c0e6-4eb6-9c49-9b11cf043d1b -->

Create `chat.sql`:

```sql
-- One row per conversation, such as order 512's chat between Ada and her rider. last_seq is the number given
-- to its latest message; locking this row is what puts the chat's messages in one order.
CREATE TABLE chats (
  id       int PRIMARY KEY,
  last_seq int NOT NULL DEFAULT 0
);

CREATE TABLE messages (
  chat      int NOT NULL REFERENCES chats (id),
  seq       int NOT NULL,
  sender    text NOT NULL,
  client_id text NOT NULL,                    -- the phone's own id for the message, so a resend isn't stored twice
  body      text NOT NULL CHECK (length(body) BETWEEN 1 AND 1000),   -- NOTIFY payloads must stay under 8,000 bytes
  sent_at   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (chat, seq),
  UNIQUE (chat, sender, client_id)
);
```

1000 characters of text is at most 4,000 bytes in UTF-8, which leaves room in a `NOTIFY` for the rest of the message.

**Done when** `chat.sql` exists.

## Step 2: the core
<!-- bite: 90c60c93-714a-42e7-bdab-14d6c4504789 -->

Create `chat.ts`:

```ts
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
```

1. **The row lock** on the chat means two messages sent at the same moment take turns, so they get 5 and 6, never 5 and 5, and never a 7 before a 6 is stored.
2. **The client id** check comes after the lock, so two copies of one resend can't both get in.
3. **`LISTEN`** needs a connection of its own that stays open, so each server keeps one outside the pool.
4. **The phone** stands in for the app on a real phone; `connect` and `disconnect` stand in for a WebSocket opening and closing.

**Done when** `chat.ts` exists.

## Step 3: two servers
<!-- bite: 565770ea-d060-4d2c-a2c5-fe2489a065e4 -->

Start two servers that don't share, with Ada on server 1 and Tunde on server 2, and have Ada send 3 messages. Then do the same with two servers that listen on PostgreSQL.

<details><summary>What you should see</summary>

Not shared: Ada sees her 3 messages and Tunde sees 0, because server 1 only knows its own phones. With half the phones on each server, about half of all messages would go missing like this, and only when the two people happened to land on different servers, which makes it hard to reproduce. Shared: both see all 3, within a few milliseconds on one machine. This is Real-time 5's pub/sub, with PostgreSQL as the bus because Mama Put already has it.

</details>

![Ada sends 3 messages through server 1: with servers that don't share, Tunde on server 2 sees 0; with both listening on PostgreSQL, he sees 3](../../images/br-fanout.svg)

**Done when** Tunde saw all 3 through the shared servers.

## Step 4: messages at the same moment
<!-- bite: 4d7da6af-5860-4acc-9dd6-91955cbbd644 -->

Send 50 messages at once, half from Ada through server 1 and half from Tunde through server 2.

<details><summary>What you should see</summary>

Both phones show 1 to 50, in the same order, message for message. Without a number from the database, each phone would show messages in the order they reached it, and two phones on two servers can receive the same pair in opposite orders, so Ada sees "yes" under one question and Tunde sees it under another. The order is the database's, decided once.

</details>

**Done when** both phones showed the same 50 in the same order.

## Step 5: a resend
<!-- bite: 44593d74-d15f-4329-a12f-cb8d4a0e663a -->

Tunde sends "I'm outside" with client id `t-7`; his phone doesn't hear back in time and sends it again with the same id.

<details><summary>What you should see</summary>

Both sends return the same number, one row is stored, and Ada sees it once. A phone on a bad network will resend; without the client id, every resend is a new message. The phone makes the id (a counter or a random id) before the first try and keeps it for every retry, the same idea as an idempotency key for payments.

</details>

**Done when** the message was stored once.

## Step 6: back from the tunnel
<!-- bite: 5dc7dbe2-fbb8-4fbf-b038-ea2fe64e54d7 -->

After 3 messages, take Tunde's phone off server 2. Ada sends 5 more. Then connect Tunde to server 1, the other server, and have Ada send one more.

<details><summary>What you should see</summary>

Tunde saw 3 before the tunnel, and afterwards 1 to 9, each once and in order: 4 to 8 from history, 9 live. Which server he comes back to doesn't matter, because what he missed is in the database, not in server 2's memory. `connect` joins the chat before reading history; done the other way round, a message stored between the two would be in neither, and lost until the next reconnect.

</details>

![Tunde's phone sees 1 to 3, is away for 4 to 8, reconnects with "after 3", gets 4 to 8 from history and 9 live](../../images/br-catchup.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py a-real-time-messaging-system/typescript` runs the checks and checks this page still shows the same code. It needs PostgreSQL 16 or later installed (`initdb` and `pg_ctl` on the path); `labs/shared/with-postgres.sh` starts a throwaway one and deletes it afterwards.

**Done when** Tunde had 1 to 9, once each.

## Where it fails, and what each section adds
<!-- bite: d098fc91-c0ee-410f-8a33-13c715203298 -->

1. **Many servers**: every server hears every message. Use a channel per chat, or Redis pub/sub with channels per chat, so a server only subscribes to chats its phones are in. Section 9 and Real-time 5.
2. **One very busy chat**: the chat row's lock makes its messages one at a time, a few thousand a second at most. Fine for an order chat; a group with 10,000 people needs a different design, such as Kafka with the chat as the partition key. Section 10.
3. **Slow phones**: a phone that can't keep up fills the server's memory. Bound each connection's queue and disconnect it when full; it will catch up from history. Real-time 5.
4. **Who may read a chat**: check on `connect` that the phone's user is the order's customer or rider, and check again when the order is reassigned. Section 7.
5. **Old chats**: once an order is delivered, the chat is read-only history; archive it, or partition `messages` by month. Section 6.

## Your turn
<!-- bite: 4a4e1bdb-8f76-485a-9598-a69295dcea89 -->

On your own, without the lab: Mama Put wants read receipts ("seen" under a message) and a typing indicator ("Tunde is typing…"). Decide, for each, whether it goes through the database, how it reaches the other phone, and what happens to it when a phone reconnects.

<details><summary>What you should see</summary>

Read receipts are state worth keeping: store, per chat and person, the highest number they've seen (`UPDATE reads SET seen = greatest(seen, $1)`), and announce it like a message, but without a new sequence number, since it isn't a message. On reconnect, the phone gets the other person's latest `seen` with the history. "Seen up to 7" also covers 1 to 6, so one row per person is enough. The typing indicator is worthless a few seconds later, so it doesn't go in the database at all: send it straight over the bus (`NOTIFY` with no table, or Redis pub/sub), have the phone send it at most every few seconds, and expire it on the other phone after 5 seconds without another. On reconnect, it's simply gone, which is right.

</details>

**Done when** your design says which of the two survives a reconnect, and why.

## Check your understanding
<!-- bite: 77e4099a-42af-49ed-9da9-92b67934003b -->

Try each one before you open the answer.

1. <!-- q: mcq id="60eb3c13" -->
   Ada is connected to server 1 and Tunde to server 2. Servers don't share anything. Ada sends a message. Who sees it?

   - [ ] both of them
   - [x] only Ada
   - [ ] only Tunde
   - [ ] nobody

   <details><summary>Answer</summary>

   Server 1 delivers to the phones it holds. Tunde's connection is on server 2, which never hears of the message.

   </details>

2. <!-- q: exact id="34cd1a7b" answer="5" -->
   A rider's phone has shown messages up to number 12 of a chat. It reconnects; the chat's latest message is number 17. How many messages does history send it?

   <details><summary>Answer</summary>

   5: numbers 13, 14, 15, 16 and 17.

   </details>

3. <!-- q: mcq id="5e08c21c" -->
   Why is the message stored and announced in one transaction?

   - [ ] it's faster
   - [x] so no server announces a message that was never stored, and every announced message can be found again in history
   - [ ] NOTIFY needs a transaction to work
   - [ ] to give it a client id

   <details><summary>Answer</summary>

   PostgreSQL sends a transaction's notifications only when it commits. Announce first and store second, and a failed store leaves phones showing a message that doesn't exist.

   </details>

4. <!-- q: mcq id="4479975e" -->
   A phone's request to send "on my way" times out, so it sends again. What stops the chat showing it twice?

   - [ ] the sequence number
   - [ ] the row lock on the chat
   - [x] the phone sends the same client id both times, and the server returns the first try's number
   - [ ] the server rejects the second one with an error

   <details><summary>Answer</summary>

   Sequence numbers are given by the server, so two sends would get two numbers. Only an id from the phone tells the server they're the same message.

   </details>

5. <!-- q: open id="bba7edd4" -->
   A developer changes `connect` to read history first and join the chat second. Describe the bug, when it happens, and how a user would notice.

   <details><summary>Answer</summary>

   A message stored after the history query but before joining is in neither: not in the history the phone received, and announced before the phone was listening. The phone misses it, and since later messages arrive, it shows 14 then 16. With this lesson's phone, 16 waits forever for 15, so the chat freezes until the next reconnect. It happens only when a message is sent in the few milliseconds of a reconnect, so it's rare, hard to reproduce, and reported as "chat sometimes gets stuck". Joining first means the message arrives both ways, and the phone drops the repeat.

   </details>

## Before moving on
<!-- bite: d126128a-f318-466d-827d-d5025ec10ae6 -->

That's the last of the five systems, and the end of the backend course's core. Each of them used ideas from many sections together, which is what designing a real system is. The [[backend/frameworks/index|framework subjects]] build each one again as a Mama Put feature, and [[backend/interview/index|Backend interview prep]] asks you to design them out loud.

## Related
<!-- bite: a8dddd51-6da0-4235-866b-55eb6a03c9a6 -->

- [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4]]: sequence numbers and catching up.
- [[backend/02-networking-and-protocols/14-real-time-5/index|Real-time 5]]: pub/sub between servers with Redis.
- [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]]: ordering within a partition.

## About this lesson
<!-- bite: 6e76cf94-fcff-4abe-834e-87fc00d68620 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 16.
- **Checked (once run):** the lab starts two servers against a throwaway PostgreSQL and asserts: with servers that don't share, Ada sees her 3 messages and Tunde 0; with both listening, both see 3; 50 messages sent at once through both servers show as 1 to 50 in the same order on both phones; a message sent twice with client id `t-7` gets the same number, is stored once and shown once; a phone away for messages 4 to 8 that reconnects to the other server shows 1 to 9, once each. The design exercise is the learner's own and isn't in the lab.
