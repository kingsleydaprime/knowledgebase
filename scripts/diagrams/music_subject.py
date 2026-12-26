"""Pictures and sounds for the music subject. Every sound is made here, with no recordings.
Run from the vault root: python3 scripts/diagrams/music_subject.py   (needs ffmpeg)
Add --pictures to skip the sounds, or --lesson 04 to make only that lesson's sounds (from lesson 03 on)."""
import array
import math
import multiprocessing
import os
import random
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, Pic, near  # noqa: E402

IMG, AUD, SR = 'music/images', 'music/audio', 22050
STEP = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
midi = lambda n: 12 * (int(n[-1]) + 1) + STEP[n[0]]  # noqa: E731
hz = lambda m: 440 * 2 ** ((m - 69) / 12)  # noqa: E731
near(hz(midi('A4')), 440)

# ---- the example song: 8 bars of 4 beats, 100 beats per minute
BPM, PER_BAR = 100, 4
CHORDS = ['C', 'G', 'Am', 'F', 'C', 'G', 'F', 'C']
TRIAD = {'C': ('C3', 'E3', 'G3'), 'G': ('G3', 'B3', 'D3'), 'Am': ('A3', 'C3', 'E3'), 'F': ('F3', 'A3', 'C3')}
TUNE = [[('E4', 1), ('G4', 1), ('G4', .5), ('A4', .5), ('G4', 1)], [('D4', 1.5), ('E4', .5), ('D4', 2)],
        [('C4', 1), ('E4', 1), ('A4', .5), ('G4', .5), ('E4', 1)], [('F4', 1.5), ('G4', .5), ('A4', 2)],
        [('G4', 1), ('C5', 1), ('C5', .5), ('A4', .5), ('G4', 1)], [('B4', 1.5), ('A4', .5), ('G4', 2)],
        [('A4', 1), ('A4', .5), ('G4', .5), ('F4', 1), ('D4', 1)], [('E4', 1), ('D4', 1), ('C4', 2)]]
assert len(TUNE) == len(CHORDS) == 8
for bar, ch in zip(TUNE, CHORDS):
    assert sum(d for _, d in bar) == PER_BAR
    assert bar[0][0][0] in {n[0] for n in TRIAD[ch]}      # each bar starts on a note of its chord
near(8 * PER_BAR * 60 / BPM, 19.2)
# numbers used in lesson 01
near(25 / 15 * 60, 100), near(60 / 75, .8), near(20 / 10 * 60, 120), near(60 / 120, .5), near(16 * 3 * 60 / 90, 32)
near(18 / 15 * 60, 72), near(60 / 150, .4), near(12 * 4 * 60 / 120, 24), near(60 / 60, 1), near(20 / 15 * 60, 80), near(30 / 15 * 60, 120)


