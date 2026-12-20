"""Draw the pictures for the SSG 434 embedded-systems lessons, and check every number in them.

    python3 scripts/diagrams/embedded_ssg434.py      # run from the vault root

The lessons are embedded/01, 02, 02a (the PIC18 and the 8051), 10, 11, 12, 12a (the character LCD), 13, 15, 17,
20, 21, 22, 23 and 29, plus embedded/ssg-434-question-bank. The checks recompute the timer preloads and control
words, the Intel HEX checksum, the bit masks, the seven-segment codes, the LCD addresses, the ADC and DAC
conversions, the INTCON values, the super-loop timing, the rate-monotonic and EDF tests (by simulating the
schedules) and the memory-map sizes. Output: embedded/images/ssg434-*.svg.
"""
import math
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402

OUT = os.path.join('embedded', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
TEAL = '#0e7490'
Svg.subscripts = False


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1, abs(b))


# ================================================================ 13 timers

T0PS = {2: 0b000, 4: 0b001, 8: 0b010, 16: 0b011, 32: 0b100, 64: 0b101, 128: 0b110, 256: 0b111}


def t0con(on=1, eight_bit=1, t0cs=0, t0se=0, psa=0, prescale=256):
    """PIC18 T0CON: TMR0ON T08BIT T0CS T0SE PSA T0PS2:T0PS0 (PSA = 0 means the prescaler is used)."""
    return on << 7 | eight_bit << 6 | t0cs << 5 | t0se << 4 | psa << 3 | T0PS[prescale]


def overflow_time(fosc, prescale, preload, bits):
    return (4 / fosc) * prescale * (2 ** bits - preload)


def preload_for(fosc, prescale, t, bits):
    ticks = t / ((4 / fosc) * prescale)
    assert close(ticks, round(ticks)), ticks
    return 2 ** bits - round(ticks)


def check_timers():
    # Example 1: 8 MHz, 1:256, preload 0, 8-bit -> 32.768 ms (the class-note example)
    assert close(4 / 8e6, 0.5e-6)
    assert close(overflow_time(8e6, 256, 0, 8), 32.768e-3)
    assert t0con(eight_bit=1, prescale=256) == 0xC7
    # Example 2: a 1 ms tick, 4 MHz, 8-bit, 1:4 -> 250 counts, preload 6
    assert preload_for(4e6, 4, 1e-3, 8) == 6
    assert t0con(eight_bit=1, prescale=4) == 0xC1
    # Example 3: 100 ms, 8 MHz, 16-bit, 1:4 -> 50 000 counts, preload 15 536 = 0x3CB0
    p = preload_for(8e6, 4, 0.1, 16)
    assert p == 15536 == 0x3CB0 and (p >> 8, p & 0xFF) == (0x3C, 0xB0)
    assert t0con(eight_bit=0, prescale=4) == 0x81
    # Example 4: 1 s, 8 MHz, 16-bit: 1:256 gives 7812.5 counts (not whole); 1:128 gives 15 625, preload 0xC2F7
    assert close(1 / (0.5e-6 * 256), 7812.5)
    p = preload_for(8e6, 128, 1.0, 16)
    assert p == 49911 == 0xC2F7
    assert t0con(eight_bit=0, prescale=128) == 0x86
    # the longest Timer0 interval at 8 MHz: 16-bit, 1:256, preload 0
    assert close(overflow_time(8e6, 256, 0, 16), 8.388608)
    # Timer1 from a 32.768 kHz watch crystal (counts the crystal directly, no /4): 65536 counts = 2 s, 0x8000 -> 1 s
    assert close(65536 / 32768, 2.0) and close((65536 - 0x8000) / 32768, 1.0)
    # Timer2 PWM: period = (PR2 + 1) * 4 * Tosc * prescale; 8 MHz, PR2 = 124, 1:4 -> 250 us, 4 kHz
    per = (124 + 1) * 4 * (1 / 8e6) * 4
    assert close(per, 250e-6) and close(1 / per, 4000)
    # software delay: a 4-cycle loop at 8 MHz takes 2 us, so 1 ms is 500 passes; the same code at 4 MHz takes 2 ms
    assert close(4 * 4 / 8e6, 2e-6) and close(1e-3 / 2e-6, 500) and close(500 * 4 * 4 / 4e6, 2e-3)


# ================================================================ 10 the Intel HEX record

def hex_record(addr, rtype, data):
    body = [len(data), addr >> 8, addr & 0xFF, rtype] + list(data)
    cs = (-sum(body)) & 0xFF
    return ':' + ''.join(f'{b:02X}' for b in body + [cs]), cs


def check_hex():
    # PIC18 GOTO 0x0200: word address k = 0x100; words 0xEF00 (1110 1111 k7..k0) and 0xF001 (1111 k19..k8),
    # stored low byte first: 00 EF 01 F0
    k = 0x200 // 2
    w1, w2 = 0xEF00 | (k & 0xFF), 0xF000 | (k >> 8)
    assert (w1, w2) == (0xEF00, 0xF001)
    data = [w1 & 0xFF, w1 >> 8, w2 & 0xFF, w2 >> 8]
    rec, cs = hex_record(0x0000, 0x00, data)
    assert sum([4, 0, 0, 0] + data) == 0x1E4
    assert rec == ':0400000000EF01F01C' and cs == 0x1C
    # the check a programmer makes: every byte of the record, checksum included, adds to 0 mod 256
    assert sum(bytes.fromhex(rec[1:])) % 256 == 0
    assert hex_record(0, 0x01, [])[0] == ':00000001FF'
    # the Your-turn record
    rec2 = ':02001000FF00EF'
    assert sum(bytes.fromhex(rec2[1:])) % 256 == 0
    assert hex_record(0x0010, 0x00, [0xFF, 0x00])[0] == rec2


# ================================================================ 11 bits and masks

def check_bits():
    portb = 0x5A                       # 0101 1010
    assert portb | (1 << 0) == 0x5B    # set bit 0
    assert portb & ~(1 << 6) & 0xFF == 0x1A    # clear bit 6
    assert portb ^ (1 << 3) == 0x52    # toggle bit 3
    assert (portb >> 4) & 1 == 1 and (portb >> 2) & 1 == 0   # test bits 4 and 2
    assert 0xFF & ~(1 << 3) == 0xF7 == 0b11110111   # TRISB with only RB3 an output
    assert 0x0F == 0b00001111
    # 8051 SFR addresses of the ports (bit-addressable: the address ends in 0 or 8)
    for name, a in (('P0', 0x80), ('P1', 0x90), ('P2', 0xA0), ('P3', 0xB0)):
        assert a % 8 == 0
    # Your turn: TRISD for RD0-RD3 outputs, RD4-RD7 inputs
    assert 0b11110000 == 0xF0


# ================================================================ 12 seven segments and debouncing

