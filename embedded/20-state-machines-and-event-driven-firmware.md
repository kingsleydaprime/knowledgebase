---
id: b9820c55-cfb6-4092-9ce5-b0682f014540
---

# State Machines and Event-Driven Firmware

**A state machine describes a device as a small set of states (such as Fill, Wash, Spin) and the events that move it from one to the next; drawn first and then turned into a `switch` statement, it keeps firmware for sequential control clear, testable and safe.**

## Before you start
<!-- bite: 82b5e639-d552-414f-ae9d-097072bd84e4 -->

You should have read [[embedded/15-interrupts-1|15 — Interrupts 1]] and [[embedded/13-timers-and-counters|13 — Timers and Counters]].

After this lesson you will be able to:

1. define states, events, transitions and actions;
2. draw a state diagram for a device from a description;
3. turn a state diagram into C with a `switch` statement;
4. add safety interlocks that work from any state;
5. list the inputs, outputs and microcontroller needs of the washing-machine case study.

## What a state machine is
<!-- bite: 437ceb22-cef6-4c71-b69d-4edc5f6b38c6 -->

Timers, interrupts and the ADC give firmware its inputs. How do you organise the decisions a washing machine makes from them? With a **finite state machine**, which has:

- a fixed set of **states**, one of which is current (Idle, Fill, Heat…);
- **events** that can happen (door shut, level reached, timer expired);
- **transitions**: in state $S$, event $E$ moves the machine to state $T$;
- **actions**: what the outputs do in each state, or on each transition.

Event-driven firmware waits for events (from interrupts, timers or polled inputs) and feeds each one to the state machine. The running example is a washing-machine controller.

## Think of it like this
<!-- bite: 350e3013-a7f8-49c5-908b-78d818a910de -->

A state machine is a board game. Your piece is always on exactly one square (the state). A dice roll or a card (an event) tells you which square to move to, and each square says what to do while you are on it. You never need to remember how you got there, only where you are now.

Where it stops matching: in a board game every square leads on; in a device, some events must be able to send the piece to a safe square from anywhere, such as "door opened" during a wash.

## The case study: inputs and outputs
<!-- bite: ebfe85ce-0de2-40f7-b6e5-1f098a27e49c -->

The washing-machine controller:

- **Inputs:** a program selector, the door switch, a water-level (pressure) sensor, a temperature sensor, Start and Stop buttons.
- **Outputs:**
  - the motor, through relays for power, direction (to reverse during the wash) and speed (slow wash, fast spin), driven by a ULN2003 Darlington array because a pin cannot drive a relay coil;
  - the water inlet valve, the drain pump, the heater;
  - the door lock, a buzzer and status LEDs.
- **Microcontroller needs:** enough I/O pins; timers for wash, rinse and spin times; an ADC for the temperature and level sensors; PWM for spin speed; a watchdog; low cost; good immunity to noise from the mains-powered motor.

## The states and events
<!-- bite: c359510f-3c45-4a26-88b5-03466ffa2f1a -->

| State | Outputs on | Leaves when | Goes to |
| :--- | :--- | :--- | :--- |
| Idle | LEDs only | Start pressed and door shut | Fill |
| Fill | inlet valve, door lock | water level reached | Heat |
| Heat | heater | temperature reached | Wash |
| Wash | motor, reversing every few seconds | wash timer expires | Drain |
| Drain | pump | level sensor reads empty | Rinse |
| Rinse | inlet, then motor, then pump | rinse cycle done | Spin |
| Spin | motor fast (PWM), pump | spin timer expires | Done |
| Done | buzzer, unlock door | door opened | Idle |

## Seeing the state machine
<!-- bite: 52439b58-2fd1-4bc7-9477-654aac36d582 -->

![State diagram: Idle to Fill on start with the door shut; Fill to Heat on level reached; Heat to Wash on temperature reached; Wash to Drain on the wash timer; Drain to Rinse when empty; Rinse to Spin when the rinse is done; Spin to Done on the spin timer. Outputs per state are listed below, and an interlock box says that an opened door or a level fault turns everything off.](images/ssg434-washer.svg)

## Interlocks: events from any state
<!-- bite: a5bf68ba-0e05-4f3f-8312-78fc13088fdd -->

Some events must be handled the same way whatever the state:

- **door opened while running:** turn off the motor, heater and valve, keep the drain safe, sound the buzzer, go to a **Paused** state;
- **level sensor fault** (water still rising after a maximum fill time): close the valve, run the pump, go to an **Error** state;
- **watchdog:** if the firmware hangs, the watchdog resets the chip, and start-up code puts every output in its safe (off) state first.

These checks run **before** the state's own logic on every pass, so no state can forget them.

## From the diagram to C
<!-- bite: 02a1f1c1-63e3-4e22-bcb4-c4e540762f37 -->

**Fragment (C; not run here).** `level_ok()`, `timer_done()` and the output functions stand for the hardware code from earlier lessons.

```c
typedef enum { IDLE, FILL, HEAT, WASH, DRAIN, RINSE, SPIN, DONE, PAUSED } state_t;
static state_t state = IDLE;

void washer_step(void) {                 /* called every 10 ms from the main loop */
    if (state != IDLE && state != DONE && door_open()) {   /* interlock first */
        all_outputs_off();  buzzer_on();  state = PAUSED;  return;
    }
    switch (state) {
    case IDLE:  if (start_pressed() && !door_open()) { lock_door(); valve_on(); state = FILL; } break;
    case FILL:  if (level_ok())       { valve_off(); heater_on();  state = HEAT; } break;
    case HEAT:  if (temp_ok())        { heater_off(); start_timer(WASH_MS); state = WASH; } break;
    case WASH:  reverse_motor_every(5000);
                if (timer_done())     { motor_off(); pump_on();   state = DRAIN; } break;
    /* DRAIN, RINSE, SPIN, DONE and PAUSED follow the same pattern */
    default: break;
    }
}
```

