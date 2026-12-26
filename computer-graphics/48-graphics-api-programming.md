---
id: e70920fc-3828-404e-9d11-9a3581b5c320
---

# Graphics API Programming

**Your program never touches the screen: it asks the graphics card to draw, and the card does the work.**

## Before you start
<!-- bite: 7c97066a-8107-4088-b819-d5bb4468748c -->

- You know how triangles become pixels: [[computer-graphics/25-how-rendering-works|How Rendering Works]].
- You know what a mesh, a vertex and an index buffer are: [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]].
- You can read a short Python program: [[languages/06-python/index|Python]].

**After this lesson you will be able to:**

1. Name the steps every graphics program takes, and say which ones happen once and which ones happen in every frame.
2. Turn a position on OpenGL's screen into a pixel.
3. Work out the stride, the offset and the size of a vertex buffer.
4. Draw a coloured shape in a window from Python, and read the same calls in C++.
5. Turn a number, such as a stress, into a colour.

## What a graphics API is
<!-- bite: a3b849bf-4df0-49e3-b806-2bf9475fa037 -->

You want a red caution sign on the screen, like the one you put behind a car that broke down on Third Mainland Bridge. You know that it is one triangle, and you know how a triangle becomes pixels. But the part of the computer that is good at this, the graphics card, is a separate machine with its own memory. How do you tell it what you want?

You call functions that somebody has already written for you.

> **A graphics API is a set of functions through which a program sends shapes, colours and drawing commands to the graphics processor. API stands for application programming interface.**

Don't run yet, it's only a big name for a list of functions. Word by word:

1. **Application**: your program.
2. **Programming interface**: the place where two programs meet. One side offers functions, and the other side calls them.
3. **Graphics processor**, or **GPU**: the chip that fills the pixels.

**OpenGL** is the graphics API in this lesson. The others, such as Vulkan and WebGPU, have different function names for the same ideas.

![Your program calls the graphics API, the driver turns the calls into orders for the GPU, and the GPU fills the pixels of the window.](images/cgapi-chain.svg)

## Think of it like this
<!-- bite: 98c92d48-a7e3-4a12-9fcd-c75c06c5b7b1 -->

You are in a buka. You don't walk into the kitchen and turn the rice yourself. You tell the waiter, "This plate, amala, two meat," and the kitchen does the rest. The waiter understands only the words on the menu, and that menu is the API.

And this waiter remembers. If you say "for table 5" once, everything you order after that goes to table 5, until you name another table. OpenGL works exactly like that.

Where it stops matching: a waiter will ask, "Oga, which table?" when you forget. OpenGL asks nothing. It draws nothing, and you look at a black window.

## Terms used in graphics API programming
<!-- bite: a9edd39e-1bd3-44d5-ba11-a1d4b0f072a0 -->

1. **Driver**: This is the program from the maker of the graphics card. It turns OpenGL calls into orders that the card understands.
2. **Context**: This is OpenGL's memory of everything you have set, for one window. No context, no OpenGL.
3. **Buffer**: This is a block of the graphics card's memory that you fill with numbers. A buffer that holds vertices is a **vertex buffer**.
4. **Bind**: This means to say "from now on, I'm talking about this one". It is the "table 5" of the waiter.
5. **Shader**: This is a small program that runs on the graphics card. The **vertex shader** places each corner, and the **fragment shader** colours each pixel that is covered.
6. **Draw call**: This is one order to draw.
7. **Uniform**: This is one value that you send to a shader, and it is the same for every corner of the shape, such as the angle of the sign.
8. **Frame**: This is one complete picture. A window normally shows 60 of them in a second.

## The whole job on one page
<!-- bite: f0abca6b-12b7-4333-8ba4-93281c2d9ece -->

Every program that draws with a graphics API takes these steps:

1. **Window**: open one, and make its context the current one.
2. **Vertex buffer**: send the corners to the graphics card.
3. **Layout**: say what the numbers mean, for example "2 for position, then 3 for colour".
4. **Shaders**: compile the two small programs, and join them into one.
5. **Loop**, once in every frame: clear the picture, bind what you need, make the draw call, and show the finished picture.
6. **Close**: delete what you made.

**Traps:**

- Steps 1 to 4 happen **once**. If you send the buffer again in every frame, the program crawls.
- The numbers in a buffer have no names. If the layout is wrong, the card reads a colour as a position, and it won't complain.
- You draw on a hidden picture, the back buffer. Forget to swap it to the front, and you see nothing.

