---
id: 745d2709-10d6-4a8b-8e73-69a0fe457d94
---

# Hexadecimal (Base 16)

**Hexadecimal is the counting system with sixteen digits: 0 to 9, then the letters A to F.**

## Before you start
<!-- bite: 4afef54a-18c0-4021-94ff-f4f4ba8ae1d9 -->

- You can convert between bases — [[01-introduction|number bases]].
- You know what a bit and a byte are — [[02-binary|binary]].

**What you will be able to do after this lesson:**

1. Read and write hex fluently, including the letter digits.
2. Convert between hex and binary by sight, with no arithmetic.
3. Explain why hex is used for memory dumps, colours and byte values.
4. Recognise hex in the wild and know what it is describing.

---

## What hexadecimal is
<!-- bite: 53cf5123-d355-4d02-8b51-221433627a61 -->

Where have you seen #FF5733? You have seen it in colour codes like #FF5733 on websites and in design apps, because one hex digit stands neatly for four binary digits.

## 1. Sixteen digits
<!-- bite: 93d7513c-c3b8-4060-930e-5716877c50a0 -->

Base 16 needs sixteen symbols. The first ten are the familiar digits; the rest borrow letters:

| Hex | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | A | B | C | D | E | F |
| :-- | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| Dec | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |

**A–F are digits, not letters that happen to be there.** `A` means the quantity ten, exactly as `7` means seven.

Hex is usually written with a marker so it is not mistaken for decimal: `0xFF`, `#FF`, `$FF` or `FFh` depending on the convention.

## 2. The one reason hex exists
<!-- bite: 113d2e9e-5263-4352-8806-075df3500b81 -->

$$16 = 2^4$$

**So one hex digit is exactly four binary digits — always, with no remainder and no carrying between them.**

```text
   1010 0101         binary
   ^^^^ ^^^^
     A    5          hex
```

You convert **digit by digit**, in either direction, with no arithmetic:

| Hex | Binary | | Hex | Binary |
| :-: | :----- | - | :-: | :----- |
| 0 | 0000 | | 8 | 1000 |
| 1 | 0001 | | 9 | 1001 |
| 2 | 0010 | | A | 1010 |
| 3 | 0011 | | B | 1011 |
| 4 | 0100 | | C | 1100 |
| 5 | 0101 | | D | 1101 |
| 6 | 0110 | | E | 1110 |
| 7 | 0111 | | F | 1111 |

**Learn those sixteen rows and hex becomes free.** It is the only memorisation this topic asks for, and it pays off permanently.

> [!NOTE]
> **Compare with decimal, which has no such relationship.** $10$ is not a power of 2, so converting binary to decimal requires actual arithmetic and mixes all the bits together. Changing one bit can change every decimal digit.
>
> In hex, changing one bit changes **exactly one hex digit**. That locality is why memory dumps, colour codes and bit masks are all written in hex — you can see which bits moved.

## Seeing one hex digit as four bits
<!-- bite: bce8e7b2-f454-4364-8369-cc72e0f394a9 -->

![One hex digit is exactly four bits because 16 = 2⁴. The byte 1010 0101 splits into two nibbles: 1010 is A and 0101 is 5, so it is 0xA5 (165). Flip the top bit of 0111 1111: in hex only one digit changes (7F to FF), but in decimal every digit changes (127 to 255)](../../../images/sweep-hex-nibbles.svg)

Cut the byte into two groups of four bits. Each group is one hex digit, with no arithmetic across the cut: 1010 is A and 0101 is 5. The bottom half shows why this helps: flip one bit and only one hex digit changes, while in decimal every digit can change.

## 3. A byte is two hex digits
<!-- bite: e763182b-ddb4-471d-ab71-9da4ce2eda06 -->

A byte is 8 bits, and $8 = 2 \times 4$, so **every byte is exactly two hex digits** — from `00` to `FF`, covering all 256 values.

That correspondence is why hex is everywhere bytes are:

- **Memory addresses** — `0x7FFE4C2A1B30`
- **Colours** — `#FF8800` is red `FF`, green `88`, blue `00`
- **MAC addresses** — `00:1B:44:11:3A:B7`
- **Byte values in a hex dump** — two characters per byte, so columns line up
- **Bit masks** — `0xFF00` obviously means "the top byte", which `65280` does not
- **Unicode code points** — `U+1F600`
- **Hashes** — a SHA-256 digest is 64 hex characters, that is 32 bytes

