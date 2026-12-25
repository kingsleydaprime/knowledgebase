---
id: 7b5ea37c-d0b2-457a-92c7-195e30f8808e
---

# Graphics Systems and Display Hardware

**Before we draw anything, we need to know what we’re drawing on.**

## What display hardware is
<!-- bite: 74cc2562-c350-4338-9e6c-7400118c21e8 -->

We’ve already said that computer graphics is about drawing on a screen…

Remember the feedback loop from [[computer-graphics/01-introduction-to-computer-graphics|lesson 1]]? The screen is the computer’s half of it.

### CRT

The video monitor is the primary output device of a graphics system. The classic monitor uses a cathode ray tube (CRT). Today’s screens are LCD or LED, but the same ideas carry over: pixels, a frame buffer, and refreshing.

## How a CRT works
<!-- bite: 0c33389f-c8da-4be1-904d-55fd660a336c -->

1. An electron gun fires a beam of electrons (the cathode ray)
2. The beam passes through focusing and deflection systems, which aim it at specific positions on the phosphor-coated screen.
3. Where the beam hits, the phosphor glows, giving a small spot of light.
4. The glow fades very quickly, so the picture must be redrawn again and again. That is refreshing.


## Seeing inside a CRT
<!-- bite: eb12105e-d0a4-40e4-85f4-a9cfc48b3bf9 -->

This is the tube cut open from the side. The numbers match the four steps above. ① On the left, the electron gun: the heater warms the cathode until it gives off electrons, the control grid sets how many get through (how bright the spot is), and the accelerating anode speeds them up. ② The focusing system squeezes them into a thin beam, and the two pairs of deflection plates bend it. ③ Where the beam lands on the phosphor coating, a spot glows.

![Side view of a cathode ray tube. On the left in the narrow neck, the electron gun: heater, cathode, control grid and accelerating anode. Then the focusing system, the vertical deflection plates and the horizontal deflection plates. The beam bends and hits the phosphor-coated screen on the right, where a spot glows.](images/crt-cross-section.svg)

## Seeing how the beam is aimed
<!-- bite: b7495966-3c6d-41d6-8638-a4000cfe7346 -->

Now look at the screen from the front. The horizontal deflection plates push the beam left or right (blue arrow), and the vertical deflection plates push it up or down (orange arrow). Set both, and the spot lands exactly where you want it. Raster scan and random scan are two different plans for where to send it next.

![The CRT screen seen from the front. The horizontal deflection plates move the beam left or right, the vertical deflection plates move it up or down, and together they land the spot at any point on the screen.](images/crt-aiming.svg)

## Ways of drawing a picture: raster scan
<!-- bite: 71cffd38-3008-40fa-9fdd-023256c47bf6 -->

There are two ways of drawing pictures on a screen.

1. **Raster scan:** The beam sweeps the whole screen, one row at a time, top to bottom. As it moves along a row, its intensity is switched on and off to make a pattern of lit spots.
    - The picture is stored in the frame buffer (also called the refresh buffer): an intensity value for every screen point
    - Each screen point is a pixel
    - After each row the beam returns to the start of the next row (horizontal retrace). After the last row it returns to the top (vertical retrace). The beam is off during a retrace.

## Seeing the raster beam's path
<!-- bite: 15251ae5-6371-4bbb-a2e7-6b86004203e8 -->

Follow the beam on a screen with 8 scan lines. It starts at the top left, sweeps line 1 with the beam on (blue), then switches off and jumps back to the start of line 2 (grey dashed: horizontal retrace). After line 8 it switches off and goes all the way back to the top left (orange: vertical retrace). That one full pass is one frame.

![Raster scan beam path on a screen of 8 scan lines: the beam sweeps each line left to right with the beam on, returns to the start of the next line with the beam off (horizontal retrace), and after the last line returns from the bottom right to the top left with the beam off (vertical retrace).](images/raster-scan-beam-path.svg)

## Seeing the frame buffer drive the screen
<!-- bite: 53c69bca-4b8e-4ec9-9a1d-536272766763 -->

