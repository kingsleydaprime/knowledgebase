---
id: 09f8b142-c496-468d-9696-6c7f8a8b6ad6
---

# Interrupts 1

**An interrupt is a hardware signal that makes the processor stop what it is doing, run a short interrupt service routine (ISR) for the event, and then carry on exactly where it stopped, so the program reacts to events at once instead of checking for them over and over.**

## Before you start
<!-- bite: 14efc15a-e7dc-4473-95f8-f02efce424b1 -->

You should have read [[embedded/13-timers-and-counters|13 — Timers and Counters]].

After this lesson you will be able to:

1. compare polling with interrupts;
2. describe what the processor does from the moment an interrupt arrives until it returns;
3. explain maskable and non-maskable interrupts, vectors and priorities;
4. set up the PIC18's INTCON, INTCON2, INTCON3 and RCON for an interrupt;
5. write an ISR that follows the rules: check the flag, keep it short, clear the flag.

## What an interrupt is
<!-- bite: b82f5234-24d8-4009-ad45-bf7aa311ecf2 -->

There are two ways for a processor to find out that something happened. With **polling**, the program keeps checking: "has the button been pressed? has the timer overflowed?" With an **interrupt**, the device signals the processor, which drops what it is doing, runs the **interrupt service routine** (ISR), and goes back.

This lesson compares the two, follows an interrupt step by step, and sets up timer and external-pin interrupts on the PIC18, including its two priority levels.

## Think of it like this
<!-- bite: fd78303f-e4a6-45c7-bd8a-fb4cb6bf5c92 -->

Polling is waiting for a visitor by walking to the gate every five minutes to look. Interrupts are fitting a doorbell: you get on with your work, and when it rings you put a bookmark in your book, answer the door, and go back to the marked page.

Where it stops matching: the processor must answer quickly and briefly. If the visitor wants a long conversation, the processor takes a note (sets a variable) and deals with it after returning to the book.

## Polling against interrupts
<!-- bite: a92215e9-ac97-4b86-ad5d-b046938deab7 -->

| | Polling | Interrupts |
| :--- | :--- | :--- |
| How the event is found | the program checks the flag in its loop | the hardware signals the CPU |
| Response time | up to one whole loop | a few instruction cycles |
| CPU use | cycles spent checking, even when nothing happened | none until the event |
| Power | the CPU stays busy | the CPU can sleep until woken |
| Complexity | simple, easy to follow | needs care with shared data and flags |

**Worked comparison:** a loop that takes 50 ms reads a button once per pass, so a press waits up to 50 ms to be noticed. An interrupt on the button's pin reaches the ISR in about 3 to 4 instruction cycles, at most 2 µs on a PIC18 at 8 MHz.

## What happens when an interrupt arrives
<!-- bite: db56d764-2339-43eb-8255-255a41293fa9 -->

1. The device sets its **interrupt flag** (for example TMR0IF when Timer0 overflows).
2. If that interrupt is **enabled** and interrupts are enabled globally, the CPU **finishes the current instruction**.
3. It **saves its context**: the return address goes on the stack, and the key registers (W, STATUS, BSR on the PIC18) are saved.
4. It jumps to the **interrupt vector**, a fixed address where the ISR starts, and disables further interrupts of that level.
5. The **ISR** runs: it checks which flag is set, does the urgent work, and **clears the flag**.
6. The return-from-interrupt instruction **restores the context** and re-enables interrupts, and the main program carries on at the next instruction.

## Seeing an interrupt
<!-- bite: 6c58c301-d254-4970-9d13-e1649792a983 -->

