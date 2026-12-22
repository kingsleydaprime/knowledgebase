# Raspberry Pi (Embedded Linux)

**A Raspberry Pi is a small, cheap computer on one board that runs Linux and has pins for wiring up sensors and other hardware.**

This subject covers the Raspberry Pi 4 and 5. On the Pi 4 it teaches both the older tools (RPi.GPIO) and the newer ones; on the Pi 5, whose pins sit behind its RP1 chip, it teaches only the tools that work there (gpiozero, lgpio, libgpiod).

## What you'll build

The **NEPA Watch hub**: the Raspberry Pi that collects readings from the measuring nodes built in the other embedded tool subjects, keeps the history, and shows a dashboard on your phone.

## Lessons

### Getting set up

- [[embedded/tools/raspberry-pi/00-introduction-to-the-raspberry-pi|00 — Introduction to the Raspberry Pi]]: what the Raspberry Pi 4 and 5 are, the hub you will build, and what to ready before lesson 01. *Coming soon.*
- [[embedded/tools/raspberry-pi/01-installing-and-setting-up-the-raspberry-pi|01 — Installing and Setting Up the Raspberry Pi]]: Raspberry Pi OS on an SD card, a headless set-up over SSH on the Pi 4 and the Pi 5, and a check that you can log in. *Coming soon.*

### Part 1: the pins from Linux

- [[embedded/tools/raspberry-pi/02-linux-on-the-pi|02 — Linux on the Pi]]: a tour of the system: files, users, packages, the terminal, and how the Pi differs from a laptop. *Coming soon.*
- [[embedded/tools/raspberry-pi/03-gpio-on-the-pi-4-rpi-gpio|03 — GPIO on the Pi 4: RPi.GPIO]]: the older library most tutorials use, blinking an LED and reading a button, and why it stops at the Pi 4. *Coming soon.*
- [[embedded/tools/raspberry-pi/04-gpio-on-the-pi-4-and-5-gpiozero|04 — GPIO on the Pi 4 and 5: gpiozero]]: the friendly Python library that works on both boards, and the same LED and button with it. *Coming soon.*
- [[embedded/tools/raspberry-pi/05-gpio-on-the-pi-4-and-5-lgpio-and-libgpiod|05 — GPIO on the Pi 4 and 5: lgpio and libgpiod]]: the lower-level libraries underneath, from Python and from C, and why the Pi 5's RP1 chip needs them. *Coming soon.*
- [[embedded/tools/raspberry-pi/06-i2c-and-spi-from-linux|06 — I2C and SPI from Linux]]: turning the buses on, finding devices, and reading a sensor from the Pi. *Coming soon.*
- [[embedded/tools/raspberry-pi/07-uart-talking-to-the-nodes|07 — UART: Talking to the Nodes]]: the Pi's serial ports, wiring a node to the hub, and reading its messages. *Coming soon.*

### Part 2: the hub

- [[embedded/tools/raspberry-pi/08-reading-node-messages|08 — Reading Node Messages]]: checking and decoding the NEPA Watch message format, and handling broken messages. *Coming soon.*
- [[embedded/tools/raspberry-pi/09-storing-readings|09 — Storing Readings]]: an SQLite database of readings and power events, and keeping it small. *Coming soon.*
- [[embedded/tools/raspberry-pi/10-running-as-a-service|10 — Running as a Service]]: systemd so the hub starts on boot and restarts after a crash. *Coming soon.*
- [[embedded/tools/raspberry-pi/11-mqtt-for-wi-fi-nodes|11 — MQTT for Wi-Fi Nodes]]: a message broker on the Pi, and Pico 2 W nodes publishing readings to it. *Coming soon.*
- [[embedded/tools/raspberry-pi/12-a-dashboard-api|12 — A Dashboard API]]: a small web API on the Pi that serves the history and the live reading. *Coming soon.*
- [[embedded/tools/raspberry-pi/13-the-phone-dashboard|13 — The Phone Dashboard]]: a web page for your phone: today's source, voltage, units left and the outage history. *Coming soon.*
- [[embedded/tools/raspberry-pi/14-alerts-to-your-phone|14 — Alerts to Your Phone]]: notifications when light goes, comes back, or the voltage turns dangerous. *Coming soon.*

### Part 3: going lower

- [[embedded/tools/raspberry-pi/15-device-tree-and-overlays|15 — Device Tree and Overlays]]: how Linux learns what is wired to the pins, and enabling hardware with overlays. *Coming soon.*
- [[embedded/tools/raspberry-pi/16-gpio-from-c|16 — GPIO from C]]: the same LED and button with libgpiod in C, and when C is worth it. *Coming soon.*
- [[embedded/tools/raspberry-pi/17-rust-on-the-pi|17 — Rust on the Pi]]: the hub's reader rewritten in Rust with the rppal crate. *Coming soon.*
- [[embedded/tools/raspberry-pi/18-cross-compiling|18 — Cross-Compiling]]: building on the laptop for the Pi's ARM processor, and copying the program over. *Coming soon.*
- [[embedded/tools/raspberry-pi/19-real-time-limits-on-linux|19 — Real-Time Limits on Linux]]: why Linux is late sometimes, measuring it, and the PREEMPT_RT kernel. *Coming soon.*
- [[embedded/tools/raspberry-pi/20-a-first-kernel-driver|20 — A First Kernel Driver]]: what a driver is, a tiny kernel module, and when you would write one. *Coming soon.*

### Part 4: shipping the hub

- [[embedded/tools/raspberry-pi/21-power-cuts-and-the-sd-card|21 — Power Cuts and the SD Card]]: why sudden power loss corrupts SD cards, a read-only system, and a UPS board for a clean shutdown. *Coming soon.*
- [[embedded/tools/raspberry-pi/22-security|22 — Security]]: SSH keys, a firewall, updates, and what the hub must never expose. *Coming soon.*
- [[embedded/tools/raspberry-pi/23-updating-the-hub-remotely|23 — Updating the Hub Remotely]]: updating the hub's software safely from anywhere, and rolling back. *Coming soon.*
- [[embedded/tools/raspberry-pi/24-pi-4-or-pi-5|24 — Pi 4 or Pi 5]]: speed, power supply, cooling and price, and which to pick for a job like this. *Coming soon.*
- [[embedded/tools/raspberry-pi/25-building-your-own-image|25 — Building Your Own Image]]: an introduction to Buildroot and Yocto, and a small image that boots straight into the hub. *Coming soon.*

## Related

- [[embedded/index|Embedded Systems]]: lesson 28 says when a Linux board is the right choice
- [[embedded/tools/index|All embedded tools]] · [[os/index|Operating Systems]]

*Source: [scaffold] — drafted for the NEPA Watch hub, Pi 4 and Pi 5. Planned 2026-12-17; every lesson is still a stub.*
