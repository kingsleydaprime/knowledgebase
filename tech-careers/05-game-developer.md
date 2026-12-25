---
id: d81a34a2-ff73-4d2d-9175-4dd48faadc47
---

# Game Developer

**A game developer is anyone who helps make a video game, but the job most people mean is the game programmer: the person who writes the code that makes the game run.**

## Before you start
<!-- bite: db665629-d050-416c-b233-6c5b951f5dba -->

You've read [[tech-careers/02-software-engineer|Software Engineer]].

After this lesson you will be able to:

- name the main jobs inside a game studio, and what a game programmer does all day;
- say what the latest industry survey shows about layoffs and AI, and what that means for you;
- list the skills the job needs, in order, with the vault's subjects for each;
- describe the portfolio that gets a game developer hired;
- say what the Nigerian games industry looks like.

## What a game developer is
<!-- bite: 93825fea-ec0c-4a9a-be64-98a3003ce401 -->

Many people get into tech because they loved games. Making games for a living is a real job, but it's a very different job from the rest of tech. What's it actually like? When Ada jumps, lands on a rooftop and a goat knocks her off, a programmer wrote the jump, the landing, the goat's behaviour and the collision between them.

A studio has many other jobs too: **designers** decide the rules and levels, **artists** draw characters and worlds, **animators** make them move, **sound designers** make them heard, **producers** keep it all on schedule, and **testers** (QA) break it before players do. In a small indie team, one person may do three of these.

## Think of it like this
<!-- bite: a655016d-18c2-4e0b-a484-e2f331a07f14 -->

Think of a film crew. The director decides the story, the actors perform, the camera crew films, and the editors cut it together. A game studio is the same kind of crew, and the programmers are the ones who build the camera, the lights and the stage, *and* make the whole thing react live to whatever the player does.

Where the picture stops working: a film is finished on release day. Many games are updated for years after, with patches, new levels and live events.

## Terms used in this lesson
<!-- bite: 411b7e65-d00e-47ef-b583-5ea48423b764 -->

1. **Engine**: A game engine (Unity, Unreal, Godot) is a ready-made toolkit that handles drawing, physics, sound and input, so a team can focus on its own game.
2. **Indie**: An indie studio is a small, independent team, often two to twenty people, that makes and often publishes its own games.
3. **AAA**: AAA ("triple-A") means the biggest, most expensive games, made by teams of hundreds.
4. **Crunch**: Crunch is a long stretch of forced overtime before a game's release.
5. **Shipping**: Shipping a game means releasing it to players, on a store like Steam, itch.io, Google Play or a console.

## 1. A normal day for a game programmer
<!-- bite: dac68fa8-1d07-42c3-9f96-cee532634e0f -->

![One normal day for a game programmer: stand-up, building a double jump with the designer, fixing playtest bugs, a performance pass, a team playtest](images/tc-game-day.svg)

1. **10:00, stand-up** with designers, artists and other programmers.
2. **10:30, build a feature**: the designer wants a double jump. Write it, tune the numbers until it *feels* right, show the designer.
3. **13:30, fix bugs** from yesterday's playtest: Ada falls through a roof tile at high speed (a collision bug; see [[game-development/08-collision-detection|collision detection]]).
4. **15:00, performance**: the market level drops below 60 frames a second on older phones. Find what's slow and fix it.
5. **16:30, playtest** the new build with the team.

## 1. A normal day: what it tells you
<!-- bite: ae39a2a7-106d-4025-b01d-568fb57d9545 -->

Most of the job is about **feel** and **speed**: does the jump feel good, does the game hold its frame rate. Those are judged by playing, not by reading code, which is why game programmers who also play critically are worth so much.

## 2. Where it's heading: a hard few years
<!-- bite: cfccc41b-f79e-44ba-881e-39b2f6d16af6 -->

GDC's 2026 *State of the Game Industry* survey asked more than 2,300 game professionals about their work:

![GDC 2026 State of the Game Industry: 28% of respondents were laid off in the past two years, 33% of US respondents](images/tc-gdc-layoffs.svg)

- **28%** said they'd been **laid off in the past two years**; among US respondents, **33%**: one in three.
- **Half** said their current or last employer had made layoffs in the past year: two-thirds at AAA studios, one-third at indies.

The cause is mostly money, not AI: studios hired heavily during the pandemic boom, games got very expensive to make, and many big releases didn't earn back their cost.

## 2. Where it's heading: AI in games
<!-- bite: feb8ca62-f9c1-447b-8386-679787963405 -->

![GDC State of the Game Industry: the share of game developers who think generative AI is hurting the industry rose from 18% in 2024 to 30% in 2025 and 52% in 2026](images/tc-gdc-ai.svg)

