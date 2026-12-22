---
id: 977b12b5-1872-45d6-9a2b-977370292112
kind: guide
---

# SSG 434: Embedded Systems Programming

**This page is the contents of SSG 434: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 400 Level, first semester
- **Units:** 2
- **Status:** Compulsory

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[embedded/01-what-embedded-systems-are|Embedded systems: characteristics and components]]**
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
2. **[[embedded/02-microprocessors-microcontrollers-and-single-board-computers|Microprocessors, microcontrollers, RISC and CISC]]**
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#What the three kinds are|What the three kinds are]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#Microprocessor against microcontroller|Microprocessor against microcontroller]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#The single-board computer|The single-board computer]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#RISC against CISC|RISC against CISC]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#Von Neumann against Harvard|Von Neumann against Harvard]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#Microcontroller families|Microcontroller families]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#Worked example: choosing the kind of computer|Worked example: choosing the kind of computer]]
   - [[embedded/02-microprocessors-microcontrollers-and-single-board-computers#Your turn: RISC or CISC?|Your turn: RISC or CISC?]]
3. **[[embedded/02a-the-pic18-and-the-8051|The PIC18 and the 8051]]**
   - [[embedded/02a-the-pic18-and-the-8051#What these two chips are|What these two chips are]]
   - [[embedded/02a-the-pic18-and-the-8051#The PIC18F452, block by block|The PIC18F452, block by block]]
   - [[embedded/02a-the-pic18-and-the-8051#The PIC18F452: ports and peripherals|The PIC18F452: ports and peripherals]]
   - [[embedded/02a-the-pic18-and-the-8051#Special function registers|Special function registers]]
   - [[embedded/02a-the-pic18-and-the-8051#The 8051's features|The 8051's features]]
   - [[embedded/02a-the-pic18-and-the-8051#Clocks and instruction rate|Clocks and instruction rate]]
   - [[embedded/02a-the-pic18-and-the-8051#Worked example: instruction time and a 1 ms loop|Worked example: instruction time and a 1 ms loop]]
   - [[embedded/02a-the-pic18-and-the-8051#The supporting circuit|The supporting circuit]]
   - [[embedded/02a-the-pic18-and-the-8051#Your turn: count the cycles|Your turn: count the cycles]]
4. **[[assembly/18-macro-assemblers|Macro-assemblers]]**
5. **[[assembly/19-conditional-assembly|Conditional assembly]]**
6. **[[embedded/10-how-code-gets-onto-the-chip|Linkers and loaders in creating load modules]]**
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
   - [[compilers/09-linking-and-loading#What linking and loading are|What linking and loading are]]
   - [[compilers/09-linking-and-loading#1. The gap this fills|1. The gap this fills]]
   - [[compilers/09-linking-and-loading#2. Why compilation and linking are separate|2. Why compilation and linking are separate]]
   - [[compilers/09-linking-and-loading#3. Symbols: promises and definitions|3. Symbols: promises and definitions]]
   - [[compilers/09-linking-and-loading#4. The sections of an object file|4. The sections of an object file]]
   - [[compilers/09-linking-and-loading#5. Relocations: the holes and their instructions|5. Relocations: the holes and their instructions]]
   - [[compilers/09-linking-and-loading#6. What the linker actually does|6. What the linker actually does]]
   - [[compilers/09-linking-and-loading#7. Static versus dynamic linking|7. Static versus dynamic linking]]
   - [[compilers/09-linking-and-loading#8. The dynamic loader|8. The dynamic loader]]
   - [[compilers/09-linking-and-loading#9. Worked example — runnable|9. Worked example — runnable]]
   - [[compilers/09-linking-and-loading#10. Common pitfalls and traps|10. Common pitfalls and traps]]
   - [[compilers/09-linking-and-loading#11. Check your understanding|11. Check your understanding]]
   - [[compilers/09-linking-and-loading#12. Practice — independent task|12. Practice — independent task]]
   - [[compilers/09-linking-and-loading#13. Tradeoffs and limits|13. Tradeoffs and limits]]
7. **[[os/10-io-models|Access methods for I/O devices]]**
   - [[os/10-io-models#What an I/O model is|What an I/O model is]]
   - [[os/10-io-models#The five models|The five models]]
   - [[os/10-io-models#Blocking|Blocking]]
   - [[os/10-io-models#Non-blocking|Non-blocking]]
   - [[os/10-io-models#Multiplexing: `select` → `poll` → `epoll`|Multiplexing: `select` → `poll` → `epoll`]]
   - [[os/10-io-models#`io_uring`|`io_uring`]]
   - [[os/10-io-models#Where each runtime sits|Where each runtime sits]]
   - [[os/10-io-models#Choosing|Choosing]]
   - [[os/10-io-models#Measuring|Measuring]]
8. **[[embedded/11-registers-and-memory-mapped-peripherals|Programming microcontrollers: registers and ports]]**
   - [[embedded/11-registers-and-memory-mapped-peripherals#What a memory-mapped peripheral is|What a memory-mapped peripheral is]]
   - [[embedded/11-registers-and-memory-mapped-peripherals#Memory-mapped against isolated I/O|Memory-mapped against isolated I/O]]
   - [[embedded/11-registers-and-memory-mapped-peripherals#Bit masks: set, clear, toggle, test|Bit masks: set, clear, toggle, test]]
   - [[embedded/11-registers-and-memory-mapped-peripherals#Worked example: three operations on one register|Worked example: three operations on one register]]
   - [[embedded/11-registers-and-memory-mapped-peripherals#SFRs in Keil C for the 8051|SFRs in Keil C for the 8051]]
   - [[embedded/11-registers-and-memory-mapped-peripherals#Worked example: write 00001111 to port 1, then read it|Worked example: write 00001111 to port 1, then read it]]
   - [[embedded/11-registers-and-memory-mapped-peripherals#Direction and value on the PIC|Direction and value on the PIC]]
   - [[embedded/11-registers-and-memory-mapped-peripherals#Worked example: toggle an LED on RB3 every second|Worked example: toggle an LED on RB3 every second]]
   - [[embedded/11-registers-and-memory-mapped-peripherals#Your turn: a direction mask|Your turn: a direction mask]]
9. **[[embedded/12-digital-input-and-output|Digital input and output, seven-segment displays]]**
   - [[embedded/12-digital-input-and-output#What digital input and output are|What digital input and output are]]
   - [[embedded/12-digital-input-and-output#Outputs: driving an LED|Outputs: driving an LED]]
   - [[embedded/12-digital-input-and-output#Inputs: why a pull-up resistor|Inputs: why a pull-up resistor]]
   - [[embedded/12-digital-input-and-output#Switch bounce|Switch bounce]]
   - [[embedded/12-digital-input-and-output#Worked example: a debounced press counter|Worked example: a debounced press counter]]
   - [[embedded/12-digital-input-and-output#Multiplexing seven-segment displays|Multiplexing seven-segment displays]]
   - [[embedded/12-digital-input-and-output#Worked example: refresh timing|Worked example: refresh timing]]
   - [[embedded/12-digital-input-and-output#Your turn: six digits|Your turn: six digits]]
10. **[[embedded/12a-driving-a-character-lcd|Character LCDs]]**
   - [[embedded/12a-driving-a-character-lcd#What a character LCD is|What a character LCD is]]
   - [[embedded/12a-driving-a-character-lcd#The pins|The pins]]
   - [[embedded/12a-driving-a-character-lcd#8-bit and 4-bit modes|8-bit and 4-bit modes]]
   - [[embedded/12a-driving-a-character-lcd#The main commands|The main commands]]
   - [[embedded/12a-driving-a-character-lcd#Where the characters go|Where the characters go]]
   - [[embedded/12a-driving-a-character-lcd#Worked example: put "5" on line 2, sixth character|Worked example: put "5" on line 2, sixth character]]
   - [[embedded/12a-driving-a-character-lcd#Sending a byte in 4-bit mode|Sending a byte in 4-bit mode]]
   - [[embedded/12a-driving-a-character-lcd#Your turn: an address and a letter|Your turn: an address and a letter]]
11. **[[embedded/13-timers-and-counters|Timers, counters and delays]]**
   - [[embedded/13-timers-and-counters#What a timer is|What a timer is]]
   - [[embedded/13-timers-and-counters#Timer0 on the PIC18|Timer0 on the PIC18]]
   - [[embedded/13-timers-and-counters#The overflow-time formula|The overflow-time formula]]
   - [[embedded/13-timers-and-counters#Worked example 1: the longest 8-bit interval at 8 MHz|Worked examples]] (4)
   - [[embedded/13-timers-and-counters#Using the timer in code|Using the timer in code]]
   - [[embedded/13-timers-and-counters#Timer1 and Timer2|Timer1 and Timer2]]
   - [[embedded/13-timers-and-counters#Software delays: benefits and challenges|Software delays: benefits and challenges]]
   - [[embedded/13-timers-and-counters#Your turn: a 10 ms tick|Your turn: a 10 ms tick]]
12. **[[embedded/15-interrupts-1|Interrupts]]**
   - [[embedded/15-interrupts-1#What an interrupt is|What an interrupt is]]
   - [[embedded/15-interrupts-1#Polling against interrupts|Polling against interrupts]]
   - [[embedded/15-interrupts-1#What happens when an interrupt arrives|What happens when an interrupt arrives]]
   - [[embedded/15-interrupts-1#Maskable, non-maskable, vectors and priorities|Maskable, non-maskable, vectors and priorities]]
   - [[embedded/15-interrupts-1#The PIC18 interrupt registers|The PIC18 interrupt registers]]
   - [[embedded/15-interrupts-1#Worked example: enabling Timer0 and INT0|Worked example: enabling Timer0 and INT0]]
   - [[embedded/15-interrupts-1#The ISR for both sources|The ISR for both sources]]
   - [[embedded/15-interrupts-1#The rules for an ISR|The rules for an ISR]]
   - [[embedded/15-interrupts-1#Your turn: build INTCON|Your turn: build INTCON]]
13. **[[embedded/17-adc-and-dac|ADC and DAC]]**
   - [[embedded/17-adc-and-dac#What an ADC and a DAC are|What an ADC and a DAC are]]
   - [[embedded/17-adc-and-dac#Resolution and step size|Resolution and step size]]
   - [[embedded/17-adc-and-dac#Worked example 1: reading to voltage|Worked examples]] (2)
   - [[embedded/17-adc-and-dac#The PIC18's 10-bit ADC|The PIC18's 10-bit ADC]]
   - [[embedded/17-adc-and-dac#Worked example 3: choosing the A/D clock|Worked example 3: choosing the A/D clock]]
   - [[embedded/17-adc-and-dac#Reading a channel in C|Reading a channel in C]]
   - [[embedded/17-adc-and-dac#The DAC|The DAC]]
   - [[embedded/17-adc-and-dac#Your turn: a 3.3 V system|Your turn: a 3.3 V system]]
14. **[[embedded/20-state-machines-and-event-driven-firmware|Case study: the washing-machine controller]]**
   - [[embedded/20-state-machines-and-event-driven-firmware#What a state machine is|What a state machine is]]
   - [[embedded/20-state-machines-and-event-driven-firmware#The case study: inputs and outputs|The case study: inputs and outputs]]
   - [[embedded/20-state-machines-and-event-driven-firmware#The states and events|The states and events]]
   - [[embedded/20-state-machines-and-event-driven-firmware#Interlocks: events from any state|Interlocks: events from any state]]
   - [[embedded/20-state-machines-and-event-driven-firmware#From the diagram to C|From the diagram to C]]
   - [[embedded/20-state-machines-and-event-driven-firmware#Why the code is shaped this way|Why the code is shaped this way]]
   - [[embedded/20-state-machines-and-event-driven-firmware#Worked example: a traffic light|Worked example: a traffic light]]
   - [[embedded/20-state-machines-and-event-driven-firmware#Your turn: add a state|Your turn: add a state]]
15. **[[embedded/21-the-super-loop-and-the-rtos|Super loops and real-time operating systems]]**
   - [[embedded/21-the-super-loop-and-the-rtos#What the super loop and the RTOS are|What the super loop and the RTOS are]]
   - [[embedded/21-the-super-loop-and-the-rtos#The super loop|The super loop]]
   - [[embedded/21-the-super-loop-and-the-rtos#Where the super loop falls short|Where the super loop falls short]]
   - [[embedded/21-the-super-loop-and-the-rtos#Worked example: a central-heating controller|Worked example: a central-heating controller]]
   - [[embedded/21-the-super-loop-and-the-rtos#What an operating system does|What an operating system does]]
   - [[embedded/21-the-super-loop-and-the-rtos#RTOS against general-purpose OS|RTOS against general-purpose OS]]
   - [[embedded/21-the-super-loop-and-the-rtos#Cooperative against pre-emptive multitasking|Cooperative against pre-emptive multitasking]]
   - [[embedded/21-the-super-loop-and-the-rtos#Your turn: will the loop do?|Your turn: will the loop do?]]
16. **[[embedded/22-rtos-tasks-scheduling-and-queues|RTOS tasks, scheduling and synchronisation]]**
   - [[embedded/22-rtos-tasks-scheduling-and-queues#What a task is|What a task is]]
   - [[embedded/22-rtos-tasks-scheduling-and-queues#Task states|Task states]]
   - [[embedded/22-rtos-tasks-scheduling-and-queues#Scheduling and the context switch|Scheduling and the context switch]]
   - [[embedded/22-rtos-tasks-scheduling-and-queues#The utilisation test|The utilisation test]]
   - [[embedded/22-rtos-tasks-scheduling-and-queues#Worked example 1: rate-monotonic|Worked examples]] (2)
   - [[embedded/22-rtos-tasks-scheduling-and-queues#Semaphores|Semaphores]]
   - [[embedded/22-rtos-tasks-scheduling-and-queues#Mutexes and priority inversion|Mutexes and priority inversion]]
   - [[embedded/22-rtos-tasks-scheduling-and-queues#Deadlock|Deadlock]]
   - [[embedded/22-rtos-tasks-scheduling-and-queues#Message queues|Message queues]]
   - [[embedded/22-rtos-tasks-scheduling-and-queues#FreeRTOS in brief|FreeRTOS in brief]]
   - [[embedded/22-rtos-tasks-scheduling-and-queues#Your turn: test a task set|Your turn: test a task set]]
17. **[[embedded/23-memory-on-a-small-chip|Memory on the chip]]**
   - [[embedded/23-memory-on-a-small-chip#What memory on a small chip is|What memory on a small chip is]]
   - [[embedded/23-memory-on-a-small-chip#Volatile against non-volatile memory|Volatile against non-volatile memory]]
   - [[embedded/23-memory-on-a-small-chip#The memory maps|The memory maps]]
   - [[embedded/23-memory-on-a-small-chip#What goes where|What goes where]]
   - [[embedded/23-memory-on-a-small-chip#Why the heap is avoided|Why the heap is avoided]]
   - [[embedded/23-memory-on-a-small-chip#Worked example: does it fit?|Worked example: does it fit?]]
   - [[embedded/23-memory-on-a-small-chip#A file system on an embedded device|A file system on an embedded device]]
   - [[embedded/23-memory-on-a-small-chip#Your turn: address bits|Your turn: address bits]]
18. **[[os/07-filesystems-and-storage|File structures]]**
   - [[os/07-filesystems-and-storage#What a filesystem is|What a filesystem is]]
   - [[os/07-filesystems-and-storage#The layers|The layers]]
   - [[os/07-filesystems-and-storage#The VFS|The VFS]]
   - [[os/07-filesystems-and-storage#Inodes|Inodes]]
   - [[os/07-filesystems-and-storage#The page cache, and why `write` is a lie|The page cache, and why `write` is a lie]]
   - [[os/07-filesystems-and-storage#`fsync` and the durability boundary|`fsync` and the durability boundary]]
   - [[os/07-filesystems-and-storage#Journaling|Journaling]]
   - [[os/07-filesystems-and-storage#The filesystems|The filesystems]]
   - [[os/07-filesystems-and-storage#The block layer|The block layer]]
   - [[os/07-filesystems-and-storage#Direct I/O|Direct I/O]]
   - [[os/07-filesystems-and-storage#Zero-copy|Zero-copy]]
19. **[[os/07-filesystems-and-storage|File and storage management]]**
   - Taught together with File structures above: [[os/07-filesystems-and-storage|read the same lesson]]
20. **[[os/08-job-control-languages|Job control languages]]**
21. **[[embedded/29-choosing-a-microcontroller-and-a-language|Choosing a microcontroller and a language]]**
   - [[embedded/29-choosing-a-microcontroller-and-a-language#What the choice is|What the choice is]]
   - [[embedded/29-choosing-a-microcontroller-and-a-language#Choosing a microcontroller|Choosing a microcontroller]]
   - [[embedded/29-choosing-a-microcontroller-and-a-language#Worked example: a chip for the washing machine|Worked example: a chip for the washing machine]]
   - [[embedded/29-choosing-a-microcontroller-and-a-language#Choosing a language|Choosing a language]]
   - [[embedded/29-choosing-a-microcontroller-and-a-language#Why C is the most widely used|Why C is the most widely used]]
   - [[embedded/29-choosing-a-microcontroller-and-a-language#The other choices|The other choices]]
   - [[embedded/29-choosing-a-microcontroller-and-a-language#Your turn: pick a language|Your turn: pick a language]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[embedded/ssg-434-question-bank#2023/24 exam|2023/24 exam]]
- [[embedded/ssg-434-question-bank#2023/24 test|2023/24 test]]
- [[embedded/ssg-434-question-bank#2020/21 paper|2020/21 paper]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written.

Back to [[old-unilag-systems-engineering/index|all courses]].
