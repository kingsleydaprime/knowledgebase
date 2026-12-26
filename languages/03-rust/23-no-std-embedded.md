---
id: 31c66aad-184a-49ba-9d75-b510ad886681
---

# `no_std` and Embedded

**`no_std` is Rust without the standard library: no `Vec`, no `File`, no `println!`, no heap allocator by default. It is what runs on a microcontroller, and it is where this subject connects to [[hardware/index|hardware/]].**

## Before you start
<!-- bite: b6a67900-9f2f-44e7-9142-9818cc3882be -->

You need ownership and `Drop` from [[languages/03-rust/03-ownership|03 — Ownership]], `unsafe` from [[languages/03-rust/15-unsafe-and-ffi|15 — Unsafe and FFI]], and `#[derive]` from lesson 06. You should be able to say what `std` provides that a bare program cannot assume. This lesson writes a `no_std` program, supplies its own panic handler and allocator, and shows how the same code is the basis of embedded work on the [[hardware/index|hardware/]] subject.

## What `no_std` and embedded are
<!-- bite: 557ac7e8-d641-4a56-bd36-dca1cf70810a -->

`std` is Rust's standard library, and it assumes an operating system: files, environment variables, threads, a heap allocator, standard input and output. A microcontroller has none of those — it has flash, RAM, registers and a reset button. `#![no_std]` tells the compiler to compile without `std`, so only `core` is available: the subset that needs no OS (types, `Option`, `Result`, iterators, `panic!`, basic math).

`no_std` splits into two:

- **`no_std` with an allocator** (`#![no_std]` + `extern crate alloc`) — you get `Vec`, `String`, `Box` from `alloc`, but still no OS. Suitable for application processors running a tiny supervisor.
- **`no_std` without an allocator** — `core` only, no heap at all. Suitable for microcontrollers where every byte is counted.

Embedded Rust is `no_std` on a specific chip: you configure the target (for example `thumbv7em-none-eabihf` for an ARM Cortex-M4), provide a panic handler, define the memory layout (flash vs RAM), and write to hardware registers through crates such as `embedded-hal`. That last step is the [[hardware/index|hardware/]] subject's job; this lesson covers the `no_std` half.

## Think of it like this
<!-- bite: 8725f69c-5faa-4130-82da-edcc25afa1d7 -->

Think of a microwave oven. Its processor runs one program, from power-on to power-off, with no operating system underneath: there is no file system to load the program from, no `stdout` to print to, and the program is stored in flash and executed in place. The program brings everything it needs — or it does without. `no_std` Rust is that program: it runs on bare metal, talks to registers directly, and panics into a handler you wrote because there is no OS to catch it.

## Where we stopped
<!-- bite: 7a9ce74f-abf9-4207-bb40-9e58f05e4fda -->

The `bill/` program from lesson 22 runs on the host with `std`: it opens `orders.json`, prints to the terminal, and relies on the system allocator. This lesson adds a separate `no_std/` crate beside `bill/` that compiles with `#![no_std]`, defines its own panic handler, and (labelled, not run here) targets an embedded processor. The two share nothing but the language.

## Terms used in this lesson
<!-- bite: 98eba75e-6866-4e06-8eab-2072df4710f9 -->

1. **`#![no_std]`**: The crate attribute that opts out of the standard library, leaving only `core`.
2. **`core`**: The OS-free subset of the standard library — types, traits, `Option`, `Result`, iterators, `panic!` — that compiles on bare metal.
3. **`alloc`**: The heap-allocating layer (`Vec`, `String`, `Box`) that sits above `core` and below `std`; opt in with `extern crate alloc` when you need a heap.
4. **Panic handler**: The function called when a `no_std` program panics. Without `std`, you must provide it yourself (`#[panic_handler]`), because there is no default.
5. **Target triple**: The string Rust uses to name a compilation target, such as `thumbv7em-none-eabihf` for a Cortex-M4 with no OS.

