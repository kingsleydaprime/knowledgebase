---
id: 518b5d05-fd1b-4038-94ba-a0851f6b1ff0
---

# Real-time 4: Keeping Connections Alive

**Long-lived connections drop, so real-time systems check who connects, spot dead connections, reconnect with random delays and let clients catch up.**

## Before you start
<!-- bite: 3e2313b4-7a2e-43ae-9ddb-c5db21f4dee2 -->

You should have finished [[backend/02-networking-and-protocols/12-real-time-3/index|Real-time 3]]: you can read frames, including ping, pong and close. It helps to know how logins work ([[backend/07-auth/01-authentication-1/index|Authentication Flows]]).

After this lesson you will be able to:

1. Log a client in on a WebSocket without leaking its token.
2. Detect a dead connection with ping and pong, and close it.
3. Reconnect with exponential backoff and jitter, and explain why jitter saves the server.
4. Resume from the last event a client saw, or tell it to reload when it's been gone too long.
5. Close connections with the right code, and drain them during a deploy.

## What keeping a connection alive involves
<!-- bite: 32c004cd-dc3b-476e-8831-e9fccda029cb -->

An HTTP request lasts a second. A kitchen screen's WebSocket lasts all day, and over a day everything happens to it: the Wi-Fi blinks, the tablet sleeps, a router quietly forgets the connection, you deploy a new version and restart every server. Each of those is normal. A real-time feature is only as good as how it handles them.

Remember Bayo stepping outside and missing the shout, back in Real-time 1? This lesson makes sure he finds out what he missed.

## Where we stopped
<!-- bite: 5d1a2a86-f01c-496d-bc91-0a7ec41e5f37 -->

`wire/echo-server.ts` answers text, ping and close frames. Anyone can connect, a dead connection stays open forever, and if a screen drops for 10 seconds, every order paid in those 10 seconds is simply lost to it.

## Think of it like this
<!-- bite: b02e4bed-7d1f-4496-a91f-cb3024d43f52 -->

The class monitor gives out news by walkie-talkie. Before anyone gets news, they say their name and the monitor checks it's on the class list (auth). Every half minute the monitor says "still there?" and expects "yes" back; if a walkie-talkie doesn't answer twice, it's switched off (heartbeat). The news is numbered, so when Bayo comes back he says "the last one I heard was number 41" and gets 42 and 43 again (resume). And when the battery dies and everyone tries to reconnect, they don't all press the button at the same second (jitter).

**Where the picture stops working.** The monitor can't keep every number forever. If Bayo was gone all day, he's told "too much has happened, start again from the full list", and his screen reloads it.

## Terms used in keeping connections alive
<!-- bite: 545190fc-fffe-45bf-9ebb-763bf491ad7a -->

1. **Heartbeat**: This is a regular small message, here a WebSocket ping that must get a pong, used to prove the connection is still alive.
2. **Half-open connection**: This is a connection one side thinks is open but the other has lost, for example when a phone loses signal without saying goodbye. Only a heartbeat or timeout finds it.
3. **Exponential backoff**: This is waiting longer after each failed attempt: 1 s, 2 s, 4 s, 8 s, up to a cap.
4. **Jitter**: This is adding randomness to each wait, so many clients don't retry at the same instant.

## More terms used in keeping connections alive
<!-- bite: dd56bdb2-ce7f-476d-a7b4-61aee18c42ff -->

Four more, about crowds, catching up and shutting down:

5. **Thundering herd**: This is many clients hitting a server at the same moment, such as every screen reconnecting the second a server comes back.
6. **Sequence number**: This is an increasing number on every event, so a client can say exactly where it got to.
7. **Snapshot**: This is the full current state (all open orders), as opposed to the stream of changes.
8. **Draining**: This is a server that is shutting down asking its clients to reconnect elsewhere before it goes, instead of cutting them off.

## Habit 1: log in on connect
<!-- bite: f1238d8f-74fd-476d-bf1d-dc132651a32c -->

The browser's `WebSocket` can't send an `Authorization` header. The usual options:

