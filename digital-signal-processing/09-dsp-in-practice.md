---
id: b2c19ffd-6409-48fd-934d-fb4fafc86707
---

# DSP in Practice

DSP in practice is how signal processing is actually done on real data: load the samples, change them, measure them and check the result. It usually takes a few lines of Python for study, or careful code on a small chip for live work. This lesson covers the tools and the habits, and shows how much of everyday technology runs on DSP.

## Think of it like this
<!-- bite: 324f246b-a583-415e-8956-e646790dbf5f -->

Everything in this folder is maths until you run it on real signals. **In practice DSP is: load samples, transform, filter, measure, reconstruct** — usually in a few lines of NumPy/SciPy for analysis, or in C on a tiny chip for real-time work. This note is where the concepts meet the keyboard, and where you see how many things you use every day are quietly DSP.

## The tooling
<!-- bite: 3d4e69d1-7655-4b39-b125-400f5985a726 -->

**For learning and analysis — Python:**

```python
import numpy as np
from scipy import signal, fft
import matplotlib.pyplot as plt

# the whole workflow in five lines
x = np.loadtxt("signal.csv")                    # samples
X = fft.rfft(x * signal.windows.hann(len(x)))   # windowed spectrum
b, a = signal.butter(4, 0.2)                     # a 4th-order low-pass
y = signal.filtfilt(b, a, x)                     # zero-phase filtering
plt.specgram(x, Fs=fs)                           # a spectrogram, one call
```

**`scipy.signal` is the workhorse** — filter design, convolution, spectrograms, resampling, all of it → [[machine-learning/02-python-and-data-tools/index|the Python data stack]]. **`librosa`** for audio specifically (loading, mel-spectrograms, feature extraction). **`numpy.fft`** or `scipy.fft` for transforms. **This is where you should learn DSP** — instant feedback, plots, no hardware.

**For real-time and embedded — C/C++:**
- **CMSIS-DSP** — ARM's optimised library for microcontrollers → [[hardware/03-embedded-systems|embedded]]
- Vendor libraries for DSP chips (TI, Analog Devices)
- The maths is identical; the constraints (fixed-point, latency, memory) are the whole difficulty

**For radio — GNU Radio** + an RTL-SDR dongle → [[digital-signal-processing/08-modulation-and-sdr|SDR]]. **MATLAB/Octave** remains common in academia and legacy signal-processing shops.

## Fixed-point vs floating-point — the hardware reality
<!-- bite: c4430081-67fb-4ee6-9c1e-ac5d34d23e50 -->

**This is the single biggest gap between DSP-on-a-laptop and DSP-on-a-chip.**

Your NumPy code uses floating-point — huge dynamic range, you never think about it. **Cheap embedded DSP chips often have no floating-point unit**, so they use **fixed-point** integer arithmetic, and that changes everything:

- **You manage the decimal point yourself** (Q-format: how many bits are the fractional part). Get the scaling wrong and values overflow or lose all precision
- **Overflow wraps or saturates** — a large intermediate result silently becomes garbage or clamps
- **Coefficient quantisation destabilises filters** — an [[digital-signal-processing/07-digital-filters|IIR filter]] that's perfectly stable in floating-point can have a pole pushed *outside* the unit circle when its coefficients are rounded to fixed-point, and then it oscillates or explodes. **This is a real, shipped-product failure mode**

**Why bother with fixed-point:** it's faster, cheaper, and lower-power — critical for battery devices and high-volume chips. **The craft of embedded DSP is largely making floating-point algorithms survive fixed-point**, and it's why "it worked in my simulation" is not the end of the job → [[computer-architecture/02-data-representation|data representation]].

## DSP is genuinely everywhere
<!-- bite: f45ca557-37bb-478c-b9e6-fa9fa421507c -->

The point of this note is to make the ubiquity concrete — you interact with DSP constantly:

**Audio:**
- Every noise-cancelling headphone runs adaptive filters in real time
- MP3/AAC compression transforms to a frequency domain and discards the inaudible → [[information-theory/03-source-coding-and-compression|compression]]
- Voice assistants convert speech to [[digital-signal-processing/06-spectral-analysis|mel-spectrograms]] before the ML model sees it
- EQ, autotune, reverb, and every audio effect is filtering and convolution

**Images and video:**
- JPEG *is* DSP — the DCT (a Fourier relative), quantise, discard imperceptible detail
- Blur, sharpen, edge-detect are 2-D [[digital-signal-processing/05-convolution-and-lti-systems|convolution]] → [[computer-graphics/index|graphics]]

**Communications** — every phone, Wi-Fi router, GPS receiver and satellite link is DSP modulating and demodulating → [[digital-signal-processing/08-modulation-and-sdr|modulation]].

**Sensors and control** — filtering noisy accelerometer/gyro data (a Kalman filter has DSP in it), extracting a heartbeat from a noisy ECG → [[control-theory/65-observers-1|state estimation]], [[robotics/index|robotics]].

**Machine learning — the connection worth internalising:**
- **A CNN's convolution layer is DSP convolution** with learned kernels → [[machine-learning/09-computer-vision/index|computer vision]]
- **Audio and speech models run on spectrograms**, not raw waveforms — the DSP front-end is half the pipeline
- **Data augmentation** (pitch shift, time stretch, adding noise) is DSP

**That so many fields reduce to "sample, transform, convolve, filter" is the reason DSP is a foundation**, not a niche.

## The practical workflow
<!-- bite: 4e4f00c2-7404-4a85-a91b-d43943c5ef19 -->

How real signal work actually goes:

1. **Look at it — in both domains.** Plot the time signal *and* its spectrum before doing anything. Half of all "bugs" are visible immediately (a DC offset, a mains hum spike, clipping, obvious aliasing)
2. **Check the sample rate and units.** Most confusion is a mislabelled frequency axis or a wrong `fs` → [[digital-signal-processing/02-sampling-and-aliasing|sampling]]
3. **Filter conservatively.** It's easy to filter out signal along with noise; compare before/after spectra
4. **Prototype in Python, then port.** Get it right in floating-point NumPy where it's easy to inspect, *then* deal with fixed-point and real-time constraints
5. **Validate against reality**, like all of [[control-theory/index|control theory]] — a filter that looks right in simulation must be checked on real recorded data with real noise

## Key insight
<!-- bite: 2f474f11-1f45-4926-98bc-4b249e108982 -->

**DSP in practice is "sample, transform, filter, reconstruct" — a few lines of SciPy for analysis — and the one thing that separates it from textbook DSP is fixed-point arithmetic, where a filter that's stable in floating-point can destabilise once its coefficients are quantised for a cheap chip.** The reason to learn it despite the maths is ubiquity: audio, images, comms, sensors and even CNNs all reduce to the same handful of operations, so understanding convolution and the frequency domain pays off across an unusually wide span of the vault.

**Next:** [[digital-signal-processing/10-practice-exercises|Practice Exercises]]. Reading about a spectrum isn't the same as making one, so the next page gives you twelve short Python scripts that make you see, hear and prove every idea in this course.

## Related
<!-- bite: 2fbfb50e-435b-41ca-9a37-93522e384bdf -->
- [[digital-signal-processing/index|the DSP course]]
- [[machine-learning/09-computer-vision/index|computer vision]] — convolution, learned
- [[hardware/03-embedded-systems|embedded systems]] — where fixed-point bites
- [[machine-learning/02-python-and-data-tools/index|the Python data stack]] — NumPy/SciPy

## About this lesson
<!-- bite: acced7fa-59a5-4215-a3b1-1a9ae9632076 -->

**Level:** Intermediate. **Covers:** the tooling, the applications that show DSP is everywhere, and the one hardware reality that separates textbook DSP from shipped DSP.

*Source: [reference] — Aug 2026.*