## 4. Reading hex in the wild
<!-- bite: 3dfbeb65-04ff-49dd-accc-c8d9aae28d75 -->

```text
   #FF8800     colour: full red, two-thirds green, no blue -> orange
   0x0F        the low four bits set
   0xFF00      the high byte of a 16-bit value
   0x80000000  the top bit of a 32-bit value -- the sign bit
   0xDEADBEEF  a deliberately recognisable marker value
```

**That last one is a real convention.** Programmers fill unused memory with distinctive hex patterns — `0xDEADBEEF`, `0xCAFEBABE`, `0xBAADF00D` — because spotting one in a debugger immediately tells you that you are reading uninitialised or freed memory rather than real data.

## 5. Practice — independent task
<!-- bite: 9d33b242-d782-4a5d-86b6-84b998ee5a71 -->

- **(a)** Convert by sight, no arithmetic: `0x3F`, `0xC0`, `0xA7`, `0xFFFF` to binary.
- **(b)** Convert to hex by sight: `1101 0110`, `0000 1111`, `1111 0000 1010 0101`.
- **(c)** What colour is `#00FF00`? What is `#808080`? What does `#FFFFFF` mean, and why?
- **(d)** A 32-bit value is `0x80000000`. Which single bit is set? What does that bit mean in a signed integer ([[computer-architecture/02-data-representation|two's complement]])?
- **(e)** Write `mask(bits)` returning the hex mask that selects the low `n` bits — `mask(4)` should give `0xF`, `mask(8)` gives `0xFF`, `mask(12)` gives `0xFFF`. Explain the pattern.
- **(f)** Given `0xAB` and the mask `0x0F`, what does a bitwise AND produce? What does that operation extract, and why is it a common idiom?

**Done when:** you can convert both directions by sight without writing anything down, and can explain what masking with `0x0F` extracts.

<details><summary>Hint for (e) and (f) — open only after an attempt</summary>
The mask for the low $n$ bits is $2^n - 1$, which in hex is a run of <code>F</code>s (plus one partial digit when $n$ is not a multiple of 4). That is <code>(1 &lt;&lt; n) - 1</code> in most languages.<br><br>
<code>0xAB &amp; 0x0F</code> keeps only the bits where the mask has 1s, giving <code>0x0B</code> — <strong>the low nibble</strong>. Since one hex digit <em>is</em> a nibble, masking with <code>0x0F</code> extracts the last hex digit. That is why bit manipulation is written in hex: the mask visually shows which digits survive.
</details>

## Before moving on
<!-- bite: cde6be8e-a580-4b23-86c2-00923c3c8a62 -->

- [ ] Recite the sixteen hex digits and their values.
- [ ] Convert hex to binary and back by sight.
- [ ] Explain why $16 = 2^4$ is the entire reason hex is used.
- [ ] Explain why a byte is exactly two hex digits.
- [ ] Read a colour code and a bit mask and say what each describes.

**Recap:** Hexadecimal uses sixteen digits, 0–9 then A–F. It exists because $16 = 2^4$, so one hex digit is exactly four bits and conversion is digit-by-digit with no arithmetic — and a byte, being 8 bits, is exactly two hex digits. That locality means changing one bit changes exactly one hex digit, which is why memory dumps, colours, masks and addresses are all written in hex rather than decimal.

**Next:** [[mathematics/01-core/00-foundations/01-number-systems|Number systems]] — from *how* numbers are written to *what kinds* of number exist.

## Related
<!-- bite: 74bf3d9d-c81c-40d6-aab6-b94cd1e0890b -->

- [[01-introduction|Number bases]] · [[02-binary|Binary]] · [[03-decimal|Decimal]]
- [[computer-architecture/02-data-representation|computer-architecture/data representation]] — where these bytes get meaning
- [[how-computers-work/index|How Computers Work]] — the course this unblocks

## About this lesson
<!-- bite: fdf2675e-23f7-4ad4-b3ca-93baa7a2dbc7 -->

**Level:** Beginner. **Covers:** The base nobody counts in and everybody reads. Chosen for one mathematical reason, and used everywhere that reason applies.
