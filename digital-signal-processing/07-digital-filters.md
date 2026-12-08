---
id: 7393d50c-1e00-471d-bd9d-48317b0db733
---

# Digital Filters

A digital filter is a calculation on a signal's numbers that lets some frequencies through and blocks others. It is how a computer removes hum, cuts noise or boosts bass. The bass boost on a speaker and the background-noise removal on a video call are digital filters.

## Think of it like this
<!-- bite: b6d80128-55d8-4618-9ce0-1a8c1048d186 -->

A filter passes some frequencies and blocks others. A bass boost, a hum remover, a noise cleaner, the tone controls on a stereo — all filters. **A digital filter does this with arithmetic on the samples**: each output is a weighted combination of recent input (and sometimes output) samples.

The weights *are* the filter. Choosing them so the filter passes what you want and blocks what you don't is **filter design**, and the two ways of structuring the arithmetic give the two great families: FIR and IIR.

## What a filter is
<!-- bite: d99eef22-a6e3-4f66-ba1a-5b5127fbdd33 -->

By type of what it passes:

```text
   low-pass    ▔▔▔╲___     keep low frequencies, cut high   (smoothing, anti-alias)
   high-pass   ___╱▔▔▔     keep high, cut low               (remove drift/DC)
   band-pass   __╱▔╲__     keep a band                      (isolate a channel)
   band-stop   ▔▔╲_╱▔▔     cut a band (notch)               (kill 50/60Hz hum)
```

