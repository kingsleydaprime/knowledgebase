"""Pictures and sounds for the music subject, lessons 00 to 02. Every sound is made here, with no recordings.
Run from the vault root: python3 scripts/diagrams/music_subject.py   (needs ffmpeg; add --pictures to skip the sounds)"""
import array
import math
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
}
total = lambda r: sum(abs(d) for d in r)  # noqa: E731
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


if '--pictures' not in sys.argv:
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