Where does the beam learn which spots to light? From the frame buffer. On the left, memory holds a 1 or 0 for every pixel, and together they make a triangle. The video controller reads that memory one row at a time, in the same order the beam scans. Look at the orange row: row 4 in memory is 0001111000, so on screen the beam paints row 4 with three pixels off, four on and three off.

![Raster scan from memory to screen. The frame buffer holds a 1 or 0 for each of 10 by 8 pixels, making a triangle. The video controller reads row 4 left to right, and the beam paints that row of the screen, on for each 1 and off for each 0.](images/raster-scan-frame-buffer.svg)

## Seeing one scan line as the beam's on and off
<!-- bite: 3f3f5973-5c2e-4b31-8e83-b913e336224c -->

Zoom in on that one row. The beam moves across at a steady speed and never stops. What changes is its intensity: off for the three 0s, on for the four 1s, off for the last three 0s, and still off during the retrace to the next row. This is what "its intensity is switched on and off to make a pattern of lit spots" means.

![Row 4 of the frame buffer, 0001111000, and below it the beam intensity over time as it sweeps that row: off for the first three pixels, on for four, off for three, then off during the horizontal retrace.](images/raster-scan-one-line.svg)

## Way 2: random scan (vector scan)
<!-- bite: 81c362cb-e92d-49c1-984f-b9ea60bc9633 -->

2. **Random scan (vector scan).** The beam goes only where the picture is. It is also called a vector display, stroke-writing display or calligraphic display.
    - The picture is stored as a list of line-drawing commands in the display file (refresh display file).
    - The system cycles through the list and draws each line in turn.
    - It can redraw 30 to 60 times a second


## Seeing the display file
<!-- bite: c630142e-3d0f-4402-9784-2f1a396c59c6 -->

Here the picture is a house with a window. Look at the display file on the left: it is not pixels, it is a list of commands. MOVE sends the beam somewhere with the beam off; LINE draws a line from where the beam is to a new point with the beam on. The display processor reads one command at a time, and on the screen each line carries the number of the command that drew it. Command 12 jumps back to command 1, so the whole house is drawn again and again: that is how random scan refreshes.

![Random scan: the display file lists commands to draw a house with a window: MOVE with the beam off, then LINE commands with the beam on, then JUMP back to the first command. The display processor reads them one at a time and the beam traces each line in that order.](images/random-scan-display-file.svg)

## Raster scan vs random scan
<!-- bite: a79fa673-c4fc-45b6-be2a-a58e3f524c69 -->

| | Raster scan | Random scan |
|---|---|---|
| **Stored** | Intensity for every pixel | List of line commands |
| **Beam** | Sweeps whole screen | Follows only the lines |
| **Good at** | Filled areas, colour, shading, realistic images | Sharp, smooth lines |
| **Weak at** | Jagged lines (staircase effect) | Filled areas, shading; many lines means slow cycle and flicker |
| **Used today** | Almost every screen | Old vector and CAD displays |

Remember this one: because raster screens are grids, a diagonal line has to be approximated with pixels. That is exactly why DDA and Bresenham exist, and we’ll reach them soon.

## Seeing the two ways of scanning
<!-- bite: 6b8ad079-fd4b-4f8e-b58b-f94ffe8d9379 -->

On the left the beam sweeps every row, whether or not anything is drawn there, and switches off for each retrace. On the right it only travels along the triangle’s three lines.

![Two screens drawing the same triangle: raster scan sweeps every row left to right with dashed retraces between rows; random scan moves the beam only along the three edges of the triangle.](images/raster-vs-random-scan.svg)

## RASTER BASICS
<!-- bite: 039af8fa-6455-4ce8-85f0-2f91b0a56d29 -->

Things we should know…

