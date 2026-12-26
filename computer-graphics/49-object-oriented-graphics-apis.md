---
id: b80bcf74-4f6e-4711-86d0-d2abd297ad2b
---

# Object-Oriented Graphics APIs

**When every sign, car and gate in a picture carries its own data and knows how to draw itself, a big scene becomes easy to build.**

## Before you start
<!-- bite: eac3b493-067d-4e31-8c88-41fa082d491a -->

- You have drawn the caution sign with OpenGL: [[computer-graphics/48-graphics-api-programming|Graphics API Programming]].
- You can write a small class in Python: [[languages/06-python/05-classes-and-the-object-model|Classes and the Object Model]].
- You can turn a point with a sine and a cosine: [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

**After this lesson you will be able to:**

1. Say which classes a graphics program needs, and what each one keeps.
2. Share one mesh among many objects, and work out the memory saved.
3. Hang one object on another, and find where it stands in the scene.
4. Build a small scene in Python, and read the same idea in C++.
5. Make a solid part with a modelling API, and check it by hand.

## What an object-oriented graphics API is
<!-- bite: aa58b3a7-67c4-45b6-b213-0f5800b2bbf0 -->

One caution sign took 85 lines. Now draw a car park: two cars, four wheels, and a barrier that goes up and down. With plain OpenGL you would have a `car_buffer`, a `wheel_buffer`, a `barrier_layout`, a `car2_x`, and by the tenth name you have drawn the wheel in the place of the gate. The computer isn't confused. You are!

So stop keeping the numbers in a heap. Give each thing its own.

> **An object-oriented graphics API is a graphics API whose parts, such as meshes, materials and scenes, are objects. Each object keeps its own data, and has methods that work on that data.**

It sounds like grammar, abi? Relax. An **object** is one thing in the program that holds its own numbers. A **method** is something that you can ask it to do. So you no longer write "bind buffer 7, then draw 3 corners". You write `sign.draw()`.

![On the left, a heap of loose numbers and calls. On the right, a car, a wheel and a barrier as three boxes, each with its own data and its own draw method.](images/oogapi-heap.svg)

## Think of it like this
<!-- bite: 0a16f9b9-fc8a-46d1-9d03-97bb285ef3a8 -->

In one sitting room there is a single remote control for the TV, the fan and the AC. Before you press anything, you must press "TV" or "Fan". Forget, and you wanted more volume but the fan is now flying. That is plain OpenGL, where you bind first and then act.

In the next house, each thing has its own remote. Pick up the fan's remote, and you can only change the fan. That is an object.

Where it stops matching: real remotes don't share anything. Our objects still use one OpenGL under the floor, so each object must do its own binding before it draws.

## Terms used in object-oriented graphics
<!-- bite: c672d276-7103-42a4-84a4-19a970a8bb58 -->

1. **Class**: This is the plan for one kind of thing, such as `Car`. From one class you can make many objects.
2. **Object**: This is also known as an **instance**. This is one thing made from the plan: this red car, standing here.
3. **Field**: This is one piece of data that an object keeps, such as its colour.
4. **Method**: This is a function that belongs to an object, such as `draw`.
5. **Encapsulation**: This means keeping the data and the methods that use it together, so that other code doesn't touch the inside.
6. **Inheritance**: This is when one class starts from another and adds to it. A `Disc` is a kind of `Shape`.
7. **Polymorphism**: This is when different objects answer the same call, each in its own way.
8. **Material**: This is how a surface looks: its shader, colour and textures.
9. **Renderer**: This is the object that puts shapes on the screen or into a file.
10. **Scene graph**: This is a tree of objects, where each one stands relative to the one above it.

## From loose calls to objects
<!-- bite: 6ab03e61-3827-4af2-a494-2b312bff260c -->

How do you find the classes? Look at the things you kept giving names to in the caution sign, and put together the ones that always travel together:

| In the caution sign | Class | It keeps | You ask it to |
| :-- | :-- | :-- | :-- |
| buffer, layout, number of corners | `Mesh` | the shape | `draw()` |
| the two shaders, the colour | `Material` | the look | `use()` |
| the angle, the position | `Node` | the place, a mesh, a material, its children | `draw()` |
| the window, clear, swap | `Renderer` | the screen | `render(scene)` |

Look at `Node`. It doesn't copy the mesh. It only **points to** one. So ten cars can point to one car mesh, and each has its own place.

![Four classes. A renderer draws a scene made of nodes. Each node has a place, points to a mesh and to a material, and may have children, which are nodes too.](images/oogapi-classes.svg)

## A mesh that looks after itself
<!-- bite: 63c9e069-5351-4878-83d7-06b55031eb20 -->

This class holds steps 2 and 3 of the caution sign. The OpenGL calls are the same ones. They have only moved into a house:

```python
class Mesh:
    def __init__(self, corners):
        data = (GLfloat * len(corners))(*corners)
        self.count = len(corners) // 5  # 5 numbers a corner
        self.layout = glGenVertexArrays(1)
        glBindVertexArray(self.layout)
        self.buffer = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.buffer)
        glBufferData(GL_ARRAY_BUFFER, ctypes.sizeof(data), data, GL_STATIC_DRAW)
        glVertexAttribPointer(0, 2, GL_FLOAT, False, 20, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(1, 3, GL_FLOAT, False, 20, ctypes.c_void_p(8))
        glEnableVertexAttribArray(1)

    def draw(self):
        glBindVertexArray(self.layout)
        glDrawArrays(GL_TRIANGLES, 0, self.count)

    def close(self):
        glDeleteBuffers(1, [self.buffer])
        glDeleteVertexArrays(1, [self.layout])
```

- `__init__` runs once, when you write `sign = Mesh(CORNERS)`.
- `draw` binds first, every time. So nobody can forget.
- The number of corners is counted, not typed. In the old program you had to remember the 3.

The whole loop now says `sign.draw()`. This is encapsulation: whoever uses the mesh never sees a buffer.

## The method on one page
<!-- bite: 9becfaf9-edae-4285-b87c-21f28fe249d9 -->

1. **List the things** in the picture: cars, wheels, a barrier.
2. **Split each thing** into its shape (mesh), its look (material) and its place (node).
3. **Share** the meshes and materials. Never copy them.
4. **Hang** the parts that move together on one parent: the wheels on the car.
5. **Give every shape the same method**, so that the renderer can draw anything without asking what it is.
6. **Walk the tree** once in every frame, from the top down. Each node gives its place to its children.
7. **Sort by material** before drawing, so that the card changes shaders as few times as possible.
8. **Clean up**: the object that made a buffer deletes it.

**Traps:**

- A child's place is measured from its parent, not from the corner of the scene.
- Turn first, then move. A barrier turns about its own hinge.

## Worked example 1: ten cars, one mesh
<!-- bite: cf0b4731-4764-4030-81e8-952c06059875 -->

A car mesh has 5,000 vertices of 32 bytes each. Ten cars stand in the park. Each car's place is one 4 × 4 matrix, which takes 64 bytes.

**What we know:** 5,000 vertices, 32 bytes each, 10 cars, 64 bytes for each place. **What we want:** bytes for ten copies $= ?$, bytes when they share $= ?$

$$\begin{aligned}
\text{one mesh} &= \text{vertices} \times \text{bytes each} &&\text{put the values in} \\
\text{one mesh} &= 5000 \times 32 &&\text{multiply} \\
\text{one mesh} &= \mathbf{160{,}000 \text{ bytes}}
\end{aligned}$$

If each car has its own copy:

$$\begin{aligned}
\text{copies} &= \text{cars} \times \text{one mesh} &&\text{put the values in} \\
\text{copies} &= 10 \times 160{,}000 &&\text{multiply} \\
\text{copies} &= \mathbf{1{,}600{,}000 \text{ bytes}}
\end{aligned}$$

If they point to one mesh, only the places are ten:

$$\begin{aligned}
\text{shared} &= \text{one mesh} + (\text{cars} \times \text{one place}) &&\text{put the values in} \\
\text{shared} &= 160{,}000 + (10 \times 64) &&\text{multiply in the bracket} \\
\text{shared} &= 160{,}000 + 640 &&\text{add} \\
\text{shared} &= \mathbf{160{,}640 \text{ bytes}}
\end{aligned}$$

That is about ten times less. The eleventh car costs 64 bytes.

![On the left, three cars each with its own mesh block. On the right, three cars whose arrows point to one shared mesh block, with only a small place each.](images/oogapi-shared.svg)

## One question, many answers
<!-- bite: f3223e54-05ed-4b17-95ae-fc3166b98dbe -->

A car body is a rectangle and a wheel is a circle. Must the renderer ask, "Are you a rectangle? Are you a circle?" for every shape? Then each new shape would mean opening the renderer again.

No. Let every shape answer one question: *where are your corners?*

```python
class Shape:
    def corners(self):
        raise NotImplementedError


class Box(Shape):
    def __init__(self, width, height):
        self.width, self.height = width, height

    def corners(self):
        w, h = self.width, self.height
        return [(0, 0), (w, 0), (w, h), (0, h)]


class Disc(Shape):
    def __init__(self, radius, sides=24):
        self.radius, self.sides = radius, sides

    def corners(self):
        step = 2 * math.pi / self.sides
        return [(self.radius * math.cos(i * step), self.radius * math.sin(i * step))
                for i in range(self.sides)]
```

`Box` and `Disc` **inherit** from `Shape`, so each of them is a shape. The renderer calls `shape.corners()` and gets the right answer from either. This is **polymorphism**. Tomorrow you can add a `Triangle`, and the renderer won't even notice.

![A box with four corners and a disc with twenty-four corners both answer the same call, corners, and the renderer joins the points it is given.](images/oogapi-poly.svg)

## Things that hang on other things
<!-- bite: c2aa2535-f43e-429b-b530-edf7e335eb6c -->

When the car moves, its wheels must move with it. You could move the car, then each wheel, and one day you will forget a wheel. So hang the wheels on the car. Each node keeps its place **measured from its parent**. The tree of them is the scene graph.

To find where a point of a node stands, turn it by the node's angle $\theta$, and then add the node's place $(x, y)$:

$$x' = x + p_x\cos\theta - p_y\sin\theta$$

$$y' = y + p_x\sin\theta + p_y\cos\theta$$

- $(p_x, p_y)$ is the point as the node itself sees it.
- $(x', y')$ is the same point as the parent sees it.

Then do it again with the parent's place, and again, until you reach the top. That gives the place in the scene.

![The scene graph of the car park. The park holds two cars and a post. Each car holds two wheels, and the post holds the arm of the barrier.](images/oogapi-tree.svg)

## Worked example 2: the front wheel
<!-- bite: 91a6ea6c-1b12-499a-92af-7f2a40b5fae5 -->

The blue car stands at $(7, 0.4)$ in the park, in metres, and it isn't turned. Its front wheel hangs at $(3.2, 0)$ on the car. Where is the centre of the wheel? And where is it after the car drives forward to $x = 9$?

**What we know:** the centre of the wheel is $(3.2, 0)$ on the car, the car is at $(7, 0.4)$, and $\theta = 0°$, so $\cos\theta = 1$ and $\sin\theta = 0$. **What we want:** $x' = ?$, $y' = ?$

$$\begin{aligned}
x' &= x + p_x\cos\theta - p_y\sin\theta &&\text{put the values in} \\
x' &= 7 + 3.2(1) - 0(0) &&\text{multiply the first pair} \\
x' &= 7 + 3.2 - 0(0) &&\text{multiply} \\
x' &= 7 + 3.2 - 0 &&\text{work it from the left} \\
x' &= \mathbf{10.2 \text{ m}}
\end{aligned}$$

$$\begin{aligned}
y' &= y + p_x\sin\theta + p_y\cos\theta &&\text{put the values in} \\
y' &= 0.4 + 3.2(0) + 0(1) &&\text{multiply the first pair} \\
y' &= 0.4 + 0 + 0(1) &&\text{multiply} \\
y' &= 0.4 + 0 + 0 &&\text{add} \\
y' &= \mathbf{0.4 \text{ m}}
\end{aligned}$$

When the car goes to $x = 9$, only the car's number changes. The wheel still says $(3.2, 0)$, and it now stands at $9 + 3.2 = \mathbf{12.2}$ m. Nobody touched it.

![The blue car before and after it moves 2 metres. The wheel keeps its place of 3.2 metres on the car, and its place in the park goes from 10.2 to 12.2 metres.](images/oogapi-wheel.svg)

## Worked example 3: the barrier goes up
<!-- bite: ae245553-7d8b-41f1-8212-c7a622cda9e9 -->

The post stands at $(13, 0)$. The arm hangs on it at $(0, 1.2)$ and is 4 m long, so the tip of the arm is $(4, 0)$ as the arm sees it. The arm is raised by 90°. Where is the tip?

**What we know:** $p = (4, 0)$, arm at $(0, 1.2)$ with $\theta = 90°$, so $\cos\theta = 0$ and $\sin\theta = 1$; post at $(13, 0)$, not turned. **What we want:** the tip on the post $= ?$, the tip in the park $= ?$

**First the arm**, which gives the tip on the post:

$$\begin{aligned}
x' &= x + p_x\cos\theta - p_y\sin\theta &&\text{put the values in} \\
x' &= 0 + 4(0) - 0(1) &&\text{multiply the first pair} \\
x' &= 0 + 0 - 0(1) &&\text{multiply} \\
x' &= 0 + 0 - 0 &&\text{work it from the left} \\
x' &= \mathbf{0}
\end{aligned}$$

$$\begin{aligned}
y' &= y + p_x\sin\theta + p_y\cos\theta &&\text{put the values in} \\
y' &= 1.2 + 4(1) + 0(0) &&\text{multiply the first pair} \\
y' &= 1.2 + 4 + 0(0) &&\text{multiply} \\
y' &= 1.2 + 4 + 0 &&\text{add} \\
y' &= \mathbf{5.2 \text{ m}}
\end{aligned}$$

**Then the post.** It isn't turned, so its place is only added:

$$\begin{aligned}
\text{tip} &= (13,\ 0) + (0,\ 5.2) &&\text{add each pair} \\
\text{tip} &= \mathbf{(13,\ 5.2)}
\end{aligned}$$

**Your turn.** The arm comes down again, to 0°. Where is the tip now?

<details><summary>Check</summary>

**What we know:** $p = (4, 0)$, arm at $(0, 1.2)$, $\theta = 0°$, post at $(13, 0)$. **What we want:** tip $= ?$

With $\theta = 0°$ nothing turns, so every place is only added:

$$\begin{aligned}
\text{tip} &= \text{post} + \text{arm} + p &&\text{put the values in} \\
\text{tip} &= (13,\ 0) + (0,\ 1.2) + (4,\ 0) &&\text{add the first two} \\
\text{tip} &= (13,\ 1.2) + (4,\ 0) &&\text{add} \\
\text{tip} &= \mathbf{(17,\ 1.2)}
\end{aligned}$$

</details>

![The barrier with its arm raised and lowered. Raised by 90 degrees, the tip is at (13, 5.2). Lowered, it is at (17, 1.2). The hinge is at (13, 1.2).](images/oogapi-barrier.svg)

## The whole car park
<!-- bite: 553b839d-48c5-4984-a7d6-143edd0c540a -->

Save this as `park.py`. It needs only Python. Its renderer doesn't open a window: it writes an SVG, a picture file that any browser can open. The scene doesn't know that, and that is the beauty of it. Write an OpenGL renderer with the same `polygon` method, and the cars won't change by one letter.

```python
# park.py
import math


class Shape:
    def corners(self):
        raise NotImplementedError


class Box(Shape):
    def __init__(self, width, height):
        self.width, self.height = width, height

    def corners(self):
        w, h = self.width, self.height
        return [(0, 0), (w, 0), (w, h), (0, h)]


class Disc(Shape):
    def __init__(self, radius, sides=24):
        self.radius, self.sides = radius, sides

    def corners(self):
        step = 2 * math.pi / self.sides
        return [(self.radius * math.cos(i * step), self.radius * math.sin(i * step))
                for i in range(self.sides)]


class Node:
    def __init__(self, shape=None, colour="grey", x=0, y=0, angle=0):
        self.shape, self.colour = shape, colour
        self.x, self.y, self.angle = x, y, angle
        self.children = []

    def add(self, child):
        self.children.append(child)
        return child

    def place(self, point):
        """Turn the point, then move it: from this node to its parent."""
        px, py = point
        c, s = math.cos(math.radians(self.angle)), math.sin(math.radians(self.angle))
        return self.x + px * c - py * s, self.y + px * s + py * c

    def draw(self, renderer, parents=()):
        chain = (self, *parents)
        if self.shape:
            points = self.shape.corners()
            for node in chain:
                points = [node.place(p) for p in points]
            renderer.polygon(points, self.colour)
        for child in self.children:
            child.draw(renderer, chain)


class SvgRenderer:
    SCALE = 40  # pixels in a metre

    def __init__(self, width, height):
        self.width, self.height, self.parts = width, height, []

    def polygon(self, points, colour):
        k = self.SCALE
        text = " ".join(f"{k * x:.1f},{k * (self.height - y):.1f}" for x, y in points)
        self.parts.append(f'<polygon points="{text}" fill="{colour}"/>')

    def save(self, name):
        w, h = self.SCALE * self.width, self.SCALE * self.height
        with open(name, "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">')
            f.write("".join(self.parts) + "</svg>")


BODY, WHEEL = Box(4, 1.2), Disc(0.4)  # one of each, shared by every car


def make_car(x, colour):
    car = Node(BODY, colour, x, 0.4)
    car.add(Node(WHEEL, "black", 0.8, 0))
    car.add(Node(WHEEL, "black", 3.2, 0))
    return car


park = Node()
red = park.add(make_car(1, "crimson"))
blue = park.add(make_car(7, "royalblue"))
post = park.add(Node(Box(0.3, 1.5), "dimgrey", 13, 0))
arm = post.add(Node(Box(4, 0.2), "orange", 0, 1.2, angle=90))

page = SvgRenderer(18, 6)
park.draw(page)
page.save("park.svg")
print(len(page.parts), "shapes drawn")
```

Find `chain` in `draw`. It holds the node first, then its parent, then its parent's parent. So a corner of a wheel goes through the wheel, the car and the park, in that order.

## Run it, then guess
<!-- bite: 70427bf2-77c7-4745-98e9-64bfc79fc3c5 -->

In the folder with `park.py`, run:

```bash
python3 park.py
```

It should print `8 shapes drawn`. Open `park.svg` in your browser:

![A red car and a blue car, each with two black wheels, and a barrier on the right whose orange arm stands straight up.](images/oogapi-park.svg)

Now put these two lines above `page = SvgRenderer(18, 6)`. **Before you run it, guess:** how many things will move?

```python
blue.x = 8
arm.angle = 0
```

<details><summary>Check</summary>

Four. The blue car moves, and both its wheels go with it, although you never touched them. The arm comes down, and the post stays where it is.

![The same car park. The blue car and its wheels are one metre further right, and the orange arm lies flat.](images/oogapi-park2.svg)

</details>

**Done when:** you have seen both pictures, and the second one still says `8 shapes drawn`.

## Worked example 4: fewer changes of material
<!-- bite: cc62d1f4-1de6-438f-94c8-4201b12e64c6 -->

Before the card can draw with another material, it must change its shader and its colours. That is called a **state change**, and it takes time. Six things are waiting to be drawn, in the order that the tree gives them. Suppose each change takes 0.05 ms:

red sign, blue car, red sign, blue car, black wheel, red sign

**What we know:** the order above, and 0.05 ms for each change. **What we want:** time in this order $= ?$, time when sorted by material $= ?$

In this order the material is different every time, so there are 6 changes:

$$\begin{aligned}
\text{time} &= \text{changes} \times \text{time for one} &&\text{put the values in} \\
\text{time} &= 6 \times 0.05 &&\text{multiply} \\
\text{time} &= \mathbf{0.3 \text{ ms}}
\end{aligned}$$

Sorted, it is red, red, red, blue, blue, black, so there are only 3 changes:

$$\begin{aligned}
\text{time} &= \text{changes} \times \text{time for one} &&\text{put the values in} \\
\text{time} &= 3 \times 0.05 &&\text{multiply} \\
\text{time} &= \mathbf{0.15 \text{ ms}}
\end{aligned}$$

Half the time, and the picture is the same. Because each object carries its own material, the renderer can sort them by itself in one line: `queue.sort(key=lambda node: node.material.name)`.

One warning: glass and other see-through things must be drawn last, from far to near, so they can't be sorted this way.

![Six coloured boxes in the order of the tree, with six changes of material, and the same boxes sorted by colour, with three changes.](images/oogapi-sort.svg)

## In C++, who throws it away?
<!-- bite: 1f1db600-3b50-4407-ae53-ff4e8e9ffe6a -->

Every buffer you make must be deleted one day, or the card's memory fills up. In Python you call `close()` yourself. C++ has something better, the **destructor**: a method that runs by itself when the object's life ends. Its name is the class name with a `~` in front:

```cpp
class Mesh {
public:
    explicit Mesh(const std::vector<float>& corners);
    ~Mesh() {
        glDeleteBuffers(1, &buffer);
        glDeleteVertexArrays(1, &layout);
    }
    Mesh(const Mesh&) = delete;
    Mesh& operator=(const Mesh&) = delete;

    void draw() const;

private:
    GLuint layout = 0;
    GLuint buffer = 0;
    GLsizei count = 0;
};
```

- `private` means that nobody outside the class can touch the buffer. Python has no such lock. There we write `_buffer` as a polite request.
- The two lines with `= delete` forbid copying. If two objects held the same buffer, the first one to die would delete it, and the second would draw nothing.

So how do ten cars share one mesh? Each holds a **pointer** to it, normally a `std::shared_ptr<Mesh>`, which deletes the mesh when the last car is gone.

## APIs that are already made of objects
<!-- bite: 9161cae1-f211-423b-8309-5749256a9bc7 -->

You rarely write all of this yourself. These four have done it:

| API | Language | Good for |
| :-- | :-- | :-- |
| **three.js** | JavaScript | 3D scenes in a web page |
| **VTK** | C++ and Python | coloured results of simulations |
| **Open Cascade** | C++ | exact solids; it is the engine inside FreeCAD |
| **CadQuery** | Python | exact solids in a few lines; it uses Open Cascade |

The first two draw pictures. The last two **make parts**, the way a CAD package does, but from code. That is geometric modelling through an API. This is a plate of 60 × 40 × 5 mm with a 10 mm hole in the middle:

```python
import cadquery as cq

plate = cq.Workplane("XY").box(60, 40, 5).faces(">Z").workplane().hole(10)
print(plate.val().Volume())
cq.exporters.export(plate, "plate.step")
```

Read the long line as a sentence: "on the XY plane make a box, take its top face, work there, and drill a hole." Each method gives back an object, so the next method can go on from there. Change the 10 to a 12, run it again, and you have a new part.

## Worked example 5: check the part by hand
<!-- bite: 63b54874-88dc-4780-b493-3ea79b35a56f -->

An API will gladly make the wrong part. So before you trust the plate, work out its volume and compare it with the number that the program prints.

**What we know:** box 60 × 40 × 5 mm, a round hole of radius $r = 5$ mm that goes through the thickness $t = 5$ mm. **What we want:** $V = ?$

$$\begin{aligned}
V_{\text{box}} &= \text{length} \times \text{width} \times t &&\text{put the values in} \\
V_{\text{box}} &= 60 \times 40 \times 5 &&\text{multiply the first two} \\
V_{\text{box}} &= 2400 \times 5 &&\text{multiply} \\
V_{\text{box}} &= 12{,}000 \text{ mm}^3
\end{aligned}$$

$$\begin{aligned}
V_{\text{hole}} &= \pi r^2 t &&\text{put the values in} \\
V_{\text{hole}} &= \pi \times 5^2 \times 5 &&\text{square 5} \\
V_{\text{hole}} &= \pi \times 25 \times 5 &&\text{multiply the last two} \\
V_{\text{hole}} &= \pi \times 125 &&\text{multiply} \\
V_{\text{hole}} &= 392.7 \text{ mm}^3
\end{aligned}$$

$$\begin{aligned}
V &= V_{\text{box}} - V_{\text{hole}} &&\text{put the values in} \\
V &= 12{,}000 - 392.7 &&\text{subtract} \\
V &= \mathbf{11{,}607.3 \text{ mm}^3}
\end{aligned}$$

The program should print the same number. If it prints 12,000, there is no hole.

![A flat plate, 60 by 40 by 5 millimetres, with a round hole of 10 millimetres in the middle.](images/oogapi-plate.svg)

## Common pitfalls
<!-- bite: 5454c38d-cbc0-4aab-9bbe-15a2026fb5e0 -->

1. **A class for everything.** `RedCar`, `BlueCar` and `GreenCar` differ only in colour. That is one class with a colour field.
2. **Inheriting where you should contain.** Ask "is a" or "has a"? A disc **is a** shape, so it inherits. A car **has a** mesh, so it keeps one in a field.
3. **Copying the mesh for each object.** It works, and it wastes the card's memory.
4. **Giving a child its place in the scene.** Put the wheel at $(3.2, 0)$, not at $(10.2, 0.4)$. Otherwise the car's place is added twice.
5. **Moving before turning.** The barrier then swings round the corner of the park and not round its hinge.
6. **Thinking that objects make it faster.** They make it easier to read and to change. The speed comes from sharing and sorting.

## Check your understanding
<!-- bite: e03bba39-20b7-45a2-ab9d-4ba15694d50d -->

1. <!-- q: mcq id="6e470ea0" -->
   A scene has a bus with four wheels. Which design is best?

   - [ ] `Bus` inherits from `Wheel`
   - [x] The bus is a node with four child nodes that share one wheel mesh
   - [ ] The four wheels are placed in the scene, beside the bus

   <details><summary>Answer</summary>

   Four child nodes that share a mesh. A bus isn't a kind of wheel, and wheels that aren't children stay behind when the bus moves.

   </details>

2. <!-- q: gap id="53560e78" answers="inheritance;polymorphism" -->
   When a class starts from another class and adds to it, that is ___. When different objects answer the same call in their own ways, that is ___.

   <details><summary>Answer</summary>

   Inheritance, polymorphism. A `Disc` is a kind of `Shape`, and both a `Disc` and a `Box` answer `corners()`.

   </details>

3. <!-- q: mcq id="fb798dc0" -->
   Fifty chairs of the same shape and colour stand in a hall. What should each chair keep for itself?

   - [x] Its place
   - [ ] Its place and its own copy of the mesh
   - [ ] Its place, its mesh and its shader

   <details><summary>Answer</summary>

   Only its place. The mesh and the material are the same for all fifty, so the chairs point to one of each.

   </details>

4. <!-- q: mcq id="5f22cdf7" -->
   Why does the C++ `Mesh` class forbid copying?

   - [ ] Copying is too slow
   - [x] Two objects would hold the same buffer, and the first to be destroyed would delete it for both
   - [ ] C++ can't copy objects that have methods

   <details><summary>Answer</summary>

   The buffer has one owner. When a copy dies, its destructor deletes the buffer, and the other object is left with nothing to draw.

   </details>

5. <!-- q: open id="7f141e2c" -->
   A program draws its scene to a window. Now the client also wants the picture as a file. Why is this easy when the renderer is an object?

   <details><summary>Answer</summary>

   The scene only calls the renderer's methods, such as `polygon`. A second renderer with the same methods can write a file instead of filling a window. You give the scene the other renderer, and nothing in the scene changes. That is polymorphism.

   </details>

## Check your understanding: worked problems
<!-- bite: 5c79d230-5a53-40e1-81c2-05b8ebf951de -->

1. <!-- q: exact id="d19d9f96" answer="81280" -->
   A tree mesh has 2,500 vertices of 32 bytes each. Twenty trees share it, and each has a place of 64 bytes. How many bytes is that in all?

   <details><summary>Answer</summary>

   **What we know:** 2,500 vertices, 32 bytes each, 20 trees, 64 bytes a place. **What we want:** shared $= ?$

   $$\begin{aligned}
   \text{one mesh} &= \text{vertices} \times \text{bytes each} &&\text{put the values in} \\
   \text{one mesh} &= 2500 \times 32 &&\text{multiply} \\
   \text{one mesh} &= 80{,}000 \text{ bytes}
   \end{aligned}$$

   $$\begin{aligned}
   \text{shared} &= \text{one mesh} + (\text{trees} \times \text{one place}) &&\text{put the values in} \\
   \text{shared} &= 80{,}000 + (20 \times 64) &&\text{multiply in the bracket} \\
   \text{shared} &= 80{,}000 + 1280 &&\text{add} \\
   \text{shared} &= \mathbf{81{,}280 \text{ bytes}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="20cd6401" answer="(9, 5)" -->
   A crane stands at $(6, 1)$ and isn't turned. A hook hangs on it at $(3, 4)$. Where is the hook in the scene? Give your answer as $(x, y)$.

   <details><summary>Answer</summary>

   **What we know:** crane at $(6, 1)$, hook at $(3, 4)$ on the crane, no turning. **What we want:** place in the scene $= ?$

   $$\begin{aligned}
   \text{place} &= \text{crane} + \text{hook} &&\text{put the values in} \\
   \text{place} &= (6,\ 1) + (3,\ 4) &&\text{add each pair} \\
   \text{place} &= \mathbf{(9,\ 5)}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="dbd7eef9" answer="(5, 9)" -->
   A robot arm stands at $(5, 2)$ and is turned by 90°. Its hand is at $(7, 0)$ as the arm sees it. Where is the hand in the scene? Give your answer as $(x, y)$.

   <details><summary>Answer</summary>

   **What we know:** $p = (7, 0)$, arm at $(5, 2)$, $\cos 90° = 0$, $\sin 90° = 1$. **What we want:** $x' = ?$, $y' = ?$

   $$\begin{aligned}
   x' &= x + p_x\cos\theta - p_y\sin\theta &&\text{put the values in} \\
   x' &= 5 + 7(0) - 0(1) &&\text{multiply the first pair} \\
   x' &= 5 + 0 - 0(1) &&\text{multiply} \\
   x' &= 5 + 0 - 0 &&\text{work it from the left} \\
   x' &= 5
   \end{aligned}$$

   $$\begin{aligned}
   y' &= y + p_x\sin\theta + p_y\cos\theta &&\text{put the values in} \\
   y' &= 2 + 7(1) + 0(0) &&\text{multiply the first pair} \\
   y' &= 2 + 7 + 0(0) &&\text{multiply} \\
   y' &= 2 + 7 + 0 &&\text{add} \\
   y' &= 9
   \end{aligned}$$

   The hand is at $\mathbf{(5, 9)}$.

   </details>

4. <!-- q: exact id="a0bee9a1" answer="4" -->
   Things wait to be drawn in this order of materials: wood, glass bottle, wood, steel, wood, cloth, steel. The glass bottle isn't see-through here, so it can be sorted like the rest. How many material changes are needed after sorting, counting the first one?

   <details><summary>Answer</summary>

   Sorted, all the wood comes together, then the glass, the steel and the cloth. There are 4 different materials, so there are **4** changes. Unsorted, there were 7.

   </details>

## Flashcards
<!-- bite: ceb07c9c-67fe-4c2f-ae70-5ad27365f3d4 -->

1. <!-- card: id="6e0fd63d" --> What is an object-oriented graphics API?

   <details><summary>Answer</summary>

   A graphics API whose parts, such as meshes, materials and scenes, are objects that keep their own data and have methods.

   </details>

2. <!-- card: id="18ddb022" --> What do a mesh, a material and a node each hold?

   <details><summary>Answer</summary>

   Mesh: the shape. Material: the look. Node: the place, with pointers to a mesh and a material, and its children.

   </details>

3. <!-- card: id="7ad9c71f" --> What is a scene graph?

   <details><summary>Answer</summary>

   A tree of objects, where each one's place is measured from its parent.

   </details>

4. <!-- card: id="4c4a4633" --> When should a class inherit, and when should it contain?

   <details><summary>Answer</summary>

   Inherit for "is a" (a disc is a shape). Contain for "has a" (a car has a mesh).

   </details>

5. <!-- card: id="97e72bb4" --> What does a destructor do for a C++ mesh?

   <details><summary>Answer</summary>

   It runs by itself when the object's life ends, and deletes the mesh's buffers from the graphics card.

   </details>

## Practice — independent task
<!-- bite: 8d85d56a-3f30-4fdc-b604-06c687abe705 -->

Work on `park.py`.

1. Write a class `Triangle(Shape)` with a width and a height, and hang a red caution sign on the post.
2. Write a class `CountingRenderer` with its own `polygon` method, which draws nothing and only counts how many shapes of each colour it was given.
3. Give the park to both renderers, without changing `Node`.

**Done when:** the counting renderer says 9 shapes, of which 4 are black, and the sign moves with the post when you change only `post.x`.

## Before moving on
<!-- bite: 91d31713-fd34-4a46-b684-e1a821f5b0ee -->

You are done when you can, with the lesson closed:

- [ ] Split a picture into meshes, materials and nodes.
- [ ] Say why ten cars need one mesh.
- [ ] Find where the tip of a turned arm stands in the scene.
- [ ] Explain polymorphism with two shapes and one renderer.

You can now build a scene, move it, and even make a real part from code. The part still has to be strong enough! **Next:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]], where the model is loaded, bent and checked before anybody cuts metal.

## Related
<!-- bite: 24a3e54e-cd06-438d-9a7e-a80229272520 -->

- [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]]: the same scene graph in 3D, with matrices
- [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]]: what is inside a mesh
- [[computer-graphics/32-the-gpu-graphics-pipeline|The GPU Graphics Pipeline]]: why draw calls and state changes cost time

## About this lesson
<!-- bite: dc388c96-30ce-4a02-b306-53f04c131e61 -->

- **Not run yet:** `park.py`, the OpenGL and C++ classes and the CadQuery plate haven't been run, so the outputs here are what they should print, not what they printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** organising a graphics program with classes: meshes, materials, nodes and renderers, sharing, the scene graph, polymorphism, sorting by material, destructors in C++, and solid modelling through an API. Part of the LAG-SSG 571 (Geometric Modelling with Application Programming Interfaces) outline in the [[unilag-ccmas-systems-engineering/index|CCMAS Systems Engineering]] course guide. The byte counts and times are made up, with easy numbers. Every number is checked, and every picture drawn, by `scripts/diagrams/object_graphics.py`.