The **cutoff frequency** is where it transitions; the **transition band** is how sharply (a real filter can't cut instantly); the **passband** and **stopband** are what it keeps and rejects. A filter is fundamentally a [[digital-signal-processing/05-convolution-and-lti-systems|frequency response `H(f)`]] — a gain to apply at each frequency — and applying it is [[digital-signal-processing/05-convolution-and-lti-systems|convolution]] with its impulse response.

## FIR — Finite Impulse Response
<!-- bite: 0e50cb99-29e5-4f8c-a313-90592e6fd0e1 -->

The output is a weighted sum of *input* samples only:

```text
y[n] = b₀·x[n] + b₁·x[n−1] + ... + bₘ·x[n−M]
```

The impulse response is finite (`M+1` taps, then it stops) — it's literally the list of `b` coefficients. **This is just convolution with a fixed kernel.**

**Properties, and they're the reason FIR is often preferred:**
- **Always stable** — no feedback, so it can't blow up. One less thing to get wrong
- **Linear phase achievable** — with symmetric coefficients, every frequency is delayed by the *same* amount, so the waveform shape is preserved (no phase distortion). **Essential for audio and for anything where the shape matters** (ECG, data)
- **The cost:** to cut sharply you need many taps (long kernel = more computation and more latency)

**Design methods:** the window method (take the ideal response, truncate it with a [[digital-signal-processing/06-spectral-analysis|window]]), or Parks–McClellan for optimal equiripple designs. In practice, `scipy.signal.firwin`.

## IIR — Infinite Impulse Response
<!-- bite: 3e3ae5de-371f-47e7-9c25-6c67b0b97e74 -->

The output feeds back on itself — it depends on past *outputs* as well as inputs:

```text
y[n] = b₀·x[n] + ... − a₁·y[n−1] − a₂·y[n−2] − ...
                        ↑ feedback: past OUTPUTS
```

The feedback means the impulse response rings on forever (infinite), and it's the digital cousin of an analog RC/RLC filter.

**Properties, the mirror image of FIR:**
- **Very efficient** — a sharp cut needs far fewer coefficients than the FIR equivalent (feedback does a lot of work cheaply). Low latency, low compute
- **Can be unstable** — feedback can blow up if the coefficients are wrong → see poles, below
- **Nonlinear phase** — different frequencies are delayed differently, distorting the waveform shape. Fine for many jobs (audio EQ), disqualifying for others

**Design methods:** usually by transforming a classic analog prototype — **Butterworth** (maximally flat passband), **Chebyshev** (sharper, at the cost of ripple), **Elliptic** (sharpest, ripple in both bands). In practice, `scipy.signal.butter` / `iirfilter`.

## The choice
<!-- bite: 885d929e-3efb-4ce4-b367-41d829d0cce7 -->

| | FIR | IIR |
|---|---|---|
| Stability | **Always stable** | Can be unstable |
| Phase | **Linear achievable** | Nonlinear |
| Efficiency | Needs many taps | **Few coefficients** |
| Latency | Higher | Lower |
| Analog analogue | None (purely digital) | Yes (RC/RLC) |
| Use when | Phase matters, stability is paramount | Compute/latency is tight, phase doesn't matter |

**Rule of thumb:** FIR when you can afford the taps and need linear phase or guaranteed stability (audio, biomedical); IIR when efficiency or low latency dominates and phase distortion is acceptable (real-time control, cheap embedded).

## Poles, zeros and the z-transform
<!-- bite: c3246f16-d6e4-4fd1-9f1b-a0573fa66328 -->

To reason about IIR stability, DSP uses the **z-transform** — the discrete-time analogue of the Laplace transform → [[control-theory/index|control theory]]. It turns the filter's difference equation into a ratio of polynomials, the **transfer function `H(z)`**:

- **Zeros** (roots of the numerator) — frequencies the filter *nulls*
- **Poles** (roots of the denominator) — frequencies the filter *boosts*, and the source of feedback/resonance

**The stability rule is exact and simple:** plot the poles on the complex plane. **A digital filter is stable if and only if all its poles lie inside the unit circle** (`|z| < 1`). A pole on or outside the circle means the feedback grows without bound — the filter rings forever or explodes.

**This is the same pole/stability analysis as [[control-theory/16-stability-1|control theory]]**, with the unit circle playing the role that the left-half-plane plays for continuous systems. If you know control theory, IIR filter stability is the same idea in `z` instead of `s`.

## Practical warnings
<!-- bite: 8ee144d3-3b82-42ee-b512-5b6ce65e5b69 -->

- **Fixed-point arithmetic** on cheap hardware causes coefficient rounding that can move a pole *outside* the unit circle — a filter that's stable in floating-point maths becomes unstable when quantised. Real embedded concern → [[digital-signal-processing/09-dsp-in-practice|fixed-point]]
- **Cascade IIR filters as second-order sections (biquads)** rather than one high-order filter — high-order direct forms are numerically fragile, and biquads are the standard robust building block
- **Don't hand-roll the coefficients** — use `scipy.signal`. Getting them right by hand is error-prone, and the design functions encode decades of care

## Key insight
<!-- bite: 10268286-d273-4e5a-90d6-8c4e7a4a6b35 -->

**A filter is a frequency response you apply by convolution, and the FIR-vs-IIR choice is the trade between guaranteed stability with linear phase (FIR, but many taps) and high efficiency with low latency (IIR, but it can go unstable).** IIR stability reduces to one geometric rule — all poles inside the unit circle — which is the same pole analysis as control theory, and the practical craft is choosing the family for your constraints and letting a library compute the coefficients rather than hand-deriving them.

## Designing an IIR filter from an analog one
<!-- bite: b838dc11-b865-4930-a43c-0f5e7bb6d937 -->

**The usual route to an IIR filter is not to design it digitally at all.** Analog filter design is a solved, century-old subject — Butterworth, Chebyshev, elliptic — so the standard move is to take a known analog prototype and *convert* it. There are two ways, and they fail differently.

**Bilinear transform**, also called **Tustin's method**. Substitute

$$s = \frac{2}{T}\cdot\frac{z-1}{z+1}$$

into the analog transfer function. This is **the trapezoidal rule applied to a system** rather than to an integral — it approximates the integration inside the filter by averaging the two ends of each sample interval, which is exactly what a trapezium does. Its great virtue is that it maps the entire left half of the $s$-plane into the unit circle, so **a stable analog filter always becomes a stable digital one**. Its cost is **frequency warping**: the whole infinite analog frequency axis is squashed into a finite digital one, so frequencies are compressed near Nyquist. The fix is *pre-warping* — deliberately distorting the design frequencies beforehand so they land where you wanted after the squash.

**Impulse invariance.** Sample the analog filter's impulse response directly, so the digital filter's impulse response matches the analog one at every sample instant. That preserves the time-domain behaviour exactly, which matters when the transient response is what you care about. Its cost is the one this whole folder is about: the analog frequency response is not band-limited, so sampling it **aliases**. High-frequency content folds back down and corrupts the passband, which makes the method unusable for high-pass and band-stop filters.

| | Bilinear / Tustin | Impulse invariance |
| :--- | :--- | :--- |
| Preserves | stability, and the shape of the response | the impulse response, sample for sample |
| Distorts | the frequency axis (warping) | the frequency response (aliasing) |
| Fixable by | pre-warping the design frequencies | nothing — it is inherent |
| Safe for high-pass? | yes | **no** |

**Bilinear is the default**, and impulse invariance is reached for only when matching the time-domain response matters more than the frequency response. The same bilinear substitution is how a continuous PID controller becomes a difference equation — see [[control-theory/48-digital-control-1|digital control]], which does it from the control side.

**Next:** [[digital-signal-processing/08-modulation-and-sdr|Modulation and SDR]]. Filters shape the frequencies in a signal; modulation moves a whole signal to a new frequency, so it can ride on a radio wave. The next lesson shows how, and how a computer can do a radio's whole job with the sampling, frequency and filter tools you now have.

## Related
<!-- bite: 3f1ba2ca-5cb8-4ff3-965f-0aedcacf351b -->
- [[digital-signal-processing/05-convolution-and-lti-systems|convolution]] — applying a filter *is* convolution
- [[digital-signal-processing/06-spectral-analysis|spectral analysis]] — windows, used in FIR design
- [[control-theory/16-stability-1|control theory: stability]] — the same pole analysis in `s`
- [[digital-signal-processing/09-dsp-in-practice|DSP in practice]] — fixed-point pitfalls

## About this lesson
<!-- bite: ed107caa-b347-484f-a96f-278dbf8d9b71 -->

**Level:** Advanced. **Covers:** the most common thing DSP is *used* for: reshaping a signal's frequency content, and the two families that do it.

*Source: [reference] — Aug 2026.*