1. The screen is a 2D array of pixels. In OpenGL the origin (0,0) is the lower-left corner. Upper-left is another common convention.
2. With $N$ bits per pixel, a pixel can show $2^N$ intensities of colors.
3. In greyscale, there’s only one byte per pixel. 1 byte = 8 bits. So total intensities of colors is $2^8 = 256$ shades. For colour, it’s 3 bytes per pixel (RGB). That is $2^{24}$ shades
4. Two primitive (most basic) operations: setpixel(x,y,color): go to the pixel at column x, row y, and put this color there. This is the write operation. getpixel(x,y): look at the pixel at (x,y) and tell me what color it is right now. This is the read operation
5. Scan conversion is turning lines, circles and polygons into pixels. It is usually an approximation, because the grid is discrete.

## Refresh rate
<!-- bite: 7df7517f-6cca-459e-9299-7abe0bde7666 -->

**Why refreshing is needed on a CRT:** the phosphor glows only briefly. Unless each spot is redrawn again and again, the picture fades and flickers. **Redrawn fast enough — roughly 50–60 times a second or more — the eye sees a steady image.**

**Raster scan:** every cycle, the hardware reads the *entire* frame buffer and paints it, even if nothing changed. **The pixel rate is pixels per frame times the refresh rate**: $1920 \times 1080 \times 60 \approx 124$ million pixels per second.

**Random scan:** every cycle redraws every line. **More lines means a longer cycle, so the refresh rate drops and the picture flickers** — which is why random scan cannot handle complex pictures.


## Seeing why a CRT must refresh
<!-- bite: 02e39a1c-4e5f-4c44-97c2-b304f56a704e -->

This graph follows one phosphor spot for 100 ms. Each time the beam passes, the spot flares bright, then fades. At the top it is redrawn 60 times a second, every 16.7 ms, so it is relit before the eye notices the fade. At the bottom it is redrawn only 20 times a second, every 50 ms, and the long dark gaps show up as flicker.

![How bright one phosphor spot is over 100 milliseconds. Redrawn 60 times a second it is lit again every 16.7 ms and the eye sees a steady picture; redrawn 20 times a second there are 50 ms gaps where it has faded to dark, and the eye sees flicker.](images/crt-glow-refresh.svg)

## Seeing why many lines make random scan flicker
<!-- bite: 1cffc8d9-8f72-4584-ad92-ced6ef3e72d4 -->

Say each line takes 20 µs to draw (an example figure). A refresh cycle draws every line, so the refreshes per second are $1 \div (\text{lines} \times 20\ \mu\text{s})$. With 500 lines that is 100 Hz, with 1,000 lines 50 Hz, and with 2,000 lines only 25 Hz: down in the red band, where the picture flickers. Double the lines and you halve the refresh rate.

![Random scan refresh rate against the number of lines, if each line takes 20 microseconds: 500 lines refresh 100 times a second, 1000 lines 50 times, 2000 lines only 25 times; below about 50 Hz the picture flickers.](images/random-scan-flicker.svg)

## Interlaced scan, and modern screens
<!-- bite: 58d06246-80fd-4a22-9751-5333521854f3 -->

**Interlaced versus non-interlaced.** Older CRTs and TVs drew odd lines on one pass and even lines on the next, so two passes make one frame. That reduces visible flicker without sending the whole picture each pass. **Non-interlaced (progressive)** scan draws every line in order on every pass.

**Modern LCD and LED panels** have no beam and no fading phosphor: a pixel holds its state until changed. **Refresh rate now means how often the panel can update what it shows.** Common values: 60, 120, 144, 240 Hz.

**The time between refreshes is 1000 divided by the refresh rate, in milliseconds.**

| Refresh rate | 30 Hz | 60 Hz | 120 Hz | 144 Hz | 240 Hz |
|---|---|---|---|---|---|
| Time between refreshes | 33.3 ms | 16.7 ms | 8.3 ms | 6.9 ms | 4.2 ms |


## Seeing interlaced scan
<!-- bite: 021c393a-d8d4-46c2-baf7-6143cf27bd7e -->

On a 10-line screen, pass 1 draws only the odd lines (blue) and pass 2 only the even lines (orange). Look at the grey retraces: each pass jumps down two lines at a time. Put the two passes together and you get one full frame.

