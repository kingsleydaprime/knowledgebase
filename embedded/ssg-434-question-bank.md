---
id: e6f888b0-3efd-4c4b-bb69-b18ed4e30f4c
kind: reference
---

# SSG 434 Question Bank

Past questions for SSG 434 Embedded Systems Programming (old UNILAG curriculum), with model answers. Each question points to the lesson that teaches it. Answers sit in a hidden "Check" block.

**How to use this:** answer each question on paper first, in the time the marks allow (about 2 minutes a mark), then open the Check block. If you are off, go to the linked lesson.

**Paper format:** 2023/24 exam: 2 hours, any three of five questions, 20 marks each. 2023/24 test: 1 hour, all five questions. 2020/21 exam: 2 hours, any three of five, 20 marks each.

**What comes up:** the characteristics and components of embedded systems; microprocessor against microcontroller and RISC against CISC; the 8051 and SFRs; super loops; RTOS against GPOS and cooperative against pre-emptive multitasking; MPLAB X, the compiler and the IPE; configuration bits; a short C program for a PIC or an 8051.

---

## 2023/24 exam

SSG 434, first semester 2023/24, March 2024 (2 hours; answer any three).

### Question 1: introduction to embedded systems

- **(a)** Enumerate the characteristics of embedded systems and explain why they are considered task-specific and how they differ from a general-purpose computer. (10 marks) → [[embedded/01-what-embedded-systems-are|What Embedded Systems Are]]

  <details><summary>Check</summary>

  Characteristics, each with an example: single-functioned (digital watch); tightly constrained in cost, size, power and memory (smart card); reactive and real-time (airbag); microprocessor or microcontroller based (washing machine); program in ROM or Flash (TV remote); connected to sensors and actuators (barcode scanner); hardware–software co-design (router); reliable, often with little user interface, running unattended for years.

  Task-specific: the hardware and firmware are designed for one application, with just enough processor, memory and peripherals, optimised for cost and power.

  Differences from a general-purpose computer: one fixed job against many user-chosen jobs; firmware fixed by the maker against user-installed software; small resources against large; real-time deadlines against best average speed; no OS or a small RTOS against a full OS; buttons and LEDs against keyboard and screen.

  </details>

- **(b)** Explain how embedded systems work and outline the typical components found in such systems. (10 marks) → [[embedded/01-what-embedded-systems-are|What Embedded Systems Are]]

  <details><summary>Check</summary>

  They run an endless cycle of reading inputs, processing them in firmware and driving outputs. Sensors turn physical quantities into signals; the input interface (ADC, GPIO, timers) turns them into numbers; the processor (MCU, MPU or DSP) runs the firmware from Flash or ROM, keeping variables in RAM; the output interface (DAC, PWM, drivers) drives actuators and displays. Supporting components: power supply, clock oscillator, reset circuit, watchdog timer, communication interfaces (UART, SPI, I²C, CAN, USB). A block diagram (sensor, ADC, processor with memory, DAC or driver, actuator) earns marks.

  </details>

### Question 2: embedded systems architecture

- **(a)** How do real-time operating systems (RTOS) differ from general-purpose operating systems? (10 marks) → [[embedded/21-the-super-loop-and-the-rtos|The Super Loop and the RTOS]]

  <details><summary>Check</summary>

  RTOS: designed to meet deadlines predictably; deterministic, bounded response; priority-based pre-emptive scheduling; small, fixed interrupt latency and context-switch time; small footprint (kilobytes); minimal services (tasks, timers, queues, semaphores, mutexes with priority inheritance); hard or soft. Examples: FreeRTOS, VxWorks, Zephyr. GPOS: designed for average throughput, fairness and features; response time varies; time-sharing schedulers; large footprint; rich services (file systems, networking, GUI, users, virtual memory). Examples: Windows, macOS, desktop Linux.

  </details>

