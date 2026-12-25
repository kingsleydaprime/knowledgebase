---
id: adcc8966-d18e-4328-ad0d-2c0ef0fcdfda
---

# Smart Pointers and Interior Mutability

**A smart pointer is a value that points at data elsewhere and manages it; interior mutability lets that data change through a shared handle.**

## Before you start
<!-- bite: f6a4af31-0b3c-4653-ac48-c36547979bc5 -->

You need ownership and borrowing from [[languages/03-rust/03-ownership|03 — Ownership]] and [[languages/03-rust/04-borrowing-and-references|04 — Borrowing and References]]: one owner, moves that invalidate the source, and the one rule — many shared references or one mutable reference, never both at once. You should be able to say why handing a `Vec` to two functions at once defeats the compiler before it starts. This lesson covers the standard ways around that wall when the sharing is real: extra owners counted at runtime, and mutation permitted through a shared handle with the borrow check carried by the value itself.

After this lesson you will be able to:

1. Choose between `Box`, `Rc`, `Arc` and `Weak` for heap data by counting how many owners it genuinely has.
2. Mutate through a shared reference with `Cell` or `RefCell`, say which state the runtime check is in at any line, and predict the panic when two mutable borrows overlap.
3. Build the shared-mutable shape for one thread, `Rc<RefCell<T>>`, and break a reference cycle with `Weak` before it leaks.
4. Read the three refusals — the runtime panic, the thread boundary, and the infinite-size type — for the promise each one is enforcing.

## What smart pointers and interior mutability are
<!-- bite: aedfba1d-abd4-4f06-80da-3321df88e602 -->

[[languages/03-rust/11-collections-and-iterators|Lesson 11]] ended with the bill's lines walked by till and kitchen alike — borrowed immutably, mutated by one loop at a time. But a live bill wants more than that: the till pushes a line while the kitchen reads the total, and both handles should still be there tomorrow. Ownership's one-owner rule does not describe that programme, however the data is passed around. A smart pointer loosens exactly one part of the rule at a time: `Box` keeps one owner but moves the data to the heap, `Rc` allows several owners and counts them, and interior mutability allows change through a shared handle by moving the borrow check from compile time to the moment of use. Each loosening has a named cost, and the cost is the lesson.

## Think of it like this
<!-- bite: ad6b2eb4-76e0-4c4d-b5e1-df7891a62494 -->

Think of a shared office whiteboard. One `Box` is a notebook in a single person's drawer: only they write in it, and it is cleared when they leave. An `Rc` board has several named markers on it at once — anyone holding a marker can read it, and the board is wiped only when the last marker is put down. A `RefCell` is the board with a guard in front of it: readers pass freely together, but the moment someone is writing, the guard turns new readers away until the pen is down.

**Where the analogy stops working.** The guard is a runtime check, not a compiler proof: two writers who grab the board at once do not get a polite refusal at the planning stage, they collide when the second pen touches the board — a panic in a running programme, where the ordinary references would have made the situation unwritable. And the markers are counted, not negotiated: dropping the last marker wipes the board whether or not anyone meant it to be finished.

## Where we stopped
<!-- bite: 6224470c-4dcb-4282-ba23-20200fc83abc -->

`bill/src/main.rs` holds the [[languages/03-rust/11-collections-and-iterators|lesson 11]] programme: `Line` data in a `Vec`, operations in print, dishes counted through the entry API, and iterator chains totalling $7800$. `bill-experiments/` holds the counter and laziness programmes from [[languages/03-rust/11-collections-and-iterators|lesson 11]]. This lesson rewrites `main.rs` around one shared bill counter — an `Rc<RefCell<...>>` the till and the kitchen both push lines into — and runs the recursive `Box` list, the weak-parent tree and the `Deref` experiments whole.

## Terms used in this lesson
<!-- bite: 3c8b7d13-24aa-466d-8304-d76e3cb200ef -->

1. **Smart pointer**: A struct that owns a pointer to data stored elsewhere, usually on the heap, and bundles the pointer with the rules for that data's lifetime. `Box`, `Rc` and `Arc` are the standard three.
2. **Strong count**: The number of owning handles to one `Rc` allocation, kept beside the value and adjusted on every clone and drop. The value is freed when the count reaches $0$.
3. **Interior mutability**: The ability to change a value through a shared reference, by carrying the borrow rule inside the value. `Cell` and `RefCell` are the standard forms, and their checks happen at runtime.
## Terms used in this lesson: continued
<!-- bite: eb2ccd87-a730-4920-b5c6-8e90b51ae4bb -->

4. **Weak pointer**: A non-owning handle to an `Rc` allocation, made with `Rc::downgrade`, that does not count toward the strong count. Its `upgrade()` method hands back an `Rc` while the value is alive, and `None` afterwards — so it can point at a parent without keeping the parent alive.
5. **Deref coercion**: The compiler's automatic conversion through a `Deref` impl, by which `&String` serves where `&str` is expected and `&Vec<T>` where `&[T]` is expected. Implementing `Deref` makes a wrapper transparent to method calls on the wrapped type.
6. **Guard**: A value whose `drop` releases something it was holding — a lock, a borrow, a file. Because guards release on drop, the release happens at scope exit and cannot be forgotten.

## `Box<T>` — heap allocation
<!-- bite: f1f70af5-2d8f-45ac-8704-3c3e813536c1 -->

```rust
// fragment — the simplest smart pointer.
let b = Box::new(5);        // the value lives on the heap; b owns it
```

One owner, heap-allocated, freed on drop: `Box` changes where the value lives, never how many owners it has. Three real uses:

**1. Recursive types**, which otherwise have infinite size:

```rust
// fragment — indirection breaks the size cycle. The refusal runs in worked example 4.
enum List { Cons(i32, Box<List>), Nil }     // without Box: "recursive type has infinite size"
```

A `List` value would otherwise contain a `List`, which contains a `List`, with no end — the compiler refuses the type before any value exists. The `Box` makes each step a pointer of known size, and the chain ends at `Nil`.

## `Box<T>` — heap allocation: trait objects and moves
<!-- bite: 5bbdfe0b-b85d-4fdb-a484-a20ad95f52a8 -->

