---
kind: reference
---

# Computer-Made Voices

**Your computer can read any text aloud in a voice nobody recorded for that sentence.**

## How a computer makes a voice

Turning text into a voice is called **text to speech (TTS)**, also known as speech synthesis. It's the opposite of what [[tools/ffmpeg/03-offline-captions-with-whisper|Whisper]] does: Whisper turns speech into text. It takes three steps:

1. **Text to sounds.** It works out how each word is said, because spelling can mislead. "Phone" starts with an "f" sound. Each separate sound is called a **phoneme**.
2. **Rhythm and tone.** It decides how long each sound lasts, and where the voice rises or falls. This is called **prosody**, and bad prosody is a big part of why a voice sounds robotic.
3. **Sounds to a wave.** It works out the sound wave, which is a long list of numbers. The speaker turns those numbers into vibrations in the air, and that's what you hear.

You can see step 1 for yourself. This prints the sounds in a word without speaking:

```bash
espeak-ng -q --ipa "phone"
```

```text
fˈəʊn
```

## Two kinds of voice

| | Made with rules | Learned by AI |
| :--- | :--- | :--- |
| **How it works** | People wrote rules for how to make each sound | A model learned from recordings of real people |
| **How it sounds** | Robotic, but clear | Much closer to a person |
| **Size** | Very small | About 63 MB for the Piper voice used here |
| **Example** | `espeak-ng` | Piper |

Both examples work without the internet.

## espeak-ng: quick and robotic

On Fedora, install it with `sudo dnf install espeak-ng` if you don't have it.

**Say something out loud:**

```bash
espeak-ng "Hello, I am a computer made voice"
```

**Read a text file and save it as sound:**

```bash
espeak-ng -v en-gb -s 140 -p 40 -f script.txt -w voice.wav
```

`-v` picks the voice, `-s` is the speed in words per minute, `-p` is the pitch from 0 to 99, and `-w` saves a file instead of speaking. To see every voice, run `espeak-ng --voices`.

## Piper: closer to a person

Install it and download a voice. This is the only part that needs the internet:

```bash
mkdir -p ~/voices && cd ~/voices
uv venv --python 3.12
uv pip install piper-tts
.venv/bin/python -m piper.download_voices en_GB-alba-medium
```

Then make speech from text:

```bash
.venv/bin/python -m piper -m en_GB-alba-medium -f voice.wav -- "Good morning. This voice was made without the internet."
```

Each voice has its own licence, so check it before using one in something you publish.

## What it's useful for

1. **Voice-overs.** Make the voice here, then [[tools/ffmpeg/01-editing-audio|put music under it]].
2. **Testing captions.** You know exactly what the voice said, so you can check whether Whisper wrote it down correctly. A clean computer voice is easier than a real recording, though, so passing this test doesn't prove it will do well on real speech.
3. **Listening instead of reading**, such as checking your own writing by ear.

## Use it honestly

Some AI tools can copy a real person's voice from a short recording. Don't copy anyone's voice without their permission, and say when a voice is computer-made if people could mistake it for a real person. It also means a familiar voice on a call is no longer proof of who is speaking. If someone who sounds like family asks for money, call them back on the number you already have.

## About this page

- **Checked:** on 23 December 2026 with espeak-ng 1.52.0 and piper-tts 1.9.2 on Fedora 44. Piper made its example with the network switched off, and Whisper then wrote the sentence down word for word. The sound was saved to files and not listened to, so how natural each voice sounds is general knowledge, not a test result.

## Related

- [[tools/ffmpeg/index|FFmpeg and Whisper]]: the parent section.
- [[digital-signal-processing/02-sampling-and-aliasing|Sampling and Aliasing]]: how sound becomes a list of numbers.
- [[natural-language-processing/index|Natural Language Processing]]: how computers work with human language.