![Interlaced scan on a 10-line screen: pass 1 draws the odd lines 1, 3, 5, 7, 9; pass 2 draws the even lines 2, 4, 6, 8, 10; the two passes together make one full frame.](images/raster-interlaced.svg)

## Refresh rate is not frame rate
<!-- bite: b55eca69-578e-4c71-a5b4-dc9781f062a1 -->

- **Refresh rate** (Hz) is what the *display* can do.
- **Frame rate** (FPS) is what the *computer* produces.
- A 60 Hz screen shows at most 60 different pictures a second. **Render 120 FPS on it and the extra frames are never all shown; render 30 FPS and each picture is shown for two refreshes.**

## Double buffering and tearing
<!-- bite: 9aac6459-7f29-443d-9529-6cb6037a5564 -->

If the program writes into the frame buffer *while* the display is reading it, the screen can show the top of the old picture and the bottom of the new one — **tearing**. **The fix is double buffering:** draw the next frame into a hidden **back buffer**, then swap it with the **front buffer** (the one on screen), ideally during vertical retrace — **V-sync**. OpenGL programs commonly use double buffering. → [[computer-graphics/32-the-gpu-graphics-pipeline|The GPU pipeline]] for the modern swap chain.

> **Back to interactive computing.** The delay between your action and the picture changing (latency) depends partly on refresh rate: at most one new picture every 16.7 ms at 60 Hz, every 6.9 ms at 144 Hz. **A low refresh rate makes dragging and drawing feel laggy, which breaks the feedback loop.**

## Seeing tearing
<!-- bite: fcedc7f8-404c-42d4-b0e7-022f1711dd9d -->

In frame 1 the post is on the left; in frame 2 it has moved right. The display reads the buffer from top to bottom. The program wrote frame 2 when the display was halfway down, so the top half on screen still comes from frame 1 and the bottom half from frame 2. The post looks cut in two along the red line: that cut is the tear.

![Tearing: frame 1 has a post on the left, frame 2 has it on the right. The program wrote frame 2 while the display was halfway down, so the screen shows the top of frame 1 and the bottom of frame 2, split at a red tear line.](images/tearing.svg)

## Seeing double buffering
<!-- bite: dcbb639c-db28-4f7d-9e17-ab71d3f6af0a -->

The program only ever draws into the hidden back buffer. The display only ever reads the front buffer. At vertical retrace they swap places, so a half-drawn frame is never on screen.

![The program draws into the back buffer while the display reads the front buffer; the two buffers swap at V-sync.](images/double-buffering.svg)

## Bitmap and vector graphics
<!-- bite: 2aeda7b3-a10f-4fe2-aa93-1df283a9e616 -->

**A bitmap is not an algorithm — it is a way of *storing* an image**, and it is the opposite of vector graphics.

**Bitmap (raster) graphics** store the picture as a grid, with a colour (for example RGB values) for every pixel. Used for photographs. **The frame buffer is a bitmap.**

**Vector graphics** store the *shapes* — lines, curves, polygons, with their coordinates, colours and widths — and draw the picture from those instructions. **Random-scan displays worked this way.**

## Bitmap vs vector
<!-- bite: 1d3d7685-0134-4cb0-a699-3e012a57c752 -->

| | Bitmap (raster) | Vector |
|---|---|---|
| Stored as | Grid of pixel colours | List of shapes and coordinates |
| Resizing | Enlarging goes blurry or blocky | Scales cleanly to any size |
| File size | Grows with $W \times H \times$ bpp | Grows with number of shapes |
| Best for | Photographs, realistic images | Logos, diagrams, fonts, technical drawings |
| Formats | BMP, PNG, JPEG | SVG; the shapes inside PDF files |

## Disadvantages of bitmaps
<!-- bite: 968e5432-481c-4a2a-9d8b-34e07ec0aa11 -->

1. **They cannot be resized without losing quality.** Enlarging either magnifies pixels into blocks or forces the computer to guess new values (interpolation), which looks blurry. Shrinking throws detail away.
2. **Colour bitmaps are large.** 1920 × 1080 at 24 bpp is about 6.2 MB uncompressed; PNG and JPEG compression reduce that.