1. **A cookie.** If the page and the WebSocket are on the same site, the session cookie goes with the upgrade request. Check it in the `upgrade` handler before sending `101`, and **check `Origin`** too (Real-time 2 showed why).
2. **A short-lived ticket in the URL.** The client first calls `POST /ws-ticket` with its normal token and gets a random ticket that's valid once, for 30 seconds. It connects to `wss://api.mamaput.example/live?ticket=...`. The server checks and deletes the ticket. Never put the real long-lived token in the URL: URLs end up in proxy logs and browser history.
3. **A first message.** Accept the connection, but ignore everything until the first frame is `{"type":"auth","token":"..."}`, and close with 1008 (policy violation) if it doesn't come within 5 seconds.

And log in **once per connection, then keep checking.** A token can expire, or the user can log out or delete their account, while the connection stays open for hours. Close sockets for a user when they log out (it's on your list of scenarios to test in [[backend/15-testing-and-hardening/index|Testing and Hardening]]: "access is revoked after logout or account deletion").

## Habit 2: notice dead connections
<!-- bite: 30e5987b-9cfe-483d-aec4-bcf08a7e1d21 -->

When the tablet's Wi-Fi dies, no close frame is sent. The server's socket looks fine. It will keep writing orders into it, and they'll vanish, for hours, until TCP finally gives up.

So the server pings every 30 seconds. A live client answers pong automatically (browsers do it for you). If no pong has come for longer than the timeout, the connection is dead: destroy it and forget it.

The client needs the same in reverse: if it hasn't heard *anything* (a message or a ping) for 60 seconds, it assumes the connection is dead and reconnects.

## Habit 3: reconnect without stampeding
<!-- bite: 6b465ed7-e1b8-49e1-a72b-eb5281434c3b -->

When a connection drops, the client reconnects. If the server is down, trying every 100 ms just hammers it. So each attempt waits twice as long as the last, up to a cap:

![Reconnect delays for attempts 1 to 7: 1, 2, 4, 8, 16 seconds, then capped at 30](../../images/bn-backoff.svg)

Written as a rule, with $n$ the attempt number, a base of 1 second and a cap of 30:

$$\text{delay}(n) = \min(30,\ 1 \times 2^{\,n-1}) \text{ seconds}$$

The bars are this rule for $n = 1$ to 7: $2^0, 2^1, \ldots, 2^4$, then $2^5 = 32$ is capped to 30.

## Habit 3: why backoff needs jitter
<!-- bite: 1b097660-14ee-4c32-962e-3548422141d8 -->

Backoff alone isn't enough. Picture the server restarting with 1,000 screens connected. They all lose the connection at the same moment, so they all wait exactly 1 second, and then all 1,000 reconnect in the same instant. The server falls over again, and they all wait exactly 2 seconds...

![A server restart: 1000 screens reconnecting at exactly 1 second all hit it at once; with full jitter about 100 arrive in each 100 ms](../../images/bn-herd.svg)

**Full jitter** fixes it: wait a random time between 0 and the backoff delay. The same 1,000 reconnects now arrive spread across the second, about 100 every 100 ms.

## Habit 4: catch up on what was missed
<!-- bite: 68623537-d3e9-4f5b-a303-e9c71eecdc45 -->

Give every event a sequence number. The client remembers the last one it saw and sends it when it reconnects: `wss://.../live?since=41`. The server replays everything after 41.

The server can't keep events forever, so it keeps the last 1,000. If the client asks for something older, the server says "too old", and the client fetches the **snapshot** (`GET /orders?status=paid`) and starts again from the current number. The safe order is: **subscribe first, then fetch the snapshot**, then drop any event already in the snapshot. Fetch first and subscribe second, and an order paid in between is lost.

SSE has this built in: `EventSource` sends the last `id:` it saw in a `Last-Event-ID` header when it reconnects. With WebSockets you write it yourself.

## Step 1: the pieces in code
<!-- bite: 8a5ea7ad-d951-4c03-a3ec-7024bba2c1d3 -->

In `wire/`, create `reconnect.ts`, the client side:

```ts
// How long to wait before reconnect attempt number `attempt` (1, 2, 3, ...).
export function backoffDelay(attempt: number, baseMs = 1000, capMs = 30_000): number {
  return Math.min(capMs, baseMs * 2 ** (attempt - 1));
}

// "Full jitter": wait a random time between 0 and the delay, so clients spread out.
export function withJitter(delayMs: number, random: () => number = Math.random): number {
  return Math.floor(random() * delayMs);
}

// The client side: reconnect on every drop, resume from the last event seen.
export function connectWithRetry(url: string, onEvent: (seq: number, data: string) => void) {
  let attempt = 0;
  let lastSeq = 0;
  let stopped = false;
  let ws: WebSocket;

  function open(): void {
    ws = new WebSocket(`${url}?since=${lastSeq}`);
    ws.onopen = () => { attempt = 0; }; // a good connection resets the count
    ws.onmessage = (e) => {
      const { seq, data } = JSON.parse(String(e.data));
      lastSeq = seq;
      onEvent(seq, data);
    };
    ws.onclose = () => {
      if (stopped) return;
      attempt += 1;
      setTimeout(open, withJitter(backoffDelay(attempt)));
    };
  }

  open();
  return { stop: () => { stopped = true; ws.close(); } };
}
```

## Step 1: what the client does
<!-- bite: 45882959-0991-4c08-9665-b72df886204c -->

`attempt` goes back to 0 on a good connection, so one blip doesn't leave the next drop waiting 30 seconds. Every reconnect sends `since=` the last sequence number.

## Step 1: the server side
<!-- bite: 43496fe6-ad6e-4db9-aa74-7bc0704e2811 -->

Then create `order-feed.ts`, the server side:

```ts
export type Event = { seq: number; data: string };

// Keeps the last `keep` events, each with a number, so a screen that reconnects
// can ask "what happened after event 41?" instead of missing orders.
export class OrderFeed {
  private events: Event[] = [];
  private nextSeq = 1;
  private keep: number;

  constructor(keep = 1000) {
    this.keep = keep;
  }

  publish(data: string): Event {
    const event = { seq: this.nextSeq++, data };
    this.events.push(event);
    if (this.events.length > this.keep) this.events.shift();
    return event;
  }

  // Everything after `seq`, or "too-old" if we've already forgotten some of it:
  // then the screen must reload the full list (the snapshot) and start again.
  since(seq: number): Event[] | "too-old" {
    const oldest = this.events[0]?.seq ?? this.nextSeq;
    if (seq < oldest - 1) return "too-old";
    return this.events.filter((e) => e.seq > seq);
  }
}

// Server side of the heartbeat: a screen that hasn't answered a ping in time is dead.
export class Heartbeat {
  private lastPong: number;
  private timeoutMs: number;

  constructor(now: number, timeoutMs = 30_000) {
    this.lastPong = now;
    this.timeoutMs = timeoutMs;
  }

  pong(now: number): void { this.lastPong = now; }
  isDead(now: number): boolean { return now - this.lastPong > this.timeoutMs; }
}
```

## Step 1: how the feed and heartbeat are used
<!-- bite: b1e8ad90-76c6-45e5-8e37-fa715b8a939f -->

`since(seq)` is the catch-up. `Heartbeat` is the dead-connection check: the server calls `pong(now)` whenever a pong frame arrives, and every few seconds checks `isDead(now)`.

## Step 2: wire them into the echo server
<!-- bite: 8112012b-1224-4bfa-81c7-31cbb97b3f75 -->

Change `echo-server.ts` from Real-time 3 so that:

1. On upgrade, it reads `since` from the URL and sends `feed.since(since)` as frames (or a `{"type":"reload"}` message if it's `"too-old"`).
2. Every 30 seconds it sends a ping to every socket, and destroys any whose `Heartbeat` is dead.
3. On a pong frame, it calls `heartbeat.pong(Date.now())`.

## Step 2: test it by hand
<!-- bite: 4e8f7348-bb47-45e0-9b31-7b4659cab8b6 -->

Test it by hand: connect with `connectWithRetry`, publish a few events, stop the server for 5 seconds, start it again and publish more. The client's log should show the reconnect delays growing, then resetting once it's back. Events published while the server was down are gone, because this feed lives in the server's memory; Real-time 5 moves the news through Redis, and the snapshot covers anything lost.

**Done when** your client reconnects by itself after a server restart, the delays in its log grow and then reset, and no event published *while it was connected or briefly disconnected from a running server* is missing from its log.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py real-time-4/typescript` checks the delays are 1, 2, 4, 8, 16, 30, 30 seconds, jitter stays in range, catch-up returns exactly the missed events, "too old" is reported, and a missing pong is noticed after the timeout. It also checks this page still shows the same code.

## Closing properly, and deploys
<!-- bite: 95b0c2f0-9dfc-4fb0-b54b-3306fa83b48e -->

1. **Close with a code.** 1000 for "done", 1001 "going away" (server shutting down, page closing), 1008 for a policy violation (bad auth), 1011 for a server error. Clients can decide from the code whether to reconnect: after 1008, don't.
2. **Drain on deploy.** When a server is about to restart, it stops accepting new connections, sends close 1001 to its clients over the next 30–60 seconds (not all at once: jitter again), and exits when they've gone. Their reconnects land on the other servers.

## Check your understanding
<!-- bite: 2ed2bca4-2b5a-4e57-bdad-8410c8906493 -->

Try each one before you open the answer.

1. <!-- q: exact id="47a5dcb0" answer="16" accept="16 s|16 seconds" -->
   Backoff starts at 2 seconds, doubles each attempt, and is capped at 60. How many seconds is the delay before attempt 4?

   <details><summary>Answer</summary>

   16: $2 \times 2^{3} = 16$. The delays are 2, 4, 8, 16, 32, then 60, 60.

   </details>

2. <!-- q: mcq id="b681c9ff" -->
   Why add jitter to reconnect delays?

   - [ ] to make each reconnect faster
   - [x] so thousands of clients that dropped together don't all reconnect at the same instant
   - [ ] to hide the client's IP address
   - [ ] because backoff alone never reaches the cap

   <details><summary>Answer</summary>

   To spread the herd. Without jitter, clients that dropped at the same moment retry in lockstep and can knock the server over every time it comes back.

   </details>

3. <!-- q: mcq id="d9f6b6d4" -->
   A screen reconnects after a short drop. In what order should it work?

   - [ ] fetch the snapshot of open orders, then subscribe to new events
   - [x] subscribe to new events, then fetch the snapshot, and ignore events already in it
   - [ ] only fetch the snapshot every minute
   - [ ] only subscribe; the snapshot isn't needed

   <details><summary>Answer</summary>

   Subscribe first. If you fetch first, an order paid between the fetch and the subscribe is in neither, and is lost.

   </details>

4. <!-- q: gap id="962b7389" answers="ping;pong" -->
   To find half-open connections, the server sends a ___ frame every 30 seconds and closes any connection that hasn't answered with a ___ in time.

   <details><summary>Answer</summary>

   Ping, then pong.

   </details>

5. <!-- q: open id="cf2107b7" -->
   Why shouldn't a WebSocket client put the user's normal access token in the connection URL, and what can it do instead?

   <details><summary>Answer</summary>

   URLs are written into proxy and server access logs, browser history and monitoring tools, so a long-lived token there can leak. Instead use the session cookie (with an `Origin` check), a one-use ticket valid for a few seconds fetched with the token by a normal request, or send the token in the first message after connecting.

   </details>

## Before moving on
<!-- bite: 0f783602-b7cf-4c00-a21d-b94eee6d06f6 -->

Everything so far assumed **one** server. The moment you run two, a new problem appears: Ada pays on server A, but the kitchen screen is connected to server B, and server A has no way to reach it. In [[backend/02-networking-and-protocols/14-real-time-5/index|Real-time 5]] we share events between servers with pub/sub, and work out how many connections one server can really hold.

## Related
<!-- bite: eb2741b6-453f-44e7-9852-f51bfa677d56 -->

- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]]: backoff and jitter for ordinary requests.
- [[backend/07-auth/01-authentication-1/index|Authentication Flows]]: sessions and tokens.
- [[architecture/index|Architecture]]: thundering herds and retry storms in whole systems.

## About this lesson
<!-- bite: bfdaf335-113a-47ae-a7f9-827066b1d758 -->

- **Level:** advanced. Part 4 of 5 on real-time, in backend section 02.
- **Checked:** the delays 1, 2, 4, 8, 16, 30, 30 are asserted by the lab and by `scripts/diagrams/backend_networking.py`. The herd picture is a simulation with a fixed random seed (1,000 clients, full jitter over 1 second), not a measurement; it gives between 81 and 120 per 100 ms. "Full jitter" is the name used in the AWS Architecture Blog's "Exponential Backoff and Jitter".