- **(b)** Compare and contrast cooperative multitasking and pre-emptive multitasking in embedded system software architectures. How does each approach manage task execution, and what are their respective advantages and disadvantages in terms of system responsiveness and resource utilisation? (10 marks) → [[embedded/21-the-super-loop-and-the-rtos|The Super Loop and the RTOS]]

  <details><summary>Check</summary>

  Cooperative: each task runs until it yields (finishes or calls yield); the scheduler only picks the next task. Advantages: simple, low overhead (few switches, can share one stack), switches only at known points so little risk of races, predictable. Disadvantages: poor responsiveness, since an urgent task waits for the running one to yield; one long or stuck task blocks all others; CPU may be held needlessly.

  Pre-emptive: the scheduler can stop the running task on a tick or when a higher-priority task becomes ready, saving its context. Advantages: good responsiveness to urgent events, fair sharing by priority, a stuck low task does not block high ones. Disadvantages: more overhead (context switches, a stack per task, more RAM); shared data needs mutexes and semaphores; risk of race conditions, priority inversion and deadlock.

  </details>

### Question 3: MPLAB IDE features

- **(a)** Describe the main features and functionalities of MPLAB IDE when used for PIC32 microcontroller development. (10 marks) → [[embedded/10-how-code-gets-onto-the-chip|How Code Gets onto the Chip]]

  <details><summary>Check</summary>

  Project manager (device, tool and compiler per project); editor with syntax highlighting and code completion; integration of the XC32 compiler and linker (build to .hex and .elf); MPLAB Harmony or Code Configurator to generate peripheral and clock set-up code; configuration-bits window; simulator (with stimulus and stopwatch); hardware debugger support for PICkit, ICD, REAL ICE and Snap (breakpoints, stepping, watch windows, register and memory views); device programming from the IDE; plug-ins such as the data visualiser.

  </details>

- **(b)** Outline the typical workflow for creating, building and debugging PIC32 projects using MPLAB IDE, emphasising the role of MPLAB IDE components in each stage. (10 marks) → [[embedded/10-how-code-gets-onto-the-chip|How Code Gets onto the Chip]]

  <details><summary>Check</summary>

  1. Create the project with the New Project wizard: choose the PIC32 device, the tool (simulator or PICkit) and XC32 (project manager). 2. Configure: set configuration bits (configuration-bits window) and generate clock and peripheral code (Harmony or MCC). 3. Write the code (editor). 4. Build: compile and link with XC32 to .hex and .elf, fix errors (build tools, output window). 5. Simulate: breakpoints, watches, stopwatch, stimulus (simulator). 6. Debug on hardware with a PICkit or ICD (debugger views). 7. Program the device (IDE or IPE) and test on the board; repeat.

  </details>

### Question 4: debugging and simulation

- **(a)** Discuss the role of MPLAB IDE's debugger and simulators in testing and debugging code, highlighting the advantages of using software simulators before transitioning to hardware debuggers. (10 marks) → [[embedded/10-how-code-gets-onto-the-chip|How Code Gets onto the Chip]]

  <details><summary>Check</summary>

  The simulator runs the program on the PC as a model of the chip: breakpoints, stepping, watch windows, register views, a cycle-accurate stopwatch and stimulus files for inputs. The hardware debugger runs it on the real chip through a PICkit or ICD with the same controls, showing real peripheral behaviour and timing. Advantages of simulating first: no hardware needed (work can start before the board exists); no risk of damaging hardware; exact cycle counts to check delays; repeatable inputs from stimulus files; logic errors found quickly. Then the hardware debugger checks what the simulator cannot: real peripherals, analogue inputs, wiring and real-time interaction.

  </details>

- **(b)** Explain the role of the IDE, compiler and IPE in developing and programming microcontroller applications, with examples. (10 marks) → [[embedded/10-how-code-gets-onto-the-chip|How Code Gets onto the Chip]]

  <details><summary>Check</summary>

  The IDE (MPLAB X) is the workspace: it manages the project, edits the code, calls the compiler, and runs the simulator and debugger. The compiler (XC8, XC16, XC32) translates C into machine code and, with the linker, produces the .hex file (and .elf for debugging). The IPE (MPLAB IPE) is a stand-alone programmer: it erases, programs, verifies and reads devices from a .hex file without the IDE, used in production. Example: write `main.c` for a PIC16F877A LED flasher in MPLAB X; build it with XC8 into `flasher.hex`; debug it with a PICkit from the IDE; the factory then programs every board from `flasher.hex` with the IPE.

  </details>

### Question 5: timing and oscillation

