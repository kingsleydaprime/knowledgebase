# Your Own CPU: PRIME-1, Four Ways

## What this subject is

**You design a 16-bit processor called PRIME-1 and build the same chip four ways: as a Python emulator, as a clickable circuit, in Verilog, and on a breadboard.**

A processor is the machine every other program runs on. Here you design its instruction set first, then build the machine that runs it. The four tracks are not alternatives. They are four passes over one design, and each pass teaches what the others cannot: the emulator shows what an instruction set means, the circuit shows what a datapath is, Verilog shows how hardware is described, and the breadboard shows that all of it is voltages on wires.

## By the end you'll be able to

- explain PRIME-1's machine state, instruction formats and sixteen instructions;
- write an emulator that runs them, and use it as the reference the other tracks are tested against;
- build the same processor as a circuit, in Verilog, and (cut down) in real chips;
- run the reference program — sum 1 to 10 — and get 55 in R1.

## Before you start

You need gates, adders, multiplexers, the ALU, flip-flops and registers. [[how-computers-work/index|How Computers Work]] teaches each of those, and the [[build-your-own-shit/17-your-own-cpu|guide]] lists the exact modules. The guide also holds the PRIME-1 specification every track implements: keep it open while you build.

## Lessons

Read them in this order. The emulator comes first because it takes one evening and becomes the oracle for the other three.

1. [[practicals/your-own-cpu/03-python-emulator|03 — Python Emulator]]: PRIME-1 as a Python program, with the assembler and a debugger. Build this first.
2. [[practicals/your-own-cpu/01-digital-simulator|01 — Digital Simulator]]: the same design as a clickable circuit you single-step one clock at a time.
3. [[practicals/your-own-cpu/02-verilog|02 — Verilog]]: the design described in Verilog, simulated and ready for an FPGA.
4. [[practicals/your-own-cpu/04-breadboard|04 — Breadboard]]: a cut-down PRIME-1 from real chips and wires.

## Related

- [[build-your-own-shit/17-your-own-cpu|Your Own CPU guide]]: the PRIME-1 specification, the build order, and what each track teaches.
- [[practicals/index|Practicals]]: other things built step by step, each in one language.
- [[how-computers-work/index|How Computers Work]]: the course this is the capstone of.
- [[computer-architecture/index|Computer Architecture]]: pipelining, caches and everything PRIME-1 deliberately leaves out.

## About this subject

- **Level:** advanced.
- **Not covered:** pipelining, caches, interrupts, virtual memory. PRIME-1 is a correct processor, not a fast one.
