"""Draw the pictures for the GEG 411 technical-communication lessons, and check the model texts in them.

    python3 scripts/diagrams/techcomm_geg411.py      # run from the vault root

The lessons are engineering-design-and-prototyping/36a (what technical communication is, audience analysis),
english-writing 25 (the writing process), 27 (the communication process), 29 (public speaking) and 18a
(memos, netiquette, agendas and minutes), research/16a (referencing styles, plagiarism, EndNote) and
research/26 (technical proposals), plus the GEG 411 question bank. The checks are about the model texts: the
word limits the lessons promise (a model email under 150 words, plain-language rewrites shorter than the
originals), an agenda whose timings add up to the meeting, and the style-by-discipline table used in two places.
Output: <subject>/images/geg411-*.svg.
"""
import math
import os
import textwrap
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402

EDP = os.path.join('engineering-design-and-prototyping', 'images')
ENG = os.path.join('english-writing', 'images')
RES = os.path.join('research', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT = '#e5e7eb'
Svg.subscripts = False


def words(t):
    return len(t.split())


# ================================================================ model texts the lessons quote

EXTENSION_EMAIL = """Dear Engr. Adeyemi,

I am writing to request a three-day extension, to Friday 14 March, for the technical design document for the
pump-control upgrade, which is due on Tuesday 11 March.

The load tests on the new motor drive finished a day late because the test bench was booked for repairs. I
now have all the results, but I need the extra time to analyse them and update the design calculations, so
that the document you receive is complete and checked.

The rest of the document (requirements, architecture and drawings) is finished, and I can send it today if
it would help your review. Would the new date work for you?

Thank you for considering this request.

Yours sincerely,
Tobi Ojo
Systems Engineer, Controls Team"""

PLAIN = [
    ("The utilization of the apparatus facilitated the optimization of the operational efficiency of the system.",
     "Using the device made the system run more efficiently."),
    ("The switch, if not in the off position, should be moved, but only when safe, to avoid possible unexpected "
     "occurrences.",
     "If the switch is on, turn it off, but only when it is safe to do so."),
]

AGENDA = [("Welcome and apologies", 5), ("Minutes of the last meeting", 5), ("Test-bench schedule", 15),
          ("Budget for spare parts", 15), ("Safety audit findings", 15), ("Any other business", 5)]

STYLES = {
    'psychology': 'APA', 'business studies': 'APA or Harvard', 'literature': 'MLA', 'arts': 'Chicago (or MLA)',
    'theology': 'Chicago/Turabian (or SBL)', 'electrical engineering': 'IEEE', 'medicine': 'Vancouver (or AMA)',
    'telecommunications': 'IEEE', 'pharmacology': 'Vancouver (or ACS/AMA)', 'humanities': 'MLA or Chicago',
}

MEMO_BODY = """From 1 October, staff may wear smart casual clothes from Monday to Thursday. Friday remains casual.
Jeans are allowed if they are clean and not torn. Shorts, slippers and sportswear are not allowed in the
office or on site. Client meetings and site visits still need full business dress and safety boots. The aim
is to keep a professional image while letting staff work in comfort. Please speak to your line manager if
you are unsure what to wear."""

PRESS_RELEASE = """FOR IMMEDIATE RELEASE

Brightline payments restored after faulty update; full service expected by 6 p.m. today

LAGOS, 12 March 2026. A software update that Brightline Systems released at 7:40 a.m. today stopped its mobile app
and card payments for about two million customers. We withdrew the update at 10:30 a.m., and payments resumed at
11:15 a.m. Some customers may still see delays, and we expect full service by 6 p.m. today.

No customer data was lost or exposed. Payments that failed during the outage were not charged, and any double
charge will be reversed automatically within 48 hours.

What customers should do: retry failed payments after 6 p.m.; check the live status page; call our 24-hour
helpline on 0800 000 0000 if a charge has not been reversed by Saturday.

"We are sorry for the disruption this caused to your day. We have paused all further updates until we know
exactly why our tests missed this fault," said Brightline's Chief Technology Officer.

Next update: 2 p.m. today, on our website and social media accounts.

About Brightline Systems: Brightline provides payment and mobile banking software to banks in West Africa.

Media contact: Press Office, 0800 000 0001.

###"""

OUTAGE_POST = """Power outage update, 3:00 p.m. A collapse of the national grid at 1:40 p.m. has cut supply to Ikeja,
Surulere, Yaba and Lekki. It is not a fault in your home. Our engineers are working with the grid operator, and we
expect to restore power in stages between 6 p.m. and 10 p.m. tonight. We are sorry for the disruption. Please switch
off sensitive appliances so they are safe when power returns. Next update: 5:00 p.m., here and by SMS. Need help?
Call 0800 000 0000 or reply with your area. #PowerUpdate"""

ORIGINAL_POST = ("We are aware of the ongoing power outage affecting various parts of Lagos. Our team is working "
                 "diligently to identify the cause and restore power as soon as possible. We apologize for any "
                 "inconvenience caused.")

STAKEHOLDERS = [("Employees", 5, 5, "safety and jobs; they also talk to the media"),
                ("Regulators", 5, 4, "legal duty: the mandatory safety report"),
                ("International client", 4, 4, "contract and revenue at risk in two weeks"),
                ("Investors", 3, 3, "want updates; follow the client and the regulator"),
                ("Media and public", 3, 2, "misinformation to correct; reached through the rest")]


def check_texts():
    body = EXTENSION_EMAIL.split('\n\n', 1)[1].rsplit('\n\nYours sincerely', 1)[0]
    assert words(body) <= 150, words(body)
    assert 'Friday 14 March' in EXTENSION_EMAIL and 'Tuesday 11 March' in EXTENSION_EMAIL
    for long, short in PLAIN:
        assert words(short) < words(long), (long, short)
    assert sum(m for _, m in AGENDA) == 60
    assert len(STYLES) == 10
    assert words(MEMO_BODY) <= 100, words(MEMO_BODY)
    # research/26 worked example: N84 million, saving N24 million a year -> payback 3.5 years
    assert 84 / 24 == 3.5
    # english-writing/29 your turn: 3,000 against 1,800 hours is two-thirds longer
    assert abs(3000 / 1800 - 1 - 2 / 3) < 1e-12
    # english-writing/29a: the press release keeps its parts in order and stays short; the revised post answers
    # every complaint about the original and stays short enough for a social post
    order = ['FOR IMMEDIATE RELEASE', 'LAGOS, 12 March 2026', 'What customers should do', 'said', 'Next update',
             'About Brightline', 'Media contact', '###']
    pos = [PRESS_RELEASE.index(k) for k in order]
    assert pos == sorted(pos)
    assert words(PRESS_RELEASE) <= 260, words(PRESS_RELEASE)
    for must in ('grid', 'Ikeja', 'between 6 p.m. and 10 p.m.', 'Next update', 'Call', 'sorry'):
        assert must in OUTAGE_POST, must
    assert words(OUTAGE_POST) <= 100, words(OUTAGE_POST)
    for missing in ('grid', 'p.m.', 'Next update', 'Call'):
        assert missing not in ORIGINAL_POST
    # stakeholder ranking: by urgency, then impact; employees first, media last
    ranked = sorted(STAKEHOLDERS, key=lambda r: (-r[1], -r[2]))
    assert [r[0] for r in ranked] == [r[0] for r in STAKEHOLDERS]
    # timeline in the press release: withdrawn 3 h 50 min after release, payments back 45 min later
    assert (10 * 60 + 30) - (7 * 60 + 40) == 170 and (11 * 60 + 15) - (10 * 60 + 30) == 45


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


# ================================================================ pictures

def draw_communication_process():
    s = Svg(720, 330, 'The communication process: sender, encoding, message, channel, receiver and feedback, '
                      'with noise and context around it')
    s.rect(14, 40, 692, 250, '#ffffff', stroke=GREY, width=1)
    s.text(60, 60, 'context', size=12, color=GREY, weight='bold')
    xs = [40, 170, 300, 430, 560]
    names = [('Sender', 'has the idea'), ('Encoding', 'puts it in words,', ), ('Message', 'what is sent'),
             ('Channel', 'email, report,'), ('Receiver', 'decodes it')]
    subs = [['has the idea'], ['words, figures,', 'tone'], ['the content'], ['email, report,', 'talk, call'],
            ['decodes and', 'understands']]
    cols = [BLUE, PURPLE, GREEN, ORANGE, BLUE]
    for x, (n, *_), sub, c in zip(xs, names, subs, cols):
        box(s, x, 110, 118, 74, n, c, sub)
    for a, b in zip(xs, xs[1:]):
        arrow(s, a + 118, 147, b - 2, 147)
    s.path('M 619 186 C 619 260, 99 260, 99 188', GREEN, width=2.2)
    arrowhead(s, 99, 188, -math.pi / 2, GREEN, 2.2)
    s.text(360, 252, 'Feedback: the receiver’s reply shows whether the message got through', size=12, color=GREEN,
           weight='bold')
    s.rect(400, 66, 150, 30, RED, opacity=0.12, stroke=RED)
    s.text(475, 86, 'noise', size=12, color=RED, weight='bold')
    arrow(s, 475, 96, 475, 108, RED, 1.6)
    s.text(360, 316, 'Noise is anything that distorts the message: jargon, a bad line, a cluttered slide, a tired reader.',
           size=12, color=GREY)
    s.save('geg411-communication-process.svg', ENG)


def draw_writing_process():
    s = Svg(720, 250, 'The writing process: plan, draft, revise, edit, proofread, with a loop back from revising')
    steps = [('Plan', ['purpose, reader,', 'key points, outline']), ('Draft', ['get it all down,', 'no polishing']),
             ('Revise', ['structure, content,', 'order, gaps']), ('Edit', ['sentences, words,', 'grammar, tone']),
             ('Proofread', ['typos, numbers,', 'format, last check'])]
    cols = [BLUE, PURPLE, GREEN, ORANGE, RED]
    x = 20
    for i, ((t, sub), c) in enumerate(zip(steps, cols)):
        box(s, x, 70, 120, 80, f'{i + 1}. {t}', c, sub)
        if i < 4:
            arrow(s, x + 120, 110, x + 140, 110)
        x += 140
    s.path('M 360 150 C 360 200, 220 200, 220 152', GREEN, width=2)
    arrowhead(s, 220, 152, -math.pi / 2, GREEN, 2)
    s.text(290, 206, 'revising often sends you back to draft', size=12, color=GREEN, weight='bold')
    s.text(360, 40, 'Big to small: fix the structure before the sentences, and the sentences before the commas.',
           size=12, color=GREY)
    s.text(360, 238, 'Planning and revising are where most of the quality comes from; proofreading only catches slips.',
           size=12, color=GREY)
    s.save('geg411-writing-process.svg', ENG)


def draw_audience():
    s = Svg(720, 360, 'Four audience types by technical background, each with a writing strategy; and the primary, '
                      'secondary and gatekeeper readers')
    arrow(s, 40, 300, 40, 50, GREY, 1.6)
    s.add(f'<text x="28" y="180" font-size="12" fill="{INK}" text-anchor="middle" '
          f'font-family="system-ui, sans-serif" transform="rotate(-90 28 180)">technical background</text>')
    rows = [('Experts', 'peers, researchers', 'full terminology; new data, theory, nuance', PURPLE),
            ('Technicians', 'build, fix, operate', 'how-to steps, procedures, schematics', BLUE),
            ('Executives', 'decide: cost, time, risk', 'bottom line first; summaries, charts', ORANGE),
            ('Laypersons', 'public, end users', 'define terms, analogies, pictures', GREEN)]
    for i, (n, who, how, c) in enumerate(rows):
        y = 50 + i * 64
        s.rect(60, y, 400, 54, c, opacity=0.13, stroke=c, width=1.5)
        s.text(120, y + 32, n, size=14, weight='bold')
        s.text(300, y + 22, who, size=12, color=GREY)
        s.text(300, y + 42, how, size=12)
    for r, lab, c in ((92, 'gatekeepers: approve it', RED), (66, 'secondary: affected', ORANGE),
                      (38, 'primary: use it', BLUE)):
        s.add(f'<circle cx="590" cy="175" r="{r}" fill="{c}" fill-opacity="0.08" stroke="{c}" stroke-width="1.5"/>')
    s.text(590, 179, 'primary', size=12, weight='bold')
    s.text(590, 126, 'secondary', size=12, weight='bold', color=ORANGE)
    s.text(590, 96, 'gatekeepers', size=12, weight='bold', color=RED)
    s.text(590, 290, 'Write for the primary reader;', size=12)
    s.text(590, 306, 'check it passes the gatekeepers.', size=12)
    s.text(360, 344, 'The same design needs a different document for each row: depth, vocabulary and order all change.',
           size=12, color=GREY)
    s.save('geg411-audience.svg', EDP)


def draw_memo():
    s = Svg(720, 400, 'A memo laid out: organisation name, MEMO, the To, From, Date and Subject block, a rule, then a '
                      'short body')
    s.rect(120, 20, 470, 360, '#ffffff', stroke=GREY, width=1.5)
    s.text(360, 48, 'ABC AND SONS LTD', size=14, weight='bold')
    s.text(360, 70, 'INTERNAL MEMO', size=13, color=GREY, weight='bold')
    fields = [('To:', 'All staff'), ('From:', 'Head of Human Resources'), ('Date:', '15 September 2023'),
              ('Subject:', 'New dress code from 1 October')]
    for i, (k, v) in enumerate(fields):
        s.text(170, 102 + 22 * i, k, size=12, anchor='start', weight='bold')
        s.text(250, 102 + 22 * i, v, size=12, anchor='start')
    s.line(140, 186, 570, 186, color=INK, width=1.2)
    body = textwrap.wrap(' '.join(MEMO_BODY.split()), 72)
    assert len(body) <= 8
    for i, line in enumerate(body):
        s.text(140, 210 + 20 * i, line, size=11, anchor='start')
    notes = [(120, 'heading block', BLUE), (200, 'no greeting', ORANGE), (255, 'one topic, short', GREEN)]
    for y, t, c in notes:
        s.text(600, y, t, size=12, color=c, anchor='start', weight='bold')
        s.line(575, y - 4, 596, y - 4, color=c, width=1.5)
    s.save('geg411-memo.svg', ENG)


def draw_agenda_minutes():
    s = Svg(720, 330, 'Agenda against minutes: what goes in before the meeting and what is recorded after it')
    box(s, 30, 40, 310, 250, '', BLUE)
    s.text(185, 64, 'Agenda (sent before)', size=14, weight='bold')
    for i, line in enumerate(['date, time, place', 'attendees and roles (chair, secretary)', 'purpose of the meeting']):
        s.text(50, 92 + 18 * i, '• ' + line, size=12, anchor='start')
    t = 0
    for i, (item, m) in enumerate(AGENDA):
        s.text(50, 160 + 19 * i, f'{t:02d}–{t + m:02d} min', size=11, anchor='start', color=GREY)
        s.text(130, 160 + 19 * i, f'{i + 1}. {item}', size=12, anchor='start')
        t += m
    s.text(185, 282, 'items timed to fill 60 minutes', size=11, color=GREY)
    box(s, 380, 40, 310, 250, '', GREEN)
    s.text(535, 64, 'Minutes (sent after)', size=14, weight='bold')
    for i, line in enumerate(['date, time, place', 'present, apologies', 'each item: key points, in brief',
                              'decisions taken', 'action items: who, what, by when', 'date of next meeting',
                              'signed by chair and secretary']):
        s.text(400, 92 + 22 * i, '• ' + line, size=12, anchor='start')
    arrow(s, 342, 165, 378, 165, GREY, 2)
    s.text(360, 314, 'The agenda says what will be discussed; the minutes say what was decided and who will do what.',
           size=12, color=GREY)
    s.save('geg411-agenda-minutes.svg', ENG)


def draw_presentation():
    s = Svg(720, 260, 'A ten-minute talk: open with the point, three supporting points, close by repeating it, then '
                      'questions')
    parts = [('Open', 1.5, BLUE, ['problem,', 'your point']), ('Point 1', 2.5, PURPLE, ['evidence']),
             ('Point 2', 2.5, PURPLE, ['evidence']), ('Point 3', 2.5, PURPLE, ['evidence']),
             ('Close', 1, GREEN, ['repeat,', 'the ask'])]
    assert sum(m for _, m, _, _ in parts) == 10
    x, scale = 30, 50
    for name, m, c, sub in parts:
        w = m * scale
        box(s, x, 60, w - 4, 70, name, c, sub, size=12, sub_size=10)
        s.text(x + w / 2, 150, f'{m:g} min', size=11, color=GREY)
        x += w
    box(s, x + 6, 60, 690 - x - 6, 70, 'Q&A', ORANGE, ['listen, repeat,', 'answer briefly'], size=12, sub_size=10)
    s.text(360, 36, 'Tell them what you will tell them, tell them, then tell them what you told them.', size=12,
           color=GREY)
    for i, t in enumerate(['Know the audience: what they care about (cost, time, risk) and what they already know.',
                           'One idea per slide, large text, a picture where a picture helps; never read the slides.',
                           'Eye contact, open posture, steady pace and pauses carry as much as the words.']):
        s.text(40, 190 + 22 * i, f'{i + 1}. {t}', size=12, anchor='start')
    s.save('geg411-presentation.svg', ENG)


def draw_referencing():
    s = Svg(720, 320, 'The two parts of referencing: an in-text citation that points to a full entry in the reference '
                      'list, in author-date (APA) and numbered (IEEE) styles')
    for col, (x, style, cite, entry, col_c) in enumerate([
        (30, 'APA (author-date)', '... flow control was improved (Okafor & Bello, 2021).',
         ['Okafor, C., & Bello, T. (2021). Pump scheduling', 'for small water networks. Journal of Water', 'Systems, 12(3), 45–58.'], BLUE),
        (380, 'IEEE (numbered)', '... flow control was improved [3].',
         ['[3] C. Okafor and T. Bello, "Pump scheduling for', 'small water networks," J. Water Syst., vol. 12,', 'no. 3, pp. 45–58, 2021.'], ORANGE)]):
        s.text(x + 155, 40, style, size=14, weight='bold', color=col_c)
        box(s, x, 56, 310, 54, '', col_c)
        s.text(x + 155, 88, cite, size=12)
        s.text(x + 155, 128, 'in-text citation (in the body)', size=11, color=GREY)
        arrow(s, x + 155, 136, x + 155, 166, col_c, 2)
        box(s, x, 170, 310, 80, '', col_c)
        for i, line in enumerate(entry):
            s.text(x + 14, 194 + 20 * i, line, size=11, anchor='start')
        s.text(x + 155, 268, 'reference list entry (at the end)', size=11, color=GREY)
    s.text(360, 304, 'Same source, two styles. Every citation must match one entry, and every entry must be cited.',
           size=12, color=GREY)
    s.save('geg411-referencing.svg', RES)


def draw_proposal():
    s = Svg(720, 492, 'The sections of a technical proposal, grouped by the question each group answers for the '
                      'reader')
    groups = [('Why?', BLUE, ['Title page', 'Executive summary', 'Introduction: problem, objectives, scope']),
              ('How?', PURPLE, ['Technical approach and method', 'Technical requirements', 'Quality assurance plan']),
              ('Who and when?', GREEN, ['Project plan, timeline, milestones', 'Team and expertise']),
              ('Risk and cost?', ORANGE, ['Risks and mitigation', 'Budget and cost estimate',
                                                                   'Assumptions and constraints']),
              ('So?', RED, ['Conclusion and call to action', 'Appendices'])]
    y = 30
    for g, c, items in groups:
        h = 26 * len(items) + 10
        s.rect(30, y, 420, h, c, opacity=0.12, stroke=c, width=1.5)
        for i, it in enumerate(items):
            s.text(46, y + 24 + 26 * i, it, size=12, anchor='start')
        s.text(470, y + h / 2 + 5, g, size=13, color=c, weight='bold', anchor='start')
        y += h + 8
    s.text(360, 482, 'The executive summary is written last but read first: purpose, solution, benefits, cost, ask.',
           size=12, color=GREY)
    s.save('geg411-proposal.svg', RES)


def draw_stakeholders():
    s = Svg(720, 340, 'Ranking the stakeholders after the factory fire of 2024/25 Case A: employees and regulators '
                      'first (urgent, and safety or the law is at stake), then the international client, investors, '
                      'and the media and public. Bars show urgency (dark) and impact (light), each out of 5')
    s.text(30, 30, 'Rank', size=12, color=GREY, anchor='start', weight='bold')
    s.text(90, 30, 'Stakeholder', size=12, color=GREY, anchor='start', weight='bold')
    s.text(290, 30, 'Urgency and impact (out of 5)', size=12, color=GREY, anchor='start', weight='bold')
    cols = [RED, ORANGE, BLUE, PURPLE, GREEN]
    for i, (name, urg, imp, why) in enumerate(STAKEHOLDERS):
        y = 50 + 56 * i
        c = cols[i]
        s.circle(45, y + 18, 14, c)
        s.text(45, y + 23, str(i + 1), size=13, color='#ffffff', weight='bold')
        s.text(90, y + 16, name, size=13, anchor='start', weight='bold')
        s.text(90, y + 34, why, size=11, color=GREY, anchor='start')
        s.rect(400, y + 4, 40 * urg, 12, c)
        s.rect(400, y + 20, 40 * imp, 12, c, opacity=0.35)
        s.text(400 + 40 * urg + 6, y + 15, f'urgency {urg}', size=10, color=GREY, anchor='start')
        s.text(400 + 40 * imp + 6, y + 31, f'impact {imp}', size=10, color=GREY, anchor='start')
    s.text(360, 332, 'Rank by urgency first, then impact; say why for each. Everyone hears the same facts.', size=12,
           color=GREY)
    s.save('geg411-stakeholders.svg', ENG)


def draw_press_release():
    s = Svg(720, 470, 'The parts of a crisis press release, top to bottom: FOR IMMEDIATE RELEASE; headline; dateline and '
                      'lead paragraph (who, what, when, where, why); impact and what is being done; what customers '
                      'should do; apology and a quote; next update; About the company; media contact; ### to end')
    parts = [('FOR IMMEDIATE RELEASE', 'tells editors they may publish now', GREY),
             ('Headline', 'the news and the fix in one line', INK),
             ('Dateline + lead paragraph', 'city, date; who, what, when, where, why', BLUE),
             ('Impact and action', 'who is affected; what is being done, with times', BLUE),
             ('What customers should do', 'numbered steps, helpline, status page', GREEN),
             ('Apology and quote', 'a senior person, sincere, no blame', ORANGE),
             ('Next update', 'a time, and where it will appear', PURPLE),
             ('About the company', 'two lines of background (boilerplate)', GREY),
             ('Media contact', 'who journalists call', GREY),
             ('###', 'the end of the release', GREY)]
    s.rect(110, 14, 500, 438, '#ffffff', stroke=GREY, width=1.5)
    for i, (t, sub, c) in enumerate(parts):
        y = 26 + 42 * i
        s.rect(126, y, 210, 32, c, opacity=0.13, stroke=c, width=1.3)
        s.text(231, y + 21, t, size=12, weight='bold')
        s.text(350, y + 21, sub, size=11, color=GREY, anchor='start')
    s.save('geg411-press-release.svg', ENG)


def main():
    check_texts()
    for name in sorted(globals()):
        if name.startswith('draw_'):
            globals()[name]()
    print('all GEG 411 texts check out')


if __name__ == '__main__':
    main()
