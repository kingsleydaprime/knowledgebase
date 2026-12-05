---
id: 0e9f66cc-3aa4-4bb3-a07e-6e69a9d82164
---

# Autoencoders & GANs

Autoencoders squeeze data and rebuild it; GANs make fakes and learn by competing.

## Before you start
<!-- bite: 90eba8ba-2d79-46bf-b38c-5acd27cb4a2a -->

You should know dense layers and how to count their parameters ([[machine-learning/08-deep-learning/01-neural-network-fundamentals-1|Neural Network Fundamentals 1]]), MSE ([[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]]) and log loss ([[machine-learning/05-model-evaluation/03-evaluation-metrics-3|Evaluation Metrics 3]]).

After this lesson you will be able to:

- say what the encoder, the bottleneck and the decoder do;
- work out how much a bottleneck compresses, and a layer's parameter count;
- flag an anomaly from its reconstruction error;
- compute the discriminator's and the generator's losses in a GAN.

## What autoencoders and GANs are
<!-- bite: f049ef6f-6dbe-427b-a51e-a1afe268886e -->

An autoencoder is a neural network that learns to squeeze its input into a small summary and then rebuild it. A GAN is a pair of networks where one makes fake examples and the other tries to catch them, and both get better by competing. These ideas are behind things like photo clean-up tools and computer-generated faces.

Next: autoencoders, then GANs.

## Autoencoders — learning compressed representations
<!-- bite: 26c0f949-3936-403b-b358-06671ce7ffd8 -->

An autoencoder is a network trained to **reconstruct its own input**, forced through a narrow middle layer (the *bottleneck*). It has two halves:

- **Encoder** — compresses the input into a small latent vector.
- **Decoder** — reconstructs the original from that vector.

![An autoencoder: input goes through the encoder to a small latent vector, then the decoder rebuilds it as a reconstruction; the loss is the difference between input and reconstruction.](../images/autoencoder.svg)

Because the bottleneck can't hold everything, the network is forced to learn a compressed, meaningful representation — the *neural, non-linear* counterpart to [[machine-learning/06-classical-ml/30-dimensionality-reduction-pca|PCA]]. It's [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|unsupervised]] (the label is the input itself, a form of self-supervision). Uses:

- **Dimensionality reduction** and feature learning.
- **Anomaly detection** — train on normal data; anything that reconstructs *badly* is anomalous (fraud, defects).
- **Denoising** — train to reconstruct clean data from corrupted input.
- **Variational autoencoders (VAEs)** — a probabilistic variant whose latent space is smooth enough to *generate* new samples, an early generative model.

## Worked example 1: how much the bottleneck squeezes
<!-- bite: 4e70a782-ab47-4b20-85a6-fff41a1146ed -->

A 28 × 28 grey image is $28 \times 28 = 784$ numbers. An autoencoder squeezes it into a bottleneck of 32 numbers.

**Compression:** $784 \div 32 = 24.5$, so the middle holds 24.5 times fewer numbers than the image.

**Encoder parameters**, one dense layer from 784 to 32: $784 \times 32 + 32 = 25120$.

**Decoder parameters**, one dense layer from 32 back to 784: $32 \times 784 + 784 = 25872$.

Whatever the decoder rebuilds has to come out of those 32 numbers. So training teaches the encoder to keep what matters most about the image, and drop the rest.

## Seeing example 1
<!-- bite: 89594b8a-e8a7-4fe2-9896-c11015a42ad6 -->

Wide at both ends, narrow in the middle.

![784 numbers go through an encoder with 25,120 parameters into a bottleneck of 32, then through a decoder with 25,872 parameters back to 784.](../images/ag-ex1-bottleneck.svg)

## Worked example 2: reconstruction error flags an anomaly
<!-- bite: c43f60d8-ab87-46dd-9b68-a317c24f3498 -->

An autoencoder was trained on normal data only. It scores each input by its reconstruction error, the MSE between the input and its reconstruction, and flags anything above 0.1.

**Input A**, (1, 0, 1, 1), comes back as (0.9, 0.1, 0.8, 1.0). The squared errors add to $0.01 + 0.01 + 0.04 + 0 = 0.06$, so MSE $= \frac{0.06}{4} = 0.015$. Below 0.1: normal.