Game developers are more worried about AI than most of tech: **52%** now think generative AI is hurting the industry, up from 30% a year earlier and 18% the year before. Yet **36%** use AI tools in their own work, mostly for research and brainstorming.

What this means for you: the jobs are fewer and less secure than in the rest of software, and the people still getting hired are the ones with **finished, shipped games** to show.

## 2. Where it's heading: which engines to learn
<!-- bite: f8ff5bb3-577e-4a7b-a7aa-7a070ac07a24 -->

The same survey asked which engine people mainly use: **Unreal 42%**, **Unity 30%**. Godot is smaller but growing fast among indies, and it's free and open source.

You don't need all three. Learn the ideas once (they're the same in every engine), then one engine deeply. The vault's game development subjects are built exactly that way.

## 3. What you need to know
<!-- bite: b17bd0f6-6972-4306-a21e-04b0e128e585 -->

![The route through the vault for game development: fundamentals, the core 2D lessons, Rooftop Runner in one library, the 3D lessons, one engine deeply, then shipping small finished games](images/tc-game-route.svg)

Learn them in the order the picture shows; the next part lists each one with its subject.

## 3. What you need to know, in order
<!-- bite: 2822e727-8eb2-489a-b7ae-42f2e41e230a -->

1. [[programming-fundamentals/index|Programming Fundamentals]], [[git/index|Git]], and [[mathematics/index|Mathematics]] up to vectors and trigonometry.
2. [[game-development/index|Game Development]] core [[game-development/01-what-game-development-actually-is|lesson 01]] to [[game-development/19-shipping-a-game|lesson 19]]: the game loop, input, movement, collision, game feel, cameras, enemies, saving, shipping: everything a 2D game needs.
3. Build **Rooftop Runner** in one library: [[game-development/libraries/canvas-threejs/index|TypeScript and Canvas]], [[game-development/libraries/pygame/index|Pygame]] or [[game-development/libraries/raylib/index|raylib]].
4. Core [[game-development/20-space-and-transforms|lesson 20]] to [[game-development/31-getting-started|lesson 31]]: 3D space, the rendering pipeline, physics, game AI, multiplayer. With them, [[computer-graphics/index|Computer Graphics]] if you want to go deep on rendering.
5. **One engine deeply**: [[game-development/engines/godot/index|Godot]], [[game-development/engines/unity/index|Unity]] or [[game-development/engines/unreal/index|Unreal]].
6. [[dsa/index|Data Structures and Algorithms]] for interviews (pathfinding and the trees used to find collisions come up often).

## 4. How people get in
<!-- bite: 11966a52-73bc-4616-bf4f-4cc3c777efef -->

**Straight in**, usually through a portfolio of finished games, not a degree. Some come through QA testing, or through general software engineering ([[tech-careers/02-software-engineer|lesson 02]]) and then move across, which is a safer route while the games industry is shaky.

**The proof:** two or three **small, finished, shipped** games, playable in a browser on itch.io, rather than one huge unfinished one. At least one should:

1. feel good to play: tuned jump, feedback when you hit something (see [[game-development/10-game-feel|game feel]]);
2. hold its frame rate on an ordinary laptop or phone;
3. have a start screen, a win and a lose, and save progress;
4. come with a short write-up of one hard problem (a collision bug, a slow level) and how you fixed it.

## 4. How people get in: game jams
<!-- bite: 269183b3-f1f1-4562-a534-82798c4ad0a8 -->

**Game jams** (make a game in 48 hours, often on a theme) are the quickest way to finish games, meet other developers and get noticed. Global Game Jam and Ludum Dare run every year, and many itch.io jams run online.

The vault's [[game-development/projects|Game development projects]] and [[game-development/interview/index|Game development interview prep]] give you practice builds and the questions studios ask.

## 5. The Nigerian angle
<!-- bite: ecd474b6-8eb0-4fa4-b1b5-172cfe08e610 -->

**The industry is young but real.** Lagos studios such as **Maliyo Games** (*Okada Ride*, *Whot King*) and **Kucheza Gaming** build games rooted in Nigerian culture for players here and abroad. AFP reported in 2025 that Maliyo had grown from three to 36 staff in five years and runs its own training programme.

**Mobile first.** Most players here are on Android phones ([[tech-careers/04-mobile-developer|lesson 04]]), so most Nigerian studios build mobile games, usually in Unity. Making a game that runs on a cheap Android phone is a local superpower.

**The hard parts**: funding is scarce, and players here have often been unwilling to pay for games, so studios rely on ads, sponsors and foreign players. Many Nigerian game developers work remotely for studios abroad, or keep a general software job and make games on the side until a game takes off.

We haven't found a reliable source for Nigerian game developer salaries, so this lesson doesn't quote one.

## Common pitfalls
<!-- bite: 4e2a6d9a-453c-49e7-ad9c-5c3be57e0336 -->

