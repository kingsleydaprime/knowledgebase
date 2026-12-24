---
kind: reference
---

# Offline Captions with Whisper

**Whisper is a speech recognition model that listens to a recording and writes down what was said, with the time of each line.**

## Install it once

You need the internet once, to install Whisper and download the model. After that it works with the network off, and your recording never leaves your computer.

These steps use **faster-whisper**, which runs the same Whisper models faster and with less memory than the original program. That matters on a laptop without a strong graphics card.

```bash
mkdir -p ~/captions && cd ~/captions
uv venv --python 3.12
uv pip install faster-whisper "av<17"
```

**Why `av<17`?** `av` is the library that opens the media file. On 23 December 2026, faster-whisper 1.2.1 installed `av` 19.1.0 by default and then crashed with `open() got an unexpected keyword argument 'metadata_errors'`. Version 16.1.0 works. A later faster-whisper may fix this, and then you can drop the limit.

## The script

Save this as `~/captions/transcribe.py`:

```python
import sys
from pathlib import Path
from faster_whisper import WhisperModel


def stamp(seconds):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


source = Path(sys.argv[1])
size = sys.argv[2] if len(sys.argv) > 2 else "small"

model = WhisperModel(size, device="cpu", compute_type="int8")
segments, info = model.transcribe(str(source), vad_filter=True)

with open(source.with_suffix(".srt"), "w", encoding="utf-8") as out:
    for n, seg in enumerate(segments, 1):
        out.write(f"{n}\n{stamp(seg.start)} --> {stamp(seg.end)}\n{seg.text.strip()}\n\n")

print(f"language: {info.language}, wrote {source.with_suffix('.srt')}")
```

`vad_filter=True` skips the parts where nobody is speaking. Whisper sometimes invents words during silence, and this reduces that.

## Make the captions

```bash
cd ~/captions
.venv/bin/python transcribe.py /path/to/video.mp4
```

It takes audio or video. The first run downloads the model. The captions are saved beside your file with the ending `.srt`, replacing any `.srt` that already has that name. An `.srt` is plain text, so you can fix it in any editor:

```text
1
00:00:00,000 --> 00:00:07,000
Good morning. This is a test of captions made without the Internet. Please read them through before you post.
```

To make sure it doesn't use the network at all, put `HF_HUB_OFFLINE=1` in front of the command once the model has been downloaded.

## Choose a model size

Bigger models make fewer mistakes, but they're slower and need more memory. Add the name after the file, such as `transcribe.py video.mp4 medium`.

| Model | Download (roughly) | Good for |
| :--- | :--- | :--- |
| `tiny`, `base` | 75 to 150 MB | quick drafts of clear speech |
| `small` | 500 MB | a good starting point on a laptop |
| `medium` | 1.5 GB | accents and noisy recordings, but slow without a graphics card |
| `turbo`, `large-v3` | 1.6 to 3 GB | the best accuracy, ideally with a graphics card |

## Put the captions on the video

**Burned in**, so they're part of the picture and always show. Choose this for social media:

```bash
ffmpeg -i video.mp4 -vf "subtitles=video.srt" -c:v libopenh264 -b:v 4M -c:a copy captioned.mp4
```

**As a separate track**, which the viewer can turn on and off in players that support it:

```bash
ffmpeg -i video.mp4 -i video.srt -map 0 -map 1 -c copy -c:s mov_text captioned.mp4
```

## Always read the captions before posting

1. **Names and references** are often wrong, such as people, places and book or Bible references.
2. **Strong accents and noisy rooms** cause more mistakes. Try a bigger model.
3. **Songs** work much less well than speech.
4. **Languages** differ a lot. Whisper supports Yoruba, for example, but is far weaker at it than at English.
5. **Long lines** can fill the screen. Split them in the `.srt` file, and give each new part its own number and times.

## About this page

- **Checked:** on 23 December 2026, the `small` model on a laptop processor wrote the example above correctly with the network switched off. That was one short, clear, computer-made voice. The model table and the list of weak spots are general knowledge about Whisper, not tests done here.

## Related

- [[tools/ffmpeg/index|FFmpeg and Whisper]]: how an FFmpeg command is built.
- [[tools/ffmpeg/02-editing-video|Editing Video]]: more about `libopenh264` and `-b:v`.
- [[ai-engineering/09-multimodal/index|Multimodal AI]]: using speech and image models inside an app.
