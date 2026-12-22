---
id: 87eb9c51-6858-4f0a-b07d-0885ae7f5bf9
kind: guide
---

# CPE 401: Microprocessors and Embedded Systems

**This page is the contents of CPE 401: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 400 Level, first semester
- **Units:** 3
- **Status:** Elective
- **Option:** Option 2: Artificial Intelligence and Machine Learning Systems; Option 4: Electronics and Control Systems

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[computer-architecture/01-what-architecture-is|A basic microprocessor system: CPU, memory, I/O and buses]]**
   - [[computer-architecture/01-what-architecture-is#What computer architecture is|What computer architecture is]]
   - [[computer-architecture/01-what-architecture-is#The layers|The layers]]
   - [[computer-architecture/01-what-architecture-is#The ISA is a contract|The ISA is a contract]]
   - [[computer-architecture/01-what-architecture-is#The major ISAs|The major ISAs]]
   - [[computer-architecture/01-what-architecture-is#Where performance comes from|Where performance comes from]]
   - [[computer-architecture/01-what-architecture-is#The numbers that matter|The numbers that matter]]
   - [[computer-architecture/01-what-architecture-is#The abstractions that leak|The abstractions that leak]]
   - [[computer-architecture/01-what-architecture-is#Reading this track|Reading this track]]
2. **[[computer-architecture/06-the-datapath|The fetch and execute cycle]]**
   - [[computer-architecture/06-the-datapath#What the datapath is|What the datapath is]]
   - [[computer-architecture/06-the-datapath#The five stages|The five stages]]
   - [[computer-architecture/06-the-datapath#The components|The components]]
   - [[computer-architecture/06-the-datapath#Single-cycle vs multi-cycle|Single-cycle vs multi-cycle]]
   - [[computer-architecture/06-the-datapath#Instruction execution, traced|Instruction execution, traced]]
   - [[computer-architecture/06-the-datapath#Control signals|Control signals]]
   - [[computer-architecture/06-the-datapath#Clocking|Clocking]]
   - [[computer-architecture/06-the-datapath#What real CPUs do instead|What real CPUs do instead]]
3. **[[embedded/04-typical-8-bit-and-16-bit-microprocessors|Typical 8-bit and 16-bit microprocessors (Intel and Motorola)]]**
4. **[[computer-architecture/03-instruction-sets|The programming model: registers, memory and addressing modes]]**
   - [[computer-architecture/03-instruction-sets#What an instruction does|What an instruction does]]
   - [[computer-architecture/03-instruction-sets#Registers|Registers]]
   - [[computer-architecture/03-instruction-sets#Addressing modes|Addressing modes]]
   - [[computer-architecture/03-instruction-sets#Load/store vs register-memory|Load/store vs register-memory]]
   - [[computer-architecture/03-instruction-sets#Instruction encoding|Instruction encoding]]
   - [[computer-architecture/03-instruction-sets#Calling conventions|Calling conventions]]
   - [[computer-architecture/03-instruction-sets#SIMD|SIMD]]
   - [[computer-architecture/03-instruction-sets#Specialised instructions|Specialised instructions]]
   - [[computer-architecture/03-instruction-sets#Practical notes|Practical notes]]
5. **[[os/11-syscalls-interrupts-and-the-abi|Interrupts: vectors, external, single and multiple interrupts]]**
   - [[os/11-syscalls-interrupts-and-the-abi#What syscalls and interrupts are|What syscalls and interrupts are]]
   - [[os/11-syscalls-interrupts-and-the-abi#One mechanism, four names|One mechanism, four names]]
   - [[os/11-syscalls-interrupts-and-the-abi#Making a system call|Making a system call]]
   - [[os/11-syscalls-interrupts-and-the-abi#What it costs|What it costs]]
   - [[os/11-syscalls-interrupts-and-the-abi#vDSO — the syscalls that aren't|vDSO — the syscalls that aren't]]
   - [[os/11-syscalls-interrupts-and-the-abi#Interrupts|Interrupts]]
   - [[os/11-syscalls-interrupts-and-the-abi#Faults and exceptions|Faults and exceptions]]
   - [[os/11-syscalls-interrupts-and-the-abi#The ABI|The ABI]]
   - [[os/11-syscalls-interrupts-and-the-abi#eBPF|eBPF]]
6. **[[os/04-virtual-memory|Protected mode: memory management, address translation, descriptor and page tables]]**
   - [[os/04-virtual-memory#What virtual memory is|What virtual memory is]]
   - [[os/04-virtual-memory#The lie every process is told|The lie every process is told]]
   - [[os/04-virtual-memory#Page tables|Page tables]]
   - [[os/04-virtual-memory#The TLB|The TLB]]
   - [[os/04-virtual-memory#Page faults|Page faults]]
   - [[os/04-virtual-memory#Demand paging and overcommit|Demand paging and overcommit]]
   - [[os/04-virtual-memory#The OOM killer|The OOM killer]]
   - [[os/04-virtual-memory#The page cache — why `free` shows no free memory|The page cache — why `free` shows no free memory]]
   - [[os/04-virtual-memory#`mmap`|`mmap`]]
   - [[os/04-virtual-memory#Copy-on-write|Copy-on-write]]
   - [[os/04-virtual-memory#Swap|Swap]]
   - [[os/04-virtual-memory#Reading a process's memory|Reading a process's memory]]
7. **[[embedded/05-memory-interfacing-and-address-decoding|Memory interfacing and address decoding]]**
8. **[[embedded/06-i-o-interfacing|I/O interfacing: memory-mapped and isolated I/O, bus timing]]**
9. **[[hardware/05-communication-protocols|Peripheral interfacing: PPI/PIA, USART/UART, DMA, timers and counters]]**
   - [[hardware/05-communication-protocols#What a communication protocol is|What a communication protocol is]]
   - [[hardware/05-communication-protocols#UART — The Simplest|UART — The Simplest]]
   - [[hardware/05-communication-protocols#I2C — Many Devices, Two Wires|I2C — Many Devices, Two Wires]]
   - [[hardware/05-communication-protocols#SPI — Fast and Simple|SPI — Fast and Simple]]
   - [[hardware/05-communication-protocols#I2S — For Audio|I2S — For Audio]]
   - [[hardware/05-communication-protocols#CAN Bus — The Automotive Standard|CAN Bus — The Automotive Standard]]
   - [[hardware/05-communication-protocols#1-Wire|1-Wire]]
   - [[hardware/05-communication-protocols#Choosing the Right Protocol|Choosing the Right Protocol]]
10. **[[computer-architecture/04-assembly|Assembly language programming]]**
   - [[computer-architecture/04-assembly#What assembly is|What assembly is]]
   - [[computer-architecture/04-assembly#Why read assembly|Why read assembly]]
   - [[computer-architecture/04-assembly#Two syntaxes|Two syntaxes]]
   - [[computer-architecture/04-assembly#Reading x86-64|Reading x86-64]]
   - [[computer-architecture/04-assembly#The stack|The stack]]
   - [[computer-architecture/04-assembly#Function calls|Function calls]]
   - [[computer-architecture/04-assembly#Common patterns|Common patterns]]
   - [[computer-architecture/04-assembly#AArch64, briefly|AArch64, briefly]]
   - [[computer-architecture/04-assembly#Inline assembly|Inline assembly]]
   - [[computer-architecture/04-assembly#Practical notes|Practical notes]]
11. **[[embedded/01-what-embedded-systems-are|Microcontrollers and embedded systems]]**
   - [[embedded/01-what-embedded-systems-are#What an embedded system is|What an embedded system is]]
   - [[embedded/01-what-embedded-systems-are#A concrete case: why not just use a laptop?|A concrete case: why not just use a laptop?]]
   - [[embedded/01-what-embedded-systems-are#Characteristics of embedded systems|Characteristics of embedded systems]]
   - [[embedded/01-what-embedded-systems-are#Why task-specific, and how that differs from a PC|Why task-specific, and how that differs from a PC]]
   - [[embedded/01-what-embedded-systems-are#How an embedded system works|How an embedded system works]]
   - [[embedded/01-what-embedded-systems-are#Worked example: naming the parts of a real device|Worked example: naming the parts of a real device]]
   - [[embedded/01-what-embedded-systems-are#Kinds of processor inside|Kinds of processor inside]]
   - [[embedded/01-what-embedded-systems-are#Classifying embedded systems|Classifying embedded systems]]
   - [[embedded/01-what-embedded-systems-are#From power-on to main()|From power-on to main()]]
   - [[embedded/01-what-embedded-systems-are#Your turn: is it embedded?|Your turn: is it embedded?]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#What the three kinds are|What the three kinds are]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#Microprocessor against microcontroller|Microprocessor against microcontroller]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#The single-board computer|The single-board computer]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#RISC against CISC|RISC against CISC]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#Von Neumann against Harvard|Von Neumann against Harvard]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#Microcontroller families|Microcontroller families]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#Worked example: choosing the kind of computer|Worked example: choosing the kind of computer]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#Your turn: RISC or CISC?|Your turn: RISC or CISC?]]
   - [[embedded/10-how-code-gets-onto-the-chip#What the toolchain is|What the toolchain is]]
   - [[embedded/10-how-code-gets-onto-the-chip#The steps from source to chip|The steps from source to chip]]
   - [[embedded/10-how-code-gets-onto-the-chip#Assemblers and object files|Assemblers and object files]]
   - [[embedded/10-how-code-gets-onto-the-chip#The linker: static and dynamic linking|The linker: static and dynamic linking]]
   - [[embedded/10-how-code-gets-onto-the-chip#The Intel HEX file|The Intel HEX file]]
   - [[embedded/10-how-code-gets-onto-the-chip#Worked example: reading a HEX record|Worked example: reading a HEX record]]
   - [[embedded/10-how-code-gets-onto-the-chip#MPLAB X IDE, the compiler and the IPE|MPLAB X IDE, the compiler and the IPE]]
   - [[embedded/10-how-code-gets-onto-the-chip#The workflow for a PIC32 project|The workflow for a PIC32 project]]
   - [[embedded/10-how-code-gets-onto-the-chip#Simulator first, then the hardware debugger|Simulator first, then the hardware debugger]]
   - [[embedded/10-how-code-gets-onto-the-chip#Configuration bits|Configuration bits]]
   - [[embedded/10-how-code-gets-onto-the-chip#Your turn: check a HEX record|Your turn: check a HEX record]]
   - [[hardware/04-microcontrollers#What a microcontroller is|What a microcontroller is]]
   - [[hardware/04-microcontrollers#The Big Players|The Big Players]]
   - [[hardware/04-microcontrollers#How You Program a Microcontroller|How You Program a Microcontroller]]
   - [[hardware/04-microcontrollers#Clocks and Timing|Clocks and Timing]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
