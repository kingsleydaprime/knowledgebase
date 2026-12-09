---
id: 96fd1110-db50-45ad-bf9b-f54845314640
---

# Fine-Tuning

Fine-tuning is continuing to train an already-trained model on a smaller, specific dataset.

## What fine-tuning is
<!-- bite: 4816de2b-6db7-413c-817e-e528575f6ed9 -->

[[ai-engineering/03-the-model-landscape|Open-source-models]] introduced fine-tuning as a reason to prefer open weights; this note is the practical side — what actually happens when you fine-tune, and the decisions involved. Fine-tuning means taking an already-trained model and continuing training on a smaller, specific dataset, so it specializes toward a particular task or domain without starting from random weights.

Next: why it is so much faster than training from scratch.

## Why fine-tuning works so much faster than training from scratch
<!-- bite: b8c77e4d-800c-4b52-9702-94885a945583 -->

A pretrained model already encodes a huge amount of general structure — grammar and world knowledge for an LLM, edge/shape/texture detectors for a vision model (see [[03-transfer-learning|transfer-learning]] for the vision-specific version of this same idea). Fine-tuning only has to adjust that existing structure toward a narrower task, rather than learning everything from zero — which is why it needs far less data and far less compute than training from scratch (see [[02-training-from-scratch-vs-fine-tuning|training-from-scratch-vs-fine-tuning]] for when full training is still the right call).

## Full fine-tuning vs parameter-efficient fine-tuning
<!-- bite: 788ed7ad-acac-4819-b290-3662ba77d042 -->

**Full fine-tuning** updates every parameter in the model — most accurate in principle, but requires enough memory to store gradients for the entire model (often far more memory than just running inference needs), making it impractical for very large models on modest hardware.

**LoRA (Low-Rank Adaptation)** and similar parameter-efficient methods freeze the original model's weights entirely and train a small number of additional parameters injected alongside them, which get combined with the frozen weights at inference time. Training a few million additional parameters instead of billions makes fine-tuning feasible on a single consumer GPU, at a small cost in flexibility versus full fine-tuning.

```python
# conceptual shape of a LoRA setup, not a specific library's exact API
base_model = load_pretrained_model()
for param in base_model.parameters():
    param.requires_grad = False          # freeze everything

lora_layers = attach_lora_adapters(base_model, rank=8)   # small additional trainable parameters
train(lora_layers, custom_dataset)                        # only these get updated
```

## Seeing how small LoRA is
<!-- bite: dfe3d870-e662-4310-8f17-cfc6b24b06b1 -->

![LoRA, counted for one 4096 by 4096 weight matrix. Full fine-tuning trains all 16,777,216 weights. LoRA freezes them and trains two thin matrices beside them: B, 4096 by 8, and A, 8 by 4096, 65,536 weights in all, 0.39% of the full count. At inference the frozen matrix plus B times A is used](../images/sweep-lora-params.svg)

One 4096 × 4096 weight matrix. Full fine-tuning trains all 16,777,216 weights. LoRA with rank 8 freezes them and trains two thin matrices beside them, 65,536 weights in all: 0.39% of the full count.

## Preparing data for fine-tuning
<!-- bite: 77ecb5cf-5a21-4013-8c95-2418defdfea4 -->

Fine-tuning data is typically much smaller than pretraining data but needs to be higher quality and closely shaped like the target task — for an LLM, this usually means (prompt, ideal response) pairs formatted consistently. The same data hygiene from [[01-missing-data-and-cleaning|missing-data-and-cleaning]] and [[03-train-val-test-splits|train-val-test-splits]] still applies: clean examples, a held-out validation set to check the fine-tuned model isn't overfitting to the small fine-tuning set specifically.

## When fine-tuning is (and isn't) the right call
<!-- bite: 3a5e05d4-e1f0-4743-89ce-d326382e5243 -->

Fine-tune when: the base model is broadly capable but needs to consistently follow a specific format, tone, or domain vocabulary that prompting alone doesn't reliably achieve, and you have at least a few hundred to a few thousand good-quality examples of the target behavior.