## Why the code is shaped this way
<!-- bite: 3f800700-6ccb-4351-95c3-ddfe94eebbb8 -->

Each `case` only tests the events that matter in that state; outputs change on transitions, so a state is entered once; the interlock sits above the `switch`, so a new state added later is protected too.

## Worked example: a traffic light
<!-- bite: b530cdb1-0de4-42b1-98c9-430f58c574c9 -->

**The device:** a pedestrian crossing. Cars see green until a pedestrian presses the button; then amber for 3 s, red for 10 s (pedestrians cross), then green again, which must last at least 20 s before the next press is served.

**States and transitions:**

1. **Green** (cars go): button pressed and green time ≥ 20 s → **Amber**.
2. **Amber**: 3 s timer → **Red**.
3. **Red** (walk signal on): 10 s timer → **Green**, restart the 20 s timer.

**Events:** the button (an interrupt or a debounced input) and timer expiries. **Interlock:** a lamp failure detected on red goes to a flashing-amber **Fault** state.

## Your turn: add a state
<!-- bite: 16140ae2-5a75-4615-ad02-891bc537a52b -->

The washing machine must also pause the wash if the Stop button is pressed, and carry on from the same state when Start is pressed again. What must the Paused state remember, and how would you add it?

<details><summary>Check</summary>

It must remember **which state it paused from** (and the time left on any running timer). Store `resume_state = state` and the timer's remaining time before entering Paused; on Start, restore the timer and set `state = resume_state`, turning that state's outputs back on. Stop is handled like the door interlock, above the `switch`.

</details>

## Common pitfalls
<!-- bite: 689dad1c-941f-47dc-b7ac-8ef05e80cffe -->

1. **Flags instead of states.** A tangle of `is_filling`, `is_heating` booleans can reach impossible combinations; one `state` variable cannot.
2. **Turning outputs on in every pass.** Change outputs on the transition, so each state's set-up runs once.
3. **Safety inside one state.** An interlock tested only in Wash misses a door opened during Spin; test it above the `switch`.
4. **Blocking waits in a state.** `__delay_ms(5000)` in Wash stops the interlocks being checked; use a timer and an event.

## Check your understanding
<!-- bite: 92fdbb93-8b67-44cd-b0cb-5baea047b278 -->

1. <!-- q: mcq id="ee01e577-4cdd-4e6b-9d1f-449fe1502deb" -->
   In a state machine, what moves the machine from one state to another?

   - [ ] an action
   - [x] an event that the current state responds to
   - [ ] the order of the `case` labels
   - [ ] the main loop's speed

   <details><summary>Answer</summary>

   A transition happens when an event that matters in the current state occurs.

   </details>

2. <!-- q: mcq id="cd179707-cc17-4982-a008-ee263afda8f3" -->
   Why is the door-open check placed before the `switch` rather than inside one `case`?

   - [ ] it makes the code shorter
   - [x] so it is checked in every running state, including states added later
   - [ ] because `switch` cannot read inputs
   - [ ] because it must run only once

   <details><summary>Answer</summary>

   A check above the `switch` runs on every pass, whatever the state.

   </details>

3. <!-- q: open id="0ae11c78-ae16-4574-90fe-a60146ea0c7f" -->
   For a microcontroller-based washing-machine controller, list the inputs and outputs, and say what the microcontroller must provide.

   <details><summary>Answer</summary>

   Inputs: program selector, door switch, water-level (pressure) sensor, temperature sensor, Start and Stop buttons. Outputs: motor relays (power, direction, speed) through a ULN2003 driver, inlet valve, drain pump, heater, door lock, buzzer and LEDs. The microcontroller needs enough I/O pins, timers for the cycle times, an ADC for the analogue sensors, PWM for spin speed, a watchdog for safety, low cost and good noise immunity. The firmware is a state machine (fill, heat, wash, drain, rinse, spin) with interlocks for the door and water level.

   </details>

## Before moving on
<!-- bite: 6e6edfbd-c745-4f5c-bd7d-499788a81066 -->

You can design a device as a state machine, code it as a `switch`, and add interlocks. **Next:** [[embedded/21-the-super-loop-and-the-rtos|21 — The Super Loop and the RTOS]], how the state machine and everything else get CPU time.

## Related
<!-- bite: 1980ac91-9084-4ed5-8b2a-d7d4cb1a0ced -->

- [[embedded/12-digital-input-and-output|12 — Digital Input and Output]]: the relay drivers and debounced buttons used here
- [[embedded/13-timers-and-counters|13 — Timers and Counters]]: the timers behind every "timer expires" event

## About this lesson
<!-- bite: 3dc2792a-b6fd-494e-9b17-12516ba3c2a3 -->

**Level:** Intermediate. **Covers:** states, events, transitions and actions; drawing a state diagram; coding it with `switch`; interlocks; the washing-machine case study's inputs, outputs and microcontroller needs; a traffic-light example. **Sources:** the SSG 434 class notes (Unit IV case studies). The picture comes from `scripts/diagrams/embedded_ssg434.py`. Planned on 2026-12-17 in this subject's first lesson list.