SEG = {0: 'abcdef', 1: 'bc', 2: 'abdeg', 3: 'abcdg', 4: 'bcfg', 5: 'acdfg', 6: 'acdefg', 7: 'abc', 8: 'abcdefg',
       9: 'abcdfg'}


def seg_code(d):
    return sum(1 << 'abcdefg'.index(c) for c in SEG[d])


def check_display():
    codes = [seg_code(d) for d in range(10)]
    assert codes == [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F]
    assert (~seg_code(5)) & 0x7F == 0x12     # common anode: a segment lights on a 0
    # four digits, each refreshed at 50 Hz -> 200 Hz switching, 5 ms per digit
    assert close(1 / (4 * 50), 5e-3)
    assert 4 * 8 == 32 and 8 + 4 == 12      # pins without and with multiplexing (7 segments + dot)
    # debounce: sample every 5 ms, accept after 4 equal samples = 20 ms
    assert 4 * 5 == 20
    # Your turn: 6 digits at 60 Hz each
    assert close(1 / (6 * 60), 1 / 360) and round(1e3 / 360, 2) == 2.78


def check_lcd():
    assert 0x80 + 0x00 == 0x80 and 0xC0 == 0x80 | 0x40
    assert 0x80 | (0x40 + 5) == 0xC5                     # line 2, sixth character
    assert (ord('H') >> 4, ord('H') & 0xF) == (0x4, 0x8)
    assert (ord('5') >> 4, ord('5') & 0xF) == (0x3, 0x5)
    assert 0x80 | 3 == 0x83                              # Your turn: line 1, fourth character
    # function set 4-bit, 2 lines, 5x8: 0010 1000
    assert 0b00101000 == 0x28 and 0b00111000 == 0x38


# ================================================================ 15 interrupts

def check_interrupts():
    GIE, PEIE, TMR0IE, INT0IE, RBIE, TMR0IF, INT0IF, RBIF = 7, 6, 5, 4, 3, 2, 1, 0
    assert 1 << GIE | 1 << TMR0IE == 0xA0
    assert 1 << GIE | 1 << TMR0IE | 1 << INT0IE == 0xB0
    assert 1 << GIE | 1 << PEIE == 0xC0
    # polling a button once per 50 ms loop: the press waits up to 50 ms; an interrupt answers in microseconds
    # PIC18 latency is about 3 to 4 instruction cycles: 2 us at 8 MHz at most
    assert close(4 * 0.5e-6, 2e-6)


# ================================================================ 17 ADC and DAC

def adc_volts(code, vref=5.0, n=10):
    return code * vref / (2 ** n - 1)


def check_adc():
    assert close(5 / 1023, 4.887585532746823e-3)
    assert round(adc_volts(512), 3) == 2.502
    assert round(adc_volts(62), 4) == 0.3030 and round(adc_volts(62) / 0.010, 1) == 30.3   # LM35, 10 mV per degree
    assert round(3.3 * 1023 / 5) == 675
    assert round(adc_volts(1023), 3) == 5.0
    assert (0x3 << 8) + 0xFF == 1023 and (0x2 << 8) + 0x00 == 512     # ADRESH:ADRESL right-justified
    # T_AD: PIC18F452 needs T_AD >= 1.6 us. 8 MHz: Fosc/8 -> 1 us (too short), Fosc/16 -> 2 us (fine)
    tosc = 1 / 8e6
    assert close(8 * tosc, 1e-6) and close(16 * tosc, 2e-6)
    assert 8 * tosc < 1.6e-6 <= 16 * tosc
    assert close(12 * 2e-6, 24e-6)            # one conversion is 12 T_AD
    # ADCON0 = 0x41: ADCS1:0 = 01, CHS = 000, ADON = 1; ADCON1 = 0xC0: ADFM = 1, ADCS2 = 1 -> 101 = Fosc/16
    a0, a1 = 0x41, 0xC0
    assert (a1 >> 6 & 1, a0 >> 7 & 1, a0 >> 6 & 1) == (1, 0, 1) and a0 & 1 == 1 and a1 >> 7 == 1
    assert (0x41 & 0xC5) | (3 << 3) == 0x59    # select channel 3
    # 8-bit DAC
    assert close(128 * 5 / 256, 2.5) and close(64 * 5 / 256, 1.25)
    # Your turn: 10-bit, 3.3 V reference, reading 310
    assert round(310 * 3.3 / 1023, 3) == 1.0


# ================================================================ 21 the super loop

def check_super_loop():
    tasks = [1, 2, 1, 6]    # read dial, read sensor, control boiler, update display (ms)
    assert sum(tasks) == 10
    # an event that happens just after its check waits a whole loop before it is seen
    assert sum(tasks) == 10


# ================================================================ 22 scheduling

def rm_bound(n):
    return n * (2 ** (1 / n) - 1)


def simulate(tasks, policy, horizon):
    """tasks: list of (C, T) with deadline = period. Returns (timeline, misses). policy 'rm' or 'edf'."""
    rem = [0] * len(tasks)
    dl = [0] * len(tasks)
    line, misses = [], []
    for t in range(horizon):
        for i, (c, p) in enumerate(tasks):
            if t % p == 0:
                if rem[i] > 0:
                    misses.append((i, t))
                rem[i], dl[i] = c, t + p
        ready = [i for i in range(len(tasks)) if rem[i] > 0]
        if not ready:
            line.append(None)
            continue
        if policy == 'rm':
            run = min(ready, key=lambda i: (tasks[i][1], i))
        else:
            run = min(ready, key=lambda i: (dl[i], i))
        rem[run] -= 1
        line.append(run)
    return line, misses


SET_A = [(1, 4), (2, 6), (2, 12)]
SET_B = [(1, 4), (2, 5), (2, 6)]


def check_scheduling():
    assert round(rm_bound(1), 4) == 1.0 and round(rm_bound(2), 4) == 0.8284 and round(rm_bound(3), 4) == 0.7798
    assert round(math.log(2), 3) == 0.693
    ua = sum(Fraction(c, p) for c, p in SET_A)
    assert ua == Fraction(3, 4)
    line, miss = simulate(SET_A, 'rm', 12)
    assert not miss and simulate(SET_A, 'rm', 120)[1] == []
    assert line == [0, 1, 1, 2, 0, 2, 1, 1, 0, None, None, None]
    ub = sum(Fraction(c, p) for c, p in SET_B)
    assert ub == Fraction(59, 60) and round(float(ub), 3) == 0.983
    assert float(ub) > rm_bound(3)
    _, miss_rm = simulate(SET_B, 'rm', 60)
    _, miss_edf = simulate(SET_B, 'edf', 600)
    assert miss_rm and not miss_edf
    assert miss_rm[0] == (2, 6)          # under RM the 6 ms task misses its first deadline
    # Your turn: (1, 5), (1, 10), (3, 15): U = 0.2 + 0.1 + 0.2 = 0.5 <= 0.7798
    assert sum(Fraction(c, p) for c, p in [(1, 5), (1, 10), (3, 15)]) == Fraction(1, 2)
    return line