![Four steps, window, vertex buffer, layout and shaders, happen once. Then a loop of clear, bind, draw and swap repeats 60 times a second. At the end everything is deleted.](images/cgapi-steps.svg)

## OpenGL's screen goes from −1 to 1
<!-- bite: f2f4245b-4ada-41f3-9d66-fd1bce5ac3ac -->

Where do you put the sign? You might say "at pixel 300". But one phone is 720 pixels wide and one laptop is 1920. So OpenGL doesn't start with pixels. The middle of the window is $(0, 0)$. The left edge is $-1$, the right edge is $1$, the bottom is $-1$ and the top is $1$, whatever the size of the window. These are the **normalised device coordinates** ($\text{NDC}$).

Our sign has its corners at $(-0.5, -0.5)$, $(0.5, -0.5)$ and $(0, 0.5)$.

To get a pixel, move the range so that it starts at 0, squeeze it so that it ends at 1, and stretch it over the window:

$$x_{\text{px}} = \dfrac{x_{\text{ndc}} + 1}{2} \times W, \qquad y_{\text{px}} = \dfrac{y_{\text{ndc}} + 1}{2} \times H$$

$W$ and $H$ are the width and the height of the window in pixels. OpenGL counts $y_{\text{px}}$ from the **bottom**.

![The window as a square from minus 1 to 1 both ways, with the red sign in it and (0, 0) in the middle. The corner at (0.5, −0.5) is marked.](images/cgapi-screen.svg)

## Worked example 1: which pixel is the corner?
<!-- bite: 6b0f2d31-4166-4560-a860-5577ed17a78c -->

**What we know:** the corner is at $(0.5, -0.5)$, and the window is 600 by 600 pixels. **What we want:** $x_{\text{px}} = ?$, $y_{\text{px}} = ?$

$$\begin{aligned}
x_{\text{px}} &= \dfrac{x_{\text{ndc}} + 1}{2} \times W &&\text{put the values in} \\
x_{\text{px}} &= \dfrac{0.5 + 1}{2} \times 600 &&\text{add on top} \\
x_{\text{px}} &= \dfrac{1.5}{2} \times 600 &&\text{divide} \\
x_{\text{px}} &= 0.75 \times 600 &&\text{multiply} \\
x_{\text{px}} &= \mathbf{450}
\end{aligned}$$

$$\begin{aligned}
y_{\text{px}} &= \dfrac{y_{\text{ndc}} + 1}{2} \times H &&\text{put the values in} \\
y_{\text{px}} &= \dfrac{-0.5 + 1}{2} \times 600 &&\text{add on top} \\
y_{\text{px}} &= \dfrac{0.5}{2} \times 600 &&\text{divide} \\
y_{\text{px}} &= 0.25 \times 600 &&\text{multiply} \\
y_{\text{px}} &= \mathbf{150}
\end{aligned}$$

So the corner is 450 pixels from the left and 150 from the bottom.

**Your turn.** The window is now 800 wide and 600 high. How many pixels wide and how many high is the sign, from $-0.5$ to $0.5$ both ways?

<details><summary>Check</summary>

**What we know:** $W = 800$, $H = 600$. **What we want:** width $= ?$, height $= ?$

The left corner is at $0.25 \times 800 = 200$ and the right one at $0.75 \times 800 = 600$:

$$\begin{aligned}
\text{width} &= \text{right} - \text{left} &&\text{put the values in} \\
\text{width} &= 600 - 200 &&\text{subtract} \\
\text{width} &= \mathbf{400 \text{ pixels}}
\end{aligned}$$

The bottom is at $0.25 \times 600 = 150$ and the top at $0.75 \times 600 = 450$:

$$\begin{aligned}
\text{height} &= \text{top} - \text{bottom} &&\text{put the values in} \\
\text{height} &= 450 - 150 &&\text{subtract} \\
\text{height} &= \mathbf{300 \text{ pixels}}
\end{aligned}$$

Same numbers in the program, but the sign is now wider than it is high! A window that isn't square stretches your picture.

![The same sign in two windows. In the square window it is 300 by 300 pixels, and in the 800 by 600 window it is 400 by 300, so it looks stretched.](images/cgapi-stretch.svg)

</details>

## One long row of numbers
<!-- bite: 271d3886-4623-49c8-af5d-fc4749d02748 -->

