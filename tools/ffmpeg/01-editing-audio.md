---
kind: reference
---

# Editing Audio with FFmpeg

**FFmpeg can cut, join, clean and mix sound files with one command each.**

## Cut and join

Times can be written in seconds (`135`) or as minutes and seconds (`2:15`).

**Keep only one part** (here, from 2:15 to 3:40):

```bash
ffmpeg -ss 2:15 -to 3:40 -i input.mp3 -c copy part.mp3
```

`-c copy` copies the sound as it is, so it's fast and loses no quality.

**Remove a part from the middle** (here, seconds 135 to 220):

```bash
ffmpeg -i input.mp3 -af "aselect='not(between(t,135,220))',asetpts=N/SR/TB" output.mp3
```

**Join files one after the other.** First make a text file called `list.txt`:

```text
file 'one.mp3'
file 'two.mp3'
```

```bash
ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp3
```

The files must be the same kind, with the same sample rate and number of channels. A "non monotonically increasing dts" warning can appear at the join; the joined test file still came out at the right length.

**Blend one track into the next** over 3 seconds:

```bash
ffmpeg -i one.mp3 -i two.mp3 -filter_complex "acrossfade=d=3" blended.mp3
```

## Volume and fades

**Even out the volume**, so one file isn't much louder than another:

```bash
ffmpeg -i input.mp3 -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 44100 output.mp3
```

`I` is the overall loudness to aim for. -16 is a common choice for podcasts, and -14 is louder. Keep `-ar 44100`, because `loudnorm` can otherwise raise the sample rate.

**Fade in and out.** The fade-out needs its start time, which is the length minus the fade. For a 200-second file with a 3-second fade-out, that's 197:

```bash
ffmpeg -i input.mp3 -af "afade=t=in:d=2,afade=t=out:st=197:d=3" output.mp3
```

To get the length in seconds:

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 input.mp3
```

## Clean up a recording

**Reduce low rumble and steady hiss:**

```bash
ffmpeg -i input.mp3 -af "highpass=f=80,afftdn=nf=-25" output.mp3
```

This helps with steady noise such as a fan. It won't remove people talking in the background, and too much of it makes a voice sound watery.

**Shorten long silences** (longer than 1 second):

```bash
ffmpeg -i input.mp3 -af "silenceremove=stop_periods=-1:stop_duration=1:stop_threshold=-40dB" output.mp3
```

If it cuts into quiet speech, lower the threshold to `-50dB`.

## Speed and pitch

**Faster, with the same pitch:**

```bash
ffmpeg -i input.mp3 -af "atempo=1.25" output.mp3
```

**Higher, at the same speed** (here, by 2 semitones):

```bash
ffmpeg -i input.mp3 -af "rubberband=pitch=1.122462" output.mp3
```

Each semitone up multiplies the pitch by about 1.0595, so 2 semitones is 1.0595 × 1.0595 ≈ 1.1225. To go down, divide 1 by that number.

## Put music under a voice

The music repeats until the voice ends, and gets quieter whenever the voice comes in. That dip is called **ducking**.

```bash
ffmpeg -i voice.mp3 -stream_loop -1 -i music.mp3 -filter_complex "[0:a]asplit=2[voice][key];[1:a]volume=0.4[music];[music][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[ducked];[voice][ducked]amix=inputs=2:duration=first:normalize=0" mixed.mp3
```

Change `volume=0.4` for the music's normal level, and `ratio=8` for how far it dips.

## Do it to a whole folder

```bash
mkdir -p done
for f in *.mp3; do
  ffmpeg -nostdin -i "$f" -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 44100 "done/$f"
done
```

The new files go into `done/`, so the originals aren't touched.

## Related

- [[tools/ffmpeg/index|FFmpeg and Whisper]]: how a command is built.
- [[tools/ffmpeg/02-editing-video|Editing Video]]: the same ideas, with pictures.
