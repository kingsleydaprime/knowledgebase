---
kind: reference
---

# Editing Video with FFmpeg

**A video file is a picture track and a sound track packed together, and FFmpeg can change either one without touching the other.**

## Before you start: libx264 or libopenh264

Many commands on the internet use `-c:v libx264`. Fedora's own FFmpeg doesn't include it, so those commands fail there. These pages use `libopenh264` instead, which makes the same kind of video (H.264).

There's one difference. `libx264` lets you set quality with `-crf 23`. With `libopenh264`, set the size per second instead, using `-b:v`: `4M` is a fair start for 720p, and `8M` for 1080p. Higher means better quality and a bigger file.

## Cut and join

In each command, `-c:v` says what to do with the picture, and `-c:a` with the sound. The word `copy` means "leave it as it is".

**Quick cut**, with no quality lost:

```bash
ffmpeg -ss 0:30 -to 1:15 -i input.mp4 -c copy part.mp4
```

This can only start cleanly at certain frames (called **keyframes**), so the start may be slightly off.

**Exact cut**, which is slower because the video is made again:

```bash
ffmpeg -ss 0:30 -to 1:15 -i input.mp4 -c:v libopenh264 -b:v 4M -c:a aac part.mp4
```

**Join two clips with a 1-second fade:**

```bash
ffmpeg -i one.mp4 -i two.mp4 -filter_complex "[0:v][1:v]xfade=transition=fade:duration=1:offset=9[v];[0:a][1:a]acrossfade=d=1[a]" -map "[v]" -map "[a]" -c:v libopenh264 -b:v 4M -c:a aac joined.mp4
```

`offset` is the first clip's length minus the fade. Here the first clip is 10 seconds, so it's 10 − 1 = 9. Both clips need the same width, height and frame rate.

## Make a vertical version (9:16)

**Crop the sides off**, keeping the middle:

```bash
ffmpeg -i input.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:v libopenh264 -b:v 5M -c:a copy vertical.mp4
```

**Keep the whole picture**, with a blurred copy filling the space behind it:

```bash
ffmpeg -i input.mp4 -filter_complex "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" -c:v libopenh264 -b:v 5M -c:a copy vertical.mp4
```

## Titles and logos

**Show a title for the first 3 seconds:**

```bash
ffmpeg -i input.mp4 -vf "drawtext=text='My title':fontsize=64:fontcolor=white:x=(w-text_w)/2:y=80:enable='lt(t,3)'" -c:v libopenh264 -b:v 4M -c:a copy titled.mp4
```

**Put a logo in the top right corner**, 20 pixels from the edges:

```bash
ffmpeg -i input.mp4 -i logo.png -filter_complex "overlay=W-w-20:20" -c:v libopenh264 -b:v 4M -c:a copy branded.mp4
```

For captions, see [[tools/ffmpeg/03-offline-captions-with-whisper|Offline Captions with Whisper]].

## Sound

**Take the sound out of a video:**

```bash
ffmpeg -i input.mp4 -vn -b:a 192k sound.mp3
```

**Replace a video's sound:**

```bash
ffmpeg -i input.mp4 -i new-sound.mp3 -map 0:v -map 1:a -c:v copy -c:a aac -shortest output.mp4
```

**Turn a sound file and one picture into a video:**

```bash
ffmpeg -loop 1 -framerate 30 -i cover.png -i sound.mp3 -c:v libopenh264 -b:v 1M -pix_fmt yuv420p -c:a aac -shortest output.mp4
```

The picture's width and height must be even numbers.

## Make the file smaller

```bash
ffmpeg -i input.mp4 -vf "scale=-2:480" -c:v libopenh264 -b:v 800k -c:a aac -b:a 96k small.mp4
```

`scale=-2:480` makes the picture 480 pixels high and works out the width for you.

To estimate the size, add the two rates: 800 + 96 = 896 kilobits per second. Divide by 8 to get 112 kilobytes per second. One minute is then 112 × 60 = 6,720 kilobytes, or about 6.7 MB.

## Check a frame without playing the video

```bash
ffmpeg -ss 0:03 -i output.mp4 -frames:v 1 frame.png
```

Use it to check that a title or caption sits in the right place.

## Related

- [[tools/ffmpeg/index|FFmpeg and Whisper]]: how a command is built.
- [[tools/ffmpeg/01-editing-audio|Editing Audio]]: evening out volume, and putting music under a voice.
- [[image-processing/index|Image Processing]]: what scaling, cropping and blurring do to a picture.