class Track:
    def __init__(self, seconds):
        self.b = [0.0] * int(SR * seconds)

    def put(self, t, wave):
        i0 = int(t * SR)
        for i, v in enumerate(wave):
            if i0 + i < len(self.b):
                self.b[i0 + i] += v

    def save(self, name):
        top = max(abs(v) for v in self.b)
        a = array.array('h', [int(v / top * .8 * 32767) for v in self.b])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '56k', '-map_metadata', '-1', f'{AUD}/{name}.mp3'],
                       input=a.tobytes(), check=True)
        print(name, f'{len(self.b) / SR:.1f} s', os.path.getsize(f'{AUD}/{name}.mp3') // 1024, 'KB')


def tone(f, d, vol, parts=((1, 1), (2, .4), (3, .15)), fade=2.5):
    n = int(d * SR)
    return [vol * math.exp(-fade * i / SR) * min(1, i / 120) * min(1, (n - i) / 400) * sum(a * math.sin(2 * math.pi * k * f * i / SR) for k, a in parts) for i in range(n)]


def drum(vol=1.0):
    out, ph = [], 0
    for i in range(int(.22 * SR)):
        t = i / SR
        ph += 2 * math.pi * (50 + 110 * math.exp(-t * 35)) / SR
        out.append(vol * math.exp(-t * 16) * math.sin(ph))
    return out


def shaker(vol=.2, r=random.Random(1)):
    return [vol * math.exp(-i / SR * 55) * r.uniform(-1, 1) for i in range(int(.07 * SR))]


def click(strong):
    return tone(1320 if strong else 880, .07, .9 if strong else .45, ((1, 1),), 45)


def clicks(name, bpm, group, beats):
    b = 60 / bpm
    t = Track(beats * b + .3)
    for i in range(beats):
        strong = bool(group) and i % group == 0
        t.put(i * b, click(strong))
        if strong:
            t.put(i * b, drum(.7))
    t.save(name)


def song(name, layers):
    b = 60 / BPM
    t = Track(32 * b + 1.2)
    for k, ch in enumerate(CHORDS):
        t0 = k * PER_BAR * b
        if 'beat' in layers:
            for i in range(PER_BAR):
                t.put(t0 + i * b, drum(.9 if i % 2 == 0 else .4))
                t.put(t0 + i * b, shaker()), t.put(t0 + (i + .5) * b, shaker(.12))
        if 'chords' in layers:
            for i in (0, 2):
                for n in TRIAD[ch]:
                    t.put(t0 + i * b, tone(hz(midi(n)), 2 * b, .16))
            t.put(t0, tone(hz(midi(ch[0] + '2')), 3.5 * b, .4, ((1, 1), (2, .5)), 1.2))
        if 'tune' in layers:
            at = t0
            for n, d in TUNE[k]:
                t.put(at, tone(hz(midi(n)), d * b * .97, .5, fade=1.8))
                at += d * b
    if 'beat' in layers:
        t.put(32 * b, drum(.9))
    t.save(name)


# ---- lesson 02: a rhythm is a list of lengths in beats; a minus sign is a silence
RHYTHMS = {
    'lengths': [4, 2, 2, 1, 1, 1, 1] + [.5] * 8,
    'rest-without': [1, 1, 1, 1], 'rest-with': [1, 1, -1, 1],
    'jollof': [.5, .5, 1, .5, .5, -1],
    'mystery-c': [2, 1, 1], 'mystery-d': [.5, .5, 1, -1, 1],
    # lesson 03
    'dot': [1.5, .5, 2], 'fruit': [1, .5, .5, 1 / 3, 1 / 3, 1 / 3, 1],
    'mystery-e': [1, .5, .5, 2], 'mystery-f': [1.5, .5, 1 / 3, 1 / 3, 1 / 3, -1],
    # lesson 04
    'offbeats': [-.5, .5] * 4, 'straight': [1, 1, 1, 1], 'pushed': [.5, 1, 1, 1, .5],
    'mystery-g': [.5, 1, .5, 1, 1], 'mystery-h': [-.5, .5, 1, -.5, .5, 1],
}
total = lambda r: round(sum(abs(d) for d in r), 6)  # noqa: E731  (rounded, because thirds of a beat don't add up exactly)
for r in RHYTHMS.values():
    assert total(r) % PER_BAR == 0
SONG_RHYTHM = [[d for _, d in bar] for bar in TUNE]
RA, RB = [1, 1, .5, .5, 1], [1.5, .5, 2]
assert [SONG_RHYTHM[k] for k in (0, 2, 4)] == [RA] * 3 and [SONG_RHYTHM[k] for k in (1, 3, 5)] == [RB] * 3
assert SONG_RHYTHM[6] != RA and SONG_RHYTHM[7] != RB
assert sum(len(b) for b in TUNE) == 32          # 32 notes and 32 beats, so the flat version is one note a beat


def starts(r):
    """The count each sound starts on: 1, 1.5 for "one and", and so on."""
    out, at = [], 0
    for d in r:
        if d > 0:
            out.append(1 + at % PER_BAR)
        at += abs(d)
    return out


assert starts([1, .5, .5, 2]) == [1, 2, 2.5, 3] and starts([1.5, .5, 1, 1]) == [1, 2.5, 3, 4]      # example 3
assert starts([.5, .5, 2, 1]) == [1, 1.5, 2, 4]
near(1 + .5 + .5 + 2, 4), near(4 - (1.5 + .5 + 1), 1), near(4 - (2 + .5 + .5), 1)                  # examples 1 and 2
near(60 / 100, .6), near(1.5 * .6, .9), near(2 * 60 / 80, 1.5)                                     # example 4
near(4 - (1 + .5 + 1.5), 1), near(3 * 60 / 90, 2), near(3 - (1.5 + .5), 1), near(8 * .5, 4)        # the quiz


def voice(d):
    """A held 'taa' on one note, so that long and short can be heard."""
    n = int(d * SR)
    return [.5 * min(1, i / 250) * min(1, (n - i) / 900) * sum(a * math.sin(2 * math.pi * k * 330 * i / SR) for k, a in ((1, 1), (2, .5), (3, .25))) for i in range(n)]


def rhythm(name, bpm, times=1):
    """Four clicks to count in, then the rhythm over the clicks."""
    b, r = 60 / bpm, RHYTHMS[name] * times
    t = Track((PER_BAR + total(r)) * b + .4)
    for i in range(PER_BAR + int(total(r))):
        t.put(i * b, [v * .45 for v in click(i % PER_BAR == 0)])
    at = PER_BAR * b
    for d in r:
        if d > 0:
            t.put(at, voice(d * b * .9))
        at += abs(d) * b
    t.save(name)


def flat_tune(name):
    b, t = 60 / BPM, Track(32 * 60 / BPM + 1.2)
    for i in range(32):
        t.put(i * b, drum(.9 if i % 2 == 0 else .4)), t.put(i * b, shaker()), t.put((i + .5) * b, shaker(.12))
    for i, (n, _) in enumerate(x for bar in TUNE for x in bar):
        t.put(i * b, tone(hz(midi(n)), b * .97, .5, fade=1.8))
    t.put(32 * b, drum(.9))
    t.save(name)


if len(sys.argv) == 1:
    song('song-1-beat', {'beat'})
    song('song-2-tune', {'beat', 'tune'})
    song('song-3-full', {'beat', 'tune', 'chords'})
    for bpm in (60, 90, 120):
        clicks(f'beat-{bpm}', bpm, 0, bpm // 60 * 8 if bpm != 90 else 12)
    clicks('bars-of-4', 100, 4, 16)
    clicks('bars-of-3', 100, 3, 15)
    clicks('mystery-a', 80, 3, 27)
    clicks('mystery-b', 120, 4, 40)
    rhythm('lengths', 80)
    rhythm('rest-without', 100, 4), rhythm('rest-with', 100, 4)
    rhythm('jollof', 90, 4)
    rhythm('mystery-c', 90, 4), rhythm('mystery-d', 90, 4)
    flat_tune('tune-flat')


def save(s, name):
    s.save(name, IMG)


# ---- pictures, lesson 00
s = Pic(700, 370, 'The example song in layers')
X = lambda beat: 90 + beat * 18.4  # noqa: E731
for k in range(9):
    s.line(X(4 * k), 30, X(4 * k), 330, '#cbd2d9', 1.2)
    if k < 8:
        s.t(X(4 * k + 2), 22, str(k + 1), GREY, 13)
at = 0
for bar in TUNE:
    for n, d in bar:
        s.rect(X(at) + 1, 190 - (midi(n) - 60) * 11, d * 18.4 - 2, 10, BLUE)
        at += d
assert at == 32
for k, ch in enumerate(CHORDS):
    s.rect(X(4 * k) + 2, 222, 4 * 18.4 - 4, 34, '#dcfce7', GREEN, 1.6), s.t(X(4 * k + 2), 245, ch, size=15)
for i in range(32):
    s.circle(X(i) + 9, 293, 7 if i % 2 == 0 else 4, ORANGE)
s.t(45, 130, 'tune', BLUE), s.t(45, 244, 'chords', GREEN), s.t(45, 298, 'beat', ORANGE)
s.t(385, 352, 'time: 8 bars, about 19 seconds', GREY, 13)
save(s, 'ms-layers.svg')

s = Pic(620, 210, 'Three questions about any sound in music')
for i, (h, a, b, c) in enumerate((('When?', 'rhythm', 'clap, clap-clap, clap', ORANGE), ('How high?', 'pitch', 'a small bell, a big drum', BLUE), ('What together?', 'harmony', 'a choir in parts', GREEN))):
    x = 15 + 200 * i
    s.rect(x, 25, 190, 160, '#f8fafc', c, 2)
    s.t(x + 95, 65, h, size=18), s.t(x + 95, 110, a, c, 20), s.t(x + 95, 155, b, GREY, 13)
save(s, 'ms-three.svg')

# ---- pictures, lesson 01
s = Pic(640, 150, 'An even beat and an uneven one')
for y, xs, c, lab in ((45, [60 + 62 * i for i in range(8)], GREEN, 'even'), (105, [60, 100, 185, 230, 330, 365, 455, 494], RED, 'uneven')):
    for x in xs:
        s.circle(x, y, 11, c)
    s.t(575, y + 5, lab, c, 15)
save(s, 'ms-even.svg')

s = Pic(640, 210, 'Walking: steps are the beat, talking is the rhythm')
s.line(20, 90, 620, 90, GREY, 1.5)
for i in range(8):
    x = 50 + 72 * i
    s.add(f'<ellipse cx="{x}" cy="{74 if i % 2 else 106}" rx="17" ry="8" fill="{ORANGE}"/>')
s.t(320, 40, 'your feet: the beat never changes', ORANGE)
for a, d in ((0, .5), (.5, .5), (1, 1), (2, .5), (2.5, .5), (3, 1), (4, 1), (5, .5), (5.5, .5), (6, 2)):
    s.rect(33 + 72 * a, 145, 72 * d - 5, 16, '#93c5fd', BLUE, 1.2)
s.t(320, 192, 'your words: long and short', BLUE)
save(s, 'ms-walk.svg')

s = Pic(680, 220, 'Four seconds at three speeds')
for j, bpm in enumerate((60, 90, 120)):
    y = 45 + 52 * j
    n = bpm * 4 / 60
    assert n == int(n)
    for i in range(int(n)):
        s.circle(130 + i * 60 / bpm * 130, y, 10, (GREEN, ORANGE, RED)[j])
    s.t(55, y + 5, str(bpm), size=17)
for k in range(5):
    s.line(130 + 130 * k, 20, 130 + 130 * k, 178, '#cbd2d9', 1.2), s.t(130 + 130 * k, 200, f'{k} s', GREY, 13)
save(s, 'ms-tempo.svg')


def bars(name, group, n, title):
    s = Pic(660, 150, title)
    d = 580 / (group * n)
    for i in range(group * n):
        x, st = 40 + d * (i + .5), i % group == 0
        s.circle(x, 65, 16 if st else 9, ORANGE if st else '#93c5fd')
        s.t(x, 115, str(i % group + 1), INK if st else GREY, 17 if st else 14)
    for k in range(n + 1):
        s.line(40 + d * group * k, 30, 40 + d * group * k, 128, INK, 2.2)
    save(s, name)


bars('ms-bars-4.svg', 4, 3, 'Three bars of four beats')
bars('ms-bars-3.svg', 3, 4, 'Four bars of three beats')

s = Pic(660, 150, 'Example 1: 25 beats in 15 seconds')
for i in range(25):
    s.circle(40 + i * 580 / 25 + 6, 55, 7, ORANGE)
s.line(40, 90, 620, 90, INK, 2), s.line(40, 82, 40, 98, INK, 2), s.line(620, 82, 620, 98, INK, 2)
s.t(330, 120, '15 seconds: 25 beats')
save(s, 'ms-ex1.svg')

s = Pic(660, 130, 'Example 2: beats 0.8 seconds apart')
for i in range(6):
    s.circle(60 + 104 * i, 45, 11, ORANGE)
    if i < 5:
        s.t(112 + 104 * i, 85, '0.8 s', GREY)
save(s, 'ms-ex2.svg')

s = Pic(660, 130, 'Example 3: 8 bars of 4 beats make 32 beats')
for k in range(8):
    s.rect(30 + 75 * k, 30, 71, 42, '#ffedd5', ORANGE, 1.8)
    for i in range(4):
        s.circle(44 + 75 * k + 15 * i, 51, 5, ORANGE)
s.t(330, 105, '32 beats, 0.6 s each: 19.2 s')
save(s, 'ms-ex3.svg')

# ---- pictures, lesson 02
BEAT = 110


def grid(s, x, y, beats=4, h=40, counts=True, ands=False, w=BEAT):
    """An empty bar: one box per beat, with the counts under it."""
    for k in range(beats + 1):
        s.line(x + w * k, y - 6, x + w * k, y + h + 6, INK if k in (0, beats) else '#cbd2d9', 2.4 if k in (0, beats) else 1.4)
    if counts:
        for k in range(beats):
            s.t(x + w * k + 8, y + h + 26, str(k + 1), INK, 16)
            if ands:
                s.t(x + w * (k + .5) + 8, y + h + 26, 'and', GREY, 14)


def blocks(s, x, y, r, words=None, h=40, w=BEAT, num=True):
    """The sounds as solid blocks, and the silences as dashed ones."""
    at, i = x, 0
    for d in r:
        n = abs(d)
        if d > 0:
            s.rect(at + 3, y, w * n - 6, h, '#93c5fd', BLUE, 1.8)
        else:
            s.add(f'<rect x="{at + 5:.1f}" y="{y + 2}" width="{w * n - 10:.1f}" height="{h - 4}" fill="none" stroke="{GREY}" stroke-width="1.8" stroke-dasharray="6 5"/>')
        lab = words[i] if words else (f'{n:g}' if num else None)
        if lab:
            s.t(at + w * n / 2, y + h / 2 + 5, lab, INK if d > 0 else GREY, 15)
        at += w * n
        i += 1


s = Pic(620, 330, 'One bar filled with sounds of 4, 2, 1 and half beats')
for j, (r, lab) in enumerate((([4], '4 beats'), ([2, 2], '2 beats'), ([1] * 4, '1 beat'), ([.5] * 8, 'half a beat'))):
    y = 25 + 66 * j
    grid(s, 130, y, counts=j == 3), blocks(s, 130, y, r, num=False), s.t(65, y + 26, lab, size=15)
save(s, 'ms-lengths.svg')

s = Pic(560, 190, 'A danfo bench with four places')
for k in range(4):
    s.rect(40 + 120 * k, 120, 116, 26, '#fde68a', INK, 1.6), s.t(98 + 120 * k, 172, f'place {k + 1}', GREY, 14)
for x, r, c in ((98, 23, BLUE), (188, 15, ORANGE), (248, 15, ORANGE), (338, 23, BLUE)):
    s.circle(x, 60 if r > 20 else 78, r * .62, c), s.rect(x - r, 76 if r > 20 else 90, 2 * r, 44 if r > 20 else 30, c)
s.add(f'<rect x="418" y="50" width="80" height="66" fill="none" stroke="{GREY}" stroke-width="2" stroke-dasharray="6 5"/>')
s.t(458, 80, 'empty,', GREY, 13), s.t(458, 98, 'but paid', GREY, 13)
s.t(98, 28, 'one', BLUE), s.t(218, 28, 'two small', ORANGE), s.t(338, 28, 'one', BLUE), s.t(458, 28, 'silence', GREY)
save(s, 'ms-bench.svg')

s = Pic(560, 150, 'Splitting each beat in two: one and two and three and four and')
grid(s, 60, 30, ands=True), blocks(s, 60, 30, [.5] * 8, num=False)
save(s, 'ms-and.svg')

s = Pic(620, 230, 'The same bar without a rest and with one')
for j, (n, lab) in enumerate((('rest-without', 'no rest'), ('rest-with', 'a rest on 3'))):
    y = 25 + 85 * j
    grid(s, 130, y, counts=j == 1), blocks(s, 130, y, RHYTHMS[n], num=False), s.t(65, y + 26, lab, size=14)
s.t(130 + 2.5 * BEAT, 25 + 85 + 25, 'silence', GREY, 14)
save(s, 'ms-rest.svg')

s = Pic(560, 150, 'Jollof rice, chicken: the words as blocks')
grid(s, 60, 30, ands=True), blocks(s, 60, 30, RHYTHMS['jollof'], ['jol', 'lof', 'rice', 'chick', 'en', 'rest'])
save(s, 'ms-jollof.svg')


def one_bar(name, title, r, words=None, ands=False):
    s = Pic(560, 150, title)
    grid(s, 60, 30, ands=ands), blocks(s, 60, 30, r, words)
    save(s, name)


one_bar('ms-rx1.svg', 'Example 1: 1, half, half and 2 fill the bar', [1, .5, .5, 2])
one_bar('ms-rx2.svg', 'Example 2: a rest of 1 beat fills the bar', [1.5, .5, 1, -1], ['1.5', '0.5', '1', 'rest: 1'])
one_bar('ms-rx3.svg', 'Example 3: the sounds start on 1, 2 and a half, 3 and 4', [1.5, .5, 1, 1], ands=True)
one_bar('ms-mystery-c.svg', 'Mystery C', RHYTHMS['mystery-c'], ands=True)
one_bar('ms-mystery-d.svg', 'Mystery D', RHYTHMS['mystery-d'], ['0.5', '0.5', '1', 'rest', '1'], ands=True)

s = Pic(560, 130, 'Example 4: 1.5 beats last 0.9 seconds')
for k in range(4):
    s.line(60 + 140 * k, 24, 60 + 140 * k, 84, '#cbd2d9', 1.4), s.t(60 + 140 * k, 110, f'{.6 * k:.1f} s', GREY, 14)
s.rect(60, 34, 210, 40, '#93c5fd', BLUE, 1.8), s.t(165, 59, '1.5 beats: 0.9 s', size=15)
save(s, 'ms-rx4.svg')

s = Pic(640, 300, 'The rhythm of the example song, bar by bar')
for k, r in enumerate(SONG_RHYTHM):
    x, y = 45 + 300 * (k % 2), 25 + 68 * (k // 2)
    grid(s, x, y, counts=False, w=66, h=34), blocks(s, x, y, r, h=34, w=66, num=False)
    s.t(x - 20, y + 23, str(k + 1), GREY, 15)
save(s, 'ms-song-rhythm.svg')


# ==== lesson 03: writing rhythm down
near(2 + 2 / 2, 3), near(1 + 1 / 2, 1.5), near(4 + 4 / 2, 6)                                       # dots
near(1.5 + .5 + 2, 4), near(1 + .5 + .5 + 1 + 1, 4)                                                # example 2
near(2 * 1 / 3, 2 / 3), near(2 / 3 * .6, .4), near(3 * 2 / 3, 2), near(2 * .5 / 3, 1 / 3)          # example 4
near(4 - (1.5 + .5 + 1), 1), near(3 * 60 / 120, 1.5), near(2 * 2 / 3 * 60 / 80, 1)                 # the quiz

LOOP = ['C', 'F', 'G', 'C']
ROOT = {'C': ('C2', 'E2', 'G2'), 'F': ('F2', 'A2', 'C3'), 'G': ('G2', 'B2', 'D3')}


def snare(vol=.5, r=random.Random(2)):
    return [vol * math.exp(-i / SR * 24) * (.7 * r.uniform(-1, 1) + .4 * math.sin(2 * math.pi * 190 * i / SR)) for i in range(int(.16 * SR))]


def band(name, chord=1, bass=False, hats=(0, .5), kit=True, times=2, bpm=BPM):
    """The C, F, G, C loop: kick on 1 and 3, snare on 2 and 4, hi-hat at the given places in each beat, and a chord every `chord` beats."""
    b, t = 60 / bpm, Track(16 * times * 60 / bpm + 1)
    for k in range(4 * times):
        ch, t0 = LOOP[k % 4], k * PER_BAR * b
        for i in range(PER_BAR):
            if kit:
                t.put(t0 + i * b, snare() if i % 2 else drum(.9))
            for h in hats:
                t.put(t0 + (i + h) * b, shaker(.3))
        for i in range(0, PER_BAR, chord or 9):
            if chord:
                for n in TRIAD[ch]:
                    t.put(t0 + i * b, tone(2 * hz(midi(n)), chord * b * .95, .13 if bass else .2))
        if bass:
            low = ((1, 1), (2, .7), (3, .4), (4, .2))          # strong overtones, so that a phone speaker can carry it
            t.put(t0, tone(hz(midi(ROOT[ch][0])), 2 * b * .95, .5, low, 1))
            for j, n in enumerate(ROOT[ch]):
                t.put(t0 + (2 + j * 2 / 3) * b, tone(hz(midi(n)), 2 / 3 * b * .95, .5, low, 1))
    t.save(name)


def job(j):
    shaker.__defaults__[1].seed(1), snare.__defaults__[1].seed(2)       # the same noise in every run
    j[0](*j[1:])


def sounds(lesson, jobs):
    """Make one lesson's sounds, three at a time."""
    if len(sys.argv) == 1 or lesson in sys.argv:
        with multiprocessing.get_context('fork').Pool(3) as pool:
            pool.map(job, jobs, 1)


sounds('03', [(band, 'loop-quarters', 1), (band, 'loop-halves', 2), (band, 'loop-bass', 2, True),
              (rhythm, 'dot', 90, 4), (rhythm, 'fruit', 75, 4), (rhythm, 'mystery-e', 90, 4), (rhythm, 'mystery-f', 75, 4)])


class Sheet:
    """Notes and rests drawn on one line, from the same lists of lengths as the sounds."""

    def __init__(self, s, color=INK):
        self.s, self.c = s, color

    def head(self, x, y, full, stem=True):
        f = self.c if full else '#ffffff'
        if stem:
            self.s.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="9" ry="6.3" fill="{f}" stroke="{self.c}" stroke-width="2.6" transform="rotate(-20 {x:.1f} {y:.1f})"/>')
            self.s.line(x + 8.6, y - 3, x + 8.6, y - 44, self.c, 2.4)
        else:
            self.s.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="11" ry="6.8" fill="{f}" stroke="{self.c}" stroke-width="3.4"/>')

    def note(self, x, y, d, tail=True):
        base = {4: 4, 6: 4, 3: 2, 2: 2, 1.5: 1, 1: 1, .5: .5}[d]
        self.head(x, y, base <= 1, base < 4)
        if base == .5 and tail:
            self.s.path(f'M {x + 8.6:.1f} {y - 44:.1f} C {x + 10:.1f} {y - 30:.1f} {x + 25:.1f} {y - 28:.1f} {x + 17:.1f} {y - 10:.1f}', self.c, 2.8)
        if d != base:
            self.s.circle(x + 19, y - 4, 3, self.c)

    def rest(self, x, y, d):
        if d in (4, 2):                                    # the whole rest hangs below its line, the half rest sits on it
            self.s.line(x - 17, y, x + 17, y, self.c, 2), self.s.rect(x - 10, y if d == 4 else y - 8, 20, 8, self.c)
        elif d == 1:
            self.s.path(f'M {x - 5} {y - 20} L {x + 5} {y - 8} Q {x - 5} {y - 2} {x + 6} {y + 9} Q {x - 9} {y + 5} {x + 1} {y + 20}', self.c, 3.6)
        else:
            assert d == .5
            self.s.circle(x - 5, y - 8, 4, self.c), self.s.path(f'M {x - 5} {y - 5} Q {x + 3} {y - 3} {x + 8} {y - 11} L {x} {y + 15}', self.c, 2.6)

    def beam(self, xs, y, three=False):
        self.s.line(xs[0] + 7.4, y - 44, xs[-1] + 9.8, y - 44, self.c, 6)
        if three:
            self.s.t((xs[0] + xs[-1]) / 2 + 8.6, y - 54, '3', self.c, 14)

    def bar(self, x, y, r, w=BEAT, first=True, ties=()):
        """One bar. Returns the x of every note and rest."""
        end, at, xs, i = x + w * total(r), 0, [], 0
        self.s.line(x, y, end, y, '#cbd2d9', 1.6)
        for e in ((x, end) if first else (end,)):
            self.s.line(e, y - 24, e, y + 24, INK, 2.4)
        px = lambda a: x + w * a + 17  # noqa: E731
        while i < len(r):
            d = r[i]
            for part, base in ((1 / 3, .5), (2 / 3, 1)):
                if abs(d - part) < 1e-6:                    # a triplet
                    g = [px(at + k * part) for k in range(3)]
                    for u in g:
                        self.note(u, y, base, False)
                    if base == .5:
                        self.beam(g, y, True)
                    else:
                        a, b, h = g[0], g[2] + 14, y - 56
                        m = (a + b) / 2
                        self.s.path(f'M {a} {h + 7} L {a} {h} L {m - 11} {h} M {m + 11} {h} L {b} {h} L {b} {h + 7}', self.c, 1.8), self.s.t(m, h + 5, '3', self.c, 14)
                    xs += g
                    at, i = round(at + 3 * part, 6), i + 3
                    break
            else:
                if d == .5 and at % 1 == 0 and i + 1 < len(r) and r[i + 1] == .5:
                    g = [px(at), px(at + .5)]
                    for u in g:
                        self.note(u, y, .5, False)
                    self.beam(g, y)
                    xs, at, i = xs + g, at + 1, i + 2
                    continue
                (self.note if d > 0 else self.rest)(px(at), y, abs(d))
                xs.append(px(at))
                at, i = at + abs(d), i + 1
        for k in ties:
            a, b = xs[k], xs[k + 1]
            self.s.path(f'M {a:.1f} {y + 13} Q {(a + b) / 2:.1f} {y + 29} {b:.1f} {y + 13}', ORANGE, 2.8)
        return xs


def counts(s, x, y, beats=4, w=BEAT, ands=True):
    for k in range(beats):
        s.t(x + w * k + 17, y, str(k + 1), INK, 16)
        if ands:
            s.t(x + w * (k + .5) + 17, y, 'and', GREY, 14)


def written(name, title, r, ands=True, lab=None):
    """A bar as signs, with the same bar as blocks under it."""
    s = Pic(560, 200, title)
    Sheet(s).bar(60, 75, r), blocks(s, 60, 112, r, lab, h=30), counts(s, 60, 170, ands=ands)
    save(s, name)


s = Pic(620, 190, 'The parts of a note: head, stem and tail')
Sheet(s).note(110, 120, .5)
s.t(48, 125, 'head', ORANGE), s.t(80, 90, 'stem', BLUE), s.t(162, 92, 'tail', GREEN)
for x, d, lab in ((260, 4, 'head only'), (350, 2, '+ stem'), (445, 1, '+ filled in'), (545, .5, '+ tail')):
    Sheet(s).note(x, 120, d), s.t(x + 4, 162, lab, GREY, 13)
save(s, 'ms-note-parts.svg')

s = Pic(640, 420, 'Whole, half, quarter and eighth notes: each row fills the same bar')
for j, (d, lab, lab2) in enumerate(((4, 'whole', '4 beats'), (2, 'half', '2 beats'), (1, 'quarter', '1 beat'), (.5, 'eighth', 'half a beat'))):
    y = 75 + 90 * j
    s.t(65, y - 8, lab, size=16), s.t(65, y + 12, lab2, GREY, 13)
    s.line(130, y, 130 + 4 * BEAT + 40, y, '#cbd2d9', 1.4)
    for k in range(int(4 / d)):
        s.rect(130 + 120 * d * k + 2, y + 16, 120 * d - 4, 12, '#93c5fd', BLUE, 1.2)
        Sheet(s).note(130 + 120 * d * k + 22, y, d)
save(s, 'ms-note-tree.svg')

s = Pic(600, 170, 'Two eighth notes with tails, and the same two joined by a beam')
Sheet(s).note(80, 100, .5), Sheet(s).note(150, 100, .5)
s.t(238, 90, '=', size=26)
Sheet(s).note(310, 100, .5, False), Sheet(s).note(380, 100, .5, False), Sheet(s).beam([310, 380], 100)
s.t(120, 145, 'two tails', GREY), s.t(352, 145, 'one beam', GREY), s.t(500, 90, 'same sound', GREEN)
save(s, 'ms-beam.svg')

s = Pic(640, 210, 'The four notes and the rest that is as long as each of them')
for x, d, lab in ((150, 4, '4 beats'), (280, 2, '2 beats'), (410, 1, '1 beat'), (540, .5, 'half a beat')):
    Sheet(s).note(x, 72, d), Sheet(s, RED).rest(x, 138, d), s.t(x, 190, lab, GREY, 14)
s.t(55, 76, 'sound'), s.t(55, 142, 'silence', RED)
save(s, 'ms-rests.svg')

s = Pic(640, 250, 'A dot adds half of the length')
for j, (d, a, b) in enumerate(((2, '2 beats', '1 more'), (1, '1 beat', 'half a beat more'))):
    y = 75 + 105 * j
    Sheet(s).note(60, y, d), s.t(105, y - 5, '+ dot =', size=14, anchor='start'), Sheet(s).note(190, y, d * 1.5)
    s.rect(260, y - 28, 110 * d, 34, '#93c5fd', BLUE, 1.8), s.rect(260 + 110 * d, y - 28, 55 * d, 34, '#ffedd5', ORANGE, 1.8)
    s.t(260 + 55 * d, y - 6, a), s.t(260 + 110 * d + 27.5 * d, y - 6, b if d == 2 else '+ half', ORANGE, 13)
    s.t(260, y + 28, f'{d * 1.5:g} beats altogether', GREY, 14, 'start')
save(s, 'ms-dot.svg')

s = Pic(560, 120, 'Example 1: a dotted half note is 3 beats long')
Sheet(s).note(70, 72, 3)
for k in range(3):
    s.rect(140 + 120 * k + 2, 42, 116, 36, '#93c5fd' if k < 2 else '#ffedd5', BLUE if k < 2 else ORANGE, 1.8), s.t(200 + 120 * k, 65, ('1', '2', 'the dot: 3')[k])
save(s, 'ms-wx1.svg')
written('ms-wx2.svg', 'Example 2: a dotted quarter, an eighth and a half note fill the bar', [1.5, .5, 2])
written('ms-wx3.svg', 'Example 3: the jollof rhythm in signs', RHYTHMS['jollof'], lab=['jol', 'lof', 'rice', 'chick', 'en', 'rest'])

s = Pic(560, 200, 'Yam, mango, banana, yam: one, two, three and one sounds in a beat')
Sheet(s).bar(60, 85, RHYTHMS['fruit'])
blocks(s, 60, 122, RHYTHMS['fruit'], ['yam', 'man', 'go', 'ba', 'na', 'na', 'yam'], h=30), counts(s, 60, 180, ands=False)
save(s, 'ms-triplet.svg')

s = Pic(560, 200, 'Example 4: a half note, and then three notes across two beats')
Sheet(s).bar(60, 85, [2] + [2 / 3] * 3)
blocks(s, 60, 122, [2] + [2 / 3] * 3, ['2 beats', '2/3', '2/3', '2/3'], h=30), counts(s, 60, 180, ands=False)
save(s, 'ms-wx4.svg')

s = Pic(620, 170, 'The two numbers at the front of a line of music')
s.text(50, 82, '4', size=34, weight='700'), s.text(50, 112, '4', size=34, weight='700')
Sheet(s).bar(85, 85, [1, 1, 1, 1], 60), Sheet(s).bar(325, 85, [2, 1, 1], 60, False)
s.t(205, 145, 'bar 1', GREY), s.t(445, 145, 'bar 2', GREY)
save(s, 'ms-time-signature.svg')

s = Pic(640, 420, 'The rhythm of the example song in signs')
for k, r in enumerate(SONG_RHYTHM):
    Sheet(s).bar(45 + 290 * (k % 2), 75 + 95 * (k // 2), r, 68), s.t(28 + 290 * (k % 2), 45 + 95 * (k // 2), str(k + 1), GREY, 14)
save(s, 'ms-song-signs.svg')
written('ms-mystery-e.svg', 'Mystery E', RHYTHMS['mystery-e'])
s = Pic(560, 130, 'Mystery F')
Sheet(s).bar(60, 70, RHYTHMS['mystery-f']), counts(s, 60, 118)
save(s, 'ms-mystery-f.svg')
s = Pic(560, 130, 'Answer: quarter, quarter rest, two eighths, quarter')
Sheet(s).bar(60, 70, [1, -1, .5, .5, 1]), counts(s, 60, 118)
save(s, 'ms-ans-signs.svg')
s = Pic(560, 110, 'A bar to read: dotted quarter, eighth, quarter, and a gap')
Sheet(s).bar(60, 70, [1.5, .5, 1]), s.line(390, 46, 390, 94, '#ffffff', 5), s.line(390, 70, 500, 70, '#cbd2d9', 1.6), s.line(500, 46, 500, 94, INK, 2.4), s.t(445, 64, '?', ORANGE, 26)
save(s, 'ms-q-gap.svg')


# ==== lesson 04: off-beats, syncopation and bell patterns
assert starts(RHYTHMS['offbeats']) == [1.5, 2.5, 3.5, 4.5]
assert starts(RHYTHMS['pushed']) == [1, 1.5, 2.5, 3.5, 4.5]                                        # example 2
assert starts(RHYTHMS['mystery-g']) == [1, 1.5, 2.5, 3, 4] and starts(RHYTHMS['mystery-h']) == [1.5, 2, 3.5, 4]
near(.5 + 1, 1.5), near(.5 + 2, 2.5), near(1 + .5, 1.5)                                            # example 1
BELL_32, BELL_12 = [1.5, 1.5, 2, 1, 2], [2, 2, 1, 2, 2, 2, 1]
assert sum(BELL_32) == 8 and sum(BELL_12) == 12
hits_32 = [1 + sum(BELL_32[:k]) for k in range(5)]
hits_12 = [1 + sum(BELL_12[:k]) for k in range(7)]
assert hits_32 == [1, 2.5, 4, 6, 7] and hits_12 == [1, 3, 5, 6, 8, 10, 12]                         # example 3: 6 and 7 are 2 and 3 of the second bar
assert sorted(set(hits_12) & {1, 4, 7, 10}) == [1, 10]                                             # example 4
assert starts([1, .5, 1, .5, 1]) == [1, 2, 2.5, 3.5, 4]                                            # the pushed question of the song
assert starts([1.5, 1, 1, .5]) == [1, 2.5, 3.5, 4.5] and [1 + sum((3, 3, 2, 2, 2)[:k]) for k in range(5)] == [1, 4, 7, 9, 11]      # the quiz
assert {1, 4, 7, 9, 11} & {1, 4, 7, 10} == {1, 4, 7}


def bell(vol=.6, f=830):
    return tone(f, .35, vol, ((1, 1), (1.51, .6), (2.63, .35), (3.9, .2)), 11)


def bell_track(name, gaps, unit, foot, times):
    """A bell pattern over a low drum. `unit` is the seconds of one unit of the gaps, and the foot comes every `foot` units."""
    n = sum(gaps)
    t = Track((n * times + n / 2) * unit + .6)
    lead = n / 2 * unit                                    # the foot alone first
    for i in range(int(n * (times + .5) / foot)):
        t.put(i * foot * unit, drum(.9)), t.put(i * foot * unit, [v * .25 for v in click(False)])
    for k in range(times):
        at = lead + k * n * unit
        for j, g in enumerate(gaps):
            t.put(at, bell(.7 if j == 0 else .5))
            at += g * unit
    t.save(name)


def pushed_song(name):
    """The tune with the third note of bars 1, 3 and 5 half a beat early."""
    keep = [TUNE[k] for k in (0, 2, 4)]
    for k in (0, 2, 4):
        TUNE[k] = [(n, d) for (n, _), d in zip(TUNE[k], (1, .5, 1, .5, 1))]
    song(name, {'beat', 'tune'})
    TUNE[0], TUNE[2], TUNE[4] = keep


sounds('04', [(rhythm, 'offbeats', 75, 4), (band, 'hats-on', 2, False, (0,)), (band, 'hats-off', 2, False, (.5,)),
              (rhythm, 'straight', 90, 4), (rhythm, 'pushed', 90, 4), (pushed_song, 'song-pushed'),
              (bell_track, 'bell-32-slow', BELL_32, .7, 1, 3), (bell_track, 'bell-32', BELL_32, .36, 1, 4),
              (bell_track, 'bell-12-slow', BELL_12, .36, 3, 3), (bell_track, 'bell-12', BELL_12, .19, 3, 5),
              (rhythm, 'mystery-g', 80, 4), (rhythm, 'mystery-h', 80, 4)])

s = Pic(600, 150, 'The off-beats are the places halfway between the beats')
for k in range(4):
    s.circle(75 + 130 * k, 60, 17, '#cbd2d9'), s.t(75 + 130 * k, 66, str(k + 1), INK, 17)
    s.circle(140 + 130 * k, 60, 17, ORANGE), s.t(140 + 130 * k, 65, 'and', '#ffffff', 13)
s.t(75, 115, 'beat', GREY), s.t(140, 115, 'off-beat', ORANGE)
save(s, 'ms-offbeats.svg')

s = Pic(640, 210, 'A seesaw: one child is down on the beat, the other on the and')
for x, up, lab, c in ((165, 1, 'on "one"', BLUE), (475, -1, 'on "and"', ORANGE)):
    s.poly([(x - 18, 150), (x + 18, 150), (x, 112)], '#cbd2d9')
    s.line(x - 110, 112 + 32 * up, x + 110, 112 - 32 * up, INK, 6)
    for side, col in ((-1, BLUE), (1, ORANGE)):
        cx, cy = x + 92 * side, 112 - 27 * up * side
        s.rect(cx - 11, cy - 34, 22, 30, col), s.circle(cx, cy - 46, 11, col)
    s.line(x - 130, 150, x + 130, 150, GREY, 1.5), s.t(x, 188, lab, c, 16)
save(s, 'ms-seesaw.svg')

s = Pic(620, 230, 'The hi-hat on the beats, and the hi-hat between them')
for j, (off, lab) in enumerate(((0, 'on the beat'), (.5, 'off the beat'))):
    y = 25 + 85 * j
    s.t(62, y + 26, lab, size=14), grid(s, 130, y, counts=j == 1, ands=True)
    for k in range(4):
        s.circle(130 + BEAT * (k + off) + 14, y + 20, 11, ORANGE if off else BLUE)
save(s, 'ms-hats.svg')


def tie_pic(name, title, parts, lab, w=BEAT):
    s = Pic(560, 170, title)
    r = [-abs(p) if p < 0 else p for p in parts]
    sh, at = Sheet(s), 0
    s.line(60, 75, 500, 75, '#cbd2d9', 1.6)
    xs = []
    for d in r:
        x = 60 + w * at + 17
        sh.note(x, 75, d), xs.append(x)
        at += d
    s.path(f'M {xs[0]} 88 Q {(xs[0] + xs[1]) / 2} 106 {xs[1]} 88', ORANGE, 2.8)
    blocks(s, 60, 112, [sum(parts)], [lab], h=32)
    save(s, name)


tie_pic('ms-tie.svg', 'Example 1: an eighth tied to a quarter is one sound of 1.5 beats', [.5, 1], 'one sound: 1.5 beats')

s = Pic(560, 280, 'Four sounds on the beat, and four of five pushed off it')
for j, n in enumerate(('straight', 'pushed')):
    y = 25 + 125 * j
    grid(s, 60, y, ands=True, h=36), blocks(s, 60, y, RHYTHMS[n], h=36)
    for c in starts(RHYTHMS[n]):
        s.circle(60 + BEAT * (c - 1) + 14, y + 52 - 78 + 18, 5, ORANGE if c % 1 else BLUE)
save(s, 'ms-pushed.svg')

s = Pic(600, 260, 'The question of the example song, straight and pushed')
for j, (r, lab) in enumerate((([1, 1, .5, .5, 1], 'before'), ([1, .5, 1, .5, 1], 'pushed'))):
    y = 65 + 110 * j
    s.t(48, y + 5, lab, size=14), Sheet(s).bar(100, y, r), counts(s, 100, y + 46)
s.rect(100 + 1.5 * BEAT + 2, 128, 32, 66, ORANGE, opacity=.2)
save(s, 'ms-song-pushed.svg')


def pulses(s, x, y, n, hits, foot, w, group=None, num=True):
    """A row of equal boxes. A hit is filled, and an orange dot below marks the foot."""
    for k in range(n):
        s.rect(x + w * k + 2, y, w - 4, 34, BLUE if k in hits else '#f1f5f9', '#94a3b8', 1.2)
        if k % foot == 0:
            s.circle(x + w * (k + .5), y + 50, 6, ORANGE)
        if num:
            s.t(x + w * (k + .5), y + 22, str(k + 1), '#ffffff' if k in hits else GREY, 13)
    for g in range(0, n + 1, group or n + 1):
        s.line(x + w * g, y - 8, x + w * g, y + 58, INK, 2.2)


s = Pic(660, 170, 'The three-two bell over two bars')
P32 = [int(2 * (h - 1)) for h in hits_32]
assert P32 == [0, 3, 6, 10, 12]
pulses(s, 26, 42, 16, P32, 2, 38, 8, False)
for k in range(16):
    s.t(26 + 38 * (k + .5), 122, str(k % 8 // 2 + 1) if k % 2 == 0 else 'and', INK if k % 2 == 0 else GREY, 14 if k % 2 == 0 else 11)
s.t(178, 24, 'bar 1: three hits', BLUE), s.t(482, 24, 'bar 2: two hits', BLUE), s.t(330, 152, 'orange dots: your foot', ORANGE, 13)
save(s, 'ms-bell-32.svg')

s = Pic(560, 380, 'The twelve-pulse bell drawn as a clock')
cx, cy, R = 280, 190, 138
P = [(cx + R * math.sin(math.pi * k / 6), cy - R * math.cos(math.pi * k / 6)) for k in range(12)]
s.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#cbd2d9" stroke-width="2"/>')
s.poly([P[k] for k in (0, 3, 6, 9)], 'none', ORANGE, 2.2)
for k, (x, y) in enumerate(P):
    hit = k + 1 in hits_12
    s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="19" fill="{BLUE if hit else "#ffffff"}" stroke="{BLUE if hit else "#94a3b8"}" stroke-width="2"/>')
    s.t(x, y + 6, str(k + 1), '#ffffff' if hit else GREY, 16)
s.t(cx, cy - 4, 'blue: the bell', BLUE), s.t(cx, cy + 18, 'corners: your foot', ORANGE)
save(s, 'ms-bell-12.svg')

s = Pic(660, 120, 'Example 4: the bell and the foot meet on pulses 1 and 10')
pulses(s, 30, 28, 12, [h - 1 for h in hits_12], 3, 50)
for k in (1, 10):
    s.rect(30 + 50 * (k - 1), 20, 50, 78, 'none', GREEN, 2.6)
save(s, 'ms-bell-meet.svg')
s = Pic(660, 110, 'A twelve-pulse pattern with hits on 1, 4, 7, 9 and 11')
pulses(s, 30, 25, 12, [0, 3, 6, 8, 10], 3, 50)
save(s, 'ms-q-bell.svg')
one_bar('ms-q-syncopated.svg', 'Lengths 1.5, 1, 1 and half', [1.5, 1, 1, .5], ands=True)
one_bar('ms-mystery-g.svg', 'Mystery G', RHYTHMS['mystery-g'], ands=True)
one_bar('ms-mystery-h.svg', 'Mystery H', RHYTHMS['mystery-h'], ['rest', '0.5', '1', 'rest', '0.5', '1'], ands=True)


# ==== lesson 05: high and low
near(1320 / 3, 440), near(2 * 261.63, 523.26), near(440 / 2 / 2, 110), near(110 * 2 * 2 * 2, 880)  # examples 1 to 4
near(750 / 3, 250), near(98 * 2, 196), near(880 / 2 / 2, 220)                                      # your turns
near(500 / 2, 250), near(2 * 330, 660), near(784 / 2 / 2, 196), near(55 * 2 ** 3, 440)             # the quiz
CEG = [('C4', 261.63), ('E4', 329.63), ('G4', 392.0)]
for n, f in CEG:
    near(round(hz(midi(n)), 2), f)
near(hz(midi('A2')), 110), near(hz(midi('A5')), 880)


def notes(name, seq):
    """Notes one after another: (frequency or a list of them, seconds, loudness)."""
    t, at = Track(sum(d for _, d, _ in seq) + .5), 0
    for f, d, v in seq:
        for g in f if isinstance(f, list) else [f]:
            if g:
                t.put(at, tone(g, d * .95, v, fade=1.2))
        at += d
    t.save(name)


def tune_heights(name):
    """Bars 1 and 2 of the song: low, then an octave higher, then both together."""
    b, t = 60 / BPM, Track(24 * 60 / BPM + 1)
    for k, shift in enumerate(((-12,), (0,), (-12, 0))):
        at = k * 8 * b
        for n, d in TUNE[0] + TUNE[1]:
            for h in shift:
                t.put(at, tone(hz(midi(n) + h), d * b * .97, .5, fade=1.8))
            at += d * b
    t.save(name)


sounds('05', [(notes, 'low-loud-high-soft', [(147, 1.6, .9), (0, .3, 0), (880, 1.6, .12)]),
              (notes, 'octave', [(220, 1.4, .5), (440, 1.4, .5), (0, .4, 0), ([220, 440], 2.4, .4)]),
              (notes, 'not-octave', [(220, 1.4, .5), (233.08, 1.4, .5), (0, .4, 0), ([220, 233.08], 2.4, .4)]),
              (notes, 'ladder-a', [(f, 1.3, .5) for f in (110, 220, 440, 880)]),
              (notes, 'c-e-g', [(f, 1, .5) for _, f in CEG] + [(0, .3, 0), ([f for _, f in CEG], 3, .4)]),
              (tune_heights, 'tune-heights'),
              (notes, 'mystery-i', [(440, 1.2, .5), (330, 1.2, .5), (0, 1.2, 0), (262, 1.2, .5), (524, 1.2, .5), (0, 1.2, 0), (392, 1.2, .7), (440, 1.2, .15)])])


def wave(s, x, y, w, cycles, h, color, sw=3):
    n = int(cycles * 24)
    s.path('M ' + ' L '.join(f'{x + w * i / n:.1f} {y - h * math.sin(2 * math.pi * cycles * i / n):.1f}' for i in range(n + 1)), color, sw)


s = Pic(640, 240, 'A mosquito wing shakes fast, and a generator shakes slowly')
s.t(85, 65, 'mosquito', BLUE, 16), s.t(85, 87, 'fast: high', GREY, 13), wave(s, 170, 70, 440, 24, 26, BLUE, 2.2)
s.t(85, 165, 'generator', ORANGE, 16), s.t(85, 187, 'slow: low', GREY, 13), wave(s, 170, 170, 440, 4, 26, ORANGE)
s.t(390, 228, 'the same short moment of time', GREY, 13)
save(s, 'ms-fast-slow.svg')

s = Pic(640, 290, 'High or low is one question, loud or soft is another')
for i, (cyc, a) in enumerate(((3, 'low'), (9, 'high'))):
    s.t(235 + 270 * i, 25, a, size=16)
    for j, (h, b) in enumerate(((36, 'loud'), (11, 'soft'))):
        s.rect(115 + 270 * i, 40 + 118 * j, 240, 105, '#f8fafc', '#cbd2d9', 1.4), wave(s, 130 + 270 * i, 92 + 118 * j, 210, cyc, h, (ORANGE, BLUE)[i], 2.6)
        s.t(58, 97 + 118 * j, b, size=16)
save(s, 'ms-loud-high.svg')

s = Pic(640, 230, 'A ruler over the edge of a table: long shakes slowly, short shakes fast')
for i, (out, lab, c) in enumerate(((170, 'long: slow, low', ORANGE), (70, 'short: fast, high', BLUE))):
    x = 20 + 320 * i
    s.rect(x, 90, 100, 14, '#cbd5e1', INK, 1.6), s.rect(x + 12, 104, 12, 85, '#cbd5e1', INK, 1.4)
    s.rect(x + 40, 82, 60, 8, '#fde68a', INK, 1.4)
    for d in (-1, 1):
        s.path(f'M {x + 100} 86 Q {x + 100 + out * .55:.0f} 86 {x + 100 + out} {86 + d * out * .2:.0f}', '#cbd2d9' if d < 0 else c, 5)
    s.t(x + 140, 215, lab, c, 15)
save(s, 'ms-ruler.svg')

s = Pic(640, 150, 'Example 1: 1320 shakes in 3 seconds are 440 in each second')
for k in range(3):
    s.rect(40 + 190 * k, 35, 184, 46, '#dbeafe', BLUE, 1.8), s.t(132 + 190 * k, 64, '440 shakes', BLUE), s.t(132 + 190 * k, 105, f'second {k + 1}', GREY, 13)
s.t(320, 136, '1320 shakes altogether', size=15)
save(s, 'ms-hx1.svg')

s = Pic(640, 270, 'Two notes an octave apart line up again and again')
for j, (cyc, c, lab) in enumerate(((4, ORANGE, '220 Hz'), (8, BLUE, '440 Hz'))):
    y = 65 + 105 * j
    s.t(60, y + 5, lab, c, 16), wave(s, 120, y, 480, cyc, 32, c)
for k in range(5):
    s.line(120 + 120 * k, 22, 120 + 120 * k, 212, GREEN, 1.8, '5 4')
s.t(360, 245, 'each time the low one shakes once, the high one shakes twice', GREEN)
save(s, 'ms-octave-waves.svg')

s = Pic(640, 290, 'The ladder of As: 110, 220, 440, 880')
for k, f in enumerate((110, 220, 440, 880)):
    h = f / 880 * 190
    s.rect(70 + 140 * k, 235 - h, 80, h, '#93c5fd', BLUE, 1.8), s.t(110 + 140 * k, 226 - h, f'{f} Hz', size=15)
    if k:
        s.t(40 + 140 * k, 262, 'times 2', ORANGE)
s.line(50, 235, 600, 235, INK, 2), s.t(320, 284, 'each step is one octave', GREY, 13)
save(s, 'ms-ladder.svg')


def octaves(name, title, vals, up=True):
    """Frequencies joined by arrows, one octave each."""
    s = Pic(640, 120, title)
    d = 560 / len(vals)
    for k, v in enumerate(vals):
        x = 40 + d * (k + .5)
        s.rect(x - 52, 50, 104, 42, '#dbeafe' if k < len(vals) - 1 else '#dcfce7', BLUE if k < len(vals) - 1 else GREEN, 1.8), s.t(x, 77, f'{v} Hz', size=15)
        if k:
            s.arr(x - d + 58, 71, 0, d - 116, None, ORANGE), s.t(x - d / 2, 40, 'times 2' if up else 'halve', ORANGE, 13)
    save(s, name)


octaves('ms-hx2.svg', 'Example 2: one octave above middle C', ['261.63', '523.26'])
octaves('ms-hx3.svg', 'Example 3: two octaves below 440', ['440', '220', '110'], False)
octaves('ms-q-octaves.svg', 'Two octaves below 784', ['784', '392', '196'], False)
octaves('ms-hx4.svg', 'Example 4: three octaves from 110 to 880', ['110', '220', '440', '880'])

s = Pic(640, 200, 'Middle C, E and G by their frequencies')
fx = lambda f: 60 + (f - 240) * 3.2  # noqa: E731
s.line(50, 110, 600, 110, INK, 2)
for n, f in CEG:
    s.circle(fx(f), 110, 13, BLUE), s.t(fx(f), 80, 'middle C' if n == 'C4' else n[0], size=17), s.t(fx(f), 150, f'{f:.2f} Hz', GREY)
s.t(75, 185, 'lower', GREY, 13), s.t(575, 185, 'higher', GREY, 13)
save(s, 'ms-ceg.svg')


# ==== lesson 06: the keyboard
SHARPS = {1: ('C♯', 'D♭'), 3: ('D♯', 'E♭'), 6: ('F♯', 'G♭'), 8: ('G♯', 'A♭'), 10: ('A♯', 'B♭')}
assert midi('G4') - midi('C4') == 7 and midi('G4') - midi('D4') == 5 and midi('C5') - midi('E4') == 8                       # examples 2 to 4
assert midi('C5') - midi('C4') == 12 and midi('A4') - midi('E4') == 5 and midi('F4') - midi('C4') == 5 and midi('D5') - midi('B4') == 3
assert midi('F4') - midi('E4') == 1 == midi('C5') - midi('B4') and midi('B4') - midi('G4') == 4 and midi('C5') - midi('A4') == 3
assert SHARPS[midi('A4') + 1 - 60] == ('A♯', 'B♭') and SHARPS[midi('E4') - 1 - 60] == ('D♯', 'E♭')
assert [n[0] for n, _ in TUNE[0] + TUNE[1]] == list('EGGAGDED')
MYSTERY_K = ['C4', 'F4', 'A4', 'C5']                       # each after middle C: 5, 9 and 12 half steps up
assert [midi(n) - 60 for n in MYSTERY_K] == [0, 5, 9, 12]


def slow_bars(name):
    """Bars 1 and 2 of the tune at half speed, with a click on each beat."""
    b, at, t = 1.0, 4.0, Track(13)
    for i in range(12):
        t.put(i * b, [v * .3 for v in click(i % 4 == 0)])
    for n, d in TUNE[0] + TUNE[1]:
        t.put(at, tone(hz(midi(n)), d * b * .97, .5, fade=1.6))
        at += d * b
    t.save(name)


sounds('06', [(notes, 'all-cs', [(hz(midi(n)), 1.2, .5) for n in ('C3', 'C4', 'C5', 'C6')]),
              (notes, 'seven-letters', [(hz(midi(n)), .7, .5) for n in ('C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5')]),
              (notes, 'half-steps', [(hz(m), .5, .5) for m in range(60, 73)]),
              (slow_bars, 'song-slow'),
              (notes, 'mystery-k', [x for n in MYSTERY_K[1:] for x in ((hz(60), 1.2, .5), (hz(midi(n)), 1.6, .5), (0, 1, 0))])])


def keys(s, x, y, octaves=1, w=52, h=150, fill=None, label=None, black=None, extra=1):
    """A keyboard from a C up. fill: colour for each half step from the first C. Returns the middle of each key."""
    fill, label, black, mid = fill or {}, label or {}, black or {}, {}
    white = [12 * o + k for o in range(octaves) for k in (0, 2, 4, 5, 7, 9, 11)] + [12 * octaves + k for k in (0, 2, 4)[:extra]]
    for i, m in enumerate(white):
        s.rect(x + w * i, y, w, h, fill.get(m, '#ffffff'), INK, 1.6)
        mid[m] = (x + w * (i + .5), y + h - 16)
        if m in label:
            s.t(mid[m][0], y + h - 14, label[m], size=16 if len(label[m]) < 3 else 12)
    for i, m in enumerate(white[:-1]):
        if white[i + 1] - m == 2:
            s.rect(x + w * (i + 1) - w * .3, y, w * .6, h * .6, fill.get(m + 1, INK), INK, 1.6)
            mid[m + 1] = (x + w * (i + 1), y + h * .6 - 12)
            if m + 1 in black:
                for j, lab in enumerate(black[m + 1]):
                    s.t(x + w * (i + 1), y + h * .6 - 30 + 18 * j, lab, '#ffffff' if m + 1 not in fill else INK, 13)
    return mid


NAMES = {0: 'C', 2: 'D', 4: 'E', 5: 'F', 7: 'G', 9: 'A', 11: 'B', 12: 'C', 14: 'D', 16: 'E', 17: 'F', 19: 'G', 21: 'A', 23: 'B', 24: 'C'}
s = Pic(640, 230, 'The black keys come in groups of two and three')
keys(s, 20, 55, 2, 40, 140)
for o in (0, 1):
    a = 20 + 280 * o
    s.path(f'M {a + 26} 48 L {a + 26} 38 L {a + 94} 38 L {a + 94} 48', ORANGE, 2.6), s.t(a + 60, 28, 'two', ORANGE, 16)
    s.path(f'M {a + 146} 48 L {a + 146} 38 L {a + 254} 38 L {a + 254} 48', BLUE, 2.6), s.t(a + 200, 28, 'three', BLUE, 16)
s.t(60, 218, 'lower', GREY, 13), s.t(580, 218, 'higher', GREY, 13)
save(s, 'ms-keys-groups.svg')

s = Pic(640, 230, 'Every C is just left of a group of two black keys')
keys(s, 20, 30, 2, 40, 140, {0: '#fdba74', 12: '#fdba74', 24: '#fdba74'}, {0: 'C', 12: 'C', 24: 'C'})
s.path('M 40 185 Q 180 225 318 185', ORANGE, 2.4), s.path('M 322 185 Q 460 225 600 185', ORANGE, 2.4)
s.t(180, 224, 'one octave', ORANGE), s.t(460, 224, 'one octave', ORANGE)
save(s, 'ms-keys-c.svg')

s = Pic(640, 210, 'The seven letters, and then C again')
keys(s, 112, 20, 1, 52, 170, {0: '#fdba74', 12: '#fdba74'}, {k: v for k, v in NAMES.items() if k <= 12})
save(s, 'ms-keys-letters.svg')

s = Pic(640, 230, 'Middle C is C4, and the number goes up at every C')
keys(s, 20, 30, 2, 40, 140, {12: '#fdba74'}, {k: v + str(3 + k // 12) for k, v in NAMES.items()})
s.t(320, 205, 'middle C', ORANGE, 16)
save(s, 'ms-keys-numbers.svg')


def path_keys(name, title, a, b):
    """One octave and a bit, with the small steps from a to b counted in order."""
    s = Pic(640, 235, title)
    fill = {a: '#fdba74', b: '#86efac'}
    mid = keys(s, 60, 60, 1, 52, 150, fill, {k: v for k, v in NAMES.items() if k <= 16}, extra=3)
    d = 1 if b > a else -1
    for i, m in enumerate(range(a, b, d)):
        x1, x2 = mid[m][0], mid[m + d][0]
        s.path(f'M {x1:.0f} 52 Q {(x1 + x2) / 2:.0f} 22 {x2:.0f} 52', BLUE, 2.2), s.t((x1 + x2) / 2, 28, str(i + 1), BLUE, 13)
    save(s, name)


s = Pic(640, 235, 'Half steps: E to F, G to G sharp, and B to C. A whole step: C to D')
mid = keys(s, 112, 60, 1, 52, 150, None, {k: v for k, v in NAMES.items() if k <= 12})
for a, b, lab, c in ((0, 2, 'whole', ORANGE), (4, 5, 'half', BLUE), (7, 8, 'half', BLUE), (11, 12, 'half', BLUE)):
    x1, x2 = mid[a][0], mid[b][0]
    s.path(f'M {x1:.0f} 52 Q {(x1 + x2) / 2:.0f} 26 {x2:.0f} 52', c, 2.6), s.t((x1 + x2) / 2, 28, lab, c, 14)
save(s, 'ms-keys-steps.svg')

s = Pic(640, 260, 'Each black key has a sharp name and a flat name')
keys(s, 40, 20, 1, 70, 220, None, {k: v for k, v in NAMES.items() if k <= 12}, SHARPS)
save(s, 'ms-keys-sharps.svg')
s = Pic(640, 260, 'Example 1: the black key to the right of F')
keys(s, 40, 20, 1, 70, 220, {5: '#fdba74', 6: '#86efac', 7: '#fdba74'}, {k: v for k, v in NAMES.items() if k <= 12}, {6: SHARPS[6]})
save(s, 'ms-kx1.svg')
path_keys('ms-kx2.svg', 'Example 2: seven half steps from C to G', 0, 7)
path_keys('ms-kx3.svg', 'Example 3: five half steps up from D is G', 2, 7)
path_keys('ms-kx4.svg', 'Example 4: eight half steps from E to the next C', 4, 12)
path_keys('ms-q-steps.svg', 'Four half steps from G to B', 7, 11)
s = Pic(640, 210, 'Two keys to name: a white one and a black one')
keys(s, 112, 20, 1, 52, 170, {5: '#fdba74', 10: '#86efac'}, {5: '?'}, {10: ('?',)})
save(s, 'ms-q-name.svg')

s = Pic(640, 300, 'The first two bars of the song on the keyboard')
keys(s, 112, 20, 1, 52, 130, {2: '#bfdbfe', 4: '#bfdbfe', 7: '#bfdbfe', 9: '#bfdbfe'}, {k: v for k, v in NAMES.items() if k <= 12})
x0 = 100
for n, d in TUNE[0] + TUNE[1]:
    s.rect(x0 + 2, 190, 55 * d - 4, 40, '#93c5fd', BLUE, 1.6), s.t(x0 + 55 * d / 2, 216, n[0], size=17)
    x0 += 55 * d
for k in range(8):
    s.t(100 + 55 * (k + .5), 256, str(k % 4 + 1), GREY, 14)
s.line(320, 180, 320, 264, INK, 2.2), s.t(210, 285, 'bar 1', GREY, 13), s.t(430, 285, 'bar 2', GREY, 13)
save(s, 'ms-keys-song.svg')


# ==== lesson 07: the major scale
MAJOR = [2, 2, 1, 2, 2, 2, 1]
assert MAJOR == BELL_12 and sum(MAJOR) == 12                                  # the bell and the scale have the same gaps
FLATS = {k: v[1] for k, v in SHARPS.items()}


def scale(start, gaps=MAJOR):
    """Half steps above C of the eight notes, from the home note to its octave."""
    return [start + sum(gaps[:k]) for k in range(len(gaps) + 1)]


def spell(vals, flat=False):
    return [NAMES[v % 12] if v % 12 in NAMES else SHARPS[v % 12][1 if flat else 0] for v in vals]


def white_from(start):
    return [v for v in range(start, start + 13) if v % 12 in STEP.values()]


D_WHITE = white_from(2)
assert [b - a for a, b in zip(D_WHITE, D_WHITE[1:])] == [2, 1, 2, 2, 2, 1, 2] and [i for i in (0, 2, 4, 5, 7, 9, 11) if [b - a for a, b in zip(white_from(i), white_from(i)[1:])] == MAJOR] == [0]
assert spell(scale(0)) == list('CDEFGABC') and spell(scale(2)) == ['D', 'E', 'F♯', 'G', 'A', 'B', 'C♯', 'D']
assert spell(scale(7)) == ['G', 'A', 'B', 'C', 'D', 'E', 'F♯', 'G'] and spell(scale(5), True) == ['F', 'G', 'A', 'B♭', 'C', 'D', 'E', 'F']
assert spell(scale(9)) == ['A', 'B', 'C♯', 'D', 'E', 'F♯', 'G♯', 'A'] and spell(scale(10), True) == ['B♭', 'C', 'D', 'E♭', 'F', 'G', 'A', 'B♭']
assert spell(scale(4)) == ['E', 'F♯', 'G♯', 'A', 'B', 'C♯', 'D♯', 'E']
assert scale(0)[4] == 7 and scale(0)[2] == 4 and scale(0)[5] == 9 and scale(0)[6] == 11 and spell([9 + 7, 4 + 7, 2 + 9]) == ['E', 'B', 'B']
assert {midi(n) - 60 for bar in TUNE for n, _ in bar} == set(scale(0))                                 # the song uses exactly these notes


def run(vals, d=.6, last=1.4):
    return [(hz(60 + v), d, .5) for v in vals[:-1]] + [(hz(60 + vals[-1]), last, .5)]


sounds('07', [(notes, 'unfinished', [(hz(60 + v), .6, .5) for v in scale(0)[:7]] + [(0, 2.5, 0), (hz(72), 2, .5)]),
              (notes, 'scale-bell', [(hz(60 + v), .3 * g, .5) for _ in range(2) for v, g in zip(scale(0), MAJOR)] + [(hz(72), 1.6, .5)]),
              (notes, 'd-white', run(D_WHITE)), (notes, 'd-major', run(scale(2))),
              (notes, 'g-major', run(scale(-5))), (notes, 'f-major', run(scale(5))),
              (notes, 'mystery-l', run(scale(-3)) + [(0, 1.4, 0)] + run(white_from(4)) + [(0, 1.4, 0)] + run(scale(3)))])


def scale_keys(name, title, vals, names, bad=(), arcs=True):
    """The notes of a scale on the keyboard, with the size of each gap in half steps above it."""
    two = vals[-1] > 16
    s = Pic(640, 245, title)
    fill = {v: '#fca5a5' if v in bad else '#fdba74' if v in (vals[0], vals[-1]) else '#bfdbfe' for v in vals}
    mid = keys(s, 20 if two else 60, 62, 2 if two else 1, 40 if two else 52, 150, fill, {v: n for v, n in zip(vals, names) if v in NAMES}, {v: (n,) for v, n in zip(vals, names) if v not in NAMES}, extra=1 if two else 3)
    for a, b in zip(vals, vals[1:]):
        x1, x2, c = mid[a][0] + 2, mid[b][0] - 2, BLUE if b - a == 1 else ORANGE
        if arcs:
            s.path(f'M {x1:.0f} 54 Q {(x1 + x2) / 2:.0f} 24 {x2:.0f} 54', c, 2.4), s.t((x1 + x2) / 2, 30, str(b - a), c, 16)
    if arcs:
        s.t(250, 236, 'orange 2: whole step', ORANGE, 13), s.t(420, 236, 'blue 1: half step', BLUE, 13)
    save(s, name)


scale_keys('ms-scale-c.svg', 'The major scale from C, with gaps of 2, 2, 1, 2, 2, 2 and 1 half steps', scale(0), list('CDEFGABC'))
scale_keys('ms-scale-d-white.svg', 'From D to D on the white keys the gaps are 2, 1, 2, 2, 2, 1 and 2', D_WHITE, list('DEFGABCD'), (5, 12))
scale_keys('ms-scale-d.svg', 'The major scale from D, with F sharp and C sharp', scale(2), spell(scale(2)))
scale_keys('ms-sx1.svg', 'Example 1: the major scale from G, with F sharp', scale(7), spell(scale(7)))
scale_keys('ms-sx2.svg', 'Example 2: the major scale from F, with B flat', scale(5), spell(scale(5), True))
E_WRONG = [4, 6, 7, 9, 11, 13, 15, 16]
assert [b - a for a, b in zip(E_WRONG, E_WRONG[1:])] == [2, 1, 2, 2, 2, 2, 1] and [k for k in range(8) if E_WRONG[k] != scale(4)[k]] == [2]
scale_keys('ms-sx4.svg', 'Example 4: a scale from E with one wrong note, G', E_WRONG, spell(E_WRONG), (7,))
scale_keys('ms-q-scale.svg', 'Eight marked keys from C to C with a black key, B flat', [0, 2, 4, 5, 7, 9, 10, 12], ['C', 'D', 'E', 'F', 'G', 'A', 'B♭', 'C'], arcs=False)

s = Pic(660, 260, 'Twelve pulses of the bell above the twelve half steps of an octave: the same boxes are filled')
for y, lab, words in ((50, 'the bell: 12 pulses', [str(k + 1) for k in range(12)]), (150, 'the scale: 12 half steps', [NAMES.get(k, SHARPS.get(k, ('',))[0]) for k in range(12)])):
    s.t(30, y - 14, lab, INK, 14, 'start')
    for k in range(12):
        hit = k in scale(0)
        s.rect(30 + 50 * k + 2, y, 46, 40, BLUE if hit else '#f1f5f9', '#94a3b8', 1.2), s.t(30 + 50 * (k + .5), y + 26, words[k], '#ffffff' if hit else GREY, 15)
for a, g in zip(scale(0), MAJOR):
    x1, x2 = 30 + 50 * a + 6, 30 + 50 * (a + g) - 6
    s.line(x1, 208, x2, 208, ORANGE if g == 2 else BLUE, 4), s.t((x1 + x2) / 2, 230, str(g), ORANGE if g == 2 else BLUE, 16)
s.t(330, 252, 'the gaps', GREY, 13)
save(s, 'ms-scale-bell.svg')

s = Pic(640, 270, 'The scale as stairs: five tall steps and two low ones')
x, y = 30, 240
for k, g in enumerate(MAJOR + [0]):
    s.rect(x, y, 70, 250 - y, '#fdba74' if k in (0, 7) else '#bfdbfe', INK, 1.6), s.t(x + 35, y - 8, list('CDEFGABC')[k], size=16)
    if k and MAJOR[k - 1] == 1:
        s.t(x + 8, y - 24, 'low step', BLUE, 12, 'start')
    x, y = x + 72, y - 16 * g
save(s, 'ms-scale-stairs.svg')


def blocks_to(name, title, n):
    """The gaps from home to note n, as blocks in a row."""
    s = Pic(640, 130, title)
    x, u = 50, 540 / sum(MAJOR[:n - 1])
    for k, g in enumerate(MAJOR[:n - 1]):
        s.rect(x, 50, u * g, 36, '#fed7aa' if g == 2 else '#bfdbfe', INK, 1.5), s.t(x + u * g / 2, 74, str(g), size=17), s.t(x, 38, str(k + 1), BLUE, 16)
        x += u * g
    s.t(x, 38, str(n), BLUE, 16), s.t(320, 112, 'above: which note of the scale. Inside: half steps', GREY, 13)
    save(s, name)


blocks_to('ms-sx3.svg', 'Example 3: from home to the fifth note is 2 + 2 + 1 + 2 = 7 half steps', 5)
blocks_to('ms-q-six.svg', 'From home to the sixth note is 2 + 2 + 1 + 2 + 2 = 9 half steps', 6)


# ==== lesson 08: tonic sol-fa. The octave marks are a small 1 above or below, as in Curwen's Standard Course
def solfa(vals, doh=0):
    """Sol-fa letters for half steps above C, with doh on the given key."""
    out = []
    for v in vals:
        o, k = divmod(v - doh, 12)
        out.append('drmfslt'[scale(0).index(k)] + {0: '', 1: '¹', -1: '₁'}[o])
    return out


up = lambda names: [midi(n) - 60 for n in names]  # noqa: E731
SONG_SOLFA = [solfa(up([n for n, _ in bar])) for bar in TUNE]
assert ' | '.join(' '.join(b) for b in SONG_SOLFA) == 'm s s l s | r m r | d m l s m | f s l | s d¹ d¹ l s | t l s | l l s f r | m r d'
START = up(['E4', 'G4', 'G4', 'A4', 'G4'])                                    # bar 1, and the same bar with doh on D, F and A
assert [spell([v + h for v in START]) for h in (2, 5, 9)] == [['F♯', 'A', 'A', 'B', 'A'], ['A', 'C', 'C', 'D', 'C'], ['C♯', 'E', 'E', 'F♯', 'E']]
assert solfa(up(['G4', 'B4', 'D5', 'B4', 'G4']), 7) == ['d', 'm', 's', 'm', 'd'] and solfa(up(['F4', 'A4', 'C5', 'A4']), 5) == ['d', 'm', 's', 'm']     # example 1 and its turn
FX3 = up(['C4', 'F4', 'G4', 'A4', 'F4'])
assert solfa(FX3, 5) == ['s₁', 'd', 'r', 'm', 'd']
assert solfa([7, 6, 7], 7) == ['d', 't₁', 'd'] and solfa(up(['D4', 'G4', 'B4', 'G4']), 7) == ['s₁', 'd', 'm', 'd'] and solfa(up(['A4']), 2) == ['s'] and solfa(up(['E4']), 0) == ['m']
MYST_M = {'drmd': [0, 2, 4, 0], 'smd': [7, 4, 0], 'dt₁dr': [0, -1, 0, 2]}
for k, v in MYST_M.items():
    assert ''.join(solfa(v)) == k


def homes(name):
    """Bars 1 and 2 of the tune with doh on C, D and G."""
    b, t = 60 / BPM, Track(27 * 60 / BPM + 1)
    for k, h in enumerate((0, 2, 7)):
        at = k * 9 * b
        for n, d in TUNE[0] + TUNE[1]:
            t.put(at, tone(hz(midi(n) + h), d * b * .97, .5, fade=1.8))
            at += d * b
    t.save(name)


def echo(name, lines, doh):
    """Doh, then each line, with a silence after it that is long enough to sing it back."""
    seq = []
    for ln in lines:
        seq += [(hz(60 + doh), 1.4, .3), (0, .6, 0)] + [(hz(60 + doh + v), .7, .5) for v in ln] + [(0, .7 * len(ln) + .8, 0)]
    notes(name, seq)


LINES = [[0, 2, 4, 2, 0], [0, 4, 7, 4, 0], [0, -1, 0, 0], [0, -5, 0, 4, 0]]
assert [' '.join(solfa(v)) for v in LINES] == ['d r m r d', 'd m s m d', 'd t₁ d d', 'd s₁ d m d']
sounds('08', [(homes, 'solfa-homes'), (echo, 'solfa-echo', LINES, 0), (notes, 'solfa-marks', run([0, 4, 7, 12, 7, 4, 0, -5, 0])),
              (notes, 'solfa-fx3', run([5, 5]) + [(0, .6, 0)] + run(FX3)), (echo, 'mystery-m', list(MYST_M.values()), -3)])

s = Pic(420, 390, 'The sol-fa ladder: d, r, m, f, s, l, t and d again, with two small gaps')
for v, a, b in zip(scale(0), solfa(scale(0)), ('doh', 'ray', 'me', 'fah', 'soh', 'lah', 'te', 'doh')):
    y = 355 - 27 * v
    s.line(130, y, 290, y, ORANGE if v % 12 == 0 else BLUE, 6), s.t(100, y + 6, a, size=20), s.t(310, y + 5, b, GREY, 15, 'start')
s.line(130, 370, 130, 20, INK, 3), s.line(290, 370, 290, 20, INK, 3)
for v in (4, 11):
    s.t(210, 355 - 27 * v - 9, 'small step', BLUE, 13)
save(s, 'ms-solfa-ladder.svg')


def solfa_keys(s, y, doh, vals, w=40, h=110, x=20, two=2, ask=None):
    """Sol-fa letters on two octaves of keys from a C. doh is orange."""
    lab = {v: '?' if v == ask else n for v, n in zip(vals, solfa(vals, doh))}
    fill = {v: '#86efac' if v == ask else '#fdba74' if (v - doh) % 12 == 0 else '#bfdbfe' for v in vals}
    return keys(s, x, y, two, w, h, fill, {v: n for v, n in lab.items() if v % 12 in STEP.values()}, {v: (n,) for v, n in lab.items() if v % 12 not in STEP.values()})


s = Pic(640, 460, 'Doh on C, on D and on G. The letters move together')
for k, (doh, n) in enumerate(((0, 'doh is C'), (2, 'doh is D'), (7, 'doh is G'))):
    s.t(20, 24 + 150 * k, n, ORANGE, 15, 'start'), solfa_keys(s, 32 + 150 * k, doh, scale(doh))
save(s, 'ms-solfa-move.svg')

s = Pic(640, 215, 'Three octaves of marks around doh on middle C')
vals = [v - 12 for v in scale(0)[4:7]] + scale(0) + [14, 16]
lab = dict(zip(vals, solfa(vals)))
W3 = [v for v in range(-12, 24) if v % 12 in STEP.values()][3:18]
for i, v in enumerate(W3):
    f = '#fdba74' if v in (0, 12) else '#e9d5ff' if v < 0 else '#bfdbfe' if v < 12 else '#bbf7d0'
    s.rect(20 + 40 * i, 20, 40, 130, f if v in lab else '#ffffff', INK, 1.6)
    if v in lab:
        s.t(40 + 40 * i, 138, lab[v], size=17)
for i, (a, b) in enumerate(zip(W3, W3[1:])):
    if b - a == 2:
        s.rect(20 + 40 * (i + 1) - 12, 20, 24, 78, INK, INK, 1)
xs = {v: 40 + 40 * i for i, v in enumerate(W3)}
for a, b, t_, c in ((-5, -1, 'below: small 1 low', '#7e22ce'), (0, 11, 'no mark', BLUE), (12, 16, 'above: small 1 high', GREEN)):
    s.line(xs[a] - 14, 168, xs[b] + 14, 168, c, 3), s.t((xs[a] + xs[b]) / 2, 192, t_, c, 13)
save(s, 'ms-solfa-marks.svg')

s = Pic(640, 150, 'Example 1: G B D B G with doh on G is d m s m d')
for i, (a, b) in enumerate(zip('GBDBG', solfa(up(['G4', 'B4', 'D5', 'B4', 'G4']), 7))):
    x = 120 + 100 * i
    s.t(x, 45, a, size=22), s.arr(x, 60, 270, 26, None, GREY), s.t(x, 122, b, ORANGE if b == 'd' else BLUE, 24)
s.t(45, 45, 'notes', GREY), s.t(45, 122, 'sol-fa', GREY)
save(s, 'ms-fx1.svg')
for n, title, doh, vals, ask in (('ms-fx2.svg', 'Example 2: the major scale from D with its sol-fa letters', 2, scale(2), None), ('ms-fx3.svg', 'Example 3: doh on F, with soh below it on C', 5, [0, 2, 4] + scale(5), None),
                                 ('ms-fx4.svg', 'Example 4: doh on A, with its octave at the next A', 9, scale(9), None), ('ms-q-solfa.svg', 'Doh is on G, and one key further up is marked with a question mark', 7, [7, 16], 16)):
    s = Pic(640, 180, title)
    solfa_keys(s, 20, doh, vals, h=140, ask=ask)
    save(s, n)
assert solfa([16], 7) == ['l']

s = Pic(640, 420, 'The eight bars of the song in sol-fa, two bars in a row')
for k, bar in enumerate(TUNE):
    x, y = 30 + 290 * (k % 2), 30 + 98 * (k // 2)
    s.t(x + 4, y - 6, f'bar {k + 1}', GREY, 12, 'start')
    for (n, d), a in zip(bar, SONG_SOLFA[k]):
        s.rect(x + 2, y, 71 * d - 4, 44, '#fed7aa' if a[0] == 'd' else '#bfdbfe', BLUE, 1.5), s.t(x + 71 * d / 2, y + 29, a, size=20)
        x += 71 * d
    for i in range(4):
        s.t(30 + 290 * (k % 2) + 71 * (i + .5), y + 62, str(i + 1), GREY, 12)
save(s, 'ms-solfa-song.svg')


# ==== lesson 09: the staff. A note is written as letter, sharp or flat, octave: 'F♯4'
pitch = lambda n: midi(n) + ('♯' in n) - ('♭' in n)  # noqa: E731
place = lambda n: 7 * int(n[-1]) + 'CDEFGAB'.index(n[0])  # noqa: E731    lines and spaces go up one per letter
rel = lambda names: [pitch(n) - 60 for n in names]  # noqa: E731


def smooth(ps, n=10):
    """An SVG path through the points (Catmull-Rom)."""
    q, out = [ps[0]] + ps + [ps[-1]], []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            u = i / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u ** 3) for j in (0, 1)))
    return 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in out + [ps[-1]])


TREBLE = [(.3, -.55), (-.35, -.1), (.05, .65), (.85, .5), (1.15, -.3), (.55, -1), (-.5, -.95), (-1.25, -.1), (-1.05, 1.1), (-.1, 2.3), (.65, 3.4), (.6, 4.5), (.25, 4.75), (-.1, 4.1), (-.05, 2.9), (.25, .6), (.55, -1.6), (.4, -2.5), (-.15, -2.75), (-.55, -2.4)]
BASS = [(-.95, .1), (-.6, .8), (.1, 1), (.8, .55), (.95, -.3), (.45, -1.5), (-.95, -2.6)]


class Staff:
    """Five lines with a clef. y is the bottom line, and g is the gap between two lines."""

    def __init__(self, s, x, y, w, clef='treble', g=14, bars=(), shift=0):
        self.s, self.x, self.y, self.g, self.low = s, x, y, g, place('E4') if clef == 'treble' else place('G2')
        for k in range(5):
            s.line(x, y - g * k, x + w, y - g * k, GREY, 1.6)
        for b in (x, *bars, x + w):
            s.line(b, y - 4 * g, b, y, INK, 2)
        cx, cy = x + (2.1 + shift) * g, self.at('G4' if clef == 'treble' else 'F3')
        s.path(smooth([(cx + g * a, cy - g * b) for a, b in (TREBLE if clef == 'treble' else BASS)]), INK, .24 * g)
        if clef == 'treble':
            s.circle(cx - .45 * g, cy + 2.3 * g, .3 * g, INK)
        else:
            s.circle(cx - .75 * g, cy, .36 * g, INK)
            for d in (-.5, .5):
                s.circle(cx + 1.6 * g, cy + d * g, .2 * g, INK)

    def at(self, n):
        return self.y - (place(n) - self.low) * self.g / 2

    def sign(self, x, y, a, c):
        g, s = self.g, self.s
        if a == '♯':
            for d in (-.2, .2):
                s.line(x + d * g, y - (1.1 + d / 2) * g, x + d * g, y + (1.1 - d / 2) * g, c, 1.8), s.line(x - .5 * g, y + (d * 2 + .15) * g, x + .5 * g, y + (d * 2 - .15) * g, c, 3.4)
        elif a == '♭':
            s.path(f'M {x - .3 * g} {y - 1.7 * g} L {x - .3 * g} {y + .55 * g} Q {x + .75 * g} {y - .15 * g} {x + .3 * g} {y - .5 * g} Q {x} {y - .65 * g} {x - .3 * g} {y - .2 * g}', c, 2.4)
        else:
            s.line(x - .28 * g, y - 1.4 * g, x - .28 * g, y + .55 * g, c, 1.8), s.line(x + .28 * g, y - .55 * g, x + .28 * g, y + 1.4 * g, c, 1.8)
            for d in (-.45, .45):
                s.line(x - .28 * g, y + (d + .1) * g, x + .28 * g, y + (d - .1) * g, c, 3.4)

    def note(self, x, n, d=1, c=INK, sign=None, tail=True):
        """d is the length in beats. Below the middle line the stem goes up, from the middle line on it goes down."""
        s, g, y, p = self.s, self.g, self.at(n), place(n) - self.low
        for k in list(range(-2, p - 1, -2)) + list(range(10, p + 1, 2)):          # small extra lines
            s.line(x - 1.15 * g, self.y - k * g / 2, x + 1.15 * g, self.y - k * g / 2, INK if c == INK else c, 2)
        full = d < 2
        s.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{.62 * g:.1f}" ry="{.44 * g:.1f}" fill="{c if full else "#ffffff"}" stroke="{c}" stroke-width="2.4" transform="rotate(-20 {x:.1f} {y:.1f})"/>')
        up = p < 4
        if d < 4:
            u = x + .6 * g * (1 if up else -1)
            s.line(u, y + (-.2 if up else .2) * g, u, y + (-3.3 if up else 3.3) * g, c, 2.2)
            if d == .5 and tail:
                e, k = y + (-3.3 if up else 3.3) * g, 1 if up else -1
                s.path(f'M {u} {e} C {u + .1 * g} {e + k * g} {u + 1.2 * g} {e + k * 1.2 * g} {u + .6 * g} {e + k * 2.4 * g}', c, 2.6)
        if d in (1.5, 3):
            s.circle(x + 1.15 * g, y - (.5 * g if p % 2 == 0 else 0), .18 * g, c)          # the dot stands in a space
        a = sign or (n[1] if len(n) == 3 else None)
        if a:
            self.sign(x - 1.45 * g, y, a, c)
        return y

    def pair(self, x1, n1, x2, n2, c=INK):
        """Two eighth notes below the middle line, joined by a beam."""
        g = self.g
        assert place(n1) - self.low < 4 and place(n2) - self.low < 4
        top = min(self.at(n1), self.at(n2)) - 3.3 * g
        for x, n in ((x1, n1), (x2, n2)):
            self.note(x, n, 1, c), self.s.line(x + .6 * g, self.at(n) - 3 * g, x + .6 * g, top, c, 2.2)
        self.s.line(x1 + .6 * g - 1, top, x2 + .6 * g + 1, top, c, 6)


def line_of(name, title, clef, names, labels=None, colors=None, d=1, h=190, w=640, step=None, lab_y=None):
    """One staff with notes in a row and a label under each."""
    s = Pic(w, h, title)
    st = Staff(s, 20, 110, w - 40, clef)
    step = step or (w - 150) / len(names)
    for i, n in enumerate(names):
        x = 105 + step * (i + .5)
        c = colors[i] if colors else INK
        st.note(x, n, d, c)
        if labels:
            s.t(x, lab_y or h - 14, labels[i], c, 18)
    save(s, name)


assert [n for n in ('E4', 'G4', 'B4', 'D5', 'F5')] == [f'{"CDEFGAB"[(30 + 2 * k) % 7]}{(30 + 2 * k) // 7}' for k in range(5)]      # treble lines
assert ['G2', 'B2', 'D3', 'F3', 'A3'] == [f'{"CDEFGAB"[(18 + 2 * k) % 7]}{(18 + 2 * k) // 7}' for k in range(5)]                      # bass lines
assert (place('E4') + place('A3')) / 2 == place('C4') and place('E4') - place('A3') == 4                                             # one line fits between the staves: middle C
TREBLE_9 = ['E4', 'F4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F5']
CLIMB = ['C3', 'D3', 'E3', 'F3', 'G3', 'A3', 'B3', 'C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5']
SX4 = ['D4', 'F♯4', 'A4', 'F♯4', 'D4']
assert solfa(rel(SX4), 2) == ['d', 'm', 's', 'm', 'd'] and solfa(rel(['F4', 'A4', 'B♭4', 'C5']), 5) == ['d', 'm', 'f', 's']
NLINES = {'A': ['C4', 'E4', 'G4', 'E4'], 'B': ['G4', 'E4', 'C4', 'E4'], 'C': ['C4', 'D4', 'G4', 'E4']}
NORDER = 'BCA'
gap = lambda d: [(0, d, 0)]  # noqa: E731

sounds('09', [(notes, 'staff-climb', run(rel(TREBLE_9))), (notes, 'staff-middle', run(rel(CLIMB), .5)),
              (notes, 'staff-signs', run(rel(['F4', 'F♯4', 'F4']), .9) + gap(.8) + run(rel(['B4', 'B♭4', 'B4']), .9)),
              (notes, 'staff-fx4', run(rel(SX4))),
              (notes, 'mystery-n', [x for k in NORDER for x in (run(rel(NLINES[k]), .7) + gap(.8)) * 2 + gap(1)])])

SONG2 = TUNE[0] + TUNE[1]
s = Pic(640, 250, 'The first two bars as letters in a row, and the same notes as dots that go up and down')
for i, (n, _) in enumerate(SONG2):
    x = 90 + 68 * i
    s.t(x, 45, n[0], size=24)
    y = 215 - 22 * (place(n) - place('D4'))
    s.circle(x, y, 9, ORANGE)
    if i:
        s.line(x - 68, last, x, y, ORANGE, 2, '4 5')
    last = y
s.t(320, 78, 'the letters lie flat', GREY, 14), s.t(320, 242, 'the dots show the shape', GREY, 14)
save(s, 'ms-staff-shape.svg')

s = Pic(640, 210, 'Five lines and four spaces, counted from the bottom')
for k in range(5):
    y = 170 - 32 * k
    s.line(120, y, 520, y, INK, 2.2), s.t(100, y + 5, str(k + 1), BLUE, 16)
    if k < 4:
        s.t(540, y - 11, str(k + 1), ORANGE, 16)
s.t(45, 111, '5 lines', BLUE, 15), s.t(595, 111, '4 spaces', ORANGE, 15)
for x, y, c, lab in ((220, 138, BLUE, 'on a line'), (400, 122, ORANGE, 'in a space')):
    s.add(f'<ellipse cx="{x}" cy="{y}" rx="20" ry="14" fill="{c}" transform="rotate(-20 {x} {y})"/>'), s.t(x, 200, lab, c, 14)
save(s, 'ms-staff-lines.svg')

s = Pic(640, 210, 'The treble clef curls round the second line, and that line is G')
st = Staff(s, 20, 145, 600, 'treble', 20)
s.line(20, st.at('G4'), 620, st.at('G4'), ORANGE, 4)
for x, n in ((230, 'F4'), (320, 'G4'), (410, 'A4')):
    st.note(x, n, 1, ORANGE if n == 'G4' else INK), s.t(x, 196, n[0], ORANGE if n == 'G4' else INK, 18)
s.t(540, 196, 'the orange line is G', ORANGE, 15)
save(s, 'ms-staff-treble.svg')

line_of('ms-staff-nine.svg', 'The nine places of the treble staff: E F G A B C D E F', 'treble', TREBLE_9, [n[0] for n in TREBLE_9], [BLUE if k % 2 == 0 else ORANGE for k in range(9)])

s = Pic(640, 220, 'The bass clef: its two dots stand on both sides of the fourth line, and that line is F')
st = Staff(s, 20, 130, 600, 'bass', 14)
s.line(20, st.at('F3'), 620, st.at('F3'), ORANGE, 3.4)
for i, n in enumerate(['G2', 'A2', 'B2', 'C3', 'D3', 'E3', 'F3', 'G3', 'A3']):
    c = ORANGE if n == 'F3' else INK
    st.note(130 + 54 * i, n, 1, c), s.t(130 + 54 * i, 200, n[0], c, 18)
save(s, 'ms-staff-bass.svg')


def grand(s, x, y, w, g=14):
    """Both staves, with room for exactly one line between them: middle C. y is that line."""
    a, b = Staff(s, x, y - g, w, 'treble', g), Staff(s, x, y + 5 * g, w, 'bass', g, shift=1.4)
    s.line(x, y - 5 * g, x, y + 5 * g, INK, 2), s.line(x + w, y - 5 * g, x + w, y + 5 * g, INK, 2)
    return a, b


s = Pic(660, 270, 'The two staves with middle C on a small line between them, and the white keys from C3 to C5 on them')
a, b = grand(s, 20, 120, 620)
near(a.at('C4'), b.at('C4'))
for i, n in enumerate(CLIMB):
    st, c = (a if pitch(n) >= 60 else b), ORANGE if n == 'C4' else INK
    st.note(110 + 36 * i, n, 4, c), s.t(110 + 36 * i, 226, n[0], c, 17)
s.t(110, 250, 'C3', GREY, 13), s.t(110 + 36 * 7, 250, 'middle C: C4', ORANGE, 14), s.t(110 + 36 * 14, 250, 'C5', GREY, 13)
save(s, 'ms-staff-middle.svg')

s = Pic(640, 190, 'F, F sharp and F natural, then B and B flat, on the staff')
st = Staff(s, 20, 110, 600, bars=(410,))
for x, n, sg, lab in ((140, 'F4', None, 'F'), (240, 'F♯4', None, 'F♯'), (340, 'F4', '♮', 'F again'), (480, 'B4', None, 'B'), (570, 'B♭4', None, 'B♭')):
    c = INK if lab in 'FB' else GREEN if sg else ORANGE
    st.note(x, n, 1, c, sg), s.t(x, 176, lab, c, 17)
save(s, 'ms-staff-signs.svg')


def climb_pic(name, title, clef, start, end):
    """Walk place by place from the note that the clef names to the note we want."""
    s = Pic(560, 200, title)
    st = Staff(s, 20, 115, 520, clef)
    a, b = place(start), place(end)
    seq = [f'{"CDEFGAB"[p % 7]}{p // 7}' for p in range(a, b + (1 if b > a else -1), 1 if b > a else -1)]
    for i, n in enumerate(seq):
        x, c = 150 + 75 * i, ORANGE if i == 0 else GREEN if n == end else LIGHT_
        st.note(x, n, 4, c), s.t(x, 185, n[0], c, 18)
    save(s, name)
    return len(seq) - 1


LIGHT_ = '#94a3b8'
assert climb_pic('ms-staff-x1.svg', 'Example 1: from the G line one place up to A', 'treble', 'G4', 'A4') == 1
assert climb_pic('ms-staff-x2.svg', 'Example 2: from the F line three places down to C', 'bass', 'F3', 'C3') == 3
assert climb_pic('ms-staff-x3.svg', 'Example 3: from the G line four places up to D', 'treble', 'G4', 'D5') == 4
assert place('A3') - place('F3') == 2 and place('E5') - place('G4') == 5
line_of('ms-staff-x4.svg', 'Example 4: D, F sharp, A, F sharp and D on the staff, with d m s m d below', 'treble', SX4, solfa(rel(SX4), 2), [ORANGE, INK, INK, INK, ORANGE])
line_of('ms-staff-x4b.svg', 'F, A, B flat and C on the staff', 'treble', ['F4', 'A4', 'B♭4', 'C5'], None, h=170)
line_of('ms-staff-q1.svg', 'One note in the first space of the treble staff', 'treble', ['F4'], h=170, w=360)
line_of('ms-staff-x1q.svg', 'One note in the third space of the treble staff', 'treble', ['C5'], h=170, w=360)
line_of('ms-staff-x2q.svg', 'One note on the top line of the bass staff', 'bass', ['A3'], h=170, w=360)
line_of('ms-staff-q2.svg', 'One note on the third line of the bass staff', 'bass', ['D3'], h=170, w=360)
line_of('ms-staff-q3.svg', 'Three notes on the treble staff: G, B flat and E', 'treble', ['G4', 'B♭4', 'E4'], h=170, w=460)
line_of('ms-staff-x3b.svg', 'The high E in the fourth space', 'treble', ['E5'], h=170, w=360)


def song_staff(name, title, sol=True, letters=False):
    """Bars 1 and 2 of the song on the staff."""
    s = Pic(660, 215 if sol else 180, title)
    x0, w = 100, 66
    st = Staff(s, 20, 110, 632, bars=(x0 + 4 * w + 4,))
    at, i, xs = 0, 0, []
    while i < len(SONG2):
        n, d = SONG2[i]
        x = x0 + w * at + 26 + (4 if at >= 4 else 0)
        if d == .5 and at % 1 == 0 and SONG2[i + 1][1] == .5:
            st.pair(x, n, x + w / 2, SONG2[i + 1][0])
            xs += [x, x + w / 2]
            at, i = at + 1, i + 2
            continue
        st.note(x, n, d)
        xs.append(x)
        at, i = at + d, i + 1
    assert at == 8 and len(xs) == len(SONG2)
    if sol:
        for x, a in zip(xs, SONG_SOLFA[0] + SONG_SOLFA[1]):
            s.t(x, 172, a, BLUE, 20)
        s.t(x0 + 2 * w, 204, 'bar 1', GREY, 13), s.t(x0 + 6 * w, 204, 'bar 2', GREY, 13)
    save(s, name)


song_staff('ms-staff-song.svg', 'Bars 1 and 2 of the song on the staff: E G G A G, then D E D, with m s s l s and r m r below')

s = Pic(600, 420, 'Mystery N: three short lines on the staff, called A, B and C')
for j, (k, v) in enumerate(NLINES.items()):
    st = Staff(s, 60, 92 + 135 * j, 520)
    s.t(30, 70 + 135 * j, k, ORANGE, 24)
    for i, n in enumerate(v):
        st.note(190 + 100 * i, n)
save(s, 'ms-mystery-n.svg')
line_of('ms-staff-ans.svg', 'Answer: middle C on its own small line, then E on the first line, G on the second and C in the third space', 'treble', ['C4', 'E4', 'G4', 'C5'], ['C', 'E', 'G', 'C'], h=190, w=560)


# ==== lesson 10: intervals. The number counts letters, both ends included, and the half steps give the kind
KINDS = {(2, 1): 'minor second', (2, 2): 'major second', (3, 3): 'minor third', (3, 4): 'major third', (4, 5): 'perfect fourth', (5, 7): 'perfect fifth', (6, 9): 'major sixth', (7, 11): 'major seventh', (8, 12): 'octave'}


def interval(a, b):
    a, b = sorted((a, b), key=pitch)
    return KINDS[place(b) - place(a) + 1, pitch(b) - pitch(a)]


HOME = ['D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5']
assert [interval('C4', n) for n in HOME] == ['major second', 'major third', 'perfect fourth', 'perfect fifth', 'major sixth', 'major seventh', 'octave']
for a, b, k in (('E4', 'G4', 'minor third'), ('D4', 'A4', 'perfect fifth'), ('G4', 'B4', 'major third'), ('A4', 'C5', 'minor third'), ('F4', 'A4', 'major third'), ('D4', 'F♯4', 'major third'), ('G4', 'B♭4', 'minor third'),
                ('B4', 'F♯5', 'perfect fifth'), ('B♭4', 'F5', 'perfect fifth'), ('C4', 'E♭4', 'minor third'), ('E4', 'F4', 'minor second'), ('E4', 'B4', 'perfect fifth'), ('A4', 'C♯5', 'major third'), ('B4', 'D5', 'minor third'), ('A4', 'E5', 'perfect fifth')):
    assert interval(a, b) == k, (a, b)
assert pitch('F5') - pitch('B4') == 6                                                               # the one fifth on white keys that is too small
FIFTHS = [(n, m) for n, m in zip(CLIMB, CLIMB[4:]) if pitch(m) - pitch(n) != 7]
assert FIFTHS == [('B3', 'F4')]
ALL = [n for bar in TUNE for n, _ in bar]
MOVES = [interval(a, b) if a != b else 'same' for a, b in zip(ALL, ALL[1:])]
COUNT = {k: MOVES.count(k) for k in sorted(set(MOVES))}
print('moves in the song', COUNT)
near(sum(COUNT.values()), 31)


def tune(name, seq, bpm):
    """A tune as (note, beats). None is a silence."""
    notes(name, [(hz(pitch(n)) if n else 0, d * 60 / bpm, .5 if n else 0) for n, d in seq])


def pairs(name, ps, times=1, answer=False):
    """Each pair: low, high, then both together. With answer, a silence stands before the high note."""
    seq = []
    for a, b in ps:
        a, b = hz(pitch(a)), hz(pitch(b))
        seq += ([(a, 1.2, .5), (0, 2.2, 0), (b, 1.4, .5), (0, .8, 0)] if answer else [(a, .9, .5), (b, .9, .5), ([a, b], 1.8, .4), (0, .5, 0)] * times + [(0, 1, 0)])
    notes(name, seq)


SAINTS = [('C4', 1), ('E4', 1), ('F4', 1), ('G4', 4), (None, 1), ('C4', 1), ('E4', 1), ('F4', 1), ('G4', 4)]
LULLABY = [('E4', .5), ('E4', .5), ('G4', 1.5), ('E4', .5), ('E4', 1), ('G4', 2)]
TWINKLE = [('C4', 1), ('C4', 1), ('G4', 1), ('G4', 1), ('A4', 1), ('A4', 1), ('G4', 2)]
assert (interval(SAINTS[0][0], SAINTS[1][0]), interval(LULLABY[1][0], LULLABY[2][0]), interval(TWINKLE[1][0], TWINKLE[2][0])) == ('major third', 'minor third', 'perfect fifth')
MYST_O = [('C4', 'G4'), ('C4', 'D4'), ('C4', 'E♭4'), ('C4', 'E4')]
SINGS = [('C4', 'E4'), ('C4', 'E♭4'), ('C4', 'G4'), ('D4', 'F♯4'), ('D4', 'A4')]
sounds('10', [(pairs, 'iv-second', [('C4', 'D4')]), (pairs, 'iv-thirds', [('C4', 'E4'), ('C4', 'E♭4')]), (pairs, 'iv-fifth', [('C4', 'G4')]),
              (tune, 'tune-saints', SAINTS, 130), (tune, 'tune-lullaby', LULLABY, 75), (tune, 'tune-twinkle', TWINKLE, 100),
              (pairs, 'iv-sing', SINGS, 1, True), (pairs, 'mystery-o', MYST_O, 2)])

s = Pic(640, 230, 'Count the letters, both ends included: C to D is 2, C to E is 3, C to G is 5')
for i, n in enumerate('CDEFG'):
    x = 130 + 95 * i
    s.rect(x - 26, 20, 52, 46, '#fdba74' if i == 0 else '#bfdbfe', INK, 1.6), s.t(x, 51, n, size=22), s.t(x, 86, str(i + 1), GREY, 15)
for y, k, lab, c in ((112, 1, 'second', GREEN), (152, 2, 'third', ORANGE), (192, 4, 'fifth', BLUE)):
    s.line(130, y, 130 + 95 * k, y, c, 4), s.circle(130, y, 6, c), s.circle(130 + 95 * k, y, 6, c), s.t(146 + 95 * k, y + 5, lab, c, 16, 'start')
save(s, 'ms-iv-letters.svg')

s = Pic(640, 210, 'A second, a third and a fifth on the staff, from a line and from a space')
st = Staff(s, 20, 110, 600, bars=(265, 445))
for x, (a, b), (e, f), lab, c in ((95, ('G4', 'A4'), ('F4', 'G4'), 'seconds', GREEN), (290, ('E4', 'G4'), ('F4', 'A4'), 'thirds', ORANGE), (470, ('E4', 'B4'), ('F4', 'C5'), 'fifths', BLUE)):
    for j, (p, q) in enumerate(((a, b), (e, f))):
        for i, n in enumerate((p, q)):
            st.note(x + 22 + 74 * j + 30 * i, n, 4, c)
    s.t(x + 74, 160, lab, c, 17)
for a, b in (('G4', 'A4'), ('F4', 'G4')):
    assert place(b) - place(a) == 1
s.t(320, 196, 'left in each bar: starting on a line. Right: starting in a space', GREY, 13)
save(s, 'ms-iv-look.svg')


def iv_keys(name, title, *groups, note=None):
    """One keyboard per group (low note, high note, colour), with the half steps counted."""
    s = Pic(640, 205 * len(groups) + 10, title)
    for j, (a, b, c) in enumerate(groups):
        va, vb = pitch(a) - 60, pitch(b) - 60
        two = vb > 16
        lab = {v: n for v, n in NAMES.items() if v <= (24 if two else 16)}
        blk = {v: (n[:-1],) for v, n in ((va, a), (vb, b)) if v not in NAMES}
        mid = keys(s, 20 if two else 125, 50 + 205 * j, 2 if two else 1, 40, 140, {va: '#fdba74', vb: '#86efac'}, lab, blk, extra=1 if two else 3)
        for i, m in enumerate(range(va, vb)):
            x1, x2 = mid[m][0], mid[m + 1][0]
            s.path(f'M {x1:.0f} {44 + 205 * j} Q {(x1 + x2) / 2:.0f} {20 + 205 * j} {x2:.0f} {44 + 205 * j}', c, 2.2), s.t((x1 + x2) / 2, 24 + 205 * j, str(i + 1), c, 13)
        if len(groups) > 1:
            s.t(20, 120 + 205 * j, f'{a[:-1]} to {b[:-1]}:', c, 15, 'start'), s.t(20, 140 + 205 * j, f'{vb - va} half steps', c, 14, 'start')
    save(s, name)


iv_keys('ms-iv-thirds.svg', 'C to E is 4 half steps, and E to G is 3 half steps', ('C4', 'E4', ORANGE), ('E4', 'G4', BLUE))
iv_keys('ms-iv-x1.svg', 'Example 1: from D up to A is 7 half steps', ('D4', 'A4', BLUE))
iv_keys('ms-iv-x2.svg', 'Example 2: from A up to C is 3 half steps', ('A4', 'C5', BLUE))
iv_keys('ms-iv-x3.svg', 'Example 3: 4 half steps up from D is F sharp', ('D4', 'F♯4', BLUE))
iv_keys('ms-iv-x4.svg', 'Example 4: 7 half steps up from B is F sharp', ('B4', 'F♯5', BLUE))
iv_keys('ms-iv-q1.svg', 'Two marked keys, E and B, with 7 half steps between them', ('E4', 'B4', BLUE))

s = Pic(640, 330, 'The intervals from home: how many half steps each one has')
for i, n in enumerate(HOME):
    y, h, k = 20 + 40 * i, pitch(n) - 60, interval('C4', n)
    c = {'major third': ORANGE, 'perfect fifth': BLUE, 'major second': GREEN}.get(k, LIGHT_)
    s.t(175, y + 20, k, INK, 15, 'end'), s.t(200, y + 20, 'drmfslt'[(i + 1) % 7] + ('¹' if i == 6 else ''), GREY, 16)
    for j in range(h):
        s.rect(225 + 31 * j, y, 29, 28, c)
    s.t(225 + 31 * h + 14, y + 20, str(h), INK, 16)
s.t(410, 318, 'half steps above doh', GREY, 13)
save(s, 'ms-iv-home.svg')

s = Pic(660, 200, 'Four moves of the song on the staff: E to G, G to A, C to E and G to the high C')
st = Staff(s, 20, 110, 620, bars=(230, 370, 505))
for x, (a, b), lab, c in ((112, ('E4', 'G4'), 'bar 1', BLUE), (260, ('G4', 'A4'), 'bar 1', GREEN), (400, ('C4', 'E4'), 'bar 3', ORANGE), (535, ('G4', 'C5'), 'bar 5', RED)):
    assert any(pitch(p[0]) == pitch(a) and pitch(q[0]) == pitch(b) for p, q in zip(TUNE[int(lab[-1]) - 1], TUNE[int(lab[-1]) - 1][1:]))
    st.note(x + 10, a, 1, c), st.note(x + 65, b, 1, c)
    s.t(x + 40, 165, interval(a, b), c, 14), s.t(x + 40, 186, lab, GREY, 13)
save(s, 'ms-iv-song.svg')
line_of('ms-iv-q2.svg', 'Two notes on the treble staff: first space and second space', 'treble', ['F4', 'A4'], h=170, w=400)
line_of('ms-iv-ans.svg', 'Answer: A on the staff, and E in the fourth space', 'treble', ['A4', 'E5'], ['A', 'E'], [ORANGE, GREEN], h=190, w=400)


# ==== lesson 11: the natural minor scale, from the home note: 2 1 2 2 1 2 2
MINOR = [2, 1, 2, 2, 1, 2, 2]
near(sum(MINOR), 12)
minor = lambda start: scale(start, MINOR)  # noqa: E731
assert [k + 1 for k in range(8) if minor(0)[k] != scale(0)[k]] == [3, 6, 7] and all(scale(0)[k] - minor(0)[k] == 1 for k in (2, 5, 6))       # the three notes that are a half step lower
MINORS = {'C': (0, True, 'C D E♭ F G A♭ B♭ C'), 'A': (9, False, 'A B C D E F G A'), 'E': (4, False, 'E F♯ G A B C D E'), 'D': (2, True, 'D E F G A B♭ C D'), 'G': (7, True, 'G A B♭ C D E♭ F G'),
          'B': (11, False, 'B C♯ D E F♯ G A B'), 'F': (5, True, 'F G A♭ B♭ C D♭ E♭ F')}
for v0, fl, want in MINORS.values():
    assert spell(minor(v0), fl) == want.split(), want
    assert {v % 12 for v in minor(v0)} == {v % 12 for v in scale(v0 + 3)}                                                                   # the relative major lies 3 half steps higher
for maj, rel_ in ((0, 'A'), (7, 'E'), (5, 'D'), (2, 'B'), (10, 'G')):                                                                       # C, G, F, D and B flat major: the sixth note
    assert spell([scale(maj)[5]]) == [rel_]
assert solfa(minor(9), 12) == ['l₁', 't₁', 'd', 'r', 'm', 'f', 's', 'l']
assert {v % 12 for v in minor(9)} == {STEP[k] for k in 'CDEFGAB'}                                                                           # A minor: only white keys
assert interval('C4', 'E♭4') == 'minor third' and interval('C4', 'G4') == 'perfect fifth' and interval('A4', 'C5') == 'minor third'
LOWER = {'E': 'E♭', 'A': 'A♭', 'B': 'B♭'}
to_minor = lambda n: LOWER.get(n[0], n[0]) + n[-1]  # noqa: E731
SONG4 = [x for k in (0, 1, 6, 7) for x in TUNE[k]]                                                                                         # bars 1, 2, 7 and 8
SONG4_MIN = [(to_minor(n), d) for n, d in SONG4]
assert [n[:-1] for n, _ in SONG4_MIN[:8]] == ['E♭', 'G', 'G', 'A♭', 'G', 'D', 'E♭', 'D'] and {p % 12 for p in rel([n for n, _ in SONG4_MIN])} <= set(minor(0))
HOME_C, HOME_A = ['C4', 'D4', 'E4', 'G4', 'E4', 'D4', 'C4'], ['A3', 'B3', 'C4', 'E4', 'C4', 'B3', 'A3']                                     # the same path on the white keys, from C and from A
assert [place(n) - place('C4') for n in HOME_C] == [place(n) - place('A3') for n in HOME_A]
DANCE = [('A4', .5), ('C5', .5), ('E5', .5), ('E5', .5), ('D5', .5), ('C5', .5), ('D5', 1), ('G4', .5), ('B4', .5), ('D5', .5), ('D5', .5), ('C5', .5), ('B4', .5), ('C5', 1),
         ('A4', .5), ('C5', .5), ('E5', .5), ('E5', .5), ('F5', .5), ('E5', .5), ('D5', 1), ('E5', .5), ('D5', .5), ('C5', .5), ('B4', .5), ('A4', 2)]
near(sum(d for _, d in DANCE), 16)
PATH5 = lambda g, h: [h + g[k] for k in (0, 1, 2, 4, 2, 1, 0)]  # noqa: E731
MYST_P = [(minor(0), 2), (scale(0), -1), (scale(0), 5), (minor(0), -3)]                                                                     # minor, major, major, minor
MIN_SING = [[0, 2, 3, 2, 0], [0, 3, 7, 3, 0], [0, -2, 0, 0], [7, 8, 7, 3, 0]]
assert all(v % 12 in minor(0) for ln in MIN_SING for v in ln)


def dance(name, bpm=132):
    """A quick tune in A minor over drums, twice."""
    b, t = 60 / bpm, Track(32 * 60 / bpm + 1.2)
    for i in range(32):
        t.put(i * b, drum(.8)), t.put((i + .5) * b, shaker(.35))
        if i % 2:
            t.put(i * b, snare(.35))
    for r in (0, 16):
        for k, n in enumerate(('A2', 'G2', 'A2', 'A2')):
            for h in (0, 1.5, 2):
                t.put((r + 4 * k + h) * b, tone(hz(midi(n)), .5 * b, .45, ((1, 1), (2, .7), (3, .4)), 2))
        at = r
        for n, d in DANCE:
            t.put(at * b, tone(hz(pitch(n)), d * b * .9, .5, fade=3))
            at += d
    t.save(name)


sounds('11', [(notes, 'mi-c-minor', run(minor(0))), (notes, 'mi-major-minor', run(scale(0)) + gap(.9) + run(minor(0))), (notes, 'mi-a-minor', run(minor(-3))),
              (notes, 'mi-two-homes', run(rel(HOME_C)) + gap(1.2) + run(rel(HOME_A))), (dance, 'mi-dance'),
              (tune, 'mi-song', SONG4 + [(None, 2)] + SONG4_MIN, 88), (echo, 'mi-echo', MIN_SING, 0),
              (notes, 'mystery-p', [x for g, h in MYST_P for x in run(PATH5(g, h), .5) + gap(1.3)])])

scale_keys('ms-mi-c.svg', 'The natural minor scale from C, with gaps of 2, 1, 2, 2, 1, 2 and 2 half steps', minor(0), spell(minor(0), True))
scale_keys('ms-mi-a.svg', 'The natural minor scale from A: only white keys', minor(9), spell(minor(9)))
scale_keys('ms-mi-x1.svg', 'Example 1: the minor scale from E, with F sharp', minor(4), spell(minor(4)))
scale_keys('ms-mi-x2.svg', 'Example 2: the minor scale from G, with B flat and E flat', minor(7), spell(minor(7), True))
MI_WRONG = [2, 4, 5, 7, 9, 11, 12, 14]
assert [k + 1 for k in range(8) if MI_WRONG[k] != minor(2)[k]] == [6]
scale_keys('ms-mi-q1.svg', 'Eight marked keys from D to D, all white', MI_WRONG, spell(MI_WRONG), arcs=False)

s = Pic(660, 270, 'C major above C minor: the third, sixth and seventh notes each move one half step to the left')
for y, lab, sc, fl in ((44, 'C major', scale(0), False), (164, 'C minor', minor(0), True)):
    s.t(30, y - 14, lab, INK, 16, 'start')
    for k in range(13):
        hit = k in sc
        moved = hit and sc.index(k) in (2, 5, 6)
        s.rect(30 + 46 * k + 2, y, 42, 42, ORANGE if moved else BLUE if hit else '#f1f5f9', '#94a3b8', 1.2)
        if hit:
            s.t(30 + 46 * (k + .5), y + 27, spell([k], fl)[0], '#ffffff', 16)
for k in (2, 5, 6):
    x1, x2 = 30 + 46 * (scale(0)[k] + .5), 30 + 46 * (minor(0)[k] + .5)
    s.line(x1, 90, x2 + 5, 152, ORANGE, 3), s.path(f'M {x2 + 17} 146 L {x2 + 3} 157 L {x2 + 1} 139', ORANGE, 3), s.t(x1 + 12, 128, {2: '3rd', 5: '6th', 6: '7th'}[k], ORANGE, 14, 'start')
s.t(330, 240, 'each box is one half step', GREY, 13)
save(s, 'ms-mi-compare.svg')

s = Pic(640, 250, 'The same white keys: from A to A they are A minor, and from C to C they are C major')
mid = keys(s, 20, 55, 2, 40, 140, {9: '#86efac', 21: '#86efac', 12: '#fdba74', 24: '#fdba74'}, NAMES)
s.path(f'M {mid[9][0] - 14} 48 L {mid[9][0] - 14} 36 L {mid[21][0] + 14} 36 L {mid[21][0] + 14} 48', GREEN, 3), s.t((mid[9][0] + mid[21][0]) / 2, 26, 'A minor', GREEN, 17)
s.path(f'M {mid[12][0] - 14} 202 L {mid[12][0] - 14} 214 L {mid[24][0] + 14} 214 L {mid[24][0] + 14} 202', ORANGE, 3), s.t((mid[12][0] + mid[24][0]) / 2, 238, 'C major', ORANGE, 17)
save(s, 'ms-mi-relatives.svg')

s = Pic(640, 150, 'The G major scale, numbered 1 to 8. The sixth note is E')
for i, n in enumerate(spell(scale(7))):
    c = '#86efac' if i == 5 else '#fdba74' if i in (0, 7) else '#bfdbfe'
    s.rect(40 + 71 * i, 40, 64, 50, c, INK, 1.6), s.t(72 + 71 * i, 73, n, size=21), s.t(72 + 71 * i, 28, str(i + 1), GREY, 15)
s.t(72 + 71 * 5, 118, 'home of the relative minor', GREEN, 15)
save(s, 'ms-mi-x3.svg')
iv_keys('ms-mi-x4.svg', 'Example 4: three half steps up from C is E flat', ('C4', 'E♭4', BLUE))

s = Pic(660, 330, 'Bars 1 and 2 of the song, first in C major and then in C minor: E becomes E flat and A becomes A flat')
for y, seq, lab in ((95, SONG4[:8], 'major'), (245, SONG4_MIN[:8], 'minor')):
    st = Staff(s, 20, y, 620, bars=(424,))
    s.t(76, y - 66, lab, GREY, 16, 'start')
    for i, (n, d) in enumerate(seq):
        x = 112 + 64 * i + (12 if i > 4 else 0)
        c = ORANGE if len(n) == 3 else INK
        st.note(x, n, d, c), s.t(x, y + 58, n[:-1], c, 17)
save(s, 'ms-mi-song.svg')
MI_ANS = ['D4', 'E4', 'F4', 'G4', 'A4', 'B♭4', 'C5', 'D5']
assert [p - 0 for p in rel(MI_ANS)] == minor(2)
line_of('ms-mi-ans.svg', 'Answer: D, E, F, G, A, B flat, C and D on the treble staff', 'treble', MI_ANS, [n[:-1] for n in MI_ANS], [ORANGE if len(n) == 3 else INK for n in MI_ANS])


# ==== lesson 12: chords. Three letters, each skipping one, and the half steps give the kind
CH_GAPS = {'major': (4, 3), 'minor': (3, 4)}


def triad(root, kind='major'):
    """The three notes of a chord, spelled with every second letter: ('D4', 'major') is D4 F♯4 A4."""
    out, v = [root], pitch(root)
    for k, g in zip((2, 4), CH_GAPS[kind]):
        p, v = place(root) + k, v + g
        n = 'CDEFGAB'[p % 7] + str(p // 7)
        out.append(n[0] + {0: '', 1: '♯', -1: '♭'}[v - pitch(n)] + n[-1])
    return out


bare = lambda ns: [n[:-1] for n in ns]  # noqa: E731
for r, k, want in (('C4', 'major', 'C E G'), ('C4', 'minor', 'C E♭ G'), ('D4', 'major', 'D F♯ A'), ('D4', 'minor', 'D F A'), ('E4', 'minor', 'E G B'), ('E4', 'major', 'E G♯ B'), ('F4', 'major', 'F A C'), ('F4', 'minor', 'F A♭ C'),
                   ('G4', 'major', 'G B D'), ('G4', 'minor', 'G B♭ D'), ('A4', 'minor', 'A C E'), ('A4', 'major', 'A C♯ E'), ('B♭4', 'major', 'B♭ D F'), ('B4', 'minor', 'B D F♯')):
    assert bare(triad(r, k)) == want.split(), (r, k)
    assert interval(triad(r, k)[0], triad(r, k)[2]) == 'perfect fifth'
ROOTS = {'C': ('C4', 'major'), 'G': ('G4', 'major'), 'Am': ('A4', 'minor'), 'F': ('F4', 'major')}
for k, v in ROOTS.items():
    assert {n[0] for n in TRIAD[k]} == set(bare(triad(*v)))                                          # the four chords of the song, whatever their order
WHITE7 = [[f'{"CDEFGAB"[p % 7]}{p // 7}' for p in range(place(r), place(r) + 5, 2)] for r in ('C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4')]
KIND7 = [{(4, 3): 'major', (3, 4): 'minor', (3, 3): 'neither'}[pitch(b) - pitch(a), pitch(c) - pitch(b)] for a, b, c in WHITE7]
assert KIND7 == ['major', 'minor', 'minor', 'major', 'major', 'minor', 'neither']
TURNED = {k: sorted((n[0] + '4' for n in v), key=pitch) for k, v in TRIAD.items()}                    # the order in which the song plays them
assert TURNED == {'C': ['C4', 'E4', 'G4'], 'G': ['D4', 'G4', 'B4'], 'Am': ['C4', 'E4', 'A4'], 'F': ['C4', 'F4', 'A4']}
MYST_Q = [triad('D4', 'minor'), triad('B♭3'), triad('E4'), triad('G3', 'minor')]
assert [bare(c) for c in MYST_Q] == [['D', 'F', 'A'], ['B♭', 'D', 'F'], ['E', 'G♯', 'B'], ['G', 'B♭', 'D']]
fz = lambda ns, o=0: [hz(pitch(n) + o) for n in ns]  # noqa: E731
together = lambda ns, d=1.8, o=0: (fz(ns, o), d, .35)  # noqa: E731
broken = lambda ns: [(f, .6, .5) for f in fz(ns)] + [together(ns)]  # noqa: E731

sounds('12', [(notes, 'ch-crowd', [together(['C4', 'D4', 'E4'])] + gap(.7) + [together(['C4', 'E4', 'G4'], 2.2)]),
              (notes, 'ch-c', broken(triad('C4'))), (notes, 'ch-major-minor', (broken(triad('C4')) + gap(.4) + broken(triad('C4', 'minor')) + gap(.8)) * 2),
              (notes, 'ch-white', [together(c, 1.3) for c in WHITE7] + [together(['C5', 'E5', 'G5'], 2)]),
              (notes, 'ch-four', [together(triad(*ROOTS[k]), 2, -12) for k in CHORDS[:4]]), (notes, 'ch-turned', [together(TURNED[k], 2, -12) for k in CHORDS[:4]]),
              (song, 'ch-song', ('beat', 'chords')), (notes, 'mystery-q', [x for c in MYST_Q for x in broken(c) + gap(.4) + broken(c) + gap(1.4)])])

RD, TH, FI = '#fdba74', '#86efac', '#93c5fd'                                                          # root, third, fifth


def chord_keys(name, title, *chords, arcs=True):
    """One keyboard for each (label, notes): the root orange, the third green, the fifth blue, and the half steps between them."""
    s = Pic(640, 205 * len(chords) + 25, title)
    for j, (lab, c) in enumerate(chords):
        y, v = 50 + 205 * j, [pitch(n) - 60 for n in c]
        two = max(v) > 16
        fill = dict(zip(v, (RD, TH, FI)))
        mid = keys(s, 20 if two else 160, y, 2 if two else 1, 40, 140, fill, {k: n for k, n in NAMES.items() if k <= (24 if two else 16)}, {k: (n[:-1],) for k, n in zip(v, c) if k not in NAMES}, extra=1 if two else 3)
        if arcs:
            for a, b in zip(v, v[1:]):
                x1, x2 = mid[a][0] + 2, mid[b][0] - 2
                s.path(f'M {x1:.0f} {y - 6} Q {(x1 + x2) / 2:.0f} {y - 36} {x2:.0f} {y - 6}', INK, 2.4), s.t((x1 + x2) / 2, y - 27, str(b - a), INK, 16)
        if lab:
            s.t(30, y + 75, lab, INK, 18, 'start')
    if arcs:
        s.t(320, 205 * len(chords) + 14, 'the numbers are half steps', GREY, 13)
    save(s, name)


chord_keys('ms-ch-c.svg', 'The C chord on the keys: C, E and G, with 4 and then 3 half steps', ('C major', triad('C4')))
chord_keys('ms-ch-two.svg', 'C major has 4 and then 3 half steps, C minor has 3 and then 4', ('C major', triad('C4')), ('C minor', triad('C4', 'minor')))
chord_keys('ms-ch-x1.svg', 'Example 1: D, F sharp and A', (None, triad('D4')))
chord_keys('ms-ch-x2.svg', 'Example 2: E, G and B', (None, triad('E4', 'minor')))
chord_keys('ms-ch-q1.svg', 'Three marked keys: A, C and E', (None, triad('A4', 'minor')), arcs=False)

s = Pic(640, 270, 'Major: 4 half steps below and 3 above. Minor: 3 below and 4 above. Both are 7 tall')
for x, lab, kind, ns in ((150, 'major', 'major', triad('C4')), (430, 'minor', 'minor', triad('C4', 'minor'))):
    y = 220
    for g, c in zip(CH_GAPS[kind], (ORANGE, BLUE)):
        for k in range(g):
            s.rect(x, y - 24 * (k + 1), 70, 22, '#fed7aa' if g == 4 else '#bfdbfe', INK, 1.4)
        s.t(x - 14, y - 12 * g + 6, f'{g}', INK, 19, 'end')
        y -= 24 * g
    y = 220
    for n, g in zip(ns, (*CH_GAPS[kind], 0)):
        s.t(x + 88, y + 5, n[:-1], INK, 19, 'start')
        s.line(x - 6, y - 1, x + 78, y - 1, INK, 3)
        y -= 24 * g
    s.t(x + 35, 256, lab, INK, 18), s.path(f'M {x + 128} 50 L {x + 138} 50 L {x + 138} 220 L {x + 128} 220', GREY, 2), s.t(x + 148, 140, '7', GREY, 17, 'start')
save(s, 'ms-ch-blocks.svg')


def chord_staff(name, title, chords, labels=None, w=640, h=200, colour=True, under=None):
    """Chords as whole notes on top of each other: the root orange, the third green, the fifth blue."""
    s = Pic(w, h, title)
    st = Staff(s, 20, 115, w - 40)
    step = (w - 150) / len(chords)
    for i, c in enumerate(chords):
        x = 105 + step * (i + .5)
        for n in c:
            col = {0: ORANGE, 2: GREEN, 4: BLUE}[(place(n) - place(under[i] if under else c[0])) % 7] if colour else INK
            st.note(x, n, 4, col)
        if labels:
            s.t(x, 172, labels[i][0], INK, 20)
            if len(labels[i]) > 1:
                s.t(x, 194, labels[i][1], GREY, 13)
    save(s, name)


chord_staff('ms-ch-staff.svg', 'Three chords on the staff: C, E minor and F. Each one stands like a snowman, all on lines or all in spaces', [triad('C4'), triad('E4', 'minor'), triad('F4')], [('C', 'all on lines'), ('Em', 'all on lines'), ('F', 'all in spaces')], h=205)
chord_staff('ms-ch-white.svg', 'The seven chords on white keys: C, D minor, E minor, F, G, A minor and the odd one on B', WHITE7, [(c[0][0] + ('m' if k == 'minor' else '' if k == 'major' else '?'), k) for c, k in zip(WHITE7, KIND7)], h=205)
chord_staff('ms-ch-x4.svg', 'Example 4: F, A flat and C on the staff', [triad('F4', 'minor')], w=380, h=165, colour=False)
chord_staff('ms-ch-x4b.svg', 'E, G and B on the staff', [triad('E4', 'minor')], w=380, h=165, colour=False)
chord_staff('ms-ch-q2.svg', 'G, B and D on the staff', [triad('G4')], w=380, h=165, colour=False)
chord_staff('ms-ch-ans.svg', 'Answer: F, A and C, then A, C and E on the staff', [triad('F4'), triad('A4', 'minor')], [('F',), ('Am',)], w=460, h=185)


def four_keys(name, title, shapes, octaves, w):
    """The four chords of the song on four small keyboards."""
    s = Pic(660, 390, title)
    for i, k in enumerate(CHORDS[:4]):
        x, y, c = 15 + 325 * (i % 2), 40 + 185 * (i // 2), shapes[k]
        root = pitch(ROOTS[k][0]) % 12
        v = [pitch(n) - 60 for n in c]
        keys(s, x, y, octaves, w, 120, {q: {0: RD, 3: TH, 4: TH, 7: FI}[(q - root) % 12] for q in v}, {q: NAMES[q] for q in v})
        s.t(x + 4, y - 12, k, INK, 20, 'start'), s.t(x + 50, y - 13, ' '.join(bare(c)), GREY, 15, 'start')
    s.t(150, 380, 'orange: root', ORANGE, 14), s.t(330, 380, 'green: third', GREEN, 14), s.t(510, 380, 'blue: fifth', BLUE, 14)
    save(s, name)


four_keys('ms-ch-four.svg', 'The chords C, G, A minor and F on the keys, each with its root at the bottom', {k: triad(*v) for k, v in ROOTS.items()}, 2, 20.5)
four_keys('ms-ch-turned.svg', 'The same four chords turned round, so that the hand hardly moves', TURNED, 1, 38)
span = lambda sh: sum(abs(pitch(a) - pitch(b)) for p, q in zip(CHORDS[:4], CHORDS[1:4]) for a, b in zip(sh[p], sh[q]))  # noqa: E731
print('half steps the fingers travel', span({k: triad(*v) for k, v in ROOTS.items()}), span(TURNED))

s = Pic(640, 250, 'Example 3: B, D and G put in order. With G at the bottom they are G, B and D, all thirds')
for y, seq, lab in ((40, ['B', 'D', 'G'], 'start on B'), (100, ['D', 'G', 'B'], 'start on D'), (160, ['G', 'B', 'D'], 'start on G')):
    s.t(40, y + 31, lab, INK, 16, 'start')
    ok = seq[0] == 'G'
    for i, n in enumerate(seq):
        s.rect(200 + 150 * i, y, 54, 46, TH if ok else '#f1f5f9', INK, 1.6), s.t(227 + 150 * i, y + 31, n, INK, 21)
        if i:
            d = ('CDEFGAB'.index(n) - 'CDEFGAB'.index(seq[i - 1])) % 7 + 1
            s.t(302 + 150 * (i - 1), y + 30, {3: 'third', 4: 'fourth'}[d], GREEN if d == 3 else RED, 15)
s.t(320, 236, 'only one order gives two thirds', GREY, 14)
save(s, 'ms-ch-x3.svg')

s = Pic(680, 235, 'The eight bars: the chord above, and the notes of the tune below. Notes that belong to the chord are orange')
near(sum(1 for b, c in zip(TUNE, CHORDS) if b[0][0][0] in {n[0] for n in TRIAD[c]}), 8)
IN = 0
for k, (bar, ch) in enumerate(zip(TUNE, CHORDS)):
    x, y = 20 + 162 * (k % 4), 30 + 100 * (k // 4)
    s.rect(x, y, 154, 42, '#dcfce7', INK, 1.5), s.t(x + 14, y + 28, ch, INK, 20, 'start'), s.t(x + 146, y + 27, ' '.join(bare(triad(*ROOTS[ch]))), GREY, 14, 'end')
    for i, (n, _) in enumerate(bar):
        hit = n[0] in {q[0] for q in TRIAD[ch]}
        IN += hit
        s.t(x + 16 + 28 * i, y + 66, n[0], ORANGE if hit else LIGHT_, 19)
    s.t(x + 4, y - 6, str(k + 1), GREY, 12, 'start')
s.t(340, 224, 'orange: this note is in the chord', ORANGE, 14)
print('tune notes that are in the chord of their bar:', IN, 'of', len(ALL))
save(s, 'ms-ch-song.svg')


# ==== lesson 13: chord progressions. A chord gets the number of its root in the scale: capitals for major, small letters for minor
ROMAN = ['I', 'ii', 'iii', 'IV', 'V', 'vi', 'vii']


def key_chords(home, flat=False):
    """The names of the first six chords of a major key, built only from the notes of its scale."""
    sc, out = scale(home)[:7], []
    for k in range(6):
        a, b, c = (sc[(k + i) % 7] + 12 * ((k + i) // 7) for i in (0, 2, 4))
        out.append(spell([a], flat)[0] + {(4, 3): '', (3, 4): 'm'}[b - a, c - b])
    return out


KEYS13 = {'C': (0, False), 'G': (7, False), 'D': (2, False), 'F': (5, True), 'A': (9, False), 'B♭': (10, True)}
for k, want in (('C', 'C Dm Em F G Am'), ('G', 'G Am Bm C D Em'), ('D', 'D Em F♯m G A Bm'), ('F', 'F Gm Am B♭ C Dm'), ('A', 'A Bm C♯m D E F♯m'), ('B♭', 'B♭ Cm Dm E♭ F Gm')):
    assert key_chords(*KEYS13[k]) == want.split(), k
in_key = lambda key, nums: [key_chords(*KEYS13[key])[ROMAN.index(n)] for n in nums]  # noqa: E731
numbers = lambda key, chords: [ROMAN[key_chords(*KEYS13[key]).index(c)] for c in chords]  # noqa: E731
assert numbers('C', CHORDS) == ['I', 'V', 'vi', 'IV', 'I', 'V', 'IV', 'I'] and numbers('C', LOOP) == ['I', 'IV', 'V', 'I']
assert in_key('D', ['I', 'V', 'vi', 'IV']) == ['D', 'A', 'Bm', 'G'] and in_key('G', ['I', 'IV', 'V', 'I']) == ['G', 'C', 'D', 'G'] and in_key('G', ['I', 'V', 'vi', 'IV']) == ['G', 'D', 'Em', 'C']
assert in_key('F', ['I', 'V', 'vi', 'IV']) == ['F', 'C', 'Dm', 'B♭'] and numbers('F', ['F', 'B♭', 'C', 'F']) == ['I', 'IV', 'V', 'I'] and in_key('D', ['I', 'IV', 'V', 'I']) == ['D', 'G', 'A', 'D']
assert numbers('G', ['G', 'Em', 'C', 'D']) == ['I', 'vi', 'IV', 'V'] and in_key('A', ['I', 'IV', 'V']) == ['A', 'D', 'E'] and in_key('F', ['I', 'vi', 'IV', 'V']) == ['F', 'Dm', 'B♭', 'C']
PLANS = {'a': 'C F C G C F G C'.split(), 'b': 'C Am F G C Am G C'.split(), 'c': 'C Em F G Am F G C'.split()}
for p in PLANS.values():
    assert len(p) == 8 and p[0] == p[7] == 'C' and p[3] == p[6] == 'G'
MYST_R = ['C F G C'.split(), 'C G F G'.split(), 'C F C G'.split(), 'C G F C'.split()]
tri = lambda ch, o=4: triad(ch.rstrip('m') + str(o), 'minor' if ch.endswith('m') else 'major')  # noqa: E731
assert len({n[:-1] for n in tri('C')} & {n[:-1] for n in tri('Am')}) == 2 and len(set(bare(tri('C'))) & set(bare(tri('F')))) == len(set(bare(tri('C'))) & set(bare(tri('G')))) == 1


def shapes(chords):
    """Each chord turned round so that the hand moves as little as possible, as MIDI numbers near middle C."""
    out = []
    for ch in chords:
        pc = [pitch(n) % 12 for n in tri(ch)]
        opts = [sorted(m for m in range(b, b + 12) if m % 12 in pc) for b in range(55, 63)]
        last = out[-1] if out else [60, 64, 67]
        out.append(min(opts, key=lambda o: (sum(abs(a - b) for a, b in zip(o, last)), abs(sum(o) / 3 - 63))))
    return out


assert shapes(['C', 'G', 'C']) == [[60, 64, 67], [59, 62, 67], [60, 64, 67]] and shapes(['C', 'F']) == [[60, 64, 67], [60, 65, 69]]
LOWB = ((1, 1), (2, .7), (3, .4), (4, .2))                                                            # the bass of lesson 03
low = lambda ch: 36 + pitch(tri(ch)[0]) % 12  # noqa: E731                                              the root, in the octave from C2


def arrange(name, chords, tune_=None, bass=None, kit=True, every=2, bpm=BPM, vol=.14, tails=1.6, count=False, kicks=(0, 2)):
    """Chords, one a bar, over the drums. tune_ and bass are lists of (note, beats), and None is a silence. Without a bass the root is held."""
    b, t = 60 / bpm, Track(((len(chords) + count) * PER_BAR) * 60 / bpm + tails)
    z = PER_BAR * b * count
    for i in range(PER_BAR * count):
        t.put(i * b, [v * .5 for v in click(i == 0)])
    for k, (ch, sh) in enumerate(zip(chords, shapes(chords))):
        t0 = z + k * PER_BAR * b
        for i in range(PER_BAR if kit else 0):
            if i % 2:
                t.put(t0 + i * b, snare(.4))
            for h in (0, .5):
                t.put(t0 + (i + h) * b, shaker(.25))
        for i in kicks if kit else ():
            t.put(t0 + i * b, drum(.9))
        for i in range(0, PER_BAR, every):
            for m in sh:
                t.put(t0 + i * b, tone(hz(m), every * b * .97, vol))
        if bass is None:
            t.put(t0, tone(hz(low(ch)), 3.8 * b, .35, LOWB, 1))
    for seq, v, parts, f in ((bass, .5, LOWB, 1), (tune_, .5, ((1, 1), (2, .4), (3, .15)), 1.8)):
        at = z
        for n, d in seq or []:
            if n:
                t.put(at, tone(hz(pitch(n)), d * b * .95, v, parts, f))
            at += d * b
    if kit:
        t.put(z + len(chords) * PER_BAR * b, drum(.9))
    t.save(name)


def slow_chords(chords, d=1.6, last=None):
    """The same chords for notes(): the shape in the middle, and the root below."""
    sh = shapes(chords)
    return [([hz(m) for m in s_] + [hz(low(c) + 12)], last if last and i == len(sh) - 1 else d, .3) for i, (c, s_) in enumerate(zip(chords, sh))]


OPEN = slow_chords(['C', 'F', 'G', 'C'], 1.6, 2.6)
sounds('13', [(notes, 'pr-open', OPEN[:3] + gap(3) + OPEN[3:]),
              (notes, 'pr-pulls', slow_chords(['C', 'F', 'C'], 1.6, 2.2) + gap(1) + slow_chords(['C', 'G', 'C'], 1.6, 2.2)),
              (notes, 'pr-halves', slow_chords(CHORDS[:4], 1.6, 2.4) + gap(2) + slow_chords(CHORDS[4:], 1.6, 2.6)),
              (notes, 'pr-keys', [x for k in 'CGD' for x in slow_chords(in_key(k, ['I', 'V', 'vi', 'IV', 'I']), 1.3, 2) + gap(1)]),
              *[(arrange, f'pr-plan-{k}', p) for k, p in PLANS.items()],
              (notes, 'mystery-r', [x for r in MYST_R for x in slow_chords(r, 1.5, 2.2) + gap(2)])])

JOBC = {'I': '#bfdbfe', 'IV': '#fde68a', 'V': '#fca5a5', 'vi': '#ddd6fe'}                               # home, the road, the gate, the neighbour


def scale_row(s, y, key, chords=True, picks=ROMAN[:6], names=True, x=20):
    """The seven notes of a key in boxes, the number of each chord above, and the name of the chord below."""
    ns, ch = spell(scale(KEYS13[key][0]), KEYS13[key][1])[:7], key_chords(*KEYS13[key])
    for i, n in enumerate(ns):
        on = i < 6 and ROMAN[i] in picks
        s.rect(x + 86 * i, y, 78, 42, (JOBC.get(ROMAN[i], '#e2e8f0') if on else '#f8fafc'), INK if on else '#cbd5e1', 1.6)
        s.t(x + 39 + 86 * i, y + 28, n, INK if on else LIGHT_, 20)
        if on:
            s.t(x + 39 + 86 * i, y - 10, ROMAN[i], INK, 19)
            if chords:
                s.t(x + 39 + 86 * i, y + 66, ch[i], GREEN if names is True else INK, 19)


s = Pic(640, 175, 'The seven notes of C major with the numbers and names of their chords: I is C, ii is D minor, iii is E minor, IV is F, V is G, vi is A minor')
scale_row(s, 45, 'C')
s.t(320, 155, 'above: the number of the chord. Below: its name', GREY, 14)
save(s, 'ms-pr-numbers.svg')


def house(s, x, y, color, lab, k=1.0):
    s.poly([(x - 34 * k, y - 34 * k), (x, y - 66 * k), (x + 34 * k, y - 34 * k)], '#fdba74', INK, 2)
    s.rect(x - 27 * k, y - 34 * k, 54 * k, 34 * k, color, INK, 2), s.t(x, y - 9 * k, lab, INK, 20)


s = Pic(640, 190, 'C, F, G and C as a trip: at home, out on the road, back at the gate, at home again')
s.line(30, 130, 610, 130, GREY, 8)
house(s, 80, 126, JOBC['I'], 'C'), house(s, 560, 126, JOBC['I'], 'C')
s.circle(240, 100, 25, JOBC['IV'], INK), s.t(240, 107, 'F', INK, 20)
for x in (378, 422):
    s.rect(x - 5, 62, 10, 64, '#a16207', INK, 1.4)
s.rect(383, 78, 34, 34, JOBC['V'], INK, 2), s.t(400, 103, 'G', INK, 20)
for x, a in ((80, 'home'), (240, 'out on the road'), (400, 'at the gate'), (560, 'home')):
    s.t(x, 165, a, INK, 15)
save(s, 'ms-pr-trip.svg')

s = Pic(640, 290, 'How the notes move home. From G to C: G stays, B goes up one half step, D goes up two. From F to C: C stays, F goes down one half step, A goes down two')
for x0, a in ((60, 'G'), (370, 'F')):
    A, B = shapes(['C', a, 'C'])[1:]
    Y = lambda m: 235 - 16 * (m - 59)  # noqa: E731
    for p, q in zip(A, B):
        s.line(x0 + 44, Y(p), x0 + 166, Y(q), ORANGE if abs(p - q) == 1 else GREY, 4 if abs(p - q) == 1 else 2.4)
        s.t(x0 + 105, (Y(p) + Y(q)) / 2 - 13, {0: 'stays', 1: '1 half step', 2: '2 half steps'}[abs(p - q)], ORANGE if abs(p - q) == 1 else GREY, 13)
    for x, sh, c, ch in ((x0 + 22, A, JOBC['V' if a == 'G' else 'IV'], a), (x0 + 188, B, JOBC['I'], 'C')):
        for m in sh:
            s.rect(x - 22, Y(m) - 13, 44, 26, c, INK, 1.6), s.t(x, Y(m) + 6, spell([m])[0], INK, 17)
        s.t(x, 270, ch, INK, 20)
    assert sorted(abs(p - q) for p, q in zip(A, B)) == [0, 1, 2]
save(s, 'ms-pr-pull.svg')


def eight(name, title, chords, nums=None, note=None, h=None):
    """Bars in rows of four, coloured by their job, with the numbers above."""
    rows = (len(chords) + 3) // 4
    s = Pic(640, 34 + 92 * rows + (22 if note else 0), title)
    for k, ch in enumerate(chords):
        x, y, n = 20 + 152 * (k % 4), 36 + 92 * (k // 4), nums[k] if nums else None
        s.rect(x, y, 144, 48, JOBC.get(n, '#f1f5f9'), INK, 1.8), s.t(x + 72, y + 32, ch, INK, 22)
        s.t(x + 6, y - 8, str(k + 1), GREY, 13, 'start')
        if n:
            s.t(x + 72, y - 8, n, INK, 17)
    if note:
        s.t(320, 34 + 92 * rows + 6, note, GREY, 14)
    save(s, name)


eight('ms-pr-song.svg', 'The eight chords of the song with their numbers: I, V, vi, IV, then I, V, IV, I', CHORDS, numbers('C', CHORDS), 'blue: home. red: the gate. yellow: the road. purple: the neighbour')
eight('ms-pr-frame.svg', 'A frame for eight bars: bar 1 is home, bar 4 is the gate, bar 7 is the gate and bar 8 is home. The others are free', ['home', '?', '?', 'gate', '?', '?', 'gate', 'home'], ['I', None, None, 'V', None, None, 'V', 'I'])

s = Pic(640, 400, 'The chords I, IV, V and vi in the keys of C, G, D and F')
for i, n in enumerate(('I', 'IV', 'V', 'vi')):
    s.t(210 + 122 * i, 32, n, INK, 21)
for j, k in enumerate(('C', 'G', 'D', 'F')):
    y = 50 + 84 * j
    s.t(30, y + 42, f'key of {k}', INK, 17, 'start')
    for i, (n, c) in enumerate(zip(('I', 'IV', 'V', 'vi'), in_key(k, ['I', 'IV', 'V', 'vi']))):
        s.rect(155 + 122 * i, y, 110, 68, JOBC[n], INK, 1.6), s.t(210 + 122 * i, y + 30, c, INK, 22), s.t(210 + 122 * i, y + 55, ' '.join(bare(tri(c))), GREY, 14)
save(s, 'ms-pr-keys.svg')


def one_row(name, title, key, picks, note=None, chords=True):
    s = Pic(640, 150 if note else 128, title)
    scale_row(s, 40, key, chords, picks)
    if note:
        s.t(320, 140, note, GREY, 14)
    save(s, name)


one_row('ms-pr-x1.svg', 'Example 1: in C major, C is I, A minor is vi, F is IV and G is V', 'C', ['I', 'IV', 'V', 'vi'])
one_row('ms-pr-x2.svg', 'Example 2: in G major, G is I, C is IV and D is V', 'G', ['I', 'IV', 'V'])
one_row('ms-pr-x4.svg', 'Example 4: in F major, F is I, B flat is IV and C is V', 'F', ['I', 'IV', 'V'])
one_row('ms-pr-q1.svg', 'The scale of A major. The first, fourth and fifth notes are coloured: A, D and E', 'A', ['I', 'IV', 'V'], chords=False)
s = Pic(640, 275, 'Example 3: I, V, vi and IV in C are C, G, A minor and F, and in D they are D, A, B minor and G')
scale_row(s, 40, 'C', picks=['I', 'IV', 'V', 'vi']), scale_row(s, 175, 'D', picks=['I', 'IV', 'V', 'vi'])
save(s, 'ms-pr-x3.svg')
eight('ms-pr-ans.svg', 'Answer: F, D minor, B flat and C, numbered I, vi, IV and V', in_key('F', ['I', 'vi', 'IV', 'V']), ['I', 'vi', 'IV', 'V'])


# ==== lesson 14: bass lines, from C2 (two octaves below middle C) up to D3
assert pitch('C4') - pitch('C2') == 24
LO = {'C': 'C2', 'F': 'F2', 'G': 'G2', 'Am': 'A2', 'Dm': 'D2', 'Em': 'E2'}
HI = {'C': 'G2', 'F': 'C3', 'G': 'D3', 'Am': 'E3', 'Dm': 'A2', 'Em': 'B2'}                               # the fifth of each chord
for c in LO:
    assert interval(LO[c], HI[c]) == 'perfect fifth' and HI[c][0] in bare(tri(c)) and LO[c][0] == c[0]


def walk(a, b, below=True, high=None):
    """One bar: the root twice, and then the two scale notes that lead to the next root, from below or from above."""
    q = place(high or LO[b])
    two = [f'{"CDEFGAB"[p % 7]}{p // 7}' for p in ((q - 2, q - 1) if below else (q + 2, q + 1))]
    return [(LO[a], 1), (LO[a], 1), (two[0], 1), (two[1], 1)]


only = lambda bar: [n for n, _ in bar]  # noqa: E731
assert only(walk('C', 'F')) == ['C2', 'C2', 'D2', 'E2'] and only(walk('G', 'C', high='C3')) == ['G2', 'G2', 'A2', 'B2'] and only(walk('F', 'G')) == ['F2', 'F2', 'E2', 'F2']
assert only(walk('F', 'C', False)) == ['F2', 'F2', 'E2', 'D2'] and only(walk('Dm', 'G')) == ['D2', 'D2', 'E2', 'F2']
B_ROOT = [x for c in LOOP for x in ((LO[c], 2), (LO[c], 2))]
B_FIFTH = [x for c in LOOP for x in ((LO[c], 2), (HI[c], 2))]
B_WALK = walk('C', 'F') + walk('F', 'G') + walk('G', 'C', high='C3') + [('C3', 1), ('C3', 1), ('G2', 2)]
B_OFF = [x for c in LOOP for x in ((None, .5), (LO[c], 1.5), (None, .5), (LO[c], 1.5))]                 # beside the kick
B_KICK = [x for c in LOOP for x in ((LO[c], 1.5), (LO[c], .5), (LO[c], 2))]                            # the kick on 1, "2 and" and 3
B_SONG = [walk('C', 'G'), [('G2', 1), ('G2', 1), ('F2', 1), ('G2', 1)], [('A2', 1), ('A2', 1), ('A2', 1), ('G2', 1)], walk('F', 'C', False), walk('C', 'G'), [('G2', 1), ('G2', 1), ('A2', 1), ('G2', 1)], walk('F', 'C', False), [('C2', 1), ('G2', 1), ('C2', 2)]]
assert only(B_SONG[0]) == ['C2', 'C2', 'E2', 'F2'] and only(B_SONG[3]) == ['F2', 'F2', 'E2', 'D2']
for b_ in (B_ROOT, B_FIFTH, B_WALK, B_OFF, B_KICK, [x for b in B_SONG for x in b]):
    assert sum(d for _, d in b_) in (16, 32)
for bar, ch, nxt in zip(B_SONG, CHORDS, CHORDS[1:] + ['C']):
    assert bar[0][0] == LO[ch] and sum(d for _, d in bar) == 4                                         # every bar starts on its root
    assert ch == nxt or abs(place(bar[-1][0]) - place(LO[nxt])) == 1                                    # and its last note is a neighbour of the next root
near(1.5 + .5 + 2, 4), near(2 + 1.5 + .5, 4)                                                        # example 5
near(pitch('E3') - pitch('A2'), 7), near(round(hz(pitch('C2'))), 65)

sounds('14', [(arrange, 'bl-with', LOOP * 2, None, [(None, 16)] + B_ROOT), (arrange, 'bl-lock', LOOP * 2, None, B_OFF + B_ROOT), (arrange, 'bl-fifth', LOOP * 2, None, B_FIFTH * 2),
              (arrange, 'bl-walk', LOOP * 2, None, B_WALK * 2), (arrange, 'bl-kick', LOOP * 2, None, B_KICK * 2, True, 2, BPM, .14, 1.6, False, (0, 1.5, 2)),
              (arrange, 'bl-song', CHORDS, [x for bar in TUNE for x in bar], [x for b in B_SONG for x in b]),
              (arrange, 'mystery-s', LOOP * 3, None, B_FIFTH + B_WALK + B_ROOT)])


def low_keys(name, title, marks, h=195, note=None):
    """The keys from C2 to E3. marks: note -> (colour, number or word above it)."""
    s = Pic(640, h, title)
    mid = keys(s, 20, 45, 1, 60, 125, {pitch(n) - 36: c for n, (c, _) in marks.items()}, {k: n for k, n in NAMES.items() if k <= 16}, extra=3)
    for n, (c, lab) in marks.items():
        s.t(mid[pitch(n) - 36][0], 34, lab, INK, 16)
    if note:
        s.t(320, h - 8, note, GREY, 14)
    save(s, name)


low_keys('ms-bl-low.svg', 'The low keys from C, two octaves below middle C. The roots C, F, G and A are orange', {LO[c]: (RD, c) for c in ('C', 'F', 'G', 'Am')}, 200, 'the first C here is two octaves below middle C')
low_keys('ms-bl-x2.svg', 'Example 2: C, then D and E, which lead to F', {'C2': (RD, '1, 2'), 'D2': (TH, '3'), 'E2': (TH, '4'), 'F2': ('#f1f5f9', 'next: 1')}, 185)
low_keys('ms-bl-x3.svg', 'Example 3: G, then A and B, which lead to the higher C', {'G2': (RD, '1, 2'), 'A2': (TH, '3'), 'B2': (TH, '4'), 'C3': ('#f1f5f9', 'next: 1')}, 185)
s = Pic(640, 130, 'Example 1: five letters from A: A, B, C, D and E')
for i, n in enumerate('ABCDE'):
    c = RD if i == 0 else FI if i == 4 else '#f8fafc'
    s.rect(110 + 88 * i, 45, 76, 46, c, INK if i in (0, 4) else '#cbd5e1', 1.6), s.t(148 + 88 * i, 76, n, INK if i in (0, 4) else LIGHT_, 21), s.t(148 + 88 * i, 34, str(i + 1), GREY, 15)
s.t(148, 116, 'root', ORANGE, 15), s.t(148 + 352, 116, 'fifth', BLUE, 15)
save(s, 'ms-bl-x1.svg')


def rows(s, y, items, x=110, w=125, lines=True):
    """Drum and bass rows on one bar of beats. items: (label, [(start, length)], colour)."""
    n = len(items)
    for k in range(9):
        s.line(x + w * k / 2, y, x + w * k / 2, y + 40 * n, INK if k in (0, 8) else '#cbd2d9' if k % 2 == 0 else '#eceff3', 2 if k in (0, 8) else 1.3)
    for j, (lab, ev, c) in enumerate(items):
        s.t(x - 12, y + 40 * j + 26, lab, INK, 15, 'end')
        for a, d in ev:
            s.rect(x + w * a + 2, y + 40 * j + 7, w * d - 5, 26, c, INK, 1.3)
    for k in range(4):
        s.t(x + w * k + 8, y + 40 * n + 20, str(k + 1), INK, 16), s.t(x + w * (k + .5) + 8, y + 40 * n + 20, 'and', GREY, 13)


ev = lambda seq: [(sum(abs(d) for d in seq[:i]), d) for i, d in enumerate(seq) if d > 0]  # noqa: E731
KICK, KB, SN = [(0, .3), (2, .3)], '#fdba74', [(1, .3), (3, .3)]
s = Pic(640, 215, 'One bar: the chord is held, the bass plays on 1 and 3, and the kick drum plays on 1 and 3 too')
rows(s, 20, [('chord', [(0, 2), (2, 2)], '#bbf7d0'), ('bass', ev([2, 2]), '#93c5fd'), ('kick', KICK, KB), ('snare', SN, '#e2e8f0')])
save(s, 'ms-bl-layers.svg')
s = Pic(640, 265, 'Above, the bass starts beside the kick. Below, every bass note starts together with a kick')
rows(s, 15, [('bass', ev([-.5, 1.5, -.5, 1.5]), '#fca5a5'), ('kick', KICK, KB)]), rows(s, 145, [('bass', ev([2, 2]), '#86efac'), ('kick', KICK, KB)])
save(s, 'ms-bl-lock.svg')
s = Pic(640, 135, 'Example 5: the kick plays on 1, on 2 and, and on 3. The bass plays 1.5, 0.5 and 2 beats')
rows(s, 15, [('bass', ev([1.5, .5, 2]), '#86efac'), ('kick', [(0, .3), (1.5, .3), (2, .3)], KB)])
save(s, 'ms-bl-x5.svg')
s = Pic(640, 135, 'The kick plays on 1, on 3 and on 4 and. The bass row is empty')
rows(s, 15, [('bass', [], KB), ('kick', [(0, .3), (2, .3), (3.5, .3)], KB)])
save(s, 'ms-bl-x5b.svg')
s = Pic(640, 135, 'Three bass notes start on 1, on 2 and, and on 4. The kick plays on 1 and 3')
rows(s, 15, [('bass', ev([1.5, 1.5, 1]), '#93c5fd'), ('kick', KICK, KB)])
save(s, 'ms-bl-q.svg')


def stairs(name, title, seq, chords, foot=None):
    """A bass line as steps: one box a beat, as high as its note, with the chord above each bar."""
    s = Pic(660, 262 if foot else 240, title)
    at, w = 0, 600 / sum(d for _, d in seq)
    for k in range(len(chords) + 1):
        s.line(30 + 4 * w * k, 30, 30 + 4 * w * k, 225, INK if k in (0, len(chords)) else '#cbd2d9', 1.8)
    for k, c in enumerate(chords):
        s.t(30 + 4 * w * (k + .5), 22, c, GREEN, 18)
    for n, d in seq:
        bar = int(at // 4)
        y = 200 - 10 * (pitch(n) - 36)
        root = n[0] == chords[bar][0]
        s.rect(30 + w * at + 1.5, y, w * d - 3, 24, RD if root else FI if n == HI[chords[bar]] and at % 2 == 0 and d == 2 else TH, INK, 1.3), s.t(30 + w * (at + d / 2), y + 18, n[0], INK, 15)
        at += d
    if foot:
        s.t(330, 252, foot, GREY, 14)
    save(s, name)


stairs('ms-bl-fifth.svg', 'Root and fifth under C, F, G and C: C G, F C, G D, C G', B_FIFTH, LOOP, 'orange: root. blue: fifth')
stairs('ms-bl-walk.svg', 'A walking bass: C C D E, F F E F, G G A B, C C G', B_WALK[:-1] + [('G2', 2)], LOOP, 'orange: root. green: the way to the next one')

s = Pic(680, 215, 'The bass of the song: C C E F, G G F G, A A A G, F F E D, C C E F, G G A G, F F E D, C G C')
for k, (bar, ch) in enumerate(zip(B_SONG, CHORDS)):
    x, y = 20 + 162 * (k % 4), 30 + 90 * (k // 4)
    s.rect(x, y, 154, 36, '#dcfce7', INK, 1.5), s.t(x + 77, y + 25, ch, INK, 19), s.t(x + 4, y - 6, str(k + 1), GREY, 12, 'start')
    a = 0
    for n, d in bar:
        s.t(x + 20 + 38 * a, y + 60, n[0], ORANGE if n[0] == ch[0] else GREEN, 20)
        a += d
s.t(340, 206, 'orange: the root of the chord. green: the other notes', GREY, 14)
save(s, 'ms-bl-song.svg')


def bass_bar(name, title, ns, labels=None, d=1, w=460):
    line_of(name, title, 'bass', ns, labels, None, d, 175 if not labels else 195, w)


bass_bar('ms-bl-x4.svg', 'Four notes on the bass staff: F, F, C and C', ['F2', 'F2', 'C3', 'C3'])
bass_bar('ms-bl-x4b.svg', 'Four notes on the bass staff: G, G, A and B', ['G2', 'G2', 'A2', 'B2'])
bass_bar('ms-bl-ans.svg', 'Answer: A, A, G and F on the bass staff', ['A2', 'A2', 'G2', 'F2'], ['A', 'A', 'G', 'F'])


# ==== lesson 15: writing a melody. The facts about our song first
def placed(bars):
    """Each note of a tune as (bar, start in the bar, note, length)."""
    return [(k, sum(d for _, d in bar[:i]), n, d) for k, bar in enumerate(bars) for i, (n, d) in enumerate(bar)]


def report(bars, chords):
    """Chord notes, chord notes that start on beat 1 or 3, how many notes start there, and the sizes of the moves in steps of the scale."""
    ev_, ns = placed(bars), [n for b in bars for n, _ in b]
    in_ = lambda k, n: n[0] in {q[0] for q in tri(chords[k])}  # noqa: E731
    strong = [(k, n) for k, a, n, _ in ev_ if a in (0, 2)]
    mv = [abs(place(a) - place(b)) for a, b in zip(ns, ns[1:])]
    return sum(in_(k, n) for k, _, n, _ in ev_), len(ev_), sum(in_(k, n) for k, n in strong), len(strong), mv.count(0), mv.count(1), sum(m > 1 for m in mv)


print('our song', report(TUNE, CHORDS))
RAIN = [[('E4', 1), ('D4', .5), ('E4', .5), ('G4', 2)], [('A4', 1), ('G4', .5), ('A4', .5), ('E4', 2)], [('F4', 1), ('E4', .5), ('F4', .5), ('A4', 2)], [('G4', 1), ('F4', .5), ('E4', .5), ('D4', 2)],
        [('E4', 1), ('D4', .5), ('E4', .5), ('G4', 2)], [('A4', 1), ('B4', .5), ('C5', .5), ('C5', 2)], [('B4', 1), ('A4', .5), ('B4', .5), ('G4', 1), ('D4', 1)], [('C4', 4)]]
print('new tune', report(RAIN, PLANS['b']), [n for b in RAIN for n, _ in b].count('C5'))
assert report(TUNE, CHORDS) == (23, 32, 16, 16, 3, 19, 9) and report(RAIN, PLANS['b']) == (22, 30, 15, 15, 1, 22, 6)
assert max((pitch(n), -k) for k, _, n, _ in placed(TUNE)) == (72, -4) and max((pitch(n), -k) for k, _, n, _ in placed(RAIN)) == (72, -5)      # the highest note: bar 5, and bar 6
for bar in RAIN:
    assert sum(d for _, d in bar) == 4
flat15 = lambda bars: [x for b in bars for x in b]  # noqa: E731
BONES = [[(n, 2) for k, a, n, _ in placed(RAIN) if k == b and a in (0, 2)] for b in range(4)]
assert BONES == [[('E4', 2), ('G4', 2)], [('A4', 2), ('E4', 2)], [('F4', 2), ('A4', 2)], [('G4', 2), ('D4', 2)]]
up_one = lambda ns: [f'{"CDEFGAB"[(place(n) + 1) % 7]}{(place(n) + 1) // 7}' for n in ns]  # noqa: E731
assert up_one(only(RAIN[0])) == only(RAIN[2]) == ['F4', 'E4', 'F4', 'A4'] and up_one(['C4', 'D4', 'E4', 'C4']) == ['D4', 'E4', 'F4', 'D4'] and up_one(['G4', 'E4', 'G4', 'C5']) == ['A4', 'F4', 'A4', 'D5']
R15 = random.Random(8)
DICE = [[(R15.choice(['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5']), d) for _, d in bar] for bar in RAIN[:4]]
print('dice tune', [only(b) for b in DICE])
MYST_T = [[('E4', 1), ('D4', .5), ('E4', .5), ('G4', 2), ('E4', 1), ('D4', .5), ('E4', .5), ('G4', 2)], [('C4', 1), ('D4', .5), ('E4', .5), ('C4', 2), ('D4', 1), ('E4', .5), ('F4', .5), ('D4', 2)],
          [('G4', 1), ('A4', .5), ('G4', .5), ('E4', 2), ('E4', .5), ('D4', .5), ('D4', 1), ('C4', 2)], [('G4', 1), ('E4', .5), ('G4', .5), ('A4', 2), ('G4', 1), ('E4', .5), ('G4', .5), ('C4', 2)]]
assert up_one(only(MYST_T[1][:4])) == only(MYST_T[1][4:]) and MYST_T[0][:4] == MYST_T[0][4:] and MYST_T[3][:3] == MYST_T[3][4:7]
PB = PLANS['b']
sounds('15', [(arrange, 'me-dice', PB[:4] * 2, flat15(DICE) + flat15(RAIN[:4])), (arrange, 'me-clash', ['C', 'C'], [('F4', 4), ('E4', 4)], None, False),
              (arrange, 'me-bones', PB[:4] * 2, flat15(BONES) + flat15(RAIN[:4])), (arrange, 'me-tune', PB, flat15(RAIN)), (arrange, 'me-band', PB, None, None, True, 2, 88, .14, 1.6, True),
              (notes, 'mystery-t', [x for m in MYST_T for x in [together(['C3', 'E3', 'G3', 'C4'], 1.5)] + gap(.5) + [(hz(pitch(n)), d * .6, .5) for n, d in m] + gap(2.4)])])


def roll(name, title, bars, chords, mark=lambda k, a, n: ORANGE, foot=None, w=640, labels=None, peak=False):
    """A tune as blocks, as high as their notes, with the chord above each bar."""
    ev_ = placed(bars)
    lo = min(pitch(n) for _, _, n, _ in ev_)
    top = max(pitch(n) for _, _, n, _ in ev_)
    y0, u = 62 + (20 if peak else 0), (w - 50) / (4 * len(bars))
    base = y0 + 13 * (top - lo) + 22
    s = Pic(w, base + 14 + (26 if foot else 0) + (22 if labels else 0), title)
    for k in range(len(bars) + 1):
        s.line(25 + 4 * u * k, 34, 25 + 4 * u * k, base + 4, INK if k in (0, len(bars)) else '#cbd2d9', 1.8)
    for k, c in enumerate(chords):
        s.t(25 + 4 * u * (k + .5), 24, c, GREEN, 18)
        if labels:
            s.t(25 + 4 * u * (k + .5), base + 22, labels[k], INK, 13)
    for k, a, n, d in ev_:
        c = mark(k, a, n)
        x, y = 25 + u * (4 * k + a), y0 + 13 * (top - pitch(n))
        s.rect(x + 1.5, y, u * d - 3, 21, c, INK, 1.2)
        if u * d > 11:
            s.t(x + u * d / 2, y + 16, n[0], INK, 14)
    if peak:
        k, a, n, d = max(ev_, key=lambda e: pitch(e[2]))
        s.t(25 + u * (4 * k + a) + 8, y0 - 10, 'the highest note', RED, 14)
    if foot:
        s.t(w / 2, base + 36 + (14 if labels else 0) - (0 if labels else 4), foot, GREY, 14)
    save(s, name)


sb = lambda k, a, n: RD if a in (0, 2) else '#bfdbfe'  # noqa: E731
roll('ms-me-song.svg', 'Bars 1 to 4 of our song. Every note on beat 1 and beat 3 is orange, and every one of them is in its chord', TUNE[:4], CHORDS[:4], sb, 'orange: starts on beat 1 or 3')
roll('ms-me-bones.svg', 'The bones of the new tune: E G over C, A E over A minor, F A over F, G D over G', BONES, PB[:4], lambda *_: RD, 'only beats 1 and 3, only notes of the chord')
roll('ms-me-fill.svg', 'The same four bars with the gaps filled by neighbour notes', RAIN[:4], PB[:4], sb, 'orange: the bones. blue: the notes between them')
roll('ms-me-x1.svg', 'Example 1: over C the notes E and G, over A minor the notes A and E', BONES[:2], PB[:2], lambda *_: RD, w=520)
roll('ms-me-x2.svg', 'Example 2: E, D, E, G over C, and A, G, A, E over A minor', RAIN[:2], PB[:2], sb, w=520)
roll('ms-me-plan.svg', 'The new tune, eight bars. The highest note, C, comes in bar 6, and the last note is C, home', RAIN, PB, lambda k, a, n: {0: RD, 1: RD, 2: RD, 4: RD}.get(k, '#fca5a5' if k == 5 else '#bbf7d0' if k == 7 else '#bfdbfe'), 'orange: the idea and its changes', labels=['idea', 'changed', 'one step up', 'stop, open', 'idea again', 'climb', 'way back', 'home'], peak=True)
roll('ms-me-q1.svg', 'A tune over C, F, G and C', [[('E4', 2), ('C4', 2)], [('F4', 2), ('A4', 2)], [('A4', 2), ('G4', 2)], [('E4', 2), ('C4', 2)]], ['C', 'F', 'G', 'C'], lambda *_: '#e2e8f0')
roll('ms-me-ans.svg', 'Answer: C on beat 1 and A on beat 3 over F, then B and G over G, with neighbours between them', [[('C5', 1), ('B4', 1), ('A4', 2)], [('B4', 1), ('A4', 1), ('G4', 2)]], ['F', 'G'], sb, w=520)

s = Pic(640, 265, 'The idea E D E G, and below it the same shape one step higher: F E F A')
for y, seq, ch, lab in ((90, RAIN[0], 'C', 'the idea'), (215, RAIN[2], 'F', 'one step up')):
    st = Staff(s, 20, y, 480)
    st.note(120, seq[0][0], 1, ORANGE), st.pair(210, seq[1][0], 260, seq[2][0]), st.note(370, seq[3][0], 2, ORANGE)
    for x, (n, _) in zip((120, 210, 260, 370), seq):
        s.t(x, y + 38, n[0], INK, 17)
    s.t(512, y - 36, lab, INK, 16, 'start'), s.t(512, y - 10, f'over {ch}', GREEN, 16, 'start')
save(s, 'ms-me-x3.svg')
s = Pic(640, 165, 'Example 4: over the chord G, the notes C and A. One step down from them are B and G, which are in the chord')
for x, seq, c, lab in ((20, ['C5', 'A4'], RED, 'before'), (340, ['B4', 'G4'], GREEN, 'after')):
    st = Staff(s, x, 95, 280)
    for i, n in enumerate(seq):
        st.note(x + 120 + 90 * i, n, 2, c), s.t(x + 120 + 90 * i, 146, n[0], c, 18)
    s.t(x + 20, 146, lab, GREY, 15, 'start')
save(s, 'ms-me-x4.svg')
s = Pic(640, 170, 'Three roads across a river: only stones to step on, only long jumps, and mostly steps with one jump')
for j, (h, c, lab) in enumerate((([0, 1, 2, 3, 4, 5, 6], '#bfdbfe', 'only steps'), ([0, 5, 1, 6, 0, 4, 2], '#fca5a5', 'only jumps'), ([2, 3, 4, 3, 7, 6, 5], '#86efac', 'steps and one jump'))):
    for i, v in enumerate(h):
        s.rect(20 + 210 * j + 27 * i, 118 - 12 * v, 24, 13, c, INK, 1.2)
    s.t(20 + 210 * j + 94, 155, lab, INK, 15)
save(s, 'ms-me-moves.svg')
s = Pic(640, 500, 'The new tune on the staff, two bars in each row, with its chords above: C, A minor, F, G, and C, A minor, G, C')
for r in range(4):
    y = 92 + 121 * r
    st = Staff(s, 15, y, 610, bars=(355,))
    s.t(24, y - 62, str(2 * r + 1), GREY, 13)
    for k in (0, 1):
        bar, x0 = RAIN[2 * r + k], 105 + 270 * k
        s.t(x0 + 218, y - 62, PB[2 * r + k], GREEN, 18)
        a, i = 0, 0
        while i < len(bar):
            n, d = bar[i]
            x = x0 + 64 * a
            if d == .5 and bar[i + 1][1] == .5 and max(place(n), place(bar[i + 1][0])) < place('B4'):
                st.pair(x, n, x + 32, bar[i + 1][0])
                a, i = a + 1, i + 2
                continue
            st.note(x if d < 4 else x0 + 84, n, d)
            a, i = a + d, i + 1
save(s, 'ms-me-staff.svg')
