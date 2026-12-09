---
id: 02743c98-536e-4fe4-9142-8fe77e51332c
---

# Multiplayer and Networking

Ada is in Lagos and her friend is in Abuja, playing Market Maze together. A message between them takes 50 ms each way. So whose screen shows where the goat really is?

## Before you start
<!-- bite: 2a6cb570-f2ac-4e23-bf1f-7bd6944a7d3e -->

You've done [[game-development/04-the-fixed-timestep|The Fixed Timestep]]. [[networking/index|Networking]] explains packets, TCP and UDP if you want the full picture.

After this lesson you will be able to:

- say why no two players ever see the same moment;
- explain client-server authority and why the client can't be trusted;
- walk through client-side prediction, server reconciliation and interpolation with numbers;
- say why games send state over UDP and how they keep it small.

## What multiplayer networking is
<!-- bite: 03fbd1c6-825c-4eac-a933-b21da4cf2874 -->

**Multiplayer networking** is the code that lets players on different computers share one game. The hard part isn't sending the data; it's that data takes time to travel. At 50 ms each way, everything you hear about other players is at least 50 ms old. **No two players ever share the same "now"**, and every technique in this lesson is a way of hiding that.

## Think of it like this
<!-- bite: 38c66d84-654c-45a1-8bd3-f85723a31967 -->

Think of watching a football match on two phones, one on a live stream and one on a stream a few seconds behind. Your friend cheers at a goal you haven't seen yet. Both streams are "the match"; neither is the present. Now imagine both of you can also *kick the ball*. That's multiplayer.

Where the picture stops working: a stream delay is seconds and the same for everyone. Game delays are tens of milliseconds and different for every player.

## Terms used in this lesson
<!-- bite: d28f9ea0-c170-4cdd-b7cd-08f6a7ba029b -->

1. **Latency**: Latency is how long a message takes to get from one computer to another. **Round-trip time (RTT)** is there and back.
2. **Server**: The server is the one computer that runs the real game. Its version is the truth.
3. **Client**: A client is a player's computer. It sends input and shows the game.
4. **Snapshot**: A snapshot is the server's message saying where everything is at one moment.
5. **UDP**: UDP (User Datagram Protocol) sends packets with no promise they arrive or arrive in order, and no waiting.
6. **TCP**: TCP (Transmission Control Protocol) promises every packet arrives, in order, and waits for a lost one before giving you anything after it.

## 1. Who is in charge
<!-- bite: cd064f36-43af-483f-8d73-ad44070ce3a9 -->

**Peer-to-peer**: every computer runs the game and they tell each other what happened. No server to pay for, but nothing decides who's right, so cheating is trivial.

**Client-server**: one server runs the real game. Clients send only their **input** ("W held, jump pressed") and get back snapshots. It costs a server, and every action needs a round trip, but there's one truth.

**Never trust the client.** A client that reports its own position can report standing beside the exit with every item collected. The server takes input and decides. This is the same rule as checking every form on a website ([[cybersecurity/04-web-security/01-input-validation-and-output-encoding/index|Input Validation]]).

## 2. Three clocks
<!-- bite: ef27f7f3-01e0-49b4-b05a-59e5ea8b0d89 -->

![Three clocks: your own character is drawn now (predicted), the server is 50 ms behind, and other players are drawn 100 ms in the past](images/gd3-netcode-times.svg)

With 50 ms each way (RTT 100 ms), a client lives with three different moments:

1. **Your own character, drawn now.** You can't wait 100 ms for every step: the controls would feel like mud.
2. **The server's latest snapshot**, which left the server 50 ms ago.
3. **Other players, drawn about 100 ms in the past**, so there are always two snapshots to blend between.

## 3. Prediction and reconciliation
<!-- bite: 5ad1b88b-c935-4442-bc9a-eb781b1de2b9 -->

**Client-side prediction.** When you press W, your client moves Ada at once, running the same movement code the server will run. It also numbers each input and keeps a copy.

**Server reconciliation.** Snapshots come back saying "after your input number $n$, Ada was here". The client throws away inputs up to $n$, puts Ada where the server says, and **replays** the inputs after $n$ on top.

**Example.** Ada walks at 4 m/s, $4/60 = 0.0667$ m a step along x. The client has sent inputs 1 to 5 and shows Ada at $5 \times 0.0667 = 0.3333$. A snapshot arrives: "after input 2, x = 0.1333". The client sets x = 0.1333 and replays inputs 3, 4, 5: 0.1333 + 3 × 0.0667 = **0.3333**. Prediction was right; nothing moves on screen.

If a goat had blocked her on the server, the snapshot would say something different, the replay would land somewhere else, and Ada would jump there. That jump is **rubber-banding**. It only works if the movement code gives the same answer on both machines: the reason for [[game-development/04-the-fixed-timestep|the fixed timestep]].

## 4. Interpolation and lag compensation
<!-- bite: 5d696628-fa73-4601-9520-72bfb9122294 -->