- **(a)** Explain the significance of setting the oscillator selection bit, watchdog timer enable bit and power-up timer bit, with examples of scenarios where each would be configured differently. (10 marks) → [[embedded/10-how-code-gets-onto-the-chip|How Code Gets onto the Chip]]

  <details><summary>Check</summary>

  Oscillator selection (FOSC) picks the clock source and so sets every timing: HS for an 8 to 20 MHz crystal when timing must be accurate (UART baud rates, a clock), XT for a lower-frequency crystal, an RC oscillator (a resistor and capacitor, or the internal oscillator on newer chips) to save the crystal's cost when precision does not matter. Watchdog enable (WDTE) decides whether a hung program is reset automatically: ON in a deployed controller that must recover unattended (a pump or boiler controller), OFF during debugging or if the code cannot clear it in time. Power-up timer (PWRTE) holds the chip in reset for about 72 ms after power-on until the supply settles: ON with a slowly rising supply (battery, large capacitor), possibly OFF with a stable supply where fast start matters.

  </details>

- **(b)** Write a C program using MPLAB IDE to toggle an LED connected to pin RB3 of a PIC16F877A with a crystal of 8 MHz, with a delay of 1 second between each state change. Assume the necessary header files are included. (10 marks) → [[embedded/11-registers-and-memory-mapped-peripherals|Registers and Memory-Mapped Peripherals]]

  <details><summary>Check</summary>

  ```c
  #define _XTAL_FREQ 8000000
  #pragma config FOSC = HS, WDTE = OFF, PWRTE = ON, BOREN = ON, LVP = OFF, CPD = OFF, WRT = OFF, CP = OFF
  #include <xc.h>

  void main(void) {
      TRISBbits.TRISB3 = 0;              /* RB3 output */
      PORTBbits.RB3 = 0;                 /* LED off */
      while (1) {
          PORTBbits.RB3 = !PORTBbits.RB3;   /* toggle */
          __delay_ms(1000);                 /* 1 s */
      }
  }
  ```

  Marks go for `_XTAL_FREQ` matching the 8 MHz crystal, HS oscillator, watchdog off, TRIS bit 0 for output, the endless loop and the 1000 ms delay.

  </details>

---

## 2023/24 test

SSG 434 test, first semester 2023/24, 15 February 2024 (1 hour; answer all). The questions were reused in the March exam, so the answers are there.

1. Enumerate the characteristics of embedded systems and explain why they are considered task-specific and how they differ from a general-purpose computer. → 2023/24 exam, Question 1(a); [[embedded/01-what-embedded-systems-are|What Embedded Systems Are]]
2. Explain how embedded systems work and outline the typical components found in such systems. → 2023/24 exam, Question 1(b)
3. How do real-time operating systems (RTOS) differ from general-purpose operating systems? → 2023/24 exam, Question 2(a); [[embedded/21-the-super-loop-and-the-rtos|The Super Loop and the RTOS]]
4. Compare and contrast cooperative multitasking and pre-emptive multitasking in embedded system software architectures. → 2023/24 exam, Question 2(b)
5. Describe the main features and functionalities of MPLAB IDE when used for PIC32 microcontroller development, and explain the typical workflow for creating, building and debugging PIC32 projects. → 2023/24 exam, Question 3; [[embedded/10-how-code-gets-onto-the-chip|How Code Gets onto the Chip]]

---

## 2020/21 paper

SSG 434 (2 units), 2020/21 session (120 minutes; answer any three).

### Question 1

- **(a)** When we talk about "embedded systems", what do we mean? → [[embedded/01-what-embedded-systems-are|What Embedded Systems Are]]

  <details><summary>Check</summary>

  A computer system (a microcontroller or microprocessor with memory, I/O and firmware) built into a larger device to perform one dedicated function, often under real-time, cost, size and power constraints. Examples: a microwave controller, ABS brakes, a router, a pacemaker.

  </details>

- **(b)** List three differences between a microprocessor and a microcontroller. → [[embedded/02-microprocessors-microcontrollers-and-single-board-computers|Microprocessors, Microcontrollers and Single-Board Computers]]

  <details><summary>Check</summary>

  A microprocessor is a CPU only and needs external RAM, ROM and I/O; a microcontroller has CPU, Flash, RAM, I/O and timers on one chip. A microprocessor is faster with more memory but costs more and uses more power; a microcontroller is cheap and low-power. A microprocessor is for general computing (PCs); a microcontroller for dedicated control (appliances).

  </details>