**Input B**, (1, 1, 0, 0), comes back as (0.2, 0.9, 0.7, 0.1). The squared errors add to $0.64 + 0.01 + 0.49 + 0.01 = 1.15$, so MSE $= \frac{1.15}{4} = 0.2875$. Above 0.1: flagged as an anomaly.

The autoencoder never saw anything like B, so it rebuilds B badly. That bad rebuild is the signal, and no labels were needed.

## Seeing example 2
<!-- bite: 04a7b291-1e98-479e-ae1f-f134cae041a0 -->

Blue is the input, orange the reconstruction. A's bars match; B's don't.

![Input A and its reconstruction nearly match, MSE 0.015, normal. Input B and its reconstruction differ a lot, MSE 0.2875, above the 0.1 threshold, an anomaly.](../images/ag-ex2-reconstruction.svg)

## GANs — generation by competition
<!-- bite: 364d641c-f69c-4a79-beb4-f4f48cf15393 -->

A **Generative Adversarial Network** pits two networks against each other:

- **Generator** — tries to produce fake data (e.g. images) that look real.
- **Discriminator** — tries to tell real data from the generator's fakes.

They train together in a contest: the generator gets better at fooling, the discriminator gets better at catching, and at equilibrium the generator produces convincingly realistic output.

![A GAN: random noise goes into the Generator, which makes a fake image; the Discriminator gets both fake and real images and decides real or fake.](../images/gan-loop.svg)

GANs produced a leap in realistic image generation (faces, art, super-resolution, style transfer). The catch: they're **notoriously hard to train** — unstable, prone to "mode collapse" (generating only a few varieties), and sensitive to hyperparameters.

## Worked example 3: the two losses in a GAN
<!-- bite: a67d4ad8-d67c-4b37-aa17-b00af26f58c0 -->

The discriminator outputs $D(x)$, its probability that $x$ is real. Both losses are log loss ([[machine-learning/05-model-evaluation/03-evaluation-metrics-3|Evaluation Metrics 3]]):

- discriminator: $-\ln D(\text{real}) - \ln(1 - D(\text{fake}))$, small when it calls real images real and fakes fake;
- generator: $-\ln D(\text{fake})$, small when its fakes get called real.

**Early on**, $D(\text{real}) = 0.9$ and $D(\text{fake}) = 0.2$:

- discriminator: $-\ln 0.9 - \ln 0.8 \approx 0.1054 + 0.2231 = 0.3285$;
- generator: $-\ln 0.2 \approx 1.6094$.

**Later**, the fakes have improved and $D(\text{fake}) = 0.6$:

- discriminator: $-\ln 0.9 - \ln 0.4 \approx 0.1054 + 0.9163 = 1.0217$;
- generator: $-\ln 0.6 \approx 0.5108$.

The generator's loss fell as the discriminator's rose. Each network's gain is the other's loss, which is why GAN training can swing back and forth instead of settling.

## Seeing example 3
<!-- bite: eb22edad-9d5d-476c-9fb8-a6959d7af4b3 -->

Two moments in training, side by side.

![Early on, with D(fake) = 0.2, the discriminator's loss is 0.3285 and the generator's 1.6094. Later, with D(fake) = 0.6, they are 1.0217 and 0.5108.](../images/ag-ex3-discriminator.svg)

## Where these sit now
<!-- bite: aab0ca88-e6e1-4708-98e0-bd9ea6572c7e -->

Both matter to recognize, but the generative frontier has largely moved to **diffusion models** ([[ai-engineering/09-multimodal/index|multimodal]]), which are more stable to train and produce higher-quality, more diverse images — they power today's image generators. Autoencoders remain widely useful for representation learning, anomaly detection, and as components (the VAE in some diffusion pipelines); GANs remain relevant for specific generation and super-resolution tasks. The through-line — encoder/decoder and adversarial training — recurs across modern architectures.

## Check your understanding
<!-- bite: 3831c563-cf59-4ad4-b421-c948caa2d187 -->

Try each one before you open the answer.