**2. Trait objects**, which are unsized:

```rust
// fragment — heterogeneous values behind one pointer type.
let shapes: Vec<Box<dyn Shape>> = vec![Box::new(Circle), Box::new(Square)];
```

[[languages/03-rust/09-traits|Lesson 09]]'s `dyn` dispatch already leans on this: a trait object has no compile-time size, so it can only live behind a pointer, and `Box` is the owning one.

**3. Moving a large value without copying it** — though this matters less than people assume, since moves are memcpy and the optimiser often elides them. The pointer is what a move transfers either way; the heap placement is the part `Box` guarantees.
## `Box<T>` — heap allocation: what one owner buys
<!-- bite: 8f0ea5f4-c9ba-45ed-a9cf-683b02801491 -->

Because `Box` keeps the one-owner rule intact, everything from [[languages/03-rust/03-ownership|lesson 03]] and [[languages/03-rust/04-borrowing-and-references|lesson 04]] still applies unchanged: the boxed value moves by move, borrows as `&T` or `&mut T` through deref, and drops exactly once. The bill programme opens with the plain case — a boxed total printed through `*`, and a boxed closure called through the box — because the later types in this lesson are all variations on this single shape with the ownership rule relaxed in one named place.

## `Rc<T>` — multiple owners, single-threaded
<!-- bite: 7313b564-c16e-485c-a5a0-402de035b5cb -->

```rust
// fragment — reference counting in three lines. Run whole in the bill program.
use std::rc::Rc;

let a = Rc::new(vec![1, 2, 3]);
let b = Rc::clone(&a);          // NOT a deep copy — increments the refcount
println!("{}", Rc::strong_count(&a));   // 2
```

Reference counting. The value drops when the last `Rc` does. Use it when a value genuinely has several owners and no single one outlives the others — a graph node, a shared config, a tree where children reference parents.

`Rc::clone(&a)` over `a.clone()` is a strong convention: it signals "cheap refcount bump" rather than "deep copy" at the call site. The two spellings do the same work; the associated-function spelling tells the reader which work that is.

**`Rc` gives you shared _immutable_ access.** You cannot get a `&mut` out of it while more than one exists, because that would break the borrow rule. `Rc::get_mut` returns `Some` only when the strong and weak counts show this handle is the sole owner — the bill programme prints the `None` case with clones alive and the `Some` case on a solo `Rc`. Combining shared ownership with mutation needs `RefCell`, below.
## `Rc<T>` — multiple owners, single-threaded: the thread boundary
<!-- bite: 514c44c0-2326-41e6-ab58-6d79f139b53e -->

**`Rc` is not thread-safe** — its counter isn't atomic. That's deliberate: you don't pay for atomics you don't use, and the compiler stops you sharing it across threads because `Rc` isn't `Send`. The refusal is run whole in worked example 4, and the threaded mirror, `Arc`, is the next lesson's first tool.

## Interior mutability
<!-- bite: be5d2624-f784-4079-ab7b-4f2e84200e42 -->

The idea: **mutate through a shared reference**, with the borrow rule enforced at _runtime_ instead of compile time.

```rust
// fragment — the core spelling.
use std::cell::RefCell;

let c = RefCell::new(5);
*c.borrow_mut() += 1;        // mutating through &self
let v = *c.borrow();
```

|              | Check        | Cost of breaking it |
| ------------ | ------------ | ------------------- |
| `&`/`&mut`   | compile time | won't compile       |
| `RefCell<T>` | runtime      | **panics**          |
## Interior mutability: when the check fires
<!-- bite: a5632fb6-2137-4bb1-8834-356fc7a53fb9 -->

```rust
// fragment — the runtime check firing. The panic runs whole in worked example 4.
let b1 = c.borrow_mut();
let b2 = c.borrow_mut();     // PANIC: second mutable borrow while the first is live
```

You haven't escaped the rule, you've moved when it's checked. That's a real trade — a bug that would have been a compile error is now a crash in production. Use `try_borrow_mut()` where a panic is unacceptable: it hands back a `Result` whose `Err` the caller handles, instead of unwinding. The bill programme holds one mutable borrow and prints both `try_` refusals as `true`.
## Interior mutability: Cell, RefCell, OnceLock
<!-- bite: ea558562-3968-4d07-99a2-9cd642c81b4a -->

- **`Cell<T>`** — for `Copy` types. No borrowing at all: `get()` copies out, `set()` writes in. No runtime check, no panic, and cheaper. Prefer it when the type is `Copy`. The bill programme's served counter is a `Cell<u32>` incremented through `&self` by two different `Rc` handles.
- **`RefCell<T>`** — for anything, with the runtime check. `borrow()` hands out shared borrows that may coexist, `borrow_mut()` hands out the exclusive one, and the flag is a plain counter in the value — cheap, and exactly as thread-unsafe as it looks.
- **`OnceCell<T>` / `OnceLock<T>`** — write exactly once, then read forever. The clean lazy-initialisation primitive; `OnceLock` is the thread-safe one and replaces the old `lazy_static` crate. Worked example 1 initialises one twice and proves the closure ran once.

## `Rc<RefCell<T>>` — shared mutable state
<!-- bite: 982a8905-945c-4baa-8a94-f3c9b4e15e4f -->

The combination, and the standard shape for graphs and observer patterns:

```rust
// fragment — the shared bill book. Run whole in the bill program below.
let shared = Rc::new(RefCell::new(Vec::new()));
let a = Rc::clone(&shared);
let b = Rc::clone(&shared);

a.borrow_mut().push(1);
b.borrow_mut().push(2);
println!("{:?}", shared.borrow());   // [1, 2]
```

`Rc` gives multiple owners; `RefCell` gives mutation. Its thread-safe counterpart is `Arc<Mutex<T>>`, and the parallel is exact: atomic count for plain count, lock for borrow flag. The next lesson builds the threaded half of that pair.

**Treat this as a smell in a first draft.** It's the right answer for genuinely shared graph-shaped data and the wrong answer for "the borrow checker was annoying me." Try restructuring first: an arena with indices instead of pointers (`Vec<Node>` plus `usize` handles) is often simpler, faster, and sidesteps the whole problem — the indices are copied values, and every borrow of the arena is an ordinary, compiler-checked borrow.

