---
id: 2d11a164-4bc8-42eb-a964-36964924b8a7
kind: interview-bank
---

# Hardware Interview Questions: RF and IoT

This is the half most candidates are weakest on, because radio resists intuition and most people have only used radios through a library. Reasoning about a link budget and a battery budget with real numbers is disproportionately impressive, and the IoT questions turn out to be distributed-systems questions in disguise.

## Radio

### Picking a radio
<!-- q: interview id="13e01ad8" level="intermediate" hot="2" -->

Pick a radio for a battery sensor that reports once a minute from across a large site.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Start from the requirements, not from WiFi: range, data rate, power, infrastructure and cost.
- WiFi: about 50 m, high power, needs an access point; ruled out on power and range.
- BLE: 10–100 m, very low power, needs a phone or gateway nearby; ruled out on range. Zigbee or Thread: similar range but meshes.
- LoRa or LoRaWAN: kilometres, very low power, very low data rate (about 0.3–50 kbps), needs a gateway; a few bytes a minute is exactly what it carries, so this is the answer.
- NB-IoT or LTE-M: cellular coverage with no gateway, but a subscription per device.

**Follow-up:** Is "once a minute" a free choice on LoRa?

**Detail worth adding:** No. Sub-GHz licence-free bands have duty-cycle rules (for example 1% in Europe's 868 MHz band), which cap how much airtime a device may use. Depending on the spreading factor and payload size, a transmission every minute may break the limit, so it's a design constraint to check. Raising regulatory limits unprompted marks someone who has shipped a radio product.

**Revise:** [[hardware/07-connectivity|Connectivity]].

</details>

### Link budgets and dBm
<!-- q: interview id="877e0178" level="intermediate" hot="2" -->

What is a link budget, and why do engineers use dBm?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A link budget adds up gains and losses from transmitter to receiver: received power = transmit power + antenna gains − path loss − cable and connector losses.
- If the received power is above the receiver's sensitivity, the link works, and the difference is your fade margin.
- dBm is logarithmic, so gains and losses add instead of multiply: easy mental arithmetic instead of numbers spanning ten orders of magnitude.
- Numbers to know: 0 dBm = 1 mW; +3 dB doubles power; −3 dB halves it; +10 dB is ten times; so +20 dBm = 100 mW.

**Follow-up:** How much more link budget do you need to double the range?

**Detail worth adding:** About 6 dB, because free-space path loss grows with the square of distance, and twice the distance is four times the loss, which is $10\log_{10}4 \approx 6\ \text{dB}$. That's why a 3 dB better antenna helps less than people expect, and why LoRa gets its range from receiver sensitivity (spreading gain) rather than by shouting louder.

**Revise:** [[hardware/06-radio-frequency|Radio Frequency]].

</details>

### 2.4 GHz or sub-GHz
<!-- q: interview id="9df110f2" level="intermediate" hot="1" -->

Why is 2.4 GHz so crowded, and when would you choose sub-GHz instead?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- 2.4 GHz is licence-free worldwide, so WiFi, Bluetooth, Zigbee, microwave ovens and cordless phones all share it.
- Its advantages: legal everywhere, small antennas and cheap chips.
- Sub-GHz (433, 868 or 915 MHz) travels further at the same power and passes through walls and leaves better, because lower frequencies bend round obstacles more and are absorbed less.
- The costs of sub-GHz: a bigger antenna, lower data rates, and different allowed frequencies in each region, so one product may not be sellable everywhere.

**Follow-up:** A 2.4 GHz link works in an empty hall but fails when the hall fills with people. Why?

**Detail worth adding:** Water absorbs 2.4 GHz strongly, and people are mostly water, as are leaves. So a crowded room drains the signal, and outdoor 2.4 GHz range drops in summer when trees are in leaf. Sub-GHz suffers much less from both.

**Revise:** [[hardware/06-radio-frequency|Radio Frequency]].

</details>

### Antenna length and layout
<!-- q: interview id="0ceabe01" level="beginner" hot="1" -->

Why does antenna length matter, and what's the most common antenna mistake?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An antenna radiates well when its size matches the wavelength, $\lambda = c / f$, usually a quarter of it.
- At 2.4 GHz, $\lambda \approx 12.5\ \text{cm}$, so a quarter-wave is about 3 cm; at 868 MHz it's about 8.6 cm, a real constraint on the enclosure.
- The most common mistake is treating the antenna as an afterthought in the layout.
- Ground plane under a chip antenna, a battery or metal beside it, or a mismatched feed line all detune it.
- The symptom is "range is much worse than the datasheet", never an error message.

**Follow-up:** How do you avoid that mistake?

**Detail worth adding:** Follow the manufacturer's reference layout exactly, including its keep-out area around the antenna. RF is the part of a board where copying the reference design is the professional choice, and you test range in the final enclosure, not on the bench.

**Revise:** [[hardware/06-radio-frequency|Radio Frequency]], [[hardware/10-kicad-basics|KiCad Basics]].

</details>

## IoT systems

### MQTT rather than HTTP
<!-- q: interview id="d9cc52cd" level="intermediate" hot="2" -->

Why use MQTT rather than HTTP for IoT devices?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- MQTT is a light publish-subscribe protocol over one long-lived TCP connection.
- Its header is a couple of bytes against hundreds for HTTP, which is the actual bill on a metered cellular plan.
- One persistent connection avoids a TCP and TLS handshake per message, which is where most of a battery device's energy goes.
- The broker can push to the device, which otherwise would have to poll from behind NAT.
- Publishers and subscribers don't know each other, so adding a consumer never touches the device.

**Follow-up:** Explain MQTT's QoS levels. Which would you use?

**Detail worth adding:** QoS 0 is at most once, QoS 1 is at least once (so duplicates happen and consumers must ignore repeats), QoS 2 is exactly once at the cost of a four-message handshake. Most production systems use QoS 1 with idempotent handling, because QoS 2 rarely earns its overhead: it's the "exactly-once is a lie" lesson from distributed systems arriving by a different door.

**Revise:** [[hardware/08-iot-architecture|IoT Architecture]].

</details>

### Battery life of a sensor
<!-- q: interview id="949a6362" level="intermediate" hot="2" -->

A sensor node wakes once a minute, transmits for 2 s at 120 mA, and sleeps the other 58 s at 10 µA, on a 2000 mAh cell. Estimate its battery life.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Battery life depends on the *average* current: a duty-cycle weighted sum of the modes, not the peak and not the sleep figure.
- Active: $120 \times \dfrac{2}{60} = 4.0\ \text{mA}$ on average.
- Sleep: $0.01 \times \dfrac{58}{60} \approx 0.0097\ \text{mA}$ on average, so the total is about 4.01 mA.
- Life $\approx \dfrac{2000}{4.01} \approx 499\ \text{h}$, about 21 days.
- Transmitting dominates sleep by about 400 to 1, so shorten the transmit time or report less often; optimise the term that dominates.

**Follow-up:** Why will the real device probably last less than 21 days?

**Detail worth adding:** Real cells deliver less than their rating under pulsed high-current loads and in the cold, and they self-discharge over a long deployment, so apply a derating factor and say why. A large capacitor across the supply helps a small cell survive the transmit pulse by supplying the peak itself.

**Revise:** [[hardware/08-iot-architecture|IoT Architecture]], [[hardware/01-electricity|Electricity]].

</details>

### Where the intelligence goes
<!-- q: interview id="f490b3d1" level="intermediate" hot="1" -->

Describe the layers of an IoT system, and say where you'd put the intelligence.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Three layers: the device (sensors, microcontroller, radio), the gateway (collects, translates protocols, buffers locally), and the cloud (storage, analytics, user interface).
- Put processing at the edge when reactions must be faster than a round trip, bandwidth or cellular cost is tight, the link is unreliable, or raw data is private.
- Keep it central when you need to correlate many devices, need heavy computing, or want to change the logic without touching hardware.
- It's a trade-off between latency, bandwidth and power.

**Follow-up:** What deciding factor do people forget?

**Detail worth adding:** Updateability. Logic in the cloud can be fixed this afternoon; logic in firmware on 500 deployed devices needs an over-the-air update path you designed in advance, with a rollback, because a bad update that bricks the fleet can't be undone. "How do I fix this when it's wrong?" is a better design question than "where is it fastest?"

**Revise:** [[hardware/08-iot-architecture|IoT Architecture]].

</details>

### Six hours offline
<!-- q: interview id="3cd8430d" level="advanced" hot="2" -->

Your devices lose connectivity for six hours. What should happen?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Buffer readings locally in a bounded ring buffer, with a deliberate overflow rule (drop oldest or newest, depending on whether recency or completeness matters more); unbounded buffering just moves the failure to a crash.
- Reconnect with exponential backoff and random jitter, or 500 devices reconnecting at once flatten your broker.
- Timestamp each reading when it's taken, not when it's uploaded.
- Make the server's ingestion idempotent, with a sequence number or event ID per reading, because retried uploads will duplicate.

**Follow-up:** The device's own clock is unreliable. How do you still get correct timestamps?

**Detail worth adding:** Device clocks drift and reset on power loss. Either sync with NTP on reconnect and record whether the clock was synced, or send a monotonic counter plus uptime and rebuild real times on the server. Seeing a fleet of devices as a distributed system with unreliable clocks is what separates a firmware engineer from a systems engineer.

**Revise:** [[hardware/08-iot-architecture|IoT Architecture]], [[architecture/04-distributed-systems/03-time-and-ordering|Time and ordering]].

</details>

### Power over Ethernet
<!-- q: interview id="1c339d34" level="beginner" hot="1" -->

Why use Power over Ethernet, and what should you check first?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- PoE carries power and data on one cable, removing a separate power run and socket: decisive for cameras, access points and ceiling or outdoor sensors, where cabling is most of the cost.
- Check the standard: 802.3af gives about 15 W at the source, 802.3at about 30 W, 802.3bt up to about 90 W.
- Check the voltage drop over long runs (up to 100 m).
- Real 802.3 PoE negotiates before applying power; cheap "passive PoE" just puts voltage on the pins and can damage a device that isn't expecting it.

**Follow-up:** You plug 24 cameras into a 24-port PoE switch and the last few won't boot. Why?

**Detail worth adding:** The power budget is per switch, not per port. A 24-port switch rarely supplies full power on all 24 at once, so once its total budget is spent the remaining ports get nothing. Add up every device's draw against the switch's total budget before buying.

**Revise:** [[hardware/07-connectivity|Connectivity]].

</details>

### Safe firmware updates
<!-- q: interview id="74c187ad" level="advanced" hot="1" -->

How would you make firmware updates safe on deployed hardware?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An A/B scheme: write the new image to the inactive bank, verify it, then switch to it; never overwrite the running image, or a power cut mid-write leaves a dead device.
- Sign images and check the signature in the bootloader, or your update channel is a remote-code-execution channel.
- Roll out in stages: a small canary group before the whole fleet.
- Version the protocol, because some devices will always be several versions behind.

**Follow-up:** What should trigger a rollback?

**Detail worth adding:** A watchdog, automatically. The new image must prove itself (connect and check in) within a timeout; if it doesn't, the watchdog resets the device and the bootloader returns to the known-good bank. If rollback needs someone to notice and press a button, it isn't a rollback, and unlike a server you can't log in to a bricked device to fix it.

**Revise:** [[hardware/08-iot-architecture|IoT Architecture]], [[hardware/09-putting-it-all-together|Putting It All Together]].

</details>

## Related
<!-- bite: 0792fb37-062e-4020-adc4-86c972ced1dc -->
- [[hardware/interview/01-electronics-and-embedded|Electronics and Embedded bank]]: the other half
- [[hardware/06-radio-frequency|Radio Frequency]] · [[hardware/08-iot-architecture|IoT Architecture]]
- [[architecture/interview/02-distributed-systems-depth|Distributed systems bank]]: MQTT and the offline question are the same conversation
- IoT Bridge, component selection: radio choice argued for real
