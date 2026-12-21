---
id: 41ad3c5b-90cd-4ac8-a956-26ad0e052451
---

# IoT Architecture

**An IoT system is the full chain from a physical measurement to cloud storage to a screen someone reads, not just a sensor.**

## What an IoT system is
<!-- bite: be62ae67-83f3-4d36-8115-a25e9542c25e -->

What happens between a sensor in the soil and a farmer seeing a chart on their phone? Three layers: the device at the edge, a gateway, and the cloud. Each layer has its own job, its own protocols and its own power budget.

## The Three Layers
<!-- bite: c2f3c3bf-5e07-4ae0-ae43-2cf85ee961ba -->

```text
┌─────────────────────────────────┐
│          Cloud / Backend        │  ← Storage, processing, APIs, dashboards
├─────────────────────────────────┤
│             Gateway             │  ← Protocol translation, local processing
├─────────────────────────────────┤
│        Edge / End Devices       │  ← Sensors, actuators, MCUs
└─────────────────────────────────┘
```

**Edge devices** — your microcontrollers, sensors, actuators. These live in the physical world, are often battery-powered, and must be power-efficient. They measure things (temperature, movement, soil moisture) and control things (valves, motors, lights).

**Gateway** — bridges the edge-to-cloud gap. Often a Raspberry Pi, industrial PC, or dedicated hardware. Speaks LoRa/Zigbee/BLE to edge devices, and WiFi/Ethernet/Cellular to the internet. Can do local processing (edge computing) — running ML inference, filtering data, making autonomous decisions without cloud round-trips.

**Cloud / Backend** — time-series databases (InfluxDB, TimescaleDB), message brokers (MQTT broker, AWS IoT Core), dashboards (Grafana, Node-RED), APIs.

## MQTT — The IoT Messaging Protocol
<!-- bite: 49654ac4-d73a-44b4-98bd-219ade212453 -->

**MQTT (Message Queuing Telemetry Transport)** is the dominant protocol for IoT messaging. It's a publish/subscribe model over TCP/IP, designed for constrained devices.

- Devices **publish** messages to **topics**: `home/livingroom/temperature`
- Other devices or servers **subscribe** to topics they care about
- A central **broker** (Mosquitto, AWS IoT Core, HiveMQ) handles routing
- **QoS levels**: 0 (fire-and-forget), 1 (at least once), 2 (exactly once)
- Tiny overhead — a minimal MQTT packet is 2 bytes fixed header

```text
Sensor ──publish──► Broker ──deliver──► Dashboard
                      │
                      └──deliver──► Automation rules
                      │
                      └──deliver──► Database writer
```

One sensor publishes temperature, and simultaneously: a dashboard updates, a database logs it, and an automation rule checks if it exceeded a threshold. The sensor doesn't know or care about any of the subscribers.

## Edge Computing
<!-- bite: c06da527-5d20-4dc4-9918-77f0dc795ac9 -->

Not everything should go to the cloud. Running inference on an MCU or gateway:

- Faster response (no round-trip latency)
- Works offline
- Cheaper (no cloud compute costs)
- More private (raw data never leaves the device)

TensorFlow Lite for Microcontrollers runs on Cortex-M devices with as little as 16KB SRAM. You can do keyword spotting, anomaly detection, gesture recognition — all on-device.

## Power Design for IoT
<!-- bite: 9a0ad658-6000-4c46-ab75-557c344994b5 -->

Battery life is everything for field-deployed IoT. The math:

```text
Battery life (hours) = Battery capacity (mAh) / Average current draw (mA)
```

A 2000mAh cell at 10mA average = 200 hours (8 days). Terrible.

The key insight: **active time is the enemy**. An ESP32 draws ~80mA when WiFi is active. But in deep sleep, it draws ~10µA. If you wake up every 10 minutes, take a reading, send an MQTT packet, and go back to sleep — the average current drops to well under 1mA. Now that 2000mAh battery lasts months.

Design pattern for battery IoT:
1. Wake from deep sleep (RTC timer or external interrupt)
2. Initialize peripherals
3. Take reading
4. Connect to WiFi / radio
5. Publish data
6. Disconnect
7. Enter deep sleep for N minutes

The entire active window should be under 2 seconds. Every millisecond of WiFi active time costs you battery life.

---

## Related
<!-- bite: ed532750-95fe-4397-ab56-feb3ad998a61 -->
- [[hardware/07-connectivity|Connectivity]] — how devices reach the layer above
- [[hardware/09-putting-it-all-together|Putting It All Together]] — the whole picture
- [[architecture/04-distributed-systems/index|Distributed Systems]] — a device fleet is a distributed system with a physical body
- [[robotics/index|Robotics]] — the direction this leads if the devices move

## About this lesson
<!-- bite: aa219bed-9c48-475c-b8b9-c7158f6df898 -->

**Level:** Intermediate. **Covers:** The three layers of an IoT system, MQTT, edge computing, and designing for a power budget rather than a CPU budget.