## Reference cycles leak
<!-- bite: 5ea327da-0130-4e90-9b49-adb93e5a6a24 -->

```rust
// fragment — two strong handles facing each other.
struct Node { children: RefCell<Vec<Rc<Node>>>, parent: RefCell<Weak<Node>> }
```

Two `Rc`s pointing at each other never reach zero, and the memory is never freed. **Rust prevents use-after-free, not leaks** — a leak is memory-safe, so it's outside the guarantee. `std::mem::forget` is even a safe function: forgetting a value is always sound, merely untidy.

The fix is `Weak<T>`: a non-owning reference that doesn't affect the count.

```rust
// fragments — the downgrade and the upgrade.
let weak: Weak<Node> = Rc::downgrade(&strong);
if let Some(rc) = weak.upgrade() { }   // Option<Rc<T>> — None if it's been dropped
```

The convention that avoids cycles: **children hold `Rc` to their data, parents are held as `Weak`.** Ownership flows one direction; back-references are weak. Worked example 2 builds exactly this tree and prints the counts at each step — the weak pointer bumps the weak count while the strong count stays where it was.

## `Deref` and deref coercion
<!-- bite: f048a3b8-bec3-4963-b379-c18170f644f0 -->

```rust
// fragment — making a wrapper transparent.
impl Deref for MyBox<T> {
    type Target = T;
    fn deref(&self) -> &T { &self.0 }
}
```

Implementing `Deref` makes a wrapper transparent — `*b` works, and methods on `T` are callable on `MyBox<T>`. Worked example 3 runs a `MyBox` whole and prints through the deref.

**Deref coercion** is why `&String` works where `&str` is expected, and why `&Vec<T>` works for `&[T]`. The compiler inserts the conversion:

```rust
// fragment — the coercion at a call site.
fn hello(name: &str) { }
let s = String::from("k");
hello(&s);           // &String → &str, automatically
```

Don't implement `Deref` for your own non-pointer types just to get method inheritance. It's a documented anti-pattern — `Deref` means "this _is_ a smart pointer", and abusing it makes method resolution confusing.

## `Drop`, again
<!-- bite: fccbcabd-3ded-451c-b373-a55d97d10f50 -->

```rust
// fragment — a guard releasing on drop.
impl Drop for Guard {
    fn drop(&mut self) { println!("released"); }
}
```

Runs deterministically at scope exit, in reverse declaration order. This is what makes `MutexGuard` work — the lock releases when the guard drops, so you cannot forget to unlock. It's also why Rust needs no `finally`, no `defer`, and no `try-with-resources`. Worked example 3 prints the release lines in scope order, with one guard dropped early by name to show the difference.

`std::mem::drop(x)` drops early by taking ownership. You can't call `x.drop()` directly, since that would leave a double-drop — the method form moves the value out of a live binding, and the compiler refuses it for exactly that reason.

## Choosing
<!-- bite: ce652f74-371f-4521-b889-c4a61a33a818 -->

| Need                                    | Use                      |
| --------------------------------------- | ------------------------ |
| One owner, heap                         | `Box<T>`                 |
| Several owners, one thread              | `Rc<T>`                  |
| Several owners, many threads            | `Arc<T>`                 |
| Mutate a `Copy` through `&`             | `Cell<T>`                |
| Mutate anything through `&`, one thread | `RefCell<T>`             |
| Mutate through `&`, many threads        | `Mutex<T>` / `RwLock<T>` |
| Shared mutable, one thread              | `Rc<RefCell<T>>`         |
| Shared mutable, many threads            | `Arc<Mutex<T>>`          |
| Break a cycle                           | `Weak<T>`                |
| Initialise once, read often             | `OnceLock<T>`            |

The single-threaded and multi-threaded columns are exact mirrors, which makes the set easier to remember than it first looks. Read the table by the question in its first column — how many owners, how many threads, must it change through a shared handle — and each row's answer follows from those three facts alone.

## The bill program now shares a counter
<!-- bite: 57a48fbe-cd8d-4598-abce-e22f55649c8e -->

Replace `bill/src/main.rs` with this complete version and run it with `cargo run` from inside `bill/`. The till and the kitchen hold clones of one `Rc<RefCell<...>>` bill book, a `Cell` counter is served through `&self`, and a `Weak` handle watches the book's lifetime from outside:

```rust
use std::cell::{Cell, RefCell};
use std::rc::Rc;

struct Counter {
    served: Cell<u32>,
}

impl Counter {
    fn serve(&self) {
        self.served.set(self.served.get() + 1);
    }
}

struct Guard(&'static str);

impl Drop for Guard {
    fn drop(&mut self) {
        println!("released {}", self.0);
    }
}

fn main() {
    let boxed_total = Box::new(7800u32);
    println!("boxed total {}", *boxed_total);
    let boxed_fn: Box<dyn Fn(u32) -> u32> = Box::new(|x| x + 100);
    println!("boxed fn {}", boxed_fn(50));

    let shared = Rc::new(RefCell::new(Vec::<String>::new()));
    println!("after create strong {}", Rc::strong_count(&shared));
    let till = Rc::clone(&shared);
    let kitchen = Rc::clone(&shared);
    println!("after two clones strong {}", Rc::strong_count(&shared));
    till.borrow_mut().push("jollof".to_string());
    kitchen.borrow_mut().push("beans".to_string());
    println!("shared entries {:?}", shared.borrow());

    let mut co_owner = Rc::clone(&shared);
    println!(
        "get_mut with other owners: {:?}",
        Rc::get_mut(&mut co_owner)
    );

    let mut solo = Rc::new(5);
    if let Some(value) = Rc::get_mut(&mut solo) {
        *value += 1;
    }
    println!("solo after get_mut {solo}");

    let cell = RefCell::new(5);
    *cell.borrow_mut() += 1;
    println!("cell after mutate {}", *cell.borrow());
    let held = cell.borrow_mut();
    println!(
        "try second mut borrow is err: {}",
        cell.try_borrow_mut().is_err()
    );
    println!(
        "try shared while mut held is err: {}",
        cell.try_borrow().is_err()
    );
    drop(held);
    println!("cell after release {}", *cell.borrow());

    let counter = Rc::new(Counter {
        served: Cell::new(0),
    });
    let till_counter = Rc::clone(&counter);
    till_counter.serve();
    counter.serve();
    counter.serve();
    println!("served through shared &self: {}", counter.served.get());

    let weak = Rc::downgrade(&shared);
    println!("weak count {}", Rc::weak_count(&shared));
    println!(
        "upgrade while alive len: {}",
        weak.upgrade().map(|rc| rc.borrow().len()).unwrap_or(99)
    );
    drop(kitchen);
    drop(till);
    drop(co_owner);
    println!("strong after dropping clones {}", Rc::strong_count(&shared));
    drop(shared);
    println!(
        "upgrade after last owner dropped: {:?}",
        weak.upgrade().map(|_| "some")
    );

    {
        let _first_till = Guard("till");
        let _second_kitchen = Guard("kitchen");
        println!("inside guard scope");
    }
    println!("after guard scope");
}
```

