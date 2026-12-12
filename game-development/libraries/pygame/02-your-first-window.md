---
id: 5847c756-598b-4177-b169-3fce5b46ff3c
---

# Your First Window

**Pygame is a library that opens a window for you and lets you draw on it with code, one frame at a time.** Everything is installed. Now we open a 640 × 352 window, paint the sky, draw one rooftop strip along the bottom, and put Ada on it as a blue box. Nothing moves yet — that is the next two lessons.

## Before you start
<!-- bite: f9073615-0f6a-4a10-972a-b4261e471431 -->

You have the project from [[game-development/libraries/pygame/01-installing-python-and-pygame|Installing Python and Pygame]]: the `rooftop-runner` folder, its `.venv` environment with `pygame-ce` installed, and a terminal with the environment activated.

After this lesson you will be able to:

- open a Pygame window of an exact size and title it;
- draw filled rectangles at pixel positions, and say where a rectangle's corners are;
- explain why the window needs an event loop even when nothing moves, and show the picture on screen with `flip()`.

## Where we stopped
<!-- bite: 5929f8b6-e41b-4c5c-a923-11c595864363 -->

[[game-development/libraries/pygame/01-installing-python-and-pygame|Lesson 01]] left an environment, not a game: no code files yet, and Pygame's own aliens example running as the check that everything works.

## The screen is a surface you paint on
<!-- bite: 69888bf7-ad00-4dab-8a0f-d98a9bf56eec -->

`pygame.display.set_mode((640, 352))` makes the window and hands you back the thing you draw on: a **Surface**, a grid of pixels held in memory. Painting on the Surface changes memory, not the screen. The screen only changes when you call `pygame.display.flip()`, which swaps the Surface you painted into the window. That is why every frame in every Pygame game ends with drawing, then `flip()`.

Coordinates work the way they do on every screen in this course: $(0, 0)$ is the **top-left** corner, $x$ grows to the right and $y$ grows **downwards**. A rectangle written as `(x, y, w, h)` starts at its top-left corner and stretches $w$ pixels right and $h$ pixels down:

![2D screen coordinates: x grows to the right, y grows downwards from the top-left corner, so the point at 100, 200 is in the lower left](../../images/gd-canvas-coords.svg)

So Ada's box at `(100, 200, 20, 28)` covers $x = 100$ to $120$ and $y = 200$ to $228$. Falling means $y$ getting **bigger**. The core lesson [[game-development/01-what-game-development-actually-is|01 — What Game Development Actually Is]] explains why screens work this way.

One more piece before code: the window is not a picture, it is a program the operating system expects you to talk to. The close button, key presses and resizes arrive as **events** in a queue. If you never read the queue, the OS decides your window has frozen and offers to kill it. So even a still picture needs a loop that reads events every iteration, draws, and flips.

## Terms used in this lesson
<!-- bite: 591e9063-f21f-46ff-9f86-f14eddbbeb39 -->

1. **Surface**: A Surface is a grid of pixels in memory that you can draw on. The window's Surface is the one `set_mode` returns, and every `pygame.draw` call paints onto a Surface.
2. **Rect**: A Rect is the rectangle `(x, y, w, h)` — a top-left corner and a size. `pygame.draw.rect` takes one, and later lessons will keep Ada's position in actual `Rect` objects.
3. **Event**: An event is one thing that happened: the close button was clicked (`pygame.QUIT`), a key went down (`pygame.KEYDOWN`), the window lost focus. Events wait in a queue until `pygame.event.get()` reads them.
4. **Flip**: Flipping is showing the Surface you just painted. Until `flip()` runs, the player sees the previous frame, or nothing.

## Step 1: the first program
<!-- bite: d3fc4591-f266-4d7c-b01e-221aad4909e7 -->

Make `main.py` in the project folder:

```python
import pygame

WIDTH, HEIGHT = 640, 352
SKY = (125, 211, 252)      # light blue
ROOF = (180, 83, 9)        # rooftop brown
ADA = (37, 99, 235)        # Ada's blue, for now a box


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Rooftop Runner")

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill(SKY)
        pygame.draw.rect(screen, ROOF, (0, 288, WIDTH, 64))
        pygame.draw.rect(screen, ADA, (100, 200, 20, 28))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
```

Read it against the ideas above:

- `pygame.init()` starts the parts of Pygame we use — display, events, sound. Call it before anything else Pygame.
- `set_mode((640, 352))` is 20 tiles of 32 px across and 11 down, the same size every Rooftop Runner in this vault uses, so the level file and the numbers from the core lessons fit unchanged.
- `screen.fill(SKY)` paints every pixel. It runs first each frame because it wipes the last frame away: whatever we draw after it lands on a clean sky. Drawing order is painting order.
- The rooftop strip is `(0, 288, 640, 64)`: its top edge is at $y = 288$, and $288 + 64 = 352$, so it ends exactly at the bottom of the window.
- `pygame.quit()` at the end closes the window cleanly when the loop exits.
- The `if __name__ == "__main__":` guard means other files can import `main` without a window opening. You will not need that yet, but it is the shape every lesson from here keeps.

## Step 2: run it
<!-- bite: 482bc872-b9eb-4fc2-9636-f7e0753aeb6f -->

With the environment activated, from the project folder:

```bash
python main.py
```

(On Windows, `py main.py` if `python` is not the launcher.)

**Done when** a 640 × 352 window titled "Rooftop Runner" opens showing a light-blue sky, a brown strip along the bottom, and a small blue box floating a little left of centre — and clicking the window's close button shuts the program down cleanly, back at your terminal prompt.

## Your project so far
<!-- bite: c5829c7c-ca63-401a-9939-cb24c2e05703 -->

```text
rooftop-runner/
├── .venv/
├── .gitignore          .venv/
├── requirements.txt    pygame-ce==2.5.2
└── main.py             opens the window, draws one still frame, waits for the close button
```

Nothing moves yet: we drew one frame and repaint it forever. A game draws a new frame about 60 times a second, and Ada should move between them — next lesson.

## Common pitfalls
<!-- bite: f9be6508-cef3-4842-b4b0-d7fc133fef87 -->

1. **Forgetting `flip()`.** The window opens grey or frozen on its first paint. You drew on a Surface in memory; nothing reaches the screen until you flip.
2. **Forgetting the event loop.** The window shows "not responding" and the close button does nothing, because the OS events pile up unread. The loop must call `pygame.event.get()` every frame even when the game is paused.
3. **Reading $y$ as "up".** Ada at $y = 200$ in a 352-high window is in the lower half, because $y$ grows downwards. "Move up" means subtracting from $y$.
4. **Drawing Ada before the sky.** The sky is a full-screen fill; drawn after Ada it paints straight over her. Background first, character last, every frame.

## Check your understanding
<!-- bite: 1ac8acba-0d68-4e1a-a1c3-a5a45f892173 -->

1. <!-- q: exact id="463a80f4" answer="120,228" accept="(120,228)|(120, 228)" -->
   Ada is drawn with `pygame.draw.rect(screen, ADA, (100, 200, 20, 28))`. What is the bottom-right corner of the box, as $(x, y)$?

   <details><summary>Answer</summary>

   Bottom-right is top-left plus size: $(100 + 20,\ 200 + 28) = (120, 228)$.

   </details>

2. <!-- q: exact id="d79ffb20" answer="352" -->
   The rooftop strip is drawn at `(0, 288, 640, 64)`. At what $y$ is its bottom edge?

   <details><summary>Answer</summary>

   $288 + 64 = 352$, the bottom edge of the 352-high window. The strip fills from $y = 288$ to the last pixel row.

   </details>

3. <!-- q: open id="0b6819ad" -->
   Nothing moves in this lesson, so why can the loop not just draw once and sleep forever? What does the event loop protect, in your own words?

   <details><summary>Answer</summary>

   Model answer: the window belongs to the operating system, which delivers events like the close click into a queue and expects the program to keep reading it. If the program sleeps without reading, the queue fills, the OS marks the window not responding, and the close button stops working. The loop reads events, repaints, and flips, so the window stays alive and closable.

   </details>

## Before moving on
<!-- bite: 10fdb86e-0026-4168-a2d0-c514e9af2646 -->

You're done when the window opens, shows sky, rooftop and Ada's box, closes from its close button, and you can say which corner $(0, 0)$ is and why you flip.

**Next:** [[game-development/libraries/pygame/03-the-game-loop-1|The Game Loop 1: Frames and Delta Time]]. One repainted frame is a picture; a game is a new picture every 1/60 of a second, with Ada moving between them at a speed that does not depend on the screen.

## About this lesson
<!-- bite: 45da910c-e3f0-4ec5-9f3b-a57f9ceb058f -->

- **Not run yet:** written from memory of pygame-ce 2.5 and not run, so what you should see is what it should show. Listed in labs/README.md, "Labs not run yet".
- **Level:** beginner. Lesson 02 of [[game-development/libraries/pygame/index|Pygame]].
- **Written:** 2026-12-12.