def check_memory():
    assert 0x7FFF + 1 == 32 * 1024                       # PIC18F452 program flash
    assert 0x5FF + 1 == 1536 == 6 * 256                  # GPR RAM, banks 0-5
    assert 0xFFF - 0xF80 + 1 == 128                      # SFRs
    assert 0x0FFF + 1 == 4096 and 0x7F + 1 == 128        # 8051: 4 KB ROM, 128 B RAM
    assert 0x1F + 1 == 32 and 0x2F - 0x20 + 1 == 16 and 16 * 8 == 128   # register banks, bit-addressable bits
    # Your turn: 64 KB of flash needs 16 address bits
    assert 2 ** 16 == 64 * 1024


def check_lesson_extras():
    # 02a: 20 MHz crystal -> 0.2 us; a 5-cycle loop -> 1 us a pass, 1000 passes a millisecond; 4 MHz -> 1 us
    assert close(4 / 20e6, 0.2e-6) and close(5 * 0.2e-6, 1e-6) and close(1e-3 / 1e-6, 1000)
    assert close(4 / 4e6, 1e-6)
    # 11: LATC = 0x3C, clear bit 2 -> 0x38
    assert 0x3C & ~(1 << 2) & 0xFF == 0x38
    # 12: LED resistor (5 - 2) / 10 mA = 300 ohm; six digits need 8 + 6 = 14 pins instead of 48
    assert close((5 - 2) / 0.010, 300) and 8 + 6 == 14 and 6 * 8 == 48
    # 13 Your turn: 10 ms at 8 MHz has no whole 8-bit setting; 16-bit at 1:8 gives 2500 counts, preload 0xF63C
    for p in T0PS:
        c = 1e-2 / (0.5e-6 * p)
        assert c > 256 or not close(c, round(c))
    assert close(1e-2 / (0.5e-6 * 8), 2500) and 65536 - 2500 == 63036 == 0xF63C
    assert close(1e-2 / (0.5e-6 * 128), 156.25) and close(1e-2 / (0.5e-6 * 256), 78.125)
    # 15 Your turn: GIE | RBIE = 0x88
    assert 1 << 7 | 1 << 3 == 0x88
    # 17: 8-bit step 19.6 mV, 12-bit 1.22 mV; LM35 reading 82 -> 40.1 C; 25 C -> 51
    assert round(5 / 255 * 1e3, 1) == 19.6 and round(5 / 4095 * 1e3, 2) == 1.22
    assert round(adc_volts(82) / 0.010, 1) == 40.1 and round(0.25 * 1023 / 5) == 51
    # 21 Your turn: a 40 ms loop cannot meet a 20 ms cut-out
    assert 40 > 20
    # 22: worked example 2 under RM, T3 has run 1 ms of its 2 when its deadline comes at 6 ms
    line, _ = simulate(SET_B, 'rm', 6)
    assert line.count(2) == 1
    # 23: EEPROM written every second lasts 1e6 s = 11.6 days; RAM budget 400 + 300 + 100 = 800 of 1536
    assert round(1e6 / 86400, 1) == 11.6 and 200 * 2 + 300 + 100 == 800 and 1536 - 800 == 736 and 1000 * 2 > 1536


def check_all():
    check_lesson_extras()
    check_timers()
    check_hex()
    check_bits()
    check_display()
    check_lcd()
    check_interrupts()
    check_adc()
    check_super_loop()
    check_memory()
    return check_scheduling()


# ================================================================ drawing helpers

def arrowhead(s, x2, y2, ang, col=INK, w=2, size=9):
    for d in (0.42, -0.42):
        s.line(x2, y2, x2 - size * math.cos(ang + d), y2 - size * math.sin(ang + d), color=col, width=w)


def arrow(s, x1, y1, x2, y2, col=INK, w=2):
    s.line(x1, y1, x2, y2, color=col, width=w)
    arrowhead(s, x2, y2, math.atan2(y2 - y1, x2 - x1), col, w)


def box(s, x, y, w, h, title, col=BLUE, sub=None, size=13, sub_size=11):
    s.rect(x, y, w, h, col, opacity=0.13, stroke=col, width=1.5)
    if sub is None:
        s.text(x + w / 2, y + h / 2 + 5, title, size=size, weight='bold')
        return
    lines = sub if isinstance(sub, list) else [sub]
    top = y + h / 2 - 8 * len(lines)
    s.text(x + w / 2, top, title, size=size, weight='bold')
    for i, line in enumerate(lines):
        s.text(x + w / 2, top + 18 + 15 * i, line, size=sub_size, color=GREY)


def caption(s, y, text):
    s.text(s.w / 2, y, text, size=12, color=GREY)


# ================================================================ pictures

def draw_block():
    s = Svg(760, 330, 'Inside an embedded system: sensors feed an input interface, the processor runs firmware '
                      'from memory, and an output interface drives actuators; power, clock, reset and a watchdog '
                      'keep it running')
    xs = [20, 160, 310, 470, 620]
    items = [('Sensors', ['temperature,', 'switch, dial'], ORANGE), ('Input', ['ADC, GPIO,', 'timers'], GREEN),
             ('Processor', ['MCU / MPU / DSP', 'runs firmware'], BLUE), ('Output', ['DAC, PWM,', 'drivers'], GREEN),
             ('Actuators', ['motor, relay,', 'display'], ORANGE)]
    ws = [120, 130, 140, 130, 120]
    for x, w, (t, sub, c) in zip(xs, ws, items):
        box(s, x, 60, w, 80, t, c, sub)
    for (x, w), nx in zip(zip(xs, ws), xs[1:]):
        arrow(s, x + w, 100, nx - 2, 100)
    box(s, 310, 175, 140, 60, 'Memory', PURPLE, ['Flash: program', 'RAM: variables'])
    arrow(s, 380, 175, 380, 142, PURPLE)
    arrow(s, 390, 142, 390, 175, PURPLE)
    box(s, 160, 260, 440, 44, 'Power supply · clock (crystal) · reset circuit · watchdog timer', GREY)
    box(s, 620, 175, 120, 60, 'Comms', TEAL, ['UART, SPI, I²C,', 'CAN, USB'])
    s.path('M 440 140 L 440 152 L 680 152 L 680 173', TEAL, width=1.6, dash='5 4')
    caption(s, 28, 'Input → process → output, one dedicated job, forever')
    s.save('ssg434-block.svg', OUT)