**Done when** the strong count has printed $1$, then $3$, then back through $2$'s neighbours to $1$, the `get_mut` calls have answered `None` with owners alive and updated the solo value from $5$ to $6$, both `try_` refusals have printed `true`, the served counter reads $3$ through shared handles, the weak upgrade has gone from a length of $2$ to `None`, and the two guards have released in reverse order, kitchen before till.

## Seeing the counts and the states
<!-- bite: 6f18d657-e821-49a8-abc6-bf5140f172e2 -->

The counts and the runtime states pictured, from the runs above: strong counts $1$ to $3$ and back to $0$, a weak count that never keeps anything alive, and the `RefCell`'s three states with the panic waiting in the third:

![The Rc strong counts and RefCell states pictured as one Rc created at strong count 1 cloned to 2 then 3 for shared entries jollof and beans, a weak pointer at weak count 1 upgrading while alive and to None after the last drop, beside the RefCell in its mutably borrowed state where a second mutable borrow panics](images/rust-rc-refcell.svg)

## Worked example 1: Box, Rc, Cell and OnceLock whole
<!-- bite: 9b13d6e4-0b73-40b4-9e9c-dc9e6687e74d -->

Save as `bill-experiments/smart_check.rs` and run it from `bill-experiments/` with `rustc smart_check.rs && ./smart_check`. The recursive list that needs `Box`, the counting `Rc`, the runtime-checked `RefCell`, the check-free `Cell`, and the initialise-once `OnceLock`, each in a few lines:

```rust
use std::cell::{Cell, RefCell};
use std::rc::Rc;
use std::sync::OnceLock;

enum List {
    Cons(i32, Box<List>),
    Nil,
}

fn list_sum(list: &List) -> i32 {
    match list {
        List::Cons(value, rest) => value + list_sum(rest),
        List::Nil => 0,
    }
}

fn main() {
    let list = List::Cons(
        1,
        Box::new(List::Cons(2, Box::new(List::Cons(3, Box::new(List::Nil))))),
    );
    println!("list sum {}", list_sum(&list));

    let a = Rc::new(vec![1, 2, 3]);
    println!("rc strong start {}", Rc::strong_count(&a));
    let b = Rc::clone(&a);
    println!("after clone strong {}", Rc::strong_count(&a));
    drop(b);
    println!("after drop strong {}", Rc::strong_count(&a));

    let cell = RefCell::new(5);
    *cell.borrow_mut() += 1;
    let value = *cell.borrow();
    println!("refcell value {value}");

    let counter = Cell::new(0);
    counter.set(counter.get() + 1);
    counter.set(counter.get() + 1);
    println!("cell counter {}", counter.get());

    let once = OnceLock::new();
    let init_calls = Cell::new(0);
    let first = once.get_or_init(|| {
        init_calls.set(init_calls.get() + 1);
        "jollof".to_string()
    });
    let second = once.get_or_init(|| {
        init_calls.set(init_calls.get() + 1);
        "beans".to_string()
    });
    println!("once first {first} second {second} init calls {}", init_calls.get());
}
```

## Worked example 1: the trace
<!-- bite: b73d4266-1f7c-4ba2-a934-fc19594281c9 -->

```text
list sum 6
rc strong start 1
after clone strong 2
after drop strong 1
refcell value 6
cell counter 2
once first jollof second jollof init calls 1
```

The list sums by recursion from the tail: $3 + 0 = 3$ at the innermost cons, then $2 + 3 = 5$, then $1 + 5 = 6$ — each step's tail is the same `list_sum` call on the boxed rest. The `Rc` lines are the count doing exactly what the picture shows: created at $1$, cloned to $2$, dropped back to $1$, with the vector itself never copied.

The last three lines pair the interior-mutability choices. `RefCell` mutated $5$ to $6$ through a shared handle and read it back the same way. `Cell` counted two `set` calls with no borrow in sight. And the `OnceLock` answered both calls with `"jollof"` — the second initialiser, which would have said `"beans"`, never ran, and the counter underneath proves it ran exactly once.
## Worked example 2: a tree with a weak parent
<!-- bite: 037e5723-eac4-4852-8102-0faa3c746a4c -->

Save as `bill-experiments/cycle_check.rs` and run it from `bill-experiments/` with `rustc cycle_check.rs && ./cycle_check`. Children hold strong handles downward, the parent is held weakly upward, and `Drop` prints each node's end in the order the counts dictate:

```rust
use std::cell::RefCell;
use std::rc::{Rc, Weak};

struct Node {
    name: String,
    children: RefCell<Vec<Rc<Node>>>,
    parent: RefCell<Weak<Node>>,
}

impl Node {
    fn new(name: &str) -> Rc<Self> {
        Rc::new(Node {
            name: name.to_string(),
            children: RefCell::new(Vec::new()),
            parent: RefCell::new(Weak::new()),
        })
    }
}

impl Drop for Node {
    fn drop(&mut self) {
        println!("dropping {}", self.name);
    }
}

fn main() {
    let root = Node::new("root");
    let child = Node::new("child");
    *child.parent.borrow_mut() = Rc::downgrade(&root);
    root.children.borrow_mut().push(Rc::clone(&child));
    println!(
        "root strong {} weak {}",
        Rc::strong_count(&root),
        Rc::weak_count(&root)
    );
    match child.parent.borrow().upgrade() {
        Some(parent) => println!("child parent is {}", parent.name),
        None => println!("child parent gone"),
    }
    println!(
        "strong child while root holds it {}",
        Rc::strong_count(&child)
    );
    drop(root);
    println!("after root dropped, child strong {}", Rc::strong_count(&child));
    drop(child);
}
```

