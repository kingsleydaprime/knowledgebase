---
id: cf13f1f6-6cf0-4a85-8008-d831f56d1ec9
---

# Light and Instruments

**Light is almost the only thing that reaches us from space, and visible light is just a small part of a much wider range that also includes radio waves, infrared and X-rays.**

## What light and telescopes are
<!-- bite: 7c03aeac-b641-4b10-a80b-e0090d11f324 -->

How do we know anything about a star we can never visit? Telescopes are the tools that collect that light, and each kind of light needs its own kind of telescope. The radio in your car and the X-ray at a hospital use other parts of the same range.

## The spectrum
<!-- bite: 4e076301-8ab6-466a-9e5e-cf84da36121f -->

Visible light is a sliver. **Each band shows you different physics, and each needed its own instrument to open:**

| Band | Reveals | Observed from |
|---|---|---|
| **Radio** | Cold hydrogen, pulsars, the CMB, jets | Ground |
| **Microwave** | **The cosmic microwave background** | Space (mostly) |
| **Infrared** | Dust-obscured regions, cool stars, **early galaxies** | Space + high dry sites |
| **Visible** | Stars, galaxies — what our eyes evolved for | Ground |
| **Ultraviolet** | Hot young stars, accretion | **Space only** |
| **X-ray** | Black hole accretion, hot gas, supernova remnants | **Space only** |
| **Gamma** | The most energetic events in the universe | **Space only** |

**The atmosphere is opaque to most of it.** Only radio and visible pass through well, with some infrared windows. **That is why space telescopes exist** — not to be closer, but to be *above* the air. Hubble is only ~540 km up; the point is the vacuum.

**Why JWST is infrared and Hubble mostly isn't:** the most distant galaxies are **redshifted** so far that their ultraviolet and visible light has stretched into the infrared. To see the early universe you must look in the infrared — and to do that you must be cold, which is why JWST sits at L2 behind a tennis-court-sized sunshield at ~40 K.

## What a telescope actually does
<!-- bite: 3fc2a27a-b0ca-4651-ae87-dfcfe83f4d0a -->

**Two jobs, and the first is the important one:**

**1. Collect light.** Light-gathering power scales with **aperture area** — the square of the diameter. A 200 mm mirror gathers 4× a 100 mm. **This is why aperture dominates every other specification**, and why "magnification" on a box is marketing.

**2. Resolve detail.** The diffraction limit: $\theta \approx 1.22\lambda/D$ — bigger aperture, finer detail.

**Ground-based telescopes rarely reach their diffraction limit**, because the atmosphere blurs everything — "seeing", typically 1–2 arcseconds. Two answers:

- **Adaptive optics** — measure the distortion with a guide star (sometimes a laser-created artificial one) and deform a mirror hundreds of times a second to cancel it. **Ground telescopes can now beat Hubble's resolution in the infrared**
- **Go to space**

**Interferometry** — combine several telescopes so resolution depends on their *separation* rather than their size. The **Event Horizon Telescope** did this across the whole Earth to image a black hole's shadow. Standard in radio; increasingly used in the optical.

## Detectors
<!-- bite: 66a8e7de-63ec-4c7a-836b-1b2a4320fc90 -->

**Photographic plates → CCDs** was the field's quiet revolution. A photographic emulsion captures ~2% of incoming photons; a CCD captures **>90%**. **Overnight, every telescope became roughly 40× more powerful**, and photometry became precise rather than approximate.

**CMOS sensors** — the technology in your phone — now compete with and often beat CCDs, and they made serious amateur astrophotography affordable.

## Spectroscopy — the technique that matters most
<!-- bite: 154db20f-2927-402e-8948-c24e9ec62d43 -->

**Split light into its spectrum and a point of light becomes a physics experiment.**

**Three spectrum types** (Kirchhoff's laws):
- **Continuous** — a hot dense object; a smooth rainbow
- **Emission lines** — a hot thin gas; bright lines at specific wavelengths
- **Absorption lines** — a continuous source seen *through* cooler gas; dark lines

**Each element produces a unique set of lines** — a fingerprint. So from a spectrum you read:

- **Composition** — which elements, and how much
- **Temperature** — from the continuum shape and which lines appear
- **Density and pressure** — from line widths
- **Magnetic field** — from Zeeman splitting
- **Motion** — from Doppler shift

**Helium was discovered in the Sun's spectrum in 1868, 27 years before it was found on Earth.** That single fact is the best argument for spectroscopy's power: an element identified in an object nobody could ever visit.

## Redshift
<!-- bite: 4b0d08c4-4bd3-4388-97af-a7d86c54668c -->

**A Doppler shift of the whole spectrum toward longer wavelengths.** Because the line *pattern* is known, you can measure the shift precisely even for objects too faint to see detail in.

**Three distinct causes, and conflating them is a common error:**
- **Doppler** — genuine motion away from us
- **Cosmological** — **the expansion of space itself** stretching light in transit. Not motion through space → [[astronomy/07-cosmology|note 07]]
- **Gravitational** — light climbing out of a gravity well → [[astronomy/06-gravity-and-relativity|note 06]]

**Cosmological redshift, denoted $z$, is astronomy's clock.** It's how "distance" and "lookback time" are actually quoted for anything far away.

## The modern reality: surveys and pipelines
<!-- bite: 7959651c-8e12-4c46-adee-81bde56d0490 -->

**Astronomy is now a data science.** The **Vera Rubin Observatory** will image the entire southern sky every few nights, producing ~20 TB nightly and millions of alerts — transients, variables, moving objects.

**Nobody looks at those images by eye.** The work is pipelines, classification, and increasingly machine learning → [[machine-learning/index|AI & ML]]. **Gaia** measured positions and motions for ~2 billion stars; that catalogue alone has generated thousands of papers.

**And the data is largely public**, usually after a short proprietary period. **Anyone can download and analyse it** → [[astronomy/10-getting-started|note 10]].

## Related
<!-- bite: 736d2728-6544-4563-ae02-93147e459be0 -->
- [[astronomy/04-stars|stars]] — what the spectra are telling you about
- [[astronomy/07-cosmology|cosmology]] — redshift as a distance measure
- [[information-theory/index|information theory]] — extracting signal from noise
- [[computer-graphics/index|computer graphics]] — the imaging maths

## About this lesson
<!-- bite: 98ecf67b-5f3e-4411-a31c-1a0026f9bdca -->

**Level:** Beginner → Intermediate. **Covers:** The electromagnetic spectrum, what telescopes actually do, and why spectroscopy is the most important technique in the field.

*Source: [reference] — written Aug 2026.*