- **(c)** Briefly give four differences between the characteristics of CISC and RISC processors. → [[embedded/02-microprocessors-microcontrollers-and-single-board-computers|Microprocessors, Microcontrollers and Single-Board Computers]]

  <details><summary>Check</summary>

  RISC: few simple instructions; fixed length; mostly one cycle each; only load and store reach memory; many registers; hard-wired, easy to pipeline (ARM, AVR, PIC). CISC: many complex instructions; variable length; several cycles each; arithmetic can use memory directly; fewer registers; often microcoded; shorter programs (x86, 8051).

  </details>

### Question 2

- **(a)** Briefly state five features of a modern 8051 microcontroller. → [[embedded/02a-the-pic18-and-the-8051|The PIC18 and the 8051]]

  <details><summary>Check</summary>

  8-bit CPU with a bit (Boolean) processor; on-chip Flash program memory (4 KB or more, often in-system programmable); on-chip RAM (128 bytes or more); four 8-bit I/O ports (32 lines); two or more 16-bit timers/counters; full-duplex UART; several interrupt sources with two priority levels; on-chip oscillator; 64 KB external program and data addressing. Modern variants add an ADC, PWM, SPI and I²C, a watchdog and single-cycle cores.

  </details>

- **(b)** Briefly explain what SFRs are. → [[embedded/02a-the-pic18-and-the-8051|The PIC18 and the 8051]]

  <details><summary>Check</summary>

  Special function registers: registers at fixed addresses in the data memory (0x80 to 0xFF on the 8051) whose bits control or report the on-chip hardware: the ports P0 to P3, the timers (TMOD, TCON, TH0, TL0), the serial port (SCON, SBUF), interrupts (IE, IP), and the accumulator, B, PSW and SP.

  </details>

- **(c)** A typical SFR header file for an 8051-family device contains `sfr P0 = 0x80; sfr P1 = 0x90; sfr P2 = 0xA0; sfr P3 = 0xB0;`. Having declared the SFR variables, write some lines of code to write 00001111 to port 1 and also read from port 1. → [[embedded/11-registers-and-memory-mapped-peripherals|Registers and Memory-Mapped Peripherals]]

  <details><summary>Check</summary>

  ```c
  unsigned char x;
  void main(void) {
      P1 = 0x0F;     /* write 0000 1111 to port 1 */
      P1 = 0xFF;     /* write 1s so the pins can be read as inputs */
      x = P1;        /* read port 1 */
      while (1);
  }
  ```

  </details>

### Question 3

- **(a)** Enumerate the differences between volatile and non-volatile memory employed in embedded systems. → [[embedded/23-memory-on-a-small-chip|Memory on a Small Chip]]

  <details><summary>Check</summary>

  Volatile (SRAM, DRAM) loses its contents without power, is fast to read and write with unlimited write cycles, and holds variables, the stack and buffers. Non-volatile (ROM, Flash, EEPROM, FRAM) keeps its contents, is fast to read but slow to write with limited write cycles (except FRAM), and holds the program, constants and settings. Flash is cheaper per byte, so chips have much more Flash than RAM.

  </details>

- **(b)** A super loop is required when there is no operating system to return to, which keeps the program running until power is interrupted. Briefly state two strengths and two weaknesses of super loops. → [[embedded/21-the-super-loop-and-the-rtos|The Super Loop and the RTOS]]

  <details><summary>Check</summary>

  Strengths: simple to write and understand; small, with no OS overhead (also portable, no task-switching races). Weaknesses: imprecise timing, since the loop time varies with each job; slow response, since an event waits up to a whole loop (also wasted power and difficulty mixing rates and priorities).

  </details>