## A `no_std` crate
<!-- bite: e514346e-1eee-46f2-864c-8569b2138636 -->

Create `no_std/Cargo.toml`:

```toml
[package]
name = "no_std"
version = "0.1.0"
edition = "2021"

[dependencies]

[profile.release]
opt-level = 2
```

And `no_std/src/lib.rs`:

```rust
#![no_std]

use core::panic::PanicInfo;

#[panic_handler]
fn panic(_info: &PanicInfo) -> ! {
    loop {}
}

#[no_mangle]
pub extern "C" fn main() -> ! {
    loop {}
}
```

`#![no_std]` removes `std`. The `#[panic_handler]` is mandatory: when something calls `panic!`, control reaches this function, and because there is no OS to terminate the process, it loops forever (or resets the chip). `#[no_mangle]` keeps the symbol named `main` so a linker script or bootloader can find it, and `extern "C"` uses the C calling convention that embedded toolchains expect.

## With an allocator
<!-- bite: 0f6f72e9-32bf-400f-8201-99a3c4530106 -->

If you need `Vec` or `String`, add `alloc` and a global allocator:

```rust
#![no_std]
extern crate alloc;

use alloc::vec::Vec;
use core::alloc::{GlobalAlloc, Layout};

struct MyAllocator;

unsafe impl GlobalAlloc for MyAllocator {
    unsafe fn alloc(&self, _layout: Layout) -> *mut u8 { core::ptr::null_mut() }
    unsafe fn dealloc(&self, _ptr: *mut u8, _layout: Layout) {}
}

#[global_allocator]
static ALLOC: MyAllocator = MyAllocator;

#[panic_handler]
fn panic(_info: &core::panic::PanicInfo) -> ! {
    loop {}
}
```

This allocator deliberately returns null on every allocation — the point is the shape, not a working heap. A real embedded allocator carves a static RAM buffer into blocks, and choosing one is a design decision: a bump allocator, a pool allocator, or no heap at all.

## Connecting to hardware
<!-- bite: 3af300ce-bea4-4a77-bea8-19b3ac2ec6b5 -->

To actually run on a chip you add a target:

```bash
rustup target add thumbv7em-none-eabihf
cargo build --target thumbv7em-none-eabihf
```

and you link against a linker script that places `.text` in flash and `.data`/`.bss` in RAM, then flash the binary with a probe. The register access itself lives in [[hardware/index|hardware/]] (memory-mapped registers, GPIO, timers, interrupts). The division of labour:

- **This lesson** (`no_std`): the language runs without `std`, supplies its own panic handler and allocator, and compiles for a bare-metal target.
- **[[hardware/index|hardware/]]**: which chip, which registers, how to blink an LED, and how to read a sensor.

## Check your understanding
<!-- bite: 8ebc17cf-6e67-48d3-849f-a082b9cde75d -->

1. <!-- q: mcq id="placeholder" -->
   A `no_std` crate panics, and no `#[panic_handler]` is defined. What happens?

   - [ ] The program prints a message and exits
   - [x] It does not compile: `no_std` requires you to provide a panic handler
   - [ ] `std`'s default panic handler is used anyway

   <details><summary>Answer</summary>
   `std` normally provides the panic handler. With `#![no_std}` there is no default, so the crate fails to link until you define `#[panic_handler]`.
   </details>

2. <!-- q: gap id="placeholder" answers="core|alloc" -->
   `Vec` and `String` live in the ___ layer, which sits above `core` and below `std`.

   <details><summary>Answer</summary>
   `alloc`. `core` is OS-free but heap-free; `alloc` adds heap-owning types on top of `core`; `std` adds the OS on top of `alloc`.
   </details>

3. <!-- q: mcq id="placeholder" -->
   Which target triple names a Cortex-M4 with no operating system?

   - [x] `thumbv7em-none-eabihf`
   - [ ] `x86_64-unknown-linux-gnu`
   - [ ] `aarch64-apple-darwin`

   <details><summary>Answer</summary>
   `thumbv7em-none-eabihf`: ARM Thumb, v7E-M, no vendor, no OS (`none`), EABI hard-float.
   </details>