Now we know where the corners go. Each corner also needs a colour, and OpenGL makes a colour from red, green and blue, each from 0 to 1. Pure red is $(1, 0, 0)$.

So one corner of the sign is five numbers: $x$, $y$, red, green, blue. The graphics card gets all the corners as **one long row**, with nothing between them. How will it know where the second corner starts? You tell it two things:

- **Stride**: how many bytes from the start of one vertex to the start of the next.
- **Offset**: how many bytes from the start of a vertex to the thing you want, such as its colour.

$$\text{stride} = \text{numbers in one vertex} \times 4, \qquad \text{offset} = \text{numbers before it} \times 4$$

The 4 is there because each number is a **float**, a number with a decimal point, and a float takes 4 bytes.

![The buffer of the sign as fifteen boxes in a row. Each corner takes five boxes, two for position and three for colour. The stride is 20 bytes and the colour starts 8 bytes into each corner.](images/cgapi-buffer.svg)

## Worked example 2: the layout of the sign
<!-- bite: 7a52c262-d0b1-40df-8fe6-aa287076def0 -->

**What we know:** 3 corners, each with 2 numbers for position and 3 for colour, and 4 bytes a number. **What we want:** stride $= ?$, offset of the colour $= ?$, size of the buffer $= ?$

$$\begin{aligned}
\text{stride} &= \text{numbers in one vertex} \times 4 &&\text{put the values in} \\
\text{stride} &= (2 + 3) \times 4 &&\text{add in the bracket} \\
\text{stride} &= 5 \times 4 &&\text{multiply} \\
\text{stride} &= \mathbf{20 \text{ bytes}}
\end{aligned}$$

$$\begin{aligned}
\text{offset} &= \text{numbers before it} \times 4 &&\text{put the value in} \\
\text{offset} &= 2 \times 4 &&\text{multiply} \\
\text{offset} &= \mathbf{8 \text{ bytes}}
\end{aligned}$$

$$\begin{aligned}
\text{size} &= \text{vertices} \times \text{stride} &&\text{put the values in} \\
\text{size} &= 3 \times 20 &&\text{multiply} \\
\text{size} &= \mathbf{60 \text{ bytes}}
\end{aligned}$$

The position comes first in each corner, so its offset is 0. In the program, these numbers go into `glVertexAttribPointer`:

```python
glVertexAttribPointer(0, 2, GL_FLOAT, False, 20, ctypes.c_void_p(0))  # position
glVertexAttribPointer(1, 3, GL_FLOAT, False, 20, ctypes.c_void_p(8))  # colour
```

Read the second line aloud: "input number 1 has 3 floats, the stride is 20, and it starts 8 bytes in". `False` means "don't rescale my numbers", and `ctypes.c_void_p` is Python's way to write a place in memory.

## Two small programs for the graphics card
<!-- bite: b01c3e42-5a40-435b-9795-bbea9c3116c5 -->

The card has the corners now. It still doesn't know what to do with them, so you write the two shaders. They are not in Python. They are in GLSL, the language of OpenGL's shaders, which looks like C.

The vertex shader runs once for **each corner**:

```glsl
#version 330 core
layout (location = 0) in vec2 position;
layout (location = 1) in vec3 colour;
out vec3 shade;

void main() {
    gl_Position = vec4(position, 0.0, 1.0);
    shade = colour;
}
```

- `vec2` is two numbers, `vec3` is three, and `vec4` is four.
- `location = 0` and `location = 1` are the input numbers from the layout.
- `gl_Position` is where the corner goes. Our sign is flat, so the third number is 0. The last 1 says "this is a point".

The fragment shader runs once for **each covered pixel**:

```glsl
#version 330 core
in vec3 shade;
out vec4 pixel;

void main() {
    pixel = vec4(shade, 1.0);
}
```

Only the corners have a colour. For a pixel in between, the card mixes the three corner colours, and gives the nearest corner the biggest share. The last number is how solid the colour is: 1 means you can't see through it.

## The whole program
<!-- bite: dcdc7ab1-c32e-45ef-912b-45e3a98d7ded -->

Save this as `sign.py`. The six comments are the six steps.