1. <!-- q: gap id="db988bd7" answers="encoder;decoder" -->
   Fill in the gaps. In an autoencoder, the ___ compresses the input into a small latent vector, and the ___ rebuilds the input from it.

   <details><summary>Answer</summary>

   Encoder, then decoder. The narrow middle (the bottleneck) forces it to learn a compact representation.

   </details>

2. <!-- q: mcq id="a2da945a" -->
   You train an autoencoder on normal transactions only. How do you spot fraud?

   - [ ] Fraud reconstructs perfectly
   - [x] Fraud reconstructs badly, because it doesn't look like the normal data
   - [ ] The autoencoder outputs a "fraud" label

   <details><summary>Answer</summary>

   Anything that reconstructs badly is unusual. That is anomaly detection with an autoencoder.

   </details>

3. <!-- q: mcq id="8ae2fdd6" -->
   In a GAN, what does the discriminator do?

   - [ ] Generates fake images from noise
   - [x] Tries to tell real data from the generator's fakes
   - [ ] Compresses the input

   <details><summary>Answer</summary>

   It tries to catch the fakes. The generator tries to fool it, and both improve by competing.

   </details>

4. <!-- q: gap id="3eec8df1" answers="mode collapse" -->
   Fill in the gap. When a GAN only generates a few kinds of output, that failure is called ___.

   <details><summary>Answer</summary>

   Mode collapse. GANs are also unstable and sensitive to hyperparameters.

   </details>

5. <!-- q: open id="732d05bc" -->
   Why have diffusion models largely replaced GANs for image generation?

   <details><summary>Answer</summary>

   Diffusion models are more stable to train, and they produce higher-quality, more varied images. GANs are notoriously hard to train and prone to mode collapse.

   </details>

## Check your understanding: worked problems
<!-- bite: aa77bb63-2d25-48e8-81d0-b898598301b7 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="41588d0a" answer="0.1" -->
   An autoencoder gets the input (0, 1) and rebuilds it as (0.2, 0.6). What is the reconstruction error (MSE)?

   <details><summary>Answer</summary>

   0.1. The squared errors are $0.2^2 = 0.04$ and $0.4^2 = 0.16$, and $\frac{0.04 + 0.16}{2} = 0.1$.

   </details>

2. <!-- q: exact id="5ee29611" answer="1.38629436112" sigfigs="3" -->
   A GAN's discriminator gives 0.5 to a real image and 0.5 to a fake one. What is its loss, $-\ln D(\text{real}) - \ln(1 - D(\text{fake}))$?

   <details><summary>Answer</summary>

   About 1.386. $-\ln 0.5 - \ln 0.5 = 2 \ln 2 \approx 1.386$. It can't tell real from fake at all.

   </details>

3. <!-- q: exact id="913816f9" answer="32" -->
   A 64 × 64 grey image goes through an autoencoder with a bottleneck of 128 numbers. How many times fewer numbers does the bottleneck hold than the image?

   <details><summary>Answer</summary>

   32. The image is $64 \times 64 = 4096$ numbers, and $4096 \div 128 = 32$.

   </details>

## Before moving on
<!-- bite: 74a8ea40-438b-4edd-9291-e8a0f626066b -->

An autoencoder squeezes data into a few numbers, the same idea as an embedding. **Next:** [[machine-learning/11-other-architectures/02-recommendation-systems|Recommendation Systems]], which use embeddings of people and items to guess what someone wants next.

## Related
<!-- bite: 1378fcc1-66e9-474a-8830-cf63a29bc178 -->
- [[machine-learning/06-classical-ml/27-clustering-1|Clustering & PCA]] — the linear version of dimensionality reduction
- [[ai-engineering/09-multimodal/index|Multimodal AI]] — diffusion models, the current generative frontier
- [[machine-learning/08-deep-learning/01-neural-network-fundamentals-1|Neural Network Fundamentals 1]] — the building blocks

## About this lesson
<!-- bite: 3ff20df3-aadf-4d10-b9d2-54daf3d2a3fb -->

**Level:** reference. **Covers:** from the roadmap.sh `machine-learning` roadmap. Two generative/representation architectures worth recognizing.

Three worked examples (bottleneck size, reconstruction error, GAN losses) and calculation questions were added; their numbers are asserted by `scripts/diagrams/ml_other_examples.py`.