**Interpolation.** Snapshots come 20 times a second: one every 1000 / 20 = 50 ms. Drawing the other player at each snapshot would jerk 20 times a second. So the client draws them 100 ms in the past, which is two snapshots back, and blends smoothly between the two snapshots either side of that moment. Smooth, at the cost of being 100 ms behind.

**Lag compensation.** If you throw a tomato at your friend, you aimed at where your screen showed them, 100 ms ago. The server rewinds your friend to where your screen showed them at that moment and checks the hit there. That's why players sometimes get hit just after ducking behind a stall: on the thrower's screen, they hadn't ducked yet.

## 5. UDP, and keeping it small
<!-- bite: 22859b94-4766-49ec-a26b-e9cd0eaf160b -->

TCP waits for any lost packet before giving you the ones after it. In a game, a position from 100 ms ago is worthless once a newer one has arrived, so waiting for it only delays the fresh ones. Games send state over **UDP** and add only what they need: numbering, and resending only the messages that matter ("you collected the yam"), not every position. The same reasoning built [[networking/13-quic-and-modern-transport|QUIC]].

**Example.** 10 players, 20 snapshots a second, each position 3 numbers of 4 bytes: 10 × 20 × 3 × 4 = **2,400 bytes a second** per client. Positions don't need full precision: storing each in 2 bytes halves it to **1,200**. Sending only what changed since the last acknowledged snapshot cuts it further, and not sending what a player can't see also stops cheats from reading it.

**Lockstep**, the other design: send only inputs, and every computer runs the whole game identically. Strategy games with thousands of units use it. Any tiny difference between machines, even in how floating-point maths rounds, splits the games apart for good.

## Common pitfalls
<!-- bite: 64bd1d24-72de-41d8-8693-e29fee9f002b -->

1. **Making your first game multiplayer.** It doubles the difficulty of everything. Finish a single-player game first.
2. **Trusting the client.** Anything the client decides, a cheater decides.
3. **Movement code that differs between client and server.** Reconciliation then corrects every step and the character shakes.
4. **Sending positions over TCP.** One lost packet freezes everything behind it.

## Check your understanding
<!-- bite: c0cf96cf-130a-4069-a87f-db2ded216152 -->

1. <!-- q: exact id="f33b1dcc" answer="160" -->
   A message takes 80 ms each way. What is the round-trip time in ms?

   <details><summary>Answer</summary>

   80 × 2 = 160 ms.

   </details>

2. <!-- q: mcq id="1b388945" -->
   The client reports "I collected the rice". What should the server do?

   - [ ] accept it; the client knows best
   - [x] check it against its own game: was Ada at the rice?
   - [ ] ask the other players
   - [ ] ignore all item pick-ups

   <details><summary>Answer</summary>

   The server is the truth and never trusts the client. Better still, the client sends only input and the server decides the pick-up itself.

   </details>

3. <!-- q: open id="8e430334" -->
   Why are other players drawn about 100 ms in the past instead of at the latest snapshot?

   <details><summary>Answer</summary>

   Snapshots arrive in steps (say every 50 ms). Drawing 100 ms back means there are always two snapshots on either side of the moment being drawn, so the client can blend smoothly between them instead of jumping at each one.

   </details>

## Check your understanding: worked problems
<!-- bite: d5029837-26bd-40c4-ba38-0e7c11b20cf8 -->

1. <!-- q: exact id="a4a7868a" answer="100" -->
   The server sends 10 snapshots a second. How many ms apart are they?

   <details><summary>Answer</summary>

   1000 / 10 = 100 ms.

   </details>

2. <!-- q: exact id="2db39a5c" answer="0.2" tolerance="0.001" -->
   A snapshot says Ada was at x = 0 after input 7. The client has also sent inputs 8, 9 and 10, each moving 4/60 m along x. Where does it show Ada after replaying?

   <details><summary>Answer</summary>

   0 + 3 × 0.0667 = 0.2 m.

   </details>

3. <!-- q: exact id="5451880b" answer="2880" accept="2,880" -->
   8 players, 30 snapshots a second, each position 3 numbers of 4 bytes. How many bytes a second is that per client?

   <details><summary>Answer</summary>

   8 × 30 × 3 × 4 = 2,880.

   </details>

## Before moving on
<!-- bite: 567787e2-4c18-4cfc-a63e-e0bf7c8ec569 -->

You can explain authority, prediction, reconciliation, interpolation and lag compensation with numbers, and say why games use UDP.

**Next:** [[game-development/30-tools-and-production|Tools and Production]]. Most of a big game isn't code. How do the art, the levels and the people get made into one game?

## About this lesson
<!-- bite: 921b8f74-9321-463f-8999-d0904465822f -->

- **Level:** advanced. Core lesson 29 of [[game-development/index|Game Development]]. Market Maze stays single-player; this lesson has no build step.
- **Rewritten:** 2026-12-09, from the August 2026 note (note 06, then 28).
- **Checked:** the replay (0.1333 to 0.3333), the snapshot spacing and the byte counts are asserted by `scripts/diagrams/gamedev3d.py`.
- **Source:** Valve's *Source Multiplayer Networking* and Gabriel Gambetta's *Fast-Paced Multiplayer*, both free online and the best further reading.