```python
# sign.py
import ctypes

import glfw
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram, compileShader

VERTEX_SHADER = """#version 330 core
layout (location = 0) in vec2 position;
layout (location = 1) in vec3 colour;
out vec3 shade;

void main() {
    gl_Position = vec4(position, 0.0, 1.0);
    shade = colour;
}
"""

FRAGMENT_SHADER = """#version 330 core
in vec3 shade;
out vec4 pixel;

void main() {
    pixel = vec4(shade, 1.0);
}
"""

# x, y, red, green, blue of each corner
CORNERS = [
    -0.5, -0.5, 1.0, 0.0, 0.0,
     0.5, -0.5, 1.0, 0.0, 0.0,
     0.0,  0.5, 1.0, 0.0, 0.0,
]
STRIDE = 20  # bytes

# 1. Window
if not glfw.init():
    raise SystemExit("GLFW did not start")
glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, True)  # macOS needs this
glfw.window_hint(glfw.RESIZABLE, False)
window = glfw.create_window(600, 600, "Caution", None, None)
if not window:
    glfw.terminate()
    raise SystemExit("No window: does this computer have OpenGL 3.3?")
glfw.make_context_current(window)
glfw.swap_interval(1)  # wait for the screen, so we don't draw too fast

# 2. Vertex buffer
layout = glGenVertexArrays(1)
glBindVertexArray(layout)
data = (GLfloat * len(CORNERS))(*CORNERS)
corners = glGenBuffers(1)
glBindBuffer(GL_ARRAY_BUFFER, corners)
glBufferData(GL_ARRAY_BUFFER, ctypes.sizeof(data), data, GL_STATIC_DRAW)

# 3. Layout
glVertexAttribPointer(0, 2, GL_FLOAT, False, STRIDE, ctypes.c_void_p(0))
glEnableVertexAttribArray(0)
glVertexAttribPointer(1, 3, GL_FLOAT, False, STRIDE, ctypes.c_void_p(8))
glEnableVertexAttribArray(1)

# 4. Shaders
program = compileProgram(
    compileShader(VERTEX_SHADER, GL_VERTEX_SHADER),
    compileShader(FRAGMENT_SHADER, GL_FRAGMENT_SHADER),
)

# 5. Loop
glClearColor(0.9, 0.9, 0.9, 1.0)  # light grey
while not glfw.window_should_close(window):
    glfw.poll_events()
    glClear(GL_COLOR_BUFFER_BIT)
    glUseProgram(program)
    glBindVertexArray(layout)
    glDrawArrays(GL_TRIANGLES, 0, 3)
    glfw.swap_buffers(window)

# 6. Close
glDeleteBuffers(1, [corners])
glDeleteVertexArrays(1, [layout])
glDeleteProgram(program)
glfw.terminate()
```

`glfw` opens the window, because OpenGL itself knows only how to draw. The name `layout` holds a **vertex array object**, which is OpenGL's note of the two lines in step 3. Bind it, and the card remembers how to read the buffer.

## Run it, then guess
<!-- bite: d9964891-8f10-43f4-b78c-522cd5124fa0 -->

In the folder with `sign.py`, run:

```bash
uv run --no-project --with PyOpenGL --with glfw python sign.py
```

You should see a grey window with a red triangle in it.

![A light grey window with a red triangle in the middle, its base at a quarter of the height and its tip at three quarters.](images/cgapi-sign.svg)

Now change the last row of `CORNERS` so that the tip is yellow, which is red and green together: `0.0, 0.5, 1.0, 1.0, 0.0`. **Before you run it, guess:** what colour will the middle of the left side be?

<details><summary>Check</summary>

Orange. Half-way between red $(1, 0, 0)$ and yellow $(1, 1, 0)$ is $(1, 0.5, 0)$. You wrote no line for orange. The card mixed it.

![The sign with a yellow tip. The colour goes smoothly from red at the base to yellow at the tip, and the middle of each side is orange.](images/cgapi-blend.svg)

</details>

**Done when:** you have seen both signs, and closing the window ends the program.

## The same calls in C++
<!-- bite: 1a7dc400-5c96-4574-8be8-e6e02a23a9d2 -->

Big programs, such as games and CAD packages, usually draw from C++, because it is faster than Python. What changes? Very little. OpenGL is one list of functions, and each language only borrows it:

| Job | Python | C++ |
| :-- | :-- | :-- |
| Make a buffer | `corners = glGenBuffers(1)` | `GLuint corners; glGenBuffers(1, &corners);` |
| Bind it | `glBindBuffer(GL_ARRAY_BUFFER, corners)` | `glBindBuffer(GL_ARRAY_BUFFER, corners);` |
| Fill it | `glBufferData(GL_ARRAY_BUFFER, 60, data, GL_STATIC_DRAW)` | `glBufferData(GL_ARRAY_BUFFER, 60, data, GL_STATIC_DRAW);` |
| The colour's offset | `ctypes.c_void_p(8)` | `(void*)8` |
| Draw | `glDrawArrays(GL_TRIANGLES, 0, 3)` | `glDrawArrays(GL_TRIANGLES, 0, 3);` |