![The main program runs until the event TMR0IF is set; the CPU saves its context, runs the ISR at the vector (check the flag, do a little, clear the flag), restores the context, and main carries on. The PIC18's high- and low-priority vectors are 0x0008 and 0x0018.](images/ssg434-interrupt.svg)

## Maskable, non-maskable, vectors and priorities
<!-- bite: 664f23d2-e8aa-4c3d-adc6-dafd04d56392 -->

- A **maskable** interrupt can be turned off by firmware (by clearing its enable bit or the global enable). Almost all microcontroller interrupts are maskable.
- A **non-maskable** interrupt (NMI) cannot be turned off; it is kept for events that must never be ignored, such as a power failure or a memory error.
- The **vector** is the address the CPU jumps to. Some chips give each source its own vector (ARM, AVR); the PIC18 has two, one per priority, so its ISR must check the flags to see which source fired.
- **Priority** decides which interrupt wins when two arrive together, and whether one ISR can interrupt another.

## The PIC18 interrupt registers
<!-- bite: d14a0bbd-48cf-4547-999f-685c35a6478d -->

| Register | Bits that matter |
| :--- | :--- |
| INTCON | bit 7 GIE/GIEH (global, or high-priority, enable), bit 6 PEIE/GIEL (peripheral, or low-priority, enable), bit 5 TMR0IE, bit 4 INT0IE, bit 3 RBIE (enables); bit 2 TMR0IF, bit 1 INT0IF, bit 0 RBIF (flags) |
| INTCON2 | RBPU (PORTB pull-ups, 0 = on); INTEDG0 to INTEDG2 (edge for INT0 to INT2: 1 = rising, 0 = falling); TMR0IP, RBIP (priorities) |
| INTCON3 | INT1 and INT2 enables, flags and priorities |
| RCON | IPEN (1 = two priority levels); reset-cause bits: POR (power-on), BOR (brown-out), TO (watchdog time-out), PD (sleep) |

Each interrupt has three bits: an **enable** (IE), a **flag** (IF) and, with IPEN = 1, a **priority** (IP). With IPEN = 1 high-priority interrupts go to **0x0008** and low-priority ones to **0x0018**.

## Worked example: enabling Timer0 and INT0
<!-- bite: 3e37cf2a-c543-40cf-8c21-0609c8998822 -->

**What we want:** Timer0's overflow and a falling edge on INT0 (RB0) both to interrupt, one priority level.

**Build INTCON:** GIE (bit 7) = 1, TMR0IE (bit 5) = 1, INT0IE (bit 4) = 1, all flags 0: $1011\,0000_2 = B0_{16}$. With only Timer0: $1010\,0000_2 = A0_{16}$.

**Edge:** INTCON2bits.INTEDG0 = 0 for a falling edge (a button pulling RB0 low).

## The ISR for both sources
<!-- bite: 00313795-7b9c-4ce3-996b-f9461143efd2 -->

**Fragment (XC8; not run here):**

```c
void __interrupt() isr(void) {
    if (INTCONbits.TMR0IF) {          /* which source? check each flag */
        TMR0L = 6;                    /* reload for the next 1 ms */
        ticks++;                      /* a counter main() reads */
        INTCONbits.TMR0IF = 0;        /* clear, or the ISR re-enters at once */
    }
    if (INTCONbits.INT0IF) {
        button_pressed = 1;           /* note it; main() does the slow work */
        INTCONbits.INT0IF = 0;
    }
}
```

`ticks` and `button_pressed` must be declared `volatile`, which lesson 16 explains.

## The rules for an ISR
<!-- bite: b80f506c-f55a-4a31-960c-620fc3003a1a -->

1. **Check the flag** of each source the ISR serves; several sources share one vector.
2. **Clear the flag** before leaving. The hardware sets it but never clears it; if it stays set, the CPU re-enters the ISR the moment it returns and the main program never runs again.
3. **Keep it short.** Set a variable and let `main()` do the slow work. Never wait, print or call `__delay_ms()` in an ISR: every other interrupt is held up while it runs.
4. **Share data carefully** with the main program (the subject of lesson 16).

## Your turn: build INTCON
<!-- bite: 121804d2-f522-4b72-84ea-3c25d3c3d1f2 -->

Enable only the PORTB change interrupt (RBIE) and global interrupts, with all flags cleared. What value goes into INTCON?

<details><summary>Check</summary>

GIE is bit 7 and RBIE bit 3: $1000\,1000_2 = 88_{16}$.

</details>

## Common pitfalls
<!-- bite: 75a1096a-db9a-4bc5-ad59-2e0aeda99efc -->

1. **Not clearing the flag.** The ISR runs forever and the program seems to freeze.
2. **Forgetting the global enable.** Each source's enable bit is not enough; GIE (and PEIE for peripherals) must be 1 too.
3. **Long ISRs.** Delays and prints inside an ISR make every other interrupt late.
4. **Assuming one source.** With one vector, an ISR that does not check flags runs the wrong code for the wrong event.

## Check your understanding
<!-- bite: 2350582f-302f-41fa-93e6-10cb15c3cba1 -->

1. <!-- q: mcq id="3f0724ff-d24a-4349-a68d-686ea140e672" -->
   Why is an interrupt usually better than polling for a rare event?

   - [ ] it needs no hardware
   - [x] the CPU does other work until the event, and responds in a few cycles
   - [ ] it can never be disabled
   - [ ] it makes the main loop shorter

   <details><summary>Answer</summary>

   Polling spends cycles checking and responds only once per loop; an interrupt costs nothing until the event and responds at once.

   </details>

2. <!-- q: mcq id="cfd5a6e5-42ab-4c15-8501-a38c0df24506" -->
   On a PIC18 with IPEN = 1, where does a high-priority interrupt go?

   - [ ] 0x0000
   - [x] 0x0008
   - [ ] 0x0018
   - [ ] 0x0080

   <details><summary>Answer</summary>

   High priority goes to 0x0008, low priority to 0x0018; 0x0000 is the reset vector.

   </details>

3. <!-- q: open id="503f8149-1a62-4542-9282-ffc92b1685ae" -->
   State three rules for writing an interrupt service routine, and say what goes wrong if each is broken.

   <details><summary>Answer</summary>

   Check the flag of each source, or the wrong code runs for the wrong event. Clear the flag before returning, or the ISR re-enters at once and the main program never runs. Keep the ISR short (set a variable and let main do the work), or other interrupts are delayed and deadlines are missed. Also: declare shared variables `volatile`, or the main program may never see their changes.

   </details>

## Before moving on
<!-- bite: 8baaf0fe-48d4-4d12-a3d8-83f4c56353a8 -->

You can explain interrupts, set them up on the PIC18 and write a correct ISR. **Next:** [[embedded/16-interrupts-2|16 — Interrupts 2]], shared data, `volatile` and critical sections.

## Related
<!-- bite: eb48e686-bc3d-4bc7-ab8d-f7417b32db6d -->

- [[os/11-syscalls-interrupts-and-the-abi|Syscalls, Interrupts and the ABI]]: interrupts as an operating system sees them
- [[embedded/13-timers-and-counters|13 — Timers and Counters]]: the Timer0 set-up this ISR reloads

## About this lesson
<!-- bite: e3ba926b-e586-4109-b699-1c5c7b002589 -->

**Level:** Intermediate. **Covers:** polling against interrupts, the interrupt sequence, maskable and non-maskable interrupts, vectors and priorities, the PIC18's INTCON, INTCON2, INTCON3 and RCON, building INTCON values, and the rules for an ISR. **Sources:** the SSG 434 class notes (Units I and III). The picture and the register values come from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list.
