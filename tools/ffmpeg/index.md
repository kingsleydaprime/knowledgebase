# FFmpeg and Whisper

## What this section is

**FFmpeg is a free program that edits audio and video by typing commands, with no editing window to open.** Whisper is its helper here: it listens to speech and writes it down as captions. Both run on your own computer, so your files never have to be uploaded anywhere.

These are pages to look things up in, not lessons to read in order. Find the job you want to do, copy the command, and change the file names.

## Pages

1. [[tools/ffmpeg/01-editing-audio|Editing Audio]]: cut, join, fade, even out the volume, reduce noise, change speed or pitch, and put music under a voice.
2. [[tools/ffmpeg/02-editing-video|Editing Video]]: cut, join, make a vertical version, add titles and logos, change the sound, and shrink the file.
3. [[tools/ffmpeg/03-offline-captions-with-whisper|Offline Captions with Whisper]]: turn speech into a caption file without the internet, then put the captions on a video.
4. [[tools/ffmpeg/04-computer-made-voices|Computer-Made Voices]]: how a computer reads text aloud, and two free programs that do it offline.

## How every command is built

```bash
ffmpeg -i input.mp3 -af "volume=0.5" output.mp3
```

1. **`-i input.mp3`** is the file you start with. Use `-i` again for each extra file.
2. **`-af "..."`** changes the sound (audio filter). **`-vf "..."`** changes the picture (video filter). **`-filter_complex "..."`** is for when several files are mixed together.
3. **`output.mp3`** always comes last. Its ending (`.mp3`, `.mp4`, `.wav`) tells FFmpeg which kind of file to make.

Always give the output a new name. FFmpeg can't edit a file in place, and if it asks to overwrite something, that file is lost once you say yes.

## Which tool for which job

| Job | Use |
| :--- | :--- |
| Cut, join, convert, shrink, or repeat one edit on many files | FFmpeg |
| Turn speech into captions or text | Whisper |
| Turn text into speech | Piper or espeak-ng |
| Separate the singing from the instruments | Demucs (a separate install, not covered here) |
| Detailed motion graphics, or cutting by feel | A normal editor, such as Kdenlive, DaVinci Resolve or CapCut |

## Can an AI assistant do this for you?

Yes, one that can run commands on your computer can write and run these for you. But know what it can't do. It usually can't hear the audio or watch the video play. It works from times, volume measurements and still frames. So give it exact times ("cut 2:15 to 3:40"), and listen to or watch the result yourself before you post it.

## Check your own copy first

Copies of FFmpeg are built differently, so a command from the internet can fail on your computer. To see what yours has:

```bash
ffmpeg -hide_banner -filters | grep subtitles
ffmpeg -hide_banner -encoders | grep 264
```

## About this section

- **Checked:** every FFmpeg command was run on 23 December 2026 with FFmpeg 8.1.4 on Fedora 44, using generated test sounds and test pictures. That shows the commands work. It doesn't show that the settings suit your recording, so treat numbers such as noise levels as starting points.
- **Not covered yet:** separating vocals with Demucs, and steadying shaky video.

## Related

- [[tools/index|Tools]]: the parent section.
- [[digital-signal-processing/index|Digital Signal Processing]]: what filters, sampling and frequency really are.
- [[devops/01-linux/12-bash-scripting|Bash Scripting]]: for running one command on a whole folder.