The shaders don't change at all, because they run on the graphics card and not in Python or C++.

So which one should you use? Python is quicker to write, and good for learning and for showing results. C++ is better when you make thousands of calls in every frame, because each call from Python costs more time.

## Worked example 3: a flag with shared corners
<!-- bite: e1369bfa-e5e6-4749-ac8d-ccac0bbcbb77 -->

The Nigerian flag is three strips: green, white, green. Each strip is a rectangle, and a rectangle is two triangles. Do we send 6 corners for each strip, or do we send 4 and share them?

![The flag as three strips with 12 numbered vertices. Two vertices stand on each line between green and white, one for each colour. Each strip is cut into two triangles.](images/cgapi-flag.svg)

**What we know:** 3 strips, 4 vertices a strip, 2 triangles a strip, 20 bytes a vertex, and 2 bytes for each index. **What we want:** bytes with an index buffer $= ?$, bytes without one $= ?$

Two strips meet along a line, but one side is green and the other is white. A vertex holds one colour, so they can't share. That gives $3 \times 4 = 12$ vertices. And $3 \times 2 = 6$ triangles need $6 \times 3 = 18$ indices.

$$\begin{aligned}
\text{with indices} &= (\text{vertices} \times 20) + (\text{indices} \times 2) &&\text{put the values in} \\
\text{with indices} &= (12 \times 20) + (18 \times 2) &&\text{multiply the first bracket} \\
\text{with indices} &= 240 + (18 \times 2) &&\text{multiply the second bracket} \\
\text{with indices} &= 240 + 36 &&\text{add} \\
\text{with indices} &= \mathbf{276 \text{ bytes}}
\end{aligned}$$

$$\begin{aligned}
\text{without} &= \text{triangles} \times 3 \times 20 &&\text{put the value in} \\
\text{without} &= 6 \times 3 \times 20 &&\text{multiply the first two} \\
\text{without} &= 18 \times 20 &&\text{multiply} \\
\text{without} &= \mathbf{360 \text{ bytes}}
\end{aligned}$$

The index buffer is one more buffer, bound to `GL_ELEMENT_ARRAY_BUFFER`. The draw call then counts indices, not vertices:

```python
glDrawElements(GL_TRIANGLES, 18, GL_UNSIGNED_SHORT, ctypes.c_void_p(0))
```

## Make it turn
<!-- bite: 8b638e64-8e3d-4603-9234-2f2df9c62faa -->

The sign stands still because the buffer never changes. To turn it, must we send new corners in every frame? No. Leave the corners alone, and send one number, the angle, as a **uniform**. The vertex shader turns each corner itself:

```glsl
uniform float angle;

void main() {
    float c = cos(angle);
    float s = sin(angle);
    gl_Position = vec4(c * position.x - s * position.y,
                       s * position.x + c * position.y, 0.0, 1.0);
    shade = colour;
}
```

That is the rotation from [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]]. In the loop, after `glUseProgram(program)`, send the angle:

```python
glUniform1f(glGetUniformLocation(program, "angle"),
            math.radians(90) * glfw.get_time())
```

`glfw.get_time()` gives the seconds since the start, so the angle is the speed times the time. Remember `import math` at the top, and `math.radians`, because shaders measure angles in radians.

## Worked example 4: the same speed on every laptop
<!-- bite: 543874f7-5092-4328-b69e-d599cf7e36ce -->

Why not just add a bit to the angle in every frame? Let us try it on two laptops. A new one shows 60 frames a second, and an old one shows 30.

$$\text{step} = \dfrac{\text{speed}}{\text{frames in a second}}$$

**What we know:** speed 90° a second, 60 frames a second on the new laptop and 30 on the old one. **What we want:** the step on each $= ?$, and where the old laptop gets to in one second with the new laptop's step $= ?$

On the new laptop:

$$\begin{aligned}
\text{step} &= \dfrac{\text{speed}}{\text{frames in a second}} &&\text{put the values in} \\
\text{step} &= \dfrac{90°}{60} &&\text{divide} \\
\text{step} &= \mathbf{1.5°}
\end{aligned}$$

