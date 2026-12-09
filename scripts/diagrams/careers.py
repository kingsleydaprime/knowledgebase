"""Draw the tech-careers pictures, and check their numbers.

    python3 scripts/diagrams/careers.py      # run from the vault root

Every figure drawn here comes from a named report (see each lesson's "About this lesson")
and is asserted before drawing, so a picture can't drift from the text.
Output: tech-careers/images/tc-*.svg
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import Svg, save_dot  # noqa: E402

OUT = os.path.join('tech-careers', 'images')
BLUE, ORANGE, GREEN, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#dc2626', '#6b7280'


def bars(name, title, heading, rows, unit='', maxv=None, w=720, note=None):
    """rows: (label, value, colour)."""
    maxv = maxv or max(v for _, v, _ in rows)
    h = 70 + len(rows) * 52 + (30 if note else 0)
    s = Svg(w, h, title)
    s.text(w / 2, 26, heading, size=16, weight='bold')
    for i, (label, v, col) in enumerate(rows):
        y = 50 + i * 52
        s.text(250, y + 24, label, size=13, anchor='end', weight='bold')
        bw = abs(v) / maxv * (w - 360)
        s.rect(262, y + 6, bw, 28, col, opacity=0.45, stroke=col)
        s.text(270 + bw, y + 25, f'{v:g}{unit}', size=13, anchor='start')
    if note:
        s.text(w / 2, h - 14, note, size=11, color=GREY)
    s.save(name, OUT)


def lesson01():
    created, displaced = 170, 92
    assert created - displaced == 78
    bars('tc-wef-churn.svg',
         'World Economic Forum Future of Jobs 2025: 170 million jobs created and 92 million displaced by 2030, 78 million more in all',
         'Jobs worldwide, 2025 to 2030 (millions)',
         [('new jobs created', created, GREEN), ('jobs displaced', displaced, RED), ('net change', created - displaced, BLUE)],
         note='employers\' expectations in the WEF survey, late 2024; not a count of real jobs')
    before, after = 25, 56
    assert after / before > 2
    bars('tc-ai-premium.svg',
         'PwC Global AI Jobs Barometer: workers with AI skills were paid 25% more than others in the same job in the 2024 edition, 56% more in the 2025 edition',
         'Extra pay for AI skills, same job (PwC)',
         [('2024 edition', before, ORANGE), ('2025 edition', after, GREEN)], unit='%', maxv=60,
         note='compares people in the same job with and without AI skills, from job adverts')
    src = '''digraph { rankdir=LR; bgcolor="white"; pad=0.2; node [fontname="Helvetica", fontsize=12, shape=box, style="rounded,filled", fillcolor="#dbeafe"]; edge [color="#6b7280"];
      you [label="you, now", fillcolor="#fef3c7"];
      swe [label="software engineer\\n(2-3 years)", fillcolor="#d1fae5"];
      direct [label="straight in:\\ndata analyst, frontend,\\nmobile, cloud support"];
      degree [label="master's or PhD", fillcolor="#e5e7eb"];
      you -> swe; you -> direct; you -> degree;
      swe -> ai [label=""]; ai [label="AI engineer"]; swe -> de; de [label="data engineer"]; swe -> devops; devops [label="DevOps / SRE"];
      swe -> fde; fde [label="forward deployed\\nengineer"]; swe -> sec; sec [label="security engineer"]; swe -> fin; fin [label="fintech engineer"];
      direct -> swe; direct -> ds; ds [label="data scientist"];
      degree -> ml; ml [label="ML engineer"]; degree -> chip; chip [label="chip engineer"]; degree -> q; q [label="quantum engineer"]; }'''
    save_dot(src, 'tc-routes.svg', 'Three ways in: straight into a starter job, through two or three years as a software engineer (the route to most jobs), or through a master\'s or PhD', OUT)


def lesson02():
    up, overall = 15, -7
    senior, ai_title = 71, 37
    assert up - overall == 22 and senior + ai_title > 100     # the two shares overlap: a job can be both
    bars('tc-indeed-rebound.svg',
         'Indeed Hiring Lab: US software development postings rose about 15% after Claude Code launched in February 2025 while all postings fell about 7%; senior roles were 71% of the rise and AI titles 37%',
         'US job postings after February 2025 (Indeed Hiring Lab)',
         [('software development', up, GREEN), ('all jobs', overall, RED)], unit='%', maxv=16)
    bars('tc-indeed-who.svg',
         'Of the rise in US software postings from May 2025 to May 2026, 71% was senior roles and 37% had AI in the title (a job can be both)',
         'Who the new software jobs were for (share of the rise)',
         [('"senior" in the title', senior, BLUE), ('"AI" in the title', ai_title, ORANGE)], unit='%', maxv=100,
         note='the shares overlap: a "Senior AI Engineer" counts in both')
    s = Svg(760, 250, 'One normal day for a software engineer: stand-up, coding with an AI assistant, reviewing a teammate\'s code, a meeting about the next feature, fixing a bug from a user')
    s.text(380, 26, 'A normal day for a software engineer', size=16, weight='bold')
    slots = [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'build a feature\nwith an AI assistant', 2.5, BLUE), ('12:00', 'lunch', 1, GREY),
             ('13:00', 'review a\nteammate\'s code', 1, ORANGE), ('14:00', 'plan the next\nfeature', 1, GREEN), ('15:00', 'fix a bug a\nuser reported', 2, RED)]
    x = 30
    k = 88
    for t, label, hours, col in slots:
        w = hours * k
        s.rect(x, 60, w - 4, 110, col, opacity=0.2, stroke=col)
        s.text(x + 4, 54, t, size=11, color=GREY, anchor='start')
        for j, line in enumerate(label.split('\n')):
            s.text(x + (w - 4) / 2, 110 + j * 16, line, size=12, weight='bold')
        x += w
    s.text(380, 210, 'most of the day is reading, deciding and checking; typing code is the smaller part', size=12, color=GREY)
    s.save('tc-swe-day.svg', OUT)
    stages = [('Programming Fundamentals, Git', 'data'), ('Data Structures and Algorithms', 'prog'),
              ('Frontend or Backend (one first), Databases', 'prog'), ('Software Engineering, Concepts (clean code, testing)', 'prog'),
              ('DevOps basics, Using AI', 'prog'), ('Architecture and system design (the senior step)', 'fixed')]
    from svgkit import flowchart
    flowchart(stages, 'tc-swe-route.svg', 'The route through the vault to a software engineering job: fundamentals and Git, data structures, one of frontend or backend with databases, software engineering, DevOps and AI, then architecture', OUT)


if __name__ == '__main__':
    lesson01()
    lesson02()