def draw_mpu_mcu():
    s = Svg(760, 320, 'A microprocessor needs external RAM, ROM and I/O chips on its buses; a microcontroller '
                      'puts the CPU, memory, I/O and timers on one chip')
    s.text(190, 30, 'Microprocessor system', size=14, weight='bold')
    box(s, 30, 60, 110, 70, 'CPU', BLUE, ['the only thing', 'on the chip'])
    for i, (t, c) in enumerate([('ROM', PURPLE), ('RAM', PURPLE), ('I/O chip', GREEN), ('Timer chip', ORANGE)]):
        box(s, 200 + (i % 2) * 120, 60 + (i // 2) * 110, 100, 60, t, c)
    s.line(140, 150, 430, 150, color=INK, width=4)
    s.text(285, 252, 'joined by the address, data and control buses', size=11, color=GREY)
    s.line(85, 130, 85, 150, width=3)
    for x in (250, 370):
        s.line(x, 120, x, 150, width=3)
        s.line(x, 150, x, 170, width=3)
    s.text(190, 290, 'more chips, more speed and memory, more cost', size=12, color=GREY)
    s.text(590, 30, 'Microcontroller', size=14, weight='bold')
    s.rect(470, 50, 250, 210, BLUE, opacity=0.06, stroke=BLUE, width=2)
    s.text(595, 72, 'one chip', size=12, color=BLUE, weight='bold')
    for i, (t, c) in enumerate([('CPU', BLUE), ('Flash', PURPLE), ('RAM', PURPLE), ('GPIO', GREEN),
                                ('Timers', ORANGE), ('ADC, UART', TEAL)]):
        box(s, 485 + (i % 2) * 120, 85 + (i // 2) * 56, 105, 44, t, c)
    s.text(595, 290, 'few parts, low cost and power, made for control', size=12, color=GREY)
    s.save('ssg434-mpu-mcu.svg', OUT)


def draw_harvard():
    s = Svg(760, 260, 'Von Neumann: one memory and one bus for instructions and data. Harvard: separate '
                      'program and data memories on separate buses, so both can be read at once')
    s.text(190, 30, 'Von Neumann', size=14, weight='bold')
    box(s, 40, 90, 110, 70, 'CPU', BLUE)
    box(s, 240, 80, 120, 90, 'Memory', PURPLE, ['instructions', 'and data'])
    arrow(s, 150, 125, 238, 125)
    arrow(s, 238, 125, 152, 125)
    s.text(195, 115, 'one bus', size=11, color=GREY)
    s.text(190, 215, 'fetch and data access take turns', size=12, color=GREY)
    s.text(190, 235, '(x86 PCs, ARM Cortex-M0)', size=11, color=GREY)
    s.text(570, 30, 'Harvard', size=14, weight='bold')
    box(s, 420, 90, 110, 70, 'CPU', BLUE)
    box(s, 620, 50, 120, 60, 'Program', PURPLE, ['Flash'])
    box(s, 620, 140, 120, 60, 'Data', GREEN, ['RAM'])
    arrow(s, 618, 80, 532, 110, PURPLE)
    arrow(s, 532, 140, 618, 170, GREEN)
    arrow(s, 618, 170, 532, 140, GREEN)
    s.text(570, 75, 'instruction bus', size=11, color=PURPLE)
    s.text(570, 185, 'data bus', size=11, color=GREEN)
    s.text(580, 235, 'fetch the next instruction while using data (PIC, AVR, 8051)', size=12, color=GREY)
    s.save('ssg434-harvard.svg', OUT)


def draw_pic18():
    s = Svg(760, 400, 'Block diagram of the PIC18F452: the CPU with its W register and ALU, 32 KB program Flash, '
                      '1536 bytes of data RAM holding the GPRs and SFRs, 256 bytes of EEPROM, a 31-level stack, '
                      'ports A to E and the peripherals')
    s.rect(20, 40, 720, 330, BLUE, opacity=0.04, stroke=BLUE, width=2)
    s.text(380, 30, 'PIC18F452 (one chip)', size=14, weight='bold')
    box(s, 40, 60, 170, 90, 'Program Flash', PURPLE, ['32 KB, holds the code', 'read by the PC'])
    box(s, 40, 170, 170, 60, 'Stack', GREY, ['31 return addresses'])
    box(s, 250, 60, 200, 170, 'CPU', BLUE, ['W register (accumulator)', 'ALU, control unit',
                                            'program counter', '4 clocks per instruction'])
    box(s, 490, 60, 230, 90, 'Data RAM', GREEN, ['1536 bytes: GPRs (variables)', '+ SFRs (control registers)'])
    box(s, 490, 170, 230, 60, 'EEPROM', PURPLE, ['256 bytes, kept without power'])
    arrow(s, 210, 105, 248, 105, PURPLE)
    arrow(s, 450, 105, 488, 105, GREEN)
    arrow(s, 488, 120, 452, 120, GREEN)
    s.text(229, 95, 'instr.', size=10, color=PURPLE)
    s.text(469, 95, 'data', size=10, color=GREEN)
    s.line(40, 265, 720, 265, color=INK, width=4)
    s.text(380, 258, 'internal data bus: every peripheral is controlled through its SFRs', size=11, color=GREY)
    per = [('Ports A–E', 'TRIS, PORT, LAT'), ('Timers 0–3', 'T0CON…'), ('10-bit ADC', '8 channels'),
           ('USART', 'TX, RX'), ('MSSP', 'SPI, I²C'), ('CCP', 'capture, PWM'), ('WDT, osc', 'reset, sleep')]
    for i, (t, sub) in enumerate(per):
        x = 40 + i * 97
        box(s, x, 285, 90, 60, t, ORANGE, [sub], size=12, sub_size=10)
        s.line(x + 45, 265, x + 45, 285, width=2)
    s.save('ssg434-pic18.svg', OUT)


def draw_toolchain():
    s = Svg(760, 300, 'From source to chip: the compiler or assembler makes object files, the linker joins them '
                      'with libraries using the linker script, the result is a HEX file, and a programmer writes it '
                      'into the chip\'s Flash')
    steps = [('Source', ['main.c, isr.asm'], BLUE), ('Compile /', ['assemble (XC8)'], PURPLE),
             ('Object files', ['.o (ELF/COFF)'], GREEN), ('Link', ['+ libraries,', 'linker script'], PURPLE),
             ('HEX file', ['.hex (+ .elf', 'for the debugger)'], GREEN), ('Program', ['PICkit/ICD', 'via IPE'], ORANGE)]
    x = 15
    for i, (t, sub, c) in enumerate(steps):
        box(s, x, 90, 112, 80, t, c, sub)
        if i < len(steps) - 1:
            arrow(s, x + 112, 130, x + 123, 130)
        x += 124
    s.rect(15, 55, 608, 22, BLUE, opacity=0.1, stroke=BLUE)
    s.text(319, 71, 'MPLAB X IDE: write, build and debug in one window', size=12, color=BLUE, weight='bold')
    s.rect(635, 180, 112, 22, ORANGE, opacity=0.1, stroke=ORANGE)
    s.text(691, 196, 'IPE: program only', size=11, color=ORANGE, weight='bold')
    s.rect(15, 215, 732, 50, GREY, opacity=0.08, stroke=GREY)
    s.text(381, 236, 'Debug: simulator first (no hardware), then the in-circuit debugger on the real chip:', size=12)
    s.text(381, 254, 'breakpoints, stepping, watch windows, stopwatch', size=12, color=GREY)
    s.save('ssg434-toolchain.svg', OUT)


def draw_hex():
    rec = ':0400000000EF01F01C'
    s = Svg(760, 220, 'One Intel HEX record split into its fields: start colon, byte count 04, address 0000, '
                      'record type 00 for data, four data bytes 00 EF 01 F0, and checksum 1C')
    fields = [(':', 'start', GREY), ('04', 'byte count', BLUE), ('0000', 'address', PURPLE),
              ('00', 'type (00 data)', ORANGE), ('00EF01F0', 'data', GREEN), ('1C', 'checksum', RED)]
    x = 60
    cw = 30
    for txt, lab, c in fields:
        w = cw * len(txt)
        s.rect(x, 50, w, 50, c, opacity=0.15, stroke=c, width=1.5)
        for j, ch in enumerate(txt):
            s.text(x + cw * j + cw / 2, 84, ch, size=22, weight='bold')
        s.text(x + w / 2, 125, lab, size=12, color=c, weight='bold')
        x += w + 6
    assert rec == ''.join(f[0] for f in fields)
    s.text(380, 170, 'Checksum: add 04 + 00 + 00 + 00 + 00 + EF + 01 + F0 = 1E4; keep E4; 100 − E4 = 1C', size=13)
    s.text(380, 196, 'Check: every byte of the record, checksum included, adds to 00 (mod 100 hex)', size=12,
           color=GREY)
    s.save('ssg434-hex.svg', OUT)


def draw_bits():
    s = Svg(760, 300, 'A register is eight bits numbered 7 to 0. Starting from PORTB = 0x5A: OR with a mask sets a '
                      'bit, AND with an inverted mask clears it, XOR toggles it')
    rows = [('PORTB', 0x5A, None, INK), ('|= 1<<0', 0x5B, 0, GREEN), ('&= ~(1<<6)', 0x1A, 6, RED),
            ('^= 1<<3', 0x52, 3, ORANGE)]
    x0, cw = 250, 48
    for b in range(8):
        s.text(x0 + cw * (7 - b) + cw / 2, 40, f'bit {b}', size=11, color=GREY)
    for r, (lab, val, bit, c) in enumerate(rows):
        y = 55 + r * 55
        s.text(x0 - 20, y + 30, lab, size=14, anchor='end', weight='bold', color=c)
        for b in range(8):
            v = (val >> b) & 1
            hit = bit == b
            s.rect(x0 + cw * (7 - b), y, cw - 4, 42, c if hit else BLUE, opacity=0.3 if hit else 0.08,
                   stroke=c if hit else BLUE)
            s.text(x0 + cw * (7 - b) + cw / 2 - 2, y + 28, v, size=18, weight='bold')
        s.text(x0 + cw * 8 + 20, y + 28, f'0x{val:02X}', size=15, anchor='start', weight='bold', color=c)
    s.text(380, 285, 'Each row starts from the original 0x5A: set bit 0, clear bit 6, toggle bit 3', size=12,
           color=GREY)
    s.save('ssg434-bits.svg', OUT)


def draw_debounce():
    s = Svg(760, 260, 'A pressed button bounces: the raw signal flips several times for a few milliseconds. '
                      'Sampling every 5 ms and accepting a change only after four equal samples gives one clean edge '
                      '20 ms later')
    x0, xs = 80, 26      # 1 ms = 26 px? no: 1 ms = 13 px
    ms = 13

    def X(t):
        return x0 + t * ms

    raw = [(0, 1), (10, 0), (11, 1), (12, 0), (13.5, 1), (14, 0), (14.6, 1), (16.4, 0)]
    pts, lev = [], 1
    y_hi, y_lo = 60, 110
    prev_t, prev = 0, 1
    path = f'M {X(0)} {y_hi}'
    for t, v in raw[1:]:
        path += f' L {X(t)} {y_hi if prev else y_lo} L {X(t)} {y_hi if v else y_lo}'
        prev = v
    path += f' L {X(48)} {y_lo}'
    s.path(path, RED, width=2.2)
    s.text(x0 - 10, 90, 'raw pin', size=12, anchor='end', color=RED, weight='bold')
    s.text(X(13), 50, 'bounce (≈ 7 ms)', size=11, color=RED)
    # samples every 5 ms; a change is accepted after four equal samples in a row
    run, accepted = 0, None
    for t in range(0, 50, 5):
        val = [v for tt, v in raw if tt <= t][-1]
        run = run + 1 if val == 0 else 0
        if run == 4 and accepted is None:
            accepted = t
    assert accepted == 35
    for t in range(0, 50, 5):
        val = 1
        for tt, v in raw:
            if tt <= t:
                val = v
        s.circle(X(t), y_hi if val else y_lo, 4, INK)
        s.line(X(t), 125, X(t), 132, color=GREY)
        s.text(X(t), 146, t, size=10, color=GREY)
    s.text(X(48) + 10, 146, 'ms', size=10, color=GREY, anchor='start')
    # debounced output: samples at 20,25,30,35 low -> accepted at 35
    y2h, y2l = 175, 220
    s.path(f'M {X(0)} {y2h} L {X(35)} {y2h} L {X(35)} {y2l} L {X(48)} {y2l}', GREEN, width=2.6)
    s.text(x0 - 10, 200, 'debounced', size=12, anchor='end', color=GREEN, weight='bold')
    s.text(X(48), 245, 'four low samples in a row (20, 25, 30, 35 ms): one press', size=11, color=GREEN,
           anchor='end')
    del xs, pts, lev, prev_t
    s.save('ssg434-debounce.svg', OUT)


def draw_sevenseg():
    s = Svg(760, 300, 'Multiplexing four seven-segment digits: the segment lines are shared, and the digit '
                      'enables turn on one digit at a time for 5 ms each, so every digit is refreshed 50 times a second')
    # one digit drawn with segment letters
    ox, oy, L = 70, 60, 60

    def seg(x1, y1, x2, y2, lab, lx, ly):
        s.line(x1, y1, x2, y2, color=RED, width=8)
        s.text(lx, ly, lab, size=12, weight='bold')

    seg(ox, oy, ox + L, oy, 'a', ox + L / 2, oy - 8)
    seg(ox + L, oy, ox + L, oy + L, 'b', ox + L + 14, oy + L / 2)
    seg(ox + L, oy + L, ox + L, oy + 2 * L, 'c', ox + L + 14, oy + 1.5 * L)
    seg(ox, oy + 2 * L, ox + L, oy + 2 * L, 'd', ox + L / 2, oy + 2 * L + 20)
    seg(ox, oy + L, ox, oy + 2 * L, 'e', ox - 14, oy + 1.5 * L)
    seg(ox, oy, ox, oy + L, 'f', ox - 14, oy + L / 2)
    seg(ox, oy + L, ox + L, oy + L, 'g', ox + L / 2, oy + L - 8)
    s.text(ox + L / 2, 230, 'bit 0 = a … bit 6 = g', size=11, color=GREY)
    s.text(ox + L / 2, 250, '"5" = acdfg = 0x6D', size=12, weight='bold')
    # timing diagram
    x0, w = 260, 120
    s.text(x0 + 2 * w, 40, 'digit enables (one on at a time)', size=12, weight='bold')
    for d in range(4):
        y = 70 + d * 42
        s.text(x0 - 10, y + 18, f'digit {d + 1}', size=12, anchor='end')
        path = f'M {x0} {y + 26}'
        for k in range(4):
            if k == d:
                path += f' L {x0 + k * w} {y + 26} L {x0 + k * w} {y + 4} L {x0 + (k + 1) * w} {y + 4}' \
                        f' L {x0 + (k + 1) * w} {y + 26}'
        path += f' L {x0 + 4 * w} {y + 26}'
        s.path(path, BLUE, width=2.2)
    for k in range(5):
        s.line(x0 + k * w, 240, x0 + k * w, 248, color=GREY)
        s.text(x0 + k * w, 262, f'{5 * k} ms', size=11, color=GREY)
    s.text(x0 + 2 * w, 288, '4 digits × 5 ms = 20 ms per round → 50 Hz per digit; pins: 8 + 4 = 12, not 32',
           size=12, color=GREY)
    s.save('ssg434-sevenseg.svg', OUT)


def draw_lcd():
    s = Svg(760, 300, 'A 16 by 2 character LCD in 4-bit mode: RS, EN and D4 to D7 from the microcontroller; the '
                    'DDRAM address of each position, 0x80 plus 0 to 15 on line 1 and 0xC0 plus 0 to 15 on line 2')
    box(s, 20, 70, 130, 150, 'MCU', BLUE, ['RD0 → RS', 'RD1 → EN', 'RD4–RD7', '→ D4–D7'])
    for i, (lab, c) in enumerate([('RS (0 cmd, 1 data)', ORANGE), ('EN (pulse to latch)', RED),
                                  ('D4–D7 (two nibbles)', GREEN), ('RW → GND (write only)', GREY)]):
        y = 95 + i * 34
        arrow(s, 150, y, 258, y, c)
        s.text(156, y - 6, lab, size=10, color=c, anchor='start')
    s.rect(262, 60, 478, 170, GREEN, opacity=0.1, stroke=GREEN, width=2)
    cw = 28
    for line, base in enumerate((0x80, 0xC0)):
        for k in range(16):
            x = 280 + k * cw
            y = 90 + line * 70
            s.rect(x, y, cw - 3, 40, '#ffffff', stroke=GREEN)
            s.text(x + cw / 2 - 1, y + 25, 'HELLO'[k] if line == 0 and k < 5 else '', size=16, weight='bold')
            if k in (0, 5, 15):
                s.text(x + cw / 2, y + 56, f'{base + k:02X}', size=10, color=PURPLE, weight='bold')
    s.rect(280 + 5 * cw, 160, cw - 3, 40, ORANGE, opacity=0.3, stroke=ORANGE)
    s.text(500, 260, 'line 1 starts at 0x80, line 2 at 0xC0; line 2, sixth character = 0xC0 + 5 = 0xC5', size=12,
           color=GREY)
    s.text(500, 282, 'VSS, VDD, VEE (contrast pot), LED+ and LED− are power and backlight', size=11, color=GREY)
    s.save('ssg434-lcd.svg', OUT)


def draw_timer():
    s = Svg(760, 280, 'Timer0 in 8-bit mode counts up from the preload to 255; the next tick overflows it to 0, '
                      'sets TMR0IF, and the software reloads the preload. Overflow time = (4/Fosc) × prescale × '
                      '(256 − preload)')
    x0, y0, H = 70, 230, 180
    s.line(x0, y0, 720, y0, width=1.5)
    s.line(x0, y0, x0, 30, width=1.5)
    s.text(x0 - 8, y0 - H + 4, '255', size=11, anchor='end')
    s.text(x0 - 8, y0 + 4, '0', size=11, anchor='end')
    period = 200
    for k in range(3):
        xa = x0 + k * period
        ya = y0 - H * 6 / 255
        s.line(xa, ya, xa + period - 12, y0 - H, color=BLUE, width=2.4)
        s.line(xa + period - 12, y0 - H, xa + period, y0, color=BLUE, width=1.2, dash='3 3')
        s.line(xa + period, y0, xa + period, ya, color=GREEN, width=1.2, dash='3 3')
        s.circle(xa + period - 6, y0 - H - 10, 5, RED)
        s.text(xa + period - 6, y0 - H - 20, 'TMR0IF = 1', size=10, color=RED)
    s.text(x0 + period / 2, y0 + 22, '250 counts × 4 µs = 1 ms', size=12, color=BLUE)
    s.text(x0 + period + 4, y0 - 20, 'reload 6', size=10, color=GREEN, anchor='start')
    s.text(400, 270, 'Example: 4 MHz clock, 1:4 prescale → one count every 4 µs; preload 6 → 250 counts → a 1 ms tick',
           size=12, color=GREY)
    s.save('ssg434-timer.svg', OUT)


def draw_interrupt():
    s = Svg(760, 280, 'An interrupt: the main program is running when the event arrives; the CPU finishes the '
                      'current instruction, saves its context, jumps to the vector and runs the ISR, which clears the '
                      'flag; then it restores the context and main carries on where it stopped')
    y = 80
    box(s, 20, y, 210, 46, 'main program', BLUE)
    s.text(250, y - 18, 'event: TMR0IF set', size=12, color=RED, weight='bold')
    arrow(s, 250, y - 12, 250, y + 8, RED)
    box(s, 250, y + 60, 110, 46, 'save context', GREY, size=12)
    box(s, 380, y + 56, 170, 62, 'ISR at the vector', RED, ['check the flag, do', 'a little, clear the flag'],
        size=12, sub_size=10)
    box(s, 570, y + 60, 120, 46, 'restore context', GREY, size=12)
    box(s, 570, y, 170, 46, 'main carries on', BLUE)
    arrow(s, 230, y + 23, 252, y + 80)
    arrow(s, 360, y + 83, 378, y + 83)
    arrow(s, 550, y + 83, 568, y + 83)
    arrow(s, 630, y + 60, 640, y + 48)
    s.text(380, 230, 'High priority vector 0x0008, low priority vector 0x0018 (PIC18, with IPEN = 1)', size=12)
    s.text(380, 254, 'Forget to clear the flag and the ISR runs again the moment it returns', size=12, color=RED)
    s.save('ssg434-interrupt.svg', OUT)


def draw_adc():
    s = Svg(760, 300, 'An ADC turns a voltage into a whole number: here a 3-bit converter for clarity, '
                      'whose output steps up by one code for every step of input voltage; a 10-bit converter has 1024 '
                      'codes, each about 4.9 mV wide with a 5 V reference')
    x0, y0, W, H = 90, 250, 560, 200
    s.line(x0, y0, x0 + W + 20, y0, width=1.5)
    s.line(x0, y0, x0, y0 - H - 20, width=1.5)
    n = 8
    path = f'M {x0} {y0}'
    for k in range(n):
        xa = x0 + W * k / n
        xb = x0 + W * (k + 1) / n
        yk = y0 - H * k / (n - 1)
        path += f' L {xa} {yk} L {xb} {yk}'
    s.path(path, BLUE, width=2.4)
    s.line(x0, y0, x0 + W, y0 - H, color=GREY, width=1, dash='4 4')
    for k in range(n):
        s.text(x0 - 10, y0 - H * k / (n - 1) + 4, f'{k:03b}', size=11, anchor='end')
    s.text(x0 + W, y0 + 20, 'Vref', size=12)
    s.text(x0, y0 + 20, '0 V', size=12)
    s.text(x0 + W / 2, y0 + 40, 'input voltage', size=12, color=GREY)
    s.text(x0 - 60, y0 - H / 2, 'code', size=12, color=GREY)
    s.text(x0 + W * 0.25, y0 - H * 0.8, 'one step = Vref / (2ⁿ − 1)', size=13, color=BLUE, weight='bold')
    s.text(x0 + W * 0.25, y0 - H * 0.8 + 22, '10-bit, 5 V: 5/1023 ≈ 4.89 mV', size=12, color=GREY)
    s.save('ssg434-adc.svg', OUT)


def draw_washer():
    s = Svg(760, 330, 'The washing-machine controller as a state machine: idle, fill, heat, wash, drain, rinse, '
                      'spin, done. Each arrow is an event such as level reached or timer expired; an open door from '
                      'any running state goes to a safe pause')
    pos = {'Idle': (70, 80), 'Fill': (220, 80), 'Heat': (370, 80), 'Wash': (520, 80), 'Drain': (670, 80),
           'Rinse': (670, 210), 'Spin': (470, 210), 'Done': (270, 210)}
    for n, (x, y) in pos.items():
        c = GREEN if n in ('Idle', 'Done') else BLUE
        box(s, x - 55, y - 24, 110, 48, n, c)
    edges = [('Idle', 'Fill', 'start + door shut'), ('Fill', 'Heat', 'level reached'),
             ('Heat', 'Wash', 'temp reached'), ('Wash', 'Drain', 'wash timer'), ('Drain', 'Rinse', 'empty'),
             ('Rinse', 'Spin', 'rinse done'), ('Spin', 'Done', 'spin timer')]
    for a, b, lab in edges:
        (xa, ya), (xb, yb) = pos[a], pos[b]
        if ya == yb:
            d = 1 if xb > xa else -1
            arrow(s, xa + 55 * d, ya, xb - 57 * d, yb)
            s.text((xa + xb) / 2, ya - 30, lab, size=10, color=GREY)
        else:
            arrow(s, xa, ya + 24, xb, yb - 26)
            s.text(xa + 12, (ya + yb) / 2, lab, size=10, color=GREY, anchor='start')
    s.text(380, 270, 'Outputs per state: Fill = inlet valve; Heat = heater; Wash = motor reversing; '
                     'Drain = pump; Spin = motor fast (PWM)', size=11)
    s.rect(140, 285, 480, 30, RED, opacity=0.1, stroke=RED)
    s.text(380, 305, 'Interlock: door opened or level sensor fault → everything off, lock, buzzer', size=12,
           color=RED, weight='bold')
    s.save('ssg434-washer.svg', OUT)


def draw_superloop():
    s = Svg(760, 280, 'A super loop runs the same tasks in order forever: read the dial, read the sensor, control '
                      'the boiler, update the display, 10 ms a round. An event that happens just after its check '
                      'waits almost a whole round to be seen')
    tasks = [('read dial', 1), ('read sensor', 2), ('control boiler', 1), ('update display', 6)]
    s.rect(30, 60, 250, 170, BLUE, opacity=0.06, stroke=BLUE, width=1.6)
    s.text(155, 84, 'while (1) {', size=14, weight='bold')
    for i, (t, d) in enumerate(tasks):
        s.text(60, 112 + 26 * i, t.replace(" ", "_") + "();", size=13, anchor="start")
        s.text(255, 112 + 26 * i, f'{d} ms', size=12, anchor='end', color=GREY)
    s.text(155, 218, '}   10 ms a round, forever', size=13, weight='bold')
    s.path('M 280 205 C 320 180, 320 100, 282 80', BLUE, width=2)
    arrowhead(s, 282, 80, math.atan2(80 - 90, 282 - 300), BLUE)
    x0, ms = 350, 36
    cols = [BLUE, GREEN, ORANGE, PURPLE]
    t = 0
    for (name, d), c in zip(tasks, cols):
        s.rect(x0 + t * ms, 80, d * ms, 34, c, opacity=0.25, stroke=c)
        s.text(x0 + t * ms + d * ms / 2, 101, name.split()[1] if d < 2 else name, size=10)
        t += d
    assert t == 10
    for k in range(11):
        s.text(x0 + k * ms, 132, k, size=10, color=GREY)
    s.text(x0 + 5 * ms, 64, 'one round of the loop (ms)', size=12, weight='bold')
    s.line(x0 + 1.3 * ms, 150, x0 + 1.3 * ms, 175, color=RED, width=2)
    s.text(x0 + 1.3 * ms, 192, 'dial turned here', size=11, color=RED)
    s.text(x0 + 5 * ms, 225, 'just missed: it is read at the next round, up to 10 ms later', size=12, color=RED)
    s.save('ssg434-superloop.svg', OUT)


def draw_task_states():
    s = Svg(760, 280, 'Task states in an RTOS: a created task is Ready; the scheduler moves the highest-priority '
                      'Ready task to Running; a Running task that waits for an event, a delay or a resource becomes '
                      'Blocked, and becomes Ready again when the event comes; a higher-priority task pre-empts it')
    pos = {'Ready': (200, 140), 'Running': (560, 140), 'Blocked': (380, 245)}
    cols = {'Ready': GREEN, 'Running': BLUE, 'Blocked': ORANGE}
    for n, (x, y) in pos.items():
        box(s, x - 70, y - 26, 140, 52, n, cols[n], size=15)
    box(s, 40, 20, 120, 40, 'Created', GREY)
    arrow(s, 100, 60, 150, 112, GREY)
    s.path('M 270 125 C 340 80, 420 80, 490 125', INK, width=2)
    arrowhead(s, 490, 125, math.atan2(125 - 108, 490 - 470))
    s.text(380, 78, 'scheduler dispatches (highest priority)', size=11)
    s.path('M 490 155 C 420 190, 340 190, 270 155', INK, width=2)
    arrowhead(s, 270, 155, math.atan2(155 - 172, 270 - 290))
    s.text(380, 200, 'pre-empted or time slice used up', size=11)
    arrow(s, 540, 168, 450, 228, ORANGE)
    s.text(600, 210, 'waits: delay, queue, semaphore', size=11, color=ORANGE)
    arrow(s, 310, 228, 220, 168, GREEN)
    s.text(150, 210, 'event comes / delay over', size=11, color=GREEN)
    box(s, 600, 20, 140, 40, 'Terminated', GREY)
    arrow(s, 600, 114, 660, 62, GREY)
    s.save('ssg434-task-states.svg', OUT)


def draw_rm(line):
    s = Svg(760, 260, 'Rate-monotonic schedule of three tasks over 12 ms: T1 (1 ms every 4 ms) has the highest '
                      'priority, then T2 (2 ms every 6 ms), then T3 (2 ms every 12 ms). Every job finishes before its '
                      'next release, and the CPU is idle from 9 to 12 ms')
    x0, ms = 110, 50
    names = ['T1 (C=1, T=4)', 'T2 (C=2, T=6)', 'T3 (C=2, T=12)']
    cols = [RED, BLUE, GREEN]
    for i, n in enumerate(names):
        y = 40 + i * 50
        s.text(x0 - 10, y + 22, n, size=12, anchor='end', weight='bold', color=cols[i])
        s.line(x0, y + 36, x0 + 12 * ms, y + 36, color=GREY, width=1)
        for t, run in enumerate(line):
            if run == i:
                s.rect(x0 + t * ms, y + 6, ms, 30, cols[i], opacity=0.35, stroke=cols[i])
        p = SET_A[i][1]
        for t in range(0, 13, p):
            arrow(s, x0 + t * ms, y - 2, x0 + t * ms, y + 8, INK, 1.5)
    for t in range(13):
        s.text(x0 + t * ms, 205, t, size=11, color=GREY)
    s.text(x0 + 6 * ms, 222, 'time (ms); small arrows mark each release (deadline = next release)', size=11,
           color=GREY)
    s.text(380, 248, 'U = 1/4 + 2/6 + 2/12 = 0.75 ≤ 3(2^(1/3) − 1) ≈ 0.780, so RM is guaranteed to work', size=12,
           weight='bold')
    s.save('ssg434-rm.svg', OUT)


def draw_memory_map():
    s = Svg(760, 360, 'Memory maps. PIC18F452 program memory: 32 KB of Flash from 0x0000 to 0x7FFF with the reset '
                      'vector at 0x0000 and interrupt vectors at 0x0008 and 0x0018. Data memory: 1536 bytes of GPRs '
                      'from 0x000 to 0x5FF and the SFRs from 0xF80 to 0xFFF. 8051 internal RAM: register banks, '
                      'bit-addressable area, scratch RAM, and SFRs from 0x80 to 0xFF')

    def column(x, title, rows, top=50, height=260):
        s.text(x + 80, top - 14, title, size=13, weight='bold')
        tot = sum(r[2] for r in rows)
        y = top
        for addr, lab, h, c in rows:
            hh = height * h / tot
            s.rect(x, y, 160, hh, c, opacity=0.15, stroke=c)
            s.text(x + 80, y + hh / 2 + 4, lab, size=11)
            s.text(x - 6, y + 11, addr, size=10, anchor='end', color=GREY)
            y += hh

    column(70, 'PIC18 program (Flash)', [('0x0000', 'reset vector', 1, RED), ('0x0008', 'high-priority vector', 1, ORANGE),
                                         ('0x0018', 'low-priority vector', 1, ORANGE),
                                         ('', 'your code and constants', 6, BLUE), ('0x7FFF', 'end (32 KB)', 0.7, GREY)])
    column(330, 'PIC18 data (RAM)', [('0x000', 'GPRs: banks 0–5', 5, GREEN), ('0x600', 'unused', 2, GREY),
                                     ('0xF80', 'SFRs (128 bytes)', 2, PURPLE)])
    column(590, '8051 internal RAM', [('0x00', 'register banks 0–3', 2, BLUE), ('0x20', 'bit-addressable', 1, ORANGE),
                                      ('0x30', 'scratch RAM, stack', 3, GREEN), ('0x80', 'SFRs (P0 0x80, P1 0x90…)', 4, PURPLE)])
    s.text(380, 340, 'Flash keeps the program without power; RAM holds variables and the stack and is lost at power-off',
           size=12, color=GREY)
    s.save('ssg434-memory-map.svg', OUT)


SELECTION = [('Digital outputs', 'about 10', 'over 30 I/O pins'), ('Digital inputs', '5', '(same pins)'),
             ('Analogue inputs', '2', '8-channel 10-bit ADC'), ('PWM outputs', '1', '2 CCP modules'),
             ('Timers', '3', '4 timers'), ('Watchdog, brown-out', 'yes', 'yes'),
             ('Program memory', 'a few KB', '32 KB Flash'), ('RAM', 'a few hundred bytes', '1536 bytes'),
             ('Cost and tools', 'very low, free', 'low; MPLAB X and XC8 free')]


def draw_selection():
    s = Svg(760, 380, 'Checking the PIC18F452 against the washing-machine controller: each need (outputs, inputs, '
                      'analogue inputs, PWM, timers, watchdog, program memory, RAM, cost and tools) beside what the chip '
                      'provides, every row ticked')
    cols = [(30, 'The job needs', 190), (230, 'Amount', 170), (410, 'PIC18F452 gives', 270), (690, 'OK?', 50)]
    for x, t, w in cols:
        s.rect(x, 20, w - 6, 32, BLUE, opacity=0.15, stroke=BLUE)
        s.text(x + (w - 6) / 2, 41, t, size=13, weight='bold')
    for i, (need, amt, gives) in enumerate(SELECTION):
        y = 58 + i * 34
        for (x, _, w), t in zip(cols, (need, amt, gives, '✓')):
            s.rect(x, y, w - 6, 30, GREEN if t == '✓' else '#ffffff', opacity=0.15 if t == '✓' else 1,
                   stroke=GREY)
            s.text(x + (w - 6) / 2, y + 20, t, size=12 if t != '✓' else 16,
                   color=GREEN if t == '✓' else INK, weight='bold' if t == '✓' else 'normal')
    s.text(380, 372, 'Every need is met with room to spare: an 8-bit PIC is enough, a 32-bit chip would add cost only',
           size=12, color=GREY)
    s.save('ssg434-selection.svg', OUT)


def main():
    line = check_all()
    for name in sorted(globals()):
        if name.startswith('draw_') and name != 'draw_rm':
            globals()[name]()
    draw_rm(line)
    print('all SSG 434 numbers check out')


if __name__ == '__main__':
    main()