**Terminology:** strictly, a **bitmap** has 1 bit per pixel (black or white), and an image with more bits per pixel is a **pixmap**. In everyday use "bitmap" covers both.

## Common pitfalls
<!-- bite: ca212338-6671-48bb-a1bf-c564cedc6ca0 -->

1. **Mixing up refresh rate and frame rate.** One is the display, the other the program.
2. **Forgetting bits versus bytes** in frame-buffer sums. 24 bits per pixel is 3 bytes.
3. **Calling a bitmap a drawing or clipping algorithm.** It is a data representation.
4. **Mixing up KB and KiB.** A kilobyte (KB) is 1000 bytes; a kibibyte (KiB) is 1024 bytes, because computers count in powers of 2 and $2^{10} = 1024$. So 6,220,800 bytes is 6.2 MB (dividing by 1000 twice) or 5.93 MiB (dividing by 1024 twice): the same memory, two units. This lesson uses 1 MB = 1,000,000 bytes.

## Check your understanding
<!-- bite: f25a22c9-33e9-483f-85a7-3a9a47771140 -->

Try each one before you open the answer.

1. <!-- q: open id="be438fe1" -->
   A random-scan display is drawing a CAD model, and the designer adds thousands more lines. What happens to the picture, and why?

   <details><summary>Answer</summary>

   Each refresh cycle must redraw every line, so the cycle gets longer, the refresh rate falls, and the picture flickers.

   </details>

2. <!-- q: exact id="28d39b85" answer="14.7456" accept="14.7 MB|14745600|14,745,600 bytes|14745600 bytes" sigfigs="2" -->
   How many megabytes does a 2560 × 1440 frame buffer need at 32 bits per pixel? (1 MB = 1,000,000 bytes.)

   <details><summary>Answer</summary>

   2560 × 1440 = 3,686,400 pixels. At 4 bytes that is 14,745,600 bytes ≈ 14.7 MB. At 8 bits (1 byte) per pixel, it would be about 3.7 MB.

   </details>

3. <!-- q: mcq id="9e5c56ae" -->
   A game renders at 90 FPS on a 60 Hz monitor without V-sync. What artefact might you see?

   - [x] Tearing
   - [ ] Jagged lines
   - [ ] Flicker from fading phosphor

   <details><summary>Answer</summary>

   Tearing: the buffer is overwritten mid-scan. The fix is double buffering, with the swap during vertical retrace (V-sync).

   </details>

4. <!-- q: exact id="4437f058" answer="256" -->
   A greyscale image uses 8 bits per pixel. How many shades can each pixel show?

   <details><summary>Answer</summary>

   256. With $N$ bits per pixel, a pixel can show $2^N$ intensities, and $2^8 = 256$.

   </details>

5. <!-- q: gap id="9e396d70" answers="16.6666666667|16.7 ms;6.94444444444|6.9 ms" sigfigs="2" -->
   Fill in the gaps. The time between refreshes is 1000 ÷ the refresh rate, in milliseconds. At 60 Hz it is ___ ms, and at 144 Hz it is ___ ms.

   <details><summary>Answer</summary>

   16.7 ms and 6.9 ms. A low refresh rate makes dragging and drawing feel laggy.

   </details>

6. <!-- q: mcq id="ed89b3f9" -->
   Why would you store a company logo as a vector image but a holiday photo as a bitmap?

   - [x] The logo must scale cleanly and is a few shapes; the photo has continuous detail no small list of shapes can describe
   - [ ] Vector files are always smaller
   - [ ] Bitmaps can't store colour

   <details><summary>Answer</summary>

   The logo must scale cleanly to any size and is made of a few shapes; the photo has continuous detail that no small list of shapes describes.

   </details>