On the old one:

$$\begin{aligned}
\text{step} &= \dfrac{\text{speed}}{\text{frames in a second}} &&\text{put the values in} \\
\text{step} &= \dfrac{90°}{30} &&\text{divide} \\
\text{step} &= \mathbf{3°}
\end{aligned}$$

If you had written "add 1.5° in every frame", then in one second the old laptop does this:

$$\begin{aligned}
\text{angle} &= \text{step} \times \text{frames} &&\text{put the values in} \\
\text{angle} &= 1.5° \times 30 &&\text{multiply} \\
\text{angle} &= \mathbf{45°}
\end{aligned}$$

Half the speed! So always work from time, never from frames.

![The sign after one second. Worked from time, it has turned 90 degrees on both laptops. With 1.5 degrees added in each frame, the old laptop has turned only 45 degrees.](images/cgapi-turn.svg)

## Worked example 5: a colour for a stress
<!-- bite: 79b54d9f-ef4d-44ca-932e-77bed9f5a14a -->

This is what an engineer wants from all of this. An analysis program gives you a list of numbers, such as "node 3 has a stress of 40 MPa". Nobody can see a weak point in a list. So give each number a colour: blue for the smallest stress, red for the biggest, and a mixture in between.

First squeeze the stress to a number $t$ from 0 to 1. Then $t$ is the red, and what is left is the blue:

$$t = \dfrac{\sigma - \sigma_{\min}}{\sigma_{\max} - \sigma_{\min}}, \qquad \text{colour} = (t,\ 0,\ 1 - t)$$

**What we know:** $\sigma = 40$ MPa, and in the whole part the stress goes from $\sigma_{\min} = 20$ to $\sigma_{\max} = 100$ MPa. **What we want:** $t = ?$, colour $= ?$

$$\begin{aligned}
t &= \dfrac{\sigma - \sigma_{\min}}{\sigma_{\max} - \sigma_{\min}} &&\text{put the values in} \\
t &= \dfrac{40 - 20}{100 - 20} &&\text{subtract on top} \\
t &= \dfrac{20}{100 - 20} &&\text{subtract below} \\
t &= \dfrac{20}{80} &&\text{divide} \\
t &= \mathbf{0.25}
\end{aligned}$$

$$\begin{aligned}
\text{colour} &= (t,\ 0,\ 1 - t) &&\text{put the value in} \\
\text{colour} &= (0.25,\ 0,\ 1 - 0.25) &&\text{subtract} \\
\text{colour} &= \mathbf{(0.25,\ 0,\ 0.75)}
\end{aligned}$$

That is a blue with a little red in it. Put it in the buffer in place of the sign's colour, and the shaders stay the same. Every coloured picture from ANSYS or SolidWorks is made this way.

![One triangle of a part. Its corners have stresses of 20, 100 and 40 megapascals, so they are blue, red and a blue-purple, and the colours blend across the triangle. A scale from blue to red is beside it.](images/cgapi-stress.svg)

## Common pitfalls
<!-- bite: 6bee758e-15bb-4a93-9b60-d9be35781492 -->

1. **Following an old tutorial.** If you see `glBegin` and `glEnd`, close it. They send one corner at a time, and modern OpenGL has removed them.
2. **Calling OpenGL before there is a context.** Every `gl` line must come after `make_context_current`.
3. **Giving the stride in numbers.** It is in bytes: 20, not 5.
4. **Forgetting that OpenGL remembers.** The last thing you bound stays bound. When the wrong shape appears, look at what was bound before the draw call.
5. **Making thousands of small draw calls.** Each one costs the processor some time. Put shapes that share a shader into one buffer, and draw them together.

**When the window stays empty,** check in this order: is there a `swap_buffers`? Did the shaders compile? Is every corner between −1 and 1? Is the count in the draw call right?

## Check your understanding
<!-- bite: 3dddefa6-24c3-4cc3-b77d-8a7bbf57d692 -->

1. <!-- q: mcq id="c843301e" -->
   Which of these belongs inside the loop, in every frame?

   - [ ] Compiling the shaders
   - [x] The draw call
   - [ ] Sending corners that never change

   <details><summary>Answer</summary>

   The draw call. The shaders and the corners are sent once, before the loop, and the card keeps them.

   </details>

2. <!-- q: gap id="bbcdfa3d" answers="vertex;fragment" -->
   The ___ shader runs once for each corner, and the ___ shader runs once for each covered pixel.

   <details><summary>Answer</summary>

   Vertex, fragment. The first places the corners, and the second colours the pixels between them.

   </details>