1. **The dream game first.** A huge open-world game is never finished. Ship tiny games; the dream comes later.
2. **Engine-hopping.** Learn the ideas once, then one engine deeply. Switching every month resets you to zero.
3. **No backup plan.** One in three US respondents to GDC's survey had been laid off in two years. General programming skill ([[tech-careers/02-software-engineer|lesson 02]]) keeps you employed between games.
4. **Never testing on real players.** Watch someone else play. What's obvious to you isn't to them.

## Check your understanding
<!-- bite: 194ba2ad-1718-4a3c-a599-4f330ed68b24 -->

1. <!-- q: mcq id="a4494de9" -->
   In a game studio, who decides the rules and the levels?

   - [ ] the programmers
   - [x] the designers
   - [ ] the testers (QA)
   - [ ] the producers

   <details><summary>Answer</summary>

   The designers. Programmers build what the designers decide, testers break it, and producers keep the schedule.

   </details>

2. <!-- q: exact id="1e370b43" answer="28" accept="28%" -->
   GDC's 2026 survey of more than 2,300 game industry professionals asked whether they'd been laid off. 28% of all respondents and 33% of US respondents said yes. What percentage of all respondents had been laid off in the past two years?

   <details><summary>Answer</summary>

   28%.

   </details>

## Check your understanding: more questions
<!-- bite: b5af9e5d-1400-45fd-a011-a229dc71d767 -->

1. <!-- q: mcq id="10b01bf0" -->
   GDC asked game developers whether generative AI is hurting the industry. Yes: 18% in the 2024 report, 30% in 2025, 52% in 2026. What's the trend?

   - [ ] falling every year
   - [ ] about the same each year
   - [x] rising every year, to more than half
   - [ ] rose, then fell

   <details><summary>Answer</summary>

   Rising every year: from fewer than one in five to more than half in two years.

   </details>

2. <!-- q: open id="38b4c041" -->
   Why does this lesson say "two or three small, finished games" beat "one big unfinished game" in a portfolio?

   <details><summary>Answer</summary>

   Finishing is the hard, rare skill: a shipped game shows you can handle menus, saving, performance, bugs and release, not just the fun first part. An unfinished game shows none of that.

   </details>

3. <!-- q: open id="acbccf9b" -->
   Most Nigerian game studios build mobile games, usually in Unity. Using [[tech-careers/04-mobile-developer|lesson 04]], give one reason.

   <details><summary>Answer</summary>

   Most players in Nigeria are on Android phones (about 84% of mobile web traffic), not consoles or gaming PCs, so mobile is where the players are.

   </details>

## Check your understanding: last question
<!-- bite: fc7492c6-72b5-4a01-ad27-30bbbacc9b8a -->

1. <!-- q: open id="aff59e98" -->
   GDC found 52% of game developers think generative AI is hurting the industry, but the layoffs were mostly about something else. What?

   <details><summary>Answer</summary>

   Money: studios over-hired during the pandemic boom, games became very expensive to make, and many big releases didn't earn back their cost.

   </details>

## Before moving on
<!-- bite: d9c44d2a-dc9f-4730-99df-ad914ecf8c10 -->

You can name the jobs in a studio, describe a game programmer's day, explain what the GDC survey shows about layoffs and AI, list the route through the vault's game development subjects, and describe a portfolio that gets you hired.

**Next:** [[tech-careers/06-data-scientist|Data Scientist]]: the first of the data and AI jobs, turning a company's data into decisions.

## About this lesson
<!-- bite: 7c538ce6-8027-49dd-9838-fc5c2f0d0c33 -->

- **Level:** beginner. Part of [[tech-careers/index|Tech Careers]].
- **Sources:** GDC, [*2026 State of the Game Industry*](https://gdconf.com/article/gdc-2026-state-of-the-game-industry-reveals-impact-of-layoffs-generative-ai-and-more/) (more than 2,300 respondents; 28% laid off in the past two years, 33% in the US; half say their employer made layoffs in the past 12 months, two-thirds at AAA and one-third at indies; 52% think generative AI is having a negative impact, up from 30% and 18%; 36% use generative AI at work; primary engine Unreal 42%, Unity 30%). AFP, [*Nigeria's gaming studios weave quests in native culture*](https://www.channelstv.com/2025/01/29/nigerias-gaming-studios-weave-quests-in-native-culture/), via Channels TV, 29 January 2025 (Maliyo's growth and games). Checked 2026-12-09.
- **Not checked:** Nigerian salary figures; none quoted. The reasons for the layoffs (over-hiring, rising costs) are the common explanation across industry coverage, not a GDC figure.
- **Pictures:** made by `scripts/diagrams/careers.py`.
- **Written:** 2026-12-09. Reported, not lived.