4. <!-- q: open id="placeholder" -->
   In your own words: why must a `no_std` program supply its own panic handler instead of reusing `std`'s?

   <details><summary>Answer</summary>
   Model answer: `std`'s panic handler unwinds and then asks the OS to terminate the process. A bare-metal chip has no OS and no process to terminate, so the language cannot define one behaviour that fits every chip — you decide whether to loop, reset, blink an error LED, or halt.
   </details>

## Practice — independent task
<!-- bite: 65cc82cd-1ab1-4349-aca9-9e4d97fb42d0 -->

In `no_std/`, without looking back:

1. Add an `extern crate alloc;` and a `Vec<u8>` that is created but never filled; confirm `cargo build --target thumbv7em-none-eabihf` compiles (the target install is required — if `rustup target add` is unavailable, treat this as a labelled fragment).
2. Replace the empty `loop {}` panic handler with one that writes the panic's message and location to a `static` buffer (a labelled fragment; real hardware output needs a UART driver from [[hardware/index|hardware/]]).
3. Draw the memory layout: flash holding `.text`, RAM holding `.data` and `.bss`, and say where the stack lives.

**Done when** the `no_std` crate compiles for a bare-metal target, the panic handler is in place, and you can say which memory region holds code versus data.

## Your project so far
<!-- bite: a1079cb6-bd86-40ab-873e-4d8001b2296b -->

```text
bill/                   ← lessons 01–22: the host program with std, serde, orders.json
no_std/
├── Cargo.toml          ← this lesson: no dependencies, release opt-level 2
└── src/lib.rs          ← this lesson: #![no_std], panic handler, entry point
```

## Tradeoffs, limits and extensions
<!-- bite: 9b440e9f-2ee3-464c-8cff-a818428079dd -->

`no_std` trades convenience for control and predictability: no `println!` to debug with, no `Vec` unless you bring an allocator, and every panic is your responsibility. The reward is deterministic memory use, no GC pauses, and a binary small enough to fit in flash. The honest limit is that you cannot test it meaningfully on a laptop without hardware or an emulator — the `no_std/` crate here compiles (if the target is installed) but cannot run here, and the register-level details belong to [[hardware/index|hardware/]]. Extensions after this lesson: a real allocator, `embedded-hal` for GPIO, interrupt handling, and a linker script.

## Before moving on
<!-- bite: cc9ba1d9-530e-4070-bb6b-1067f310e846 -->

Rust without `std` is Rust on its own terms: `core`, a panic handler you wrote, and a target triple that names a chip rather than an operating system. This is the bridge to embedded work, and the other side of that bridge is [[hardware/index|hardware/]].

**Next:** [[languages/03-rust/24-advanced-types|24 — Advanced Types]]. GATs, HRTBs and the typestate pattern — the type-system features that let the compiler prove more of your program.

## Related
<!-- bite: d72090f2-b6f2-46d9-963c-f8ab22a7c750 -->

- [[languages/03-rust/15-unsafe-and-ffi|Unsafe and FFI]] — `unsafe` and `extern "C"`, both used above
- [[hardware/index|hardware/]] — chips, registers, GPIO, the embedded target this crate would run on
- [[languages/03-rust/index|Rust course map]]

## About this lesson
<!-- bite: 3990284e-1a9a-489e-8bae-6d7aef295fce -->

- **Not run on the authoring machine:** no embedded target or chip is available here, so `cargo build --target thumbv7em-none-eabihf` was not executed and the `no_std/` crate is a labelled fragment. The syntax and structure follow Rust's documented `no_std` requirements.
- **Level:** Advanced. **Covers:** `#![no_std]`, `core` vs `alloc`, `#[panic_handler]`, `#[global_allocator]`, target triples, the split between this lesson and `hardware/`.