## Check your understanding: worked problems
<!-- bite: 5b569ab1-9e19-4e43-b766-c6778b30e2ea -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="41f84255" answer="3147264" accept="3,147,264" -->
   How many bytes does a 1366 × 768 frame buffer need at 24 bits per pixel?

   <details><summary>Answer</summary>

   3,147,264 bytes (about 3.1 MB). 1366 × 768 = 1,049,088 pixels, × 3 bytes per pixel.

   </details>

2. <!-- q: exact id="d57291ce" answer="60000" accept="60,000" -->
   An 800 × 600 black-and-white bitmap uses 1 bit per pixel. How many bytes is it?

   <details><summary>Answer</summary>

   60,000 bytes. 800 × 600 = 480,000 bits, ÷ 8 = 60,000 bytes.

   </details>

3. <!-- q: exact id="18ecc9ee" answer="55296000" accept="55,296,000" sigfigs="2" -->
   A 1280 × 720 raster display refreshes at 60 Hz. How many pixels per second must it paint?

   <details><summary>Answer</summary>

   55,296,000, about 55 million. Pixels per frame × refresh rate = 921,600 × 60.

   </details>

4. <!-- q: exact id="337182b3" answer="2359296" accept="2,359,296" -->
   A 1024 × 768 black-and-white bitmap (1 bit per pixel) takes 98,304 bytes. How many bytes does the same image take as a 24-bit colour pixmap?

   <details><summary>Answer</summary>

   2,359,296 bytes. Each pixel goes from 1 bit to 24 bits (8 each for red, green and blue), so the image is exactly 24 times bigger: 98,304 × 24 = 2,359,296.

   </details>

5. <!-- q: exact id="a8beca38" answer="1024" -->
   A frame buffer takes 1,048,576 bytes. That is 1048.576 KB. How many KiB is it? (1 KiB = 1024 bytes.)

   <details><summary>Answer</summary>

   1024 KiB. 1,048,576 ÷ 1024 = 1024. It is exactly 1 MiB, but about 1.05 MB: the KiB number is smaller because each KiB holds 24 more bytes than a KB.

   </details>

## Practice
<!-- bite: e51f7236-a4fe-4152-9a79-e4fe255ea709 -->

Write `framebuffer_size(w, h, bpp)` and `pixel_rate(w, h, hz)` in Python. **Done when** they reproduce 6,220,800 bytes and ≈124 million pixels/s for 1080p at 24 bpp and 60 Hz, and you can explain each factor out loud.

## Before moving on
<!-- bite: c32d62a5-7f8f-4514-9d14-1b989a0a81c5 -->

You can explain how a CRT draws a picture, raster versus random scan, the frame buffer, and why refresh exists. **Next:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing and Antialiasing 1: Slopes and the DDA Algorithm]] — the first scan-conversion algorithm, and the raster weakness it fights.

## Related
<!-- bite: 1d0d55ca-bc13-442e-a256-df07fb5cea6c -->
- [[computer-graphics/25-how-rendering-works|How Rendering Works]] — the modern view of the same pipeline
- [[computer-graphics/32-the-gpu-graphics-pipeline|The GPU Graphics Pipeline]] — swap chains and presentation today
- [[computer-graphics/index|Computer graphics map]]

## About this lesson
<!-- bite: 5142a9ec-b23e-41e1-a4b7-4405387fae82 -->

**Level:** Beginner → Intermediate. **Covers:** the hardware the picture ends up on: the CRT, raster and random scan, the frame buffer, raster basics, refresh rate, and bitmap versus vector images.

**Where it sits:** the second lesson of Part 1, after [[computer-graphics/01-introduction-to-computer-graphics|Introduction to Computer Graphics]].

**Source:** the author's own SSG 511 notes, with the refresh-rate and bitmap sections cross-checked against standard textbook treatments.

**Before you start:** You need nothing beyond school maths: coordinates, multiplication, and the idea of a grid.

**After this lesson you will be able to:**
1. Explain how a CRT draws a picture, and compare raster scan with random scan.
2. Work out frame-buffer size and pixel rate for a given resolution and refresh rate.
3. Say when a bitmap is the right representation and when a vector one is.