## Worked example 2: the trace
<!-- bite: fe7e6b33-a9f2-459a-8238-2b594e8ff641 -->

```text
root strong 1 weak 1
child parent is root
strong child while root holds it 2
dropping root
after root dropped, child strong 1
dropping child
```

The first line is the weak pointer's whole trick in numbers: the root's strong count is still $1$ — its own handle — while its weak count is $1$ for the child's back-reference. The upgrade in the `match` finds the parent alive and prints its name. The child's strong count is $2$ because the root's `children` vector holds a clone beside the local handle.

Dropping the root handle prints `dropping root` and frees the root node — whose field drops the vector, whose element was the second child handle. The local child handle survives at strong count $1$, which is why the next line can still print it, and the final `drop(child)` ends the child last. Ownership flowed one direction, so every count reached zero and nothing leaked.
## Worked example 3: Deref and guards whole
<!-- bite: 93f5385e-6d56-490e-a676-1c3c66997f57 -->

Save as `bill-experiments/mybox_check.rs` and run it from `bill-experiments/` with `rustc mybox_check.rs && ./mybox_check`. A hand-written `Deref`, the coercion at a normal call, and guards releasing in scope order with one dropped early by name:

```rust
use std::ops::Deref;

struct MyBox<T>(T);

impl<T> MyBox<T> {
    fn new(value: T) -> Self {
        MyBox(value)
    }
}

impl<T> Deref for MyBox<T> {
    type Target = T;

    fn deref(&self) -> &T {
        &self.0
    }
}

struct Guard(&'static str);

impl Drop for Guard {
    fn drop(&mut self) {
        println!("released {}", self.0);
    }
}

fn hello(name: &str) {
    println!("hello {name}");
}

fn main() {
    let boxed = MyBox::new(42);
    println!("mybox deref {}", *boxed);

    let dish = String::from("jollof");
    hello(&dish);

    {
        let _till = Guard("till");
        let second = Guard("kitchen");
        println!("inside scope");
        drop(second);
        println!("after explicit drop");
    }
    println!("after scope");

    let early = Guard("early");
    drop(early);
    println!("after early drop line");
}
```

## Worked example 3: the trace
<!-- bite: 2554d069-16ce-4af2-9841-e9a8e988aaea -->

```text
mybox deref 42
hello jollof
inside scope
released kitchen
after explicit drop
released till
after scope
released early
after early drop line
```

`*boxed` prints $42$ — the star goes through `MyBox`'s `Deref` to the integer inside, which is the transparency the impl promises. `hello(&dish)` passes a `&String` where `&str` is expected, and the coercion inserts the deref; nobody wrote it by hand.

The guard lines are `Drop` order made audible. Inside the scope, "till" is declared first and "kitchen" second; the explicit `drop(second)` releases the kitchen while the scope is still open, and the scope's end then releases the till — reverse declaration order for the ones left to scope exit. The last pair shows `mem::drop` by name: `early` releases before its line's own print, not at the end of `main`.
## Worked example 4: the refusals and the panic
<!-- bite: bbdbe0fe-4f41-4617-9f58-001737afdb67 -->

Three complete programmes, each an **intentional failure**. First, the runtime borrow check firing. Save as `bill-experiments/double_borrow_panic.rs` and run `rustc double_borrow_panic.rs && ./double_borrow_panic` from `bill-experiments/`. This programme compiles and then panics when run:

```rust
use std::cell::RefCell;

fn main() {
    let c = RefCell::new(5);
    let _a = c.borrow_mut();
    let _b = c.borrow_mut();
    println!("never reached");
}
```

```text
thread 'main' panicked at double_borrow_panic.rs:6:16:
RefCell already borrowed
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

The process exits with code $101$.
## Worked example 4: the thread boundary refusal
<!-- bite: 608b8dcc-4d6f-434a-adf3-a9265a7a70ef -->

Second, the shared book sent to a thread. Save as `bill-experiments/rc_thread.rs` and run `rustc rc_thread.rs` from `bill-experiments/`. This programme is also an **intentional failure**:

```rust
use std::rc::Rc;

fn main() {
    let rc = Rc::new(vec![1, 2, 3]);
    let handle = std::thread::spawn(move || println!("{rc:?}"));
    handle.join().unwrap();
}
```

```text
error[E0277]: `Rc<Vec<i32>>` cannot be sent between threads safely
 --> rc_thread.rs:5:37
  |
5 |     let handle = std::thread::spawn(move || println!("{rc:?}"));
  |                  ------------------ -------^^^^^^^^^^^^^^^^^^^
  |                  |                  |
  |                  |                  `Rc<Vec<i32>>` cannot be sent between threads safely
  |
  = help: within `{closure@rc_thread.rs:5:37: 5:44}`, the trait `Send` is not implemented for `Rc<Vec<i32>>`
```

## Worked example 4: the infinite-size refusal
<!-- bite: 2aecbd10-5e60-4325-93fc-ac54711d2577 -->

Third, the recursive type with nothing between the steps. Save as `bill-experiments/infinite_size.rs` and run `rustc infinite_size.rs` from `bill-experiments/`. This programme is also an **intentional failure**:

```rust
enum List {
    Cons(i32, List),
    Nil,
}

fn main() {
    let _x = List::Nil;
}
```

```text
error[E0072]: recursive type `List` has infinite size
 --> infinite_size.rs:1:1
  |
2 |     Cons(i32, List),
  |               ---- recursive without indirection
  |
help: insert some indirection (e.g., a `Box`, `Rc`, or `&`) to break the cycle
  |
2 |     Cons(i32, Box<List>),
  |               ++++    +