Don't reach for fine-tuning when: the actual problem is that the model lacks specific factual/current knowledge — that's a retrieval/grounding problem (see [[ai-engineering/03-the-model-landscape|ai-tools-landscape]]), not a fine-tuning problem, since fine-tuning changes *behavior/style* far more reliably than it reliably injects new, precise factual knowledge. Also skip it when better prompting (see [[ai-engineering/05-prompt-engineering/index|prompting]]) already solves the problem — fine-tuning is more expensive and less flexible than a well-crafted prompt, and isn't worth it if the cheaper option already works.

## Gotchas
<!-- bite: 070a97c1-ec8c-4b9e-b814-475d995132eb -->

- **Catastrophic forgetting** — fine-tuning too aggressively (too high a learning rate, too many epochs on a narrow dataset) can degrade the model's original general capabilities while it specializes, the same underlying failure mode as [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|overfitting]], just showing up as lost general ability rather than lost test-set accuracy.
- A small, unrepresentative fine-tuning dataset can teach a model bad habits just as easily as good ones — data quality matters more than data quantity here, unlike large-scale pretraining where quantity is often the bigger lever.

## Check your understanding
<!-- bite: 98e469d2-3be4-4a6a-90af-8bc8984dd6de -->

Try each one before you open the answer.

1. <!-- q: mcq id="0b5952d0" -->
   What does LoRA do?

   - [ ] Updates every parameter in the model
   - [x] Freezes the original weights and trains a small number of added parameters
   - [ ] Trains the model from random weights

   <details><summary>Answer</summary>

   It freezes the base model and trains small adapters, so fine-tuning fits on a single consumer GPU.

   </details>

2. <!-- q: gap id="a1124620" answers="catastrophic forgetting" -->
   Fill in the gap. Fine-tuning too aggressively can wreck the model's original general abilities. This is called ___.

   <details><summary>Answer</summary>

   Catastrophic forgetting. It is over-fitting that shows up as lost general ability.

   </details>

3. <!-- q: mcq id="e1e97888" -->
   Your LLM doesn't know your company's latest prices. Is fine-tuning the right fix?

   - [ ] Yes, fine-tuning is the best way to add facts
   - [x] No, that is a retrieval (grounding) problem

   <details><summary>Answer</summary>

   No. Fine-tuning changes behaviour and style much more reliably than it adds precise facts. Give the model the facts with retrieval.

   </details>

4. <!-- q: mcq id="d7f6ef0c" -->
   When is fine-tuning a good call? Choose all that apply.

   - [x] The model must follow a specific format, tone or domain vocabulary
   - [x] Prompting alone doesn't do it reliably
   - [x] You have a few hundred to a few thousand good examples
   - [ ] A well-written prompt already solves it

   <details><summary>Answer</summary>

   The first three together. If better prompting already works, skip fine-tuning: it costs more and is less flexible.

   </details>

5. <!-- q: open id="24d7930a" -->
   Why does fine-tuning need far less data and compute than training from scratch?

   <details><summary>Answer</summary>

   A pretrained model already knows a lot of general structure, like grammar and world knowledge, or edges and textures. Fine-tuning only adjusts that structure toward a narrower task, instead of learning everything from zero.

   </details>

## Before moving on
<!-- bite: 6f228c72-2a2e-4871-8d56-ce0a33edfef6 -->

A fine-tuned model can be accurate and still hard to trust if no one can say why it decides what it does. **Next:** [[machine-learning/12-building-and-fine-tuning/04-explainable-ai|Explainable AI]].

## Related
<!-- bite: d857c71c-74bd-4d8a-bd12-9b1e8302e482 -->
- [[ai-engineering/03-the-model-landscape|open-source-models]]
- [[03-transfer-learning|transfer-learning]]
- [[02-training-from-scratch-vs-fine-tuning|training-from-scratch-vs-fine-tuning]]