3. <!-- q: mcq id="af2d5c8d" -->
   A program clears, binds and draws in every frame, but the window never shows the shape. Everything compiled. What was most likely left out?

   - [x] Swapping the hidden picture to the front
   - [ ] Deleting the buffer
   - [ ] Sending the corners again

   <details><summary>Answer</summary>

   The swap. You always draw on the hidden back buffer, and nobody sees it until it is swapped.

   </details>

4. <!-- q: mcq id="db31a996" -->
   You move a working OpenGL program from Python to C++. What happens to the shaders?

   - [ ] They must be written again in C++
   - [x] They stay exactly the same
   - [ ] They are no longer needed

   <details><summary>Answer</summary>

   They stay the same. They are written in GLSL and run on the graphics card, whichever language sends them.

   </details>

5. <!-- q: open id="a2fc301d" -->
   What does it mean to "bind" a buffer, and what goes wrong if you forget?

   <details><summary>Answer</summary>

   Binding makes that buffer the current one, so the calls after it work on that buffer. If you forget, the calls still work on whatever was bound before. You may fill or draw the wrong thing, and OpenGL gives no warning.

   </details>

## Check your understanding: worked problems
<!-- bite: 350a75ab-3f13-4865-96c4-e3bf17e43d8d -->

1. <!-- q: exact id="17e2cb46" answer="960" -->
   A window is 1280 pixels wide. A corner has $x_{\text{ndc}} = 0.5$. How many pixels from the left edge is it?

   <details><summary>Answer</summary>

   **What we know:** $x_{\text{ndc}} = 0.5$, $W = 1280$ pixels. **What we want:** $x_{\text{px}} = ?$

   $$\begin{aligned}
   x_{\text{px}} &= \dfrac{x_{\text{ndc}} + 1}{2} \times W &&\text{put the values in} \\
   x_{\text{px}} &= \dfrac{0.5 + 1}{2} \times 1280 &&\text{add on top} \\
   x_{\text{px}} &= \dfrac{1.5}{2} \times 1280 &&\text{divide} \\
   x_{\text{px}} &= 0.75 \times 1280 &&\text{multiply} \\
   x_{\text{px}} &= \mathbf{960}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="d1021e8d" answer="32" -->
   Each vertex has a position (3 floats), a normal (3 floats) and a texture position (2 floats). What is the stride, in bytes?

   <details><summary>Answer</summary>

   **What we know:** 3, 3 and 2 floats, 4 bytes each. **What we want:** stride $= ?$

   $$\begin{aligned}
   \text{stride} &= \text{numbers in one vertex} \times 4 &&\text{put the values in} \\
   \text{stride} &= (3 + 3 + 2) \times 4 &&\text{add the first two} \\
   \text{stride} &= (6 + 2) \times 4 &&\text{add in the bracket} \\
   \text{stride} &= 8 \times 4 &&\text{multiply} \\
   \text{stride} &= \mathbf{32 \text{ bytes}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="4897f45e" answer="24" -->
   In each vertex, a position (3 floats) comes first, then a normal (3 floats), then a texture position (2 floats). What is the offset of the texture position, in bytes?

   <details><summary>Answer</summary>

   **What we know:** $3 + 3 = 6$ floats come before it, 4 bytes each. **What we want:** offset $= ?$

   $$\begin{aligned}
   \text{offset} &= \text{numbers before it} \times 4 &&\text{put the value in} \\
   \text{offset} &= 6 \times 4 &&\text{multiply} \\
   \text{offset} &= \mathbf{24 \text{ bytes}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="1ef68fd9" answer="0.6" accept="3/5" -->
   Temperatures in a pipe go from 30 °C to 80 °C. Blue is the coldest and red is the hottest, with $\text{colour} = (t, 0, 1 - t)$. What is the red part, $t$, of a node at 60 °C?

   <details><summary>Answer</summary>

   **What we know:** value 60 °C, smallest 30 °C, biggest 80 °C. **What we want:** $t = ?$

   $$\begin{aligned}
   t &= \dfrac{\text{value} - \text{smallest}}{\text{biggest} - \text{smallest}} &&\text{put the values in} \\
   t &= \dfrac{60 - 30}{80 - 30} &&\text{subtract on top} \\
   t &= \dfrac{30}{80 - 30} &&\text{subtract below} \\
   t &= \dfrac{30}{50} &&\text{divide} \\
   t &= \mathbf{0.6}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="ba733520" answer="4" -->
   A fan on the screen must turn 120° in a second. The computer shows 30 frames a second. How many degrees must it turn in each frame?

   <details><summary>Answer</summary>

   **What we know:** speed 120° a second, 30 frames a second. **What we want:** step $= ?$

   $$\begin{aligned}
   \text{step} &= \dfrac{\text{speed}}{\text{frames in a second}} &&\text{put the values in} \\
   \text{step} &= \dfrac{120°}{30} &&\text{divide} \\
   \text{step} &= \mathbf{4°}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 46e6267b-2b28-41c7-a127-2618da40070a -->

1. <!-- card: id="84e32a31" --> What is a graphics API?

   <details><summary>Answer</summary>

   A set of functions through which a program sends shapes, colours and drawing commands to the graphics processor.

   </details>

2. <!-- card: id="755bf996" --> How do you turn $x_{\text{ndc}}$ into a pixel?

   <details><summary>Answer</summary>

   $x_{\text{px}} = \dfrac{x_{\text{ndc}} + 1}{2} \times W$: add 1, halve it, and multiply by the width.

   </details>

3. <!-- card: id="61ee940b" --> What are the stride and the offset of a vertex buffer?

   <details><summary>Answer</summary>

   Stride: bytes from one vertex to the next. Offset: bytes from the start of a vertex to the item you want.

   </details>

4. <!-- card: id="e6cc6a50" --> What is a uniform?

   <details><summary>Answer</summary>

   One value sent to a shader that is the same for every corner of the shape, such as an angle.

   </details>

5. <!-- card: id="b92c17f6" --> How do you keep an animation at the same speed on every computer?

   <details><summary>Answer</summary>

   Work from time, not from frames: $\text{step} = \dfrac{\text{speed}}{\text{frames in a second}}$.

   </details>

## Practice — independent task
<!-- bite: 59f8c458-f57d-4887-a6f1-40eb76bbb331 -->

Draw the flag, starting from `sign.py`. The strips go from $x = -0.9$ to $0.9$, so each is 0.6 wide, and from $y = -0.6$ to $0.6$. Green is $(0, 0.53, 0.32)$.

1. Write the 12 vertices, and the 18 indices.
2. Add the index buffer, and change the draw call to `glDrawElements`.
3. Then rock the whole flag gently from side to side with a uniform. A sine of the time swings; the time alone goes round and round.

**Done when:** the lines between green and white are sharp, not blended, and the flag rocks at the same speed when you change `swap_interval(1)` to `swap_interval(2)`.

## Before moving on
<!-- bite: c27be627-9f1e-42bb-a934-c181a9d29749 -->

You are done when you can, with the lesson closed:

- [ ] List the six steps, and say which ones are inside the loop.
- [ ] Turn a corner into a pixel.
- [ ] Find a stride and an offset, and say what goes wrong when they are wrong.
- [ ] Turn a stress into a colour.

One sign took 85 lines, and we had to remember by ourselves which buffer goes with which shader. Now imagine a car park with fifty signs, ten cars and a gate. Who will keep track of it all? **Next:** [[computer-graphics/49-object-oriented-graphics-apis|Object-Oriented Graphics APIs]], where each thing you draw looks after itself.

## Related
<!-- bite: e49b5ada-d94d-4a76-a5e4-7d96bfcd392c -->

- [[computer-graphics/32-the-gpu-graphics-pipeline|The GPU Graphics Pipeline]]: what the card does after the draw call, and how the other APIs compare
- [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]]: the matrices that the vertex shader uses for a 3D scene
- [[finite-element-method/09-nastran|NASTRAN]]: a program that gives you the stresses to colour

## About this lesson
<!-- bite: f87f62ff-1569-466d-ad86-890c7a3b41a5 -->

- **Not run yet:** the program hasn't been run, so the window here is what it should show, not what it showed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** drawing with OpenGL from Python, with the same calls in C++: the window, vertex buffers, shaders, the loop, index buffers, uniforms and colour maps. Part of the SSG 532 (Design Simulation, Analysis and Optimization) outline in the [[unilag-ccmas-systems-engineering/index|CCMAS Systems Engineering]] course guide. The stresses are made up, with easy numbers. Every number is checked, and every picture drawn, by `scripts/diagrams/graphics_api.py`.