```

## Worked example 4: reading the three refusals
<!-- bite: b1575d9d-947e-4ec5-a081-5c2da26e6d43 -->

Each failure guards a different promise. The panic is the borrow rule itself, moved to runtime: on `rustc` 1.96.0 its message is the short `RefCell already borrowed`, while `BorrowMutError` is the `Err` type `try_borrow_mut` hands back — the non-panicking spelling the bill programme prints instead: the values were perfectly ordinary, the overlap was the bug, and on a `RefCell` the overlap is discovered when the second borrow is taken rather than when the programme is written — which is why `try_borrow_mut` exists for the places a panic is not an acceptable answer. E0277 is the thread boundary doing [[languages/03-rust/13-concurrency|lesson 13]]'s work early: `Rc`'s plain counter cannot be bumped from two threads at once, so the type is not `Send` and the spawn refuses it at compile time, where an atomic counter would have made the same programme legal. E0072 is the oldest of the three — a type that contains itself at full size cannot be laid out at all, and `Box` is the indirection the error itself names.

**Done when** the panic has been read whole with its exit code, the `Rc` programme has been rewritten with `Arc` to print its vector from the thread, and the `List` enum has gained its `Box` and summed to $6$.

## The Rust in this lesson
<!-- bite: 96287031-42ca-4da8-8d31-c2bf5107d91d -->

1. **Box keeps one owner**: heap placement and recursive types, with moves, borrows and drop unchanged from an ordinary value.
2. **Rc counts owners**: clones bump a strong count beside the value, the last drop frees it, and `get_mut` answers only for a sole owner — all single-threaded, because the count is not atomic.
3. **Interior mutability moves the check**: `Cell` for `Copy` values with no check at all, `RefCell` for anything with a runtime flag whose violation panics, and `try_borrow_mut` where the panic must become a handled `Err`.
4. **The shared-mutable pair**: `Rc<RefCell<T>>` on one thread mirrors `Arc<Mutex<T>>` across threads — shared ownership outside, checked mutation inside.
## The Rust in this lesson: continued
<!-- bite: 0a3832e9-219e-429d-a348-7f7d97b7b235 -->

5. **Weak breaks cycles**: a downgrade that counts weakly, upgrades to an owner while the value lives, and reports `None` after — children strong, parents weak, and every count able to reach zero.
6. **Deref and Drop as plumbing**: `Deref` makes a wrapper transparent and feeds coercion; `Drop` runs guards at scope exit in reverse order, which is what every lock in the next lesson relies on.

## Common pitfalls and traps
<!-- bite: 7a305ce3-de0a-4d76-88ea-baedc366b2e8 -->

1. **Reaching for `Rc<RefCell<T>>` first.** Shared mutable everything is usually a programme whose ownership was never drawn. Restructure around one owner, or an arena of indices, and keep the shared shape for data that is genuinely graph-shaped.
2. **Letting a `RefCell` panic be the error handling.** The panic unwinds through whoever called the borrowing code. Where an overlap is a real possibility rather than a programming error, `try_borrow_mut` returning its `Err` is the honest interface.
3. **Strong handles in both directions.** A parent `Rc` and a child `Rc` facing each other leak by design — no count reaches zero, and the memory is never freed. The back-reference is `Weak`, always.
## Common pitfalls and traps: continued
<!-- bite: f1823b78-97ff-4ef4-82be-474bc39e7c2a -->

4. **Reading `clone` on an `Rc` as a copy of the data.** `Rc::clone` bumps a counter; the value is shared, not duplicated. Code that needs independent values needs an actual deep copy of the contents.
5. **Implementing `Deref` for method inheritance.** `Deref` advertises "this is a smart pointer"; using it to borrow another type's methods makes resolution surprising and coercions appear where nobody expected them.
6. **Calling `x.drop()` directly.** The method form moves the value out of its binding into the call, and the compiler refuses it. Early release is spelled `std::mem::drop(x)`, which takes ownership on purpose.

## Check your understanding
<!-- bite: 9fb21c81-2749-47e2-a3ce-c22dd6df56c2 -->

Try each one before you open the answer.

1. <!-- q: exact id="28bfa8fb" answer="2" accept="2|two" -->
   ```rust
   let a = Rc::new(vec![1, 2, 3]);
   let b = Rc::clone(&a);
   let c = Rc::clone(&a);
   drop(b);
   ```
   Type `Rc::strong_count(&a)` at this point.
   <details><summary>Answer</summary>

   $2$. Creation made $1$, the two clones raised it through $2$ to $3$, and dropping `b` brought it back to $2$ — `a` and `c` still own the vector between them.

   </details>

2. <!-- q: mcq id="553472a0" -->
   Two `borrow_mut()` guards from the same `RefCell` are live at once in one thread. What happens, and when?
   - [ ] A compile error at the second `borrow_mut()` call
   - [x] A panic at runtime when the second borrow is taken, `RefCell already borrowed`
   - [ ] The second borrow silently waits for the first to drop
   - [ ] Undefined behaviour, because the check is missing

   <details><summary>Answer</summary>

   A runtime panic. The flag inside the `RefCell` sees the first mutable borrow still held and panics on the second request — the borrow rule enforced at the moment of use instead of at compile time, which is the whole interior-mutability trade.

   </details>

3. <!-- q: gap id="34c66a2b" answers="Weak" accept="Weak|weak" -->
   A child's back-reference to its parent must not keep the parent's strong count above zero. The handle type for that direction is ___.
   <details><summary>Answer</summary>

   `Weak`. A `Weak` handle counts weakly, so the parent can still reach strong count $0$ and drop, after which the child's `upgrade()` returns `None`.

   </details>

4. <!-- q: exact id="b823a722" answer="None" accept="none|None" -->
   ```rust
   let a = Rc::new(RefCell::new(vec![1]));
   let b = Rc::clone(&a);
   let mut handle = Rc::clone(&a);
   ```
   Type what `Rc::get_mut(&mut handle)` returns at this point.
   <details><summary>Answer</summary>

   `None`. Three strong handles exist, so no handle is the sole owner and no `&mut` to the contents can be handed out — the borrow rule again, read off the count instead of the references.

   </details>

5. <!-- q: mcq id="93a2071b" -->
   Why is `Rc::clone(&a)` preferred over `a.clone()` in most Rust codebases?
   - [ ] It is faster, because it skips the `Clone` trait
   - [ ] It clones deeply, where `a.clone()` would not
   - [x] It signals a cheap refcount bump at the call site, not a deep copy of the value
   - [ ] It is required by the compiler whenever `a` is shared

   <details><summary>Answer</summary>

   The spelling is the documentation. `Rc::clone` says exactly one thing happens — a counter increments — while `.clone()` on a value readers may assume is a deep copy. Both compile to the same bump; the associated function keeps nobody guessing.

   </details>

6. <!-- q: open id="bb1c7219" -->
   In your own words: why can a memory leak through an `Rc` cycle never produce use-after-free, and what does that tell you about which guarantee Rust actually makes?

   <details><summary>Answer</summary>

   Model answer: a cycle keeps every strong count above zero forever, so the value is never freed while any handle to it exists — nothing can be freed early and then touched. Rust's guarantee is memory safety, not reclamation: leaked memory is still-owned memory, which is why the leak is a bug of tidiness rather than of soundness, and why `mem::forget` is a safe function.

   </details>

## Check your understanding: worked problems
<!-- bite: 73a996fa-5819-4322-80c9-157281a64a9e -->

1. <!-- q: exact id="d1b6798e" answer="6" accept="6|six" -->
   ```rust
   enum List { Cons(i32, Box<List>), Nil }
   fn list_sum(list: &List) -> i32 {
       match list { List::Cons(v, rest) => v + list_sum(rest), List::Nil => 0 }
   }
   let list = List::Cons(4, Box::new(List::Cons(2, Box::new(List::Nil))));
   println!("{}", list_sum(&list));
   ```
   Type the printed sum.
   <details><summary>Answer</summary>

   $6$. The recursive step adds the head to the tail's sum: $2 + 0 = 2$ for the inner cons, then $4 + 2 = 6$ for the whole list.

   </details>

2. <!-- q: exact id="01522a75" answer="4" accept="4|four" -->
   ```rust
   let counter = Cell::new(10);
   counter.set(counter.get() + 1);
   counter.set(counter.get() + 1);
   counter.set(0);
   counter.set(counter.get() + 4);
   ```
   Type `counter.get()`.
   <details><summary>Answer</summary>

   $4$. The two increments take the cell to $12$, the `set(0)` replaces the contents wholesale, and the last increment adds $4$ — `Cell` for a `Copy` value never borrows, so every line is an ordinary read and write.

   </details>

3. <!-- q: mcq id="9a5bf82e" -->
   ```rust
   let cell = RefCell::new(5);
   let held = cell.borrow_mut();
   ```
   What does `cell.try_borrow_mut()` return while `held` is live?
   - [ ] `Ok` with a second mutable borrow
   - [x] `Err`, with no panic and no borrow taken
   - [ ] It blocks until `held` drops

   <details><summary>Answer</summary>

   `Err`. The flag shows a mutable borrow outstanding, so the `try_` form refuses politely — the same check `borrow_mut` performs, with the panic replaced by a value the caller handles.

   </details>

4. <!-- q: exact id="93b2954a" answer="kitchen-till" accept="kitchen-till|kitchen then till|kitchen,till" -->
   Two guards are declared in a block, `till` first and `kitchen` second, and neither is dropped early. Type the release order, joined by a hyphen.
   <details><summary>Answer</summary>

   kitchen-till. Guards drop at scope exit in reverse declaration order, so the second-declared kitchen releases before the till — the order worked example 3 prints.

   </details>

## Practice — independent task
<!-- bite: f6c41664-ef58-40a4-a6d3-9bfd482fb370 -->

In `bill/` and `bill-experiments/`, without looking back at the worked examples:

1. Push three dish names into an `Rc<RefCell<Vec<String>>>` through two different clones, then print the length through the original handle.
2. Rewrite the double-borrow panic programme so the second borrow goes through `try_borrow_mut` and prints its `Err` instead of unwinding.
3. Build a parent and child node with the child holding a `Weak` to the parent, print the upgraded parent's name, then drop the parent handle and print the upgrade result.
## Practice — independent task: continued
<!-- bite: 40d4300f-72e9-4dd5-87f1-4b29060e8259 -->

4. Wrap a `String` in your own `MyBox`-style struct with a `Deref` impl, and pass it to a function expecting `&str` without writing the deref yourself.

**Done when** the shared vector holds all three dishes through both clones, the refused borrow prints as an `Err` with the process completing normally, the weak upgrade answers the parent's name and then `None`, and the wrapper reaches the `&str` parameter through coercion alone.

## Your project so far
<!-- bite: 193b185f-0751-4605-9162-3a9632242bd7 -->

```text
bill/
├── Cargo.toml                  ← lesson 01: generated by cargo new bill, the manifest naming the package bill
└── src/main.rs                 ← lesson 12: Rc<RefCell<...>> shared bill book, Cell counter, Weak watch, guard scope
bill-experiments/
├── bindings_types.rs           ← lesson 02 worked example 1: shadowing, overflow four ways, conversions, compound types
├── expressions.rs              ← lesson 02 worked example 2: if, match, block and loop as values, ranges, labelled break
├── strings_check.rs            ← lesson 02 worked example 3: owned String, borrowed slice, greet, UTF-8 counts
├── move_copy_drop.rs           ← lesson 03 worked example 1: clone, mem::take, Copy, reverse-order drops, explicit drop
├── functions_partial.rs        ← lesson 03 worked example 2: takes, gives, take-and-give-back, partial move, remove and take
├── nll_slices.rs               ← lesson 04 worked example 1: last-use borrows, text and vector slices, general signatures
├── four_patterns.rs            ← lesson 04 worked example 2: shorten, restructure, split fields and slices, clone-out last
├── longest_static.rs           ← lesson 05 worked example 1: shared label, first, the static bound, outlives wrapper, for-all bound
├── parser_check.rs             ← lesson 05 worked example 2: Parser<'a> borrowing the text, advancing, dropping only its handles
├── structs_tour.rs             ← lesson 06 worked example 1: all struct forms, shorthand, update move, four receivers
├── patterns_check.rs           ← lesson 06 worked example 2: ranges, guards, slice patterns, at-bindings, if let, let else, while let
├── combinators_check.rs        ← lesson 07 worked example 1: nested chain, lazy fallback counter, filter, ok_or, take and replace
├── propagate_check.rs          ← lesson 07 worked example 2: ? through run into a Result main, Error line, exit 1
├── err-thiserror/              ← lesson 08 worked example 1: the bill loader with thiserror generating Display, source and From
├── app-anyhow/                 ← lesson 08 worked example 2: port checks with anyhow context, bail, chains and a downcast
├── boxdyn_check.rs             ← lesson 08 worked example 3: the zero-dependency Box<dyn Error> version, exit 1 on stderr
├── status_check.rs             ← lesson 08 worked example 4: status_for mapping variants to 404, 400 and a logged generic 500
├── point_derives.rs            ← lesson 09 worked example 1: one derive line, Debug Clone Copy Eq Ord Hash Default exercised
├── wrapper_check.rs            ← lesson 09 newtype workaround: Display for Wrapper(Vec<String>) after the E0117 refusal
├── container_check.rs          ← lesson 09 worked example 2: associated Item, Loud supertrait, blanket Describe over Display
├── object_check.rs             ← lesson 09 worked example 3: Box<dyn Bad> refused with E0038, Self return named
├── bounds_check.rs             ← lesson 10 worked example 1: inline bounds, where clause, impl Trait, adder and iterator returns
├── closures_check.rs           ← lesson 10 worked example 2: Fn twice, FnMut counter, FnOnce dish, moving thread closure
├── const_check.rs              ← lesson 10 worked example 3: const sum stamps, Matrix, thin-wrapper read_orders, ?Sized, PhantomData
├── counter_check.rs            ← lesson 11 worked example 1: hand-written next, zip skip map filter sum, collect targets
├── lazy_check.rs               ← lesson 11 worked example 2: chain equals loop, call counter, windows, grouping, flatten
├── smart_check.rs              ← lesson 12 worked example 1: Box list sum, Rc counts, RefCell and Cell, OnceLock once
├── cycle_check.rs              ← lesson 12 worked example 2: Rc children, Weak parent, counts and drop order
└── mybox_check.rs              ← lesson 12 worked example 3: Deref wrapper, coercion call, guards released in scope order
```

## Tradeoffs, limits and extensions
<!-- bite: 58ffb389-e6f6-4a58-b357-9e8308020d65 -->

Every loosening in this lesson is paid for at the exact point it is used. `Rc` counts on every clone and drop — a plain increment and decrement where `Box` pays nothing. `RefCell` checks its flag on every borrow — a comparison where `Cell` pays nothing, and a panic where an ordinary reference pays a compile error instead. `Arc`'s atomic count costs more than `Rc`'s plain one, which is precisely why both types exist: the single-threaded programme should not pay for a guarantee across threads it never uses.

The deeper limit is that runtime checks move failures later. A `RefCell` overlap that would have been a red squiggle becomes an unwind in a running process, and a strong cycle becomes memory that quietly never returns. Both are the price of expressing programmes the one-owner rule cannot state — paid knowingly, at the boundary, with `try_` spellings and `Weak` handles as the safer forms of the same shapes. What this lesson deliberately leaves alone is the threaded half of every mirror pair; the next lesson builds it.

## Before moving on
<!-- bite: 50d70d06-8184-43e4-84f1-b642fad854fc -->

The bill now has shared hands: one book counted by its owners, pushed into through the till's handle and the kitchen's alike, watched weakly from outside after the last owner drops, and released in an order a reader can predict from the declarations alone. Every one of those handles belonged to a single thread, because the counter underneath them is a plain integer no second thread may touch. Put a second thread in the kitchen and the whole shape must change its counter — and that is the next lesson's work.

**Next:** [[languages/03-rust/13-concurrency|13 — Concurrency]]. Threads that fetch and report over the same bill, channels that move values between them, and the `Send`/`Sync` boundary that decides which of this lesson's types may cross.

## Related
<!-- bite: e69314c0-4387-4aa3-9ec0-7ed885c49a5f -->

- [[languages/03-rust/13-concurrency|Concurrency]] — `Arc<Mutex<T>>`, the threaded mirror of this
- [[languages/03-rust/04-borrowing-and-references|Borrowing and References]] — the rule being moved to runtime
- [[languages/03-rust/15-unsafe-and-ffi|Unsafe and FFI]] — what these are built on
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 320b26d6-ff6d-4657-910b-6fa92e0afa31 -->

- **Run-verified:** the complete programs printed here were compiled and run on the authoring machine with rustc and cargo 1.96.0, standard library only — the lesson 12 `bill/` program printed the boxed total $7800$ and boxed closure $150$, the strong counts $1$ then $3$, the shared entries, the `get_mut` `None` beside the solo value updated $5$ to $6$, both `try_` refusals as `true`, the served counter at $3$, the weak upgrade from length $2$ to `None`, and the guards releasing kitchen before till; `smart_check.rs` printed the list sum $6$, the counts $1$–$2$–$1$, and the `OnceLock` answering jollof twice with one initialisation; `cycle_check.rs` printed the root at strong $1$ weak $1$ and both drops in order; `mybox_check.rs` printed the deref, the coercion and the three releases. The intentional failures behaved as quoted: the double `borrow_mut` panicked at runtime with exit code $101$ and the message `RefCell already borrowed`; the `Rc` sent to a thread was refused with E0277; the unboxed recursive enum was refused with E0072. The counts picture asserts the strong-count trace $1, 2, 3, 2, 1, 0$ and the three `RefCell` states from these runs. One correction against the original text: its fragment labelled the second-borrow panic `BorrowMutError`, which on `rustc` 1.96.0 is the `Err` type `try_borrow_mut` returns, not the panic message — the message printed here is the one the run actually emitted.
- **Level:** Intermediate → Advanced. **Covers:** The escape hatches for when one owner isn't enough, and the runtime checks you pay for when the compiler can't do it statically. `[reference]` material, run-verified as above; the `bill/` programme remains the learner project built inside these lessons, not production experience.