- **(c)** A microcontroller-based central-heating controller has a gas-fired boiler, a room-temperature sensor and a temperature dial (Figure Q3: sensor and dial feed the controller, which drives the boiler). Write a simple C snippet for the system using a super loop. → [[embedded/21-the-super-loop-and-the-rtos|The Super Loop and the RTOS]]

  <details><summary>Check</summary>

  ```c
  void main(void) {
      C_HEAT_Init();                          /* set up sensor, dial and boiler I/O */
      while (1) {                             /* super loop */
          C_HEAT_Get_Required_Temperature();  /* read the dial */
          C_HEAT_Get_Actual_Temperature();    /* read the sensor */
          C_HEAT_Control_Boiler();            /* boiler on if actual < required, else off */
      }
  }
  ```

  A small hysteresis in `C_HEAT_Control_Boiler` stops the boiler switching on and off every pass.

  </details>

### Question 4

- **(a)** Why is C the most widely used embedded systems programming language? → [[embedded/29-choosing-a-microcontroller-and-a-language|Choosing a Microcontroller and a Language]]

  <details><summary>Check</summary>

  It reaches the hardware directly (pointers, bit operators, register access) while being a structured high-level language; it compiles to small, fast code with a tiny run-time; compilers exist for almost every microcontroller; code is portable between chips; and there is a huge base of code, skills, tools and safety standards (MISRA C).

  </details>

- **(b)** Briefly outline the two fundamental differences between embedded systems and desktop computer systems. → [[embedded/01-what-embedded-systems-are|What Embedded Systems Are]]

  <details><summary>Check</summary>

  An embedded system is dedicated to one task with fixed firmware, whereas a desktop is general-purpose and runs whatever the user installs. An embedded system is resource-constrained with real-time requirements, whereas a desktop has abundant resources and a full operating system with no timing guarantees.

  </details>

- **(c)** Microcontrollers are categorised by memory, architecture, bits and instruction set. Briefly discuss the 8051, PIC, AVR and ARM families in relation to these attributes. → [[embedded/02-microprocessors-microcontrollers-and-single-board-computers|Microprocessors, Microcontrollers and Single-Board Computers]]

  <details><summary>Check</summary>

  8051: 8-bit, Harvard (separate code and data spaces), CISC; originally 4 KB ROM and 128 bytes RAM. PIC: 8-, 16- and 32-bit families, Harvard, RISC (about 35 instructions on the PIC16); Flash program memory, RAM and EEPROM. AVR: 8-bit (and 32-bit), modified Harvard, RISC with 32 working registers and mostly single-cycle instructions; Flash, SRAM and EEPROM (the Arduino Uno's ATmega328P). ARM Cortex-M: 32-bit, Harvard (M3, M4) or von Neumann (M0), RISC (Thumb-2); large Flash and RAM and rich peripherals.

  </details>

### Question 5

- **(a)** Briefly examine five factors that are considered before selecting an embedded programming language to adopt. → [[embedded/29-choosing-a-microcontroller-and-a-language|Choosing a Microcontroller and a Language]]

  <details><summary>Check</summary>

  Compiler support for the target chip; efficiency in speed, code size and memory; low-level hardware access and real-time behaviour; portability to other chips; developer skills and community and library support. Also: safety and certification requirements, tools and debugging support, cost and licensing.

  </details>

- **(b)** Implementing a file system for embedded systems can be narrowed down to three steps. Briefly highlight these steps. → [[embedded/23-memory-on-a-small-chip|Memory on a Small Chip]]

  <details><summary>Check</summary>

  1. Choose the storage medium and its driver (SD card over SPI, or on-chip Flash) and initialise the block driver. 2. Choose or port a file system (FAT, LittleFS, SPIFFS) and mount it. 3. Use the file API (open, read, write, close) with wear levelling and power-fail safety, flushing after each write.

  </details>

- **(c)** Delays between processes can be implemented with hardware and software delays. Briefly state two benefits and two challenges of software delays. → [[embedded/13-timers-and-counters|Timers and Counters]]

  <details><summary>Check</summary>

  Benefits: no hardware timer needed; simple to write. Challenges: the CPU is busy for the whole delay, so it cannot respond to other events and wastes power; the length depends on the clock frequency and compiler optimisation and is stretched by interrupts, so it is inaccurate and not portable.

  </details>

---

## Related

- [[embedded/index|Embedded Systems]]: the subject's lessons
- [[old-unilag-systems-engineering/400l/ssg-434-embedded-systems-programming|SSG 434 course page]]: the course outline and topics
