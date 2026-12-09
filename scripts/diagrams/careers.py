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


def day(name, title, heading, slots, footer):
    """slots: (time, label with \\n, hours, colour)."""
    s = Svg(760, 250, title)
    s.text(380, 26, heading, size=16, weight='bold')
    x, k = 30, 88
    assert abs(sum(h for _, _, h, _ in slots) - 8) < 1e-9     # a working day fills the picture
    for t, label, hours, col in slots:
        w = hours * k
        s.rect(x, 60, w - 4, 110, col, opacity=0.2, stroke=col)
        s.text(x + 4, 54, t, size=11, color=GREY, anchor='start')
        for j, line in enumerate(label.split('\n')):
            s.text(x + (w - 4) / 2, 110 + j * 16, line, size=12, weight='bold')
        x += w
    s.text(380, 210, footer, size=12, color=GREY)
    s.save(name, OUT)


def lesson03():
    # Indeed Hiring Lab, "The US Tech Hiring Freeze Continues" (30 July 2025): early 2020 to early 2025.
    swe, specialised, ml = -49, -60, 59        # web, iOS, Android, Java, .NET: "all down by over 60%" (60 = the floor)
    assert specialised < swe < 0 < ml
    bars('tc-indeed-titles.svg',
         'Indeed Hiring Lab: from early 2020 to early 2025 US postings for software engineers fell 49%, for web, iOS and Android developers more than 60%, while machine learning engineer postings rose 59%',
         'US job postings, early 2020 to early 2025 (Indeed Hiring Lab)',
         [('software engineer', swe, BLUE), ('web, iOS, Android developer', specialised, RED), ('machine learning engineer', ml, GREEN)],
         unit='%', maxv=65, note='web, iOS and Android: "down by over 60%" (drawn at 60, the least it fell); bars show size, sign shows direction')
    day('tc-fe-day.svg',
        'One normal day for a design engineer: stand-up, building a screen from a design, an accessibility and performance check, a session with the designer, polishing animation',
        'A normal day for a design engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'build a screen\nfrom the design', 2.5, BLUE), ('12:00', 'lunch', 1, GREY),
         ('13:00', 'accessibility and\nspeed check', 1.5, ORANGE), ('14:30', 'session with\nthe designer', 1, GREEN), ('15:30', 'polish the\nmotion', 1.5, BLUE)],
        'the code is half the job; the other half is judging whether it looks and feels right')
    src = '''digraph { rankdir=LR; bgcolor="white"; pad=0.2; node [fontname="Helvetica", fontsize=12, shape=box, style="rounded,filled", fillcolor="#dbeafe"]; edge [color="#6b7280"];
      fe [label="frontend developer\\n(HTML, CSS, React)", fillcolor="#fef3c7"];
      de [label="design engineer\\ncode + taste in UI", fillcolor="#d1fae5"];
      fs [label="full-stack, backend\\nor AI engineer", fillcolor="#d1fae5"];
      fe -> de [label="  go deeper into design"]; fe -> fs [label="  go wider into the system"]; }'''
    save_dot(src, 'tc-fe-ways.svg', 'Two ways forward from pure frontend: deeper into design (design engineer) or wider into the system (full-stack, backend or AI engineer)', OUT)
    from svgkit import flowchart
    flowchart([('Your first web page, HTML, CSS, JavaScript', 'data'), ('Components, state and data fetching', 'prog'),
               ('Styling, accessibility, performance', 'prog'), ('React and Next.js', 'prog'),
               ('Then one: design and motion (design engineer)', 'fixed'), ('or: backend, databases (full-stack)', 'fixed')],
              'tc-fe-route.svg', 'The route through the vault for frontend: first web page and JavaScript, components and state, styling, accessibility and performance, React and Next.js, then design and motion or backend and databases', OUT)


def lesson04():
    android, ios = 84.21, 15.67               # StatCounter, Nigeria, mobile OS, September 2026
    assert android + ios <= 100 and android > 5 * ios
    bars('tc-ng-mobile-os.svg',
         'StatCounter, September 2026: in Nigeria about 84% of mobile web traffic came from Android phones and about 16% from iPhones',
         'Phones in Nigeria by operating system (StatCounter, Sept 2026)',
         [('Android', round(android), GREEN), ('iOS (iPhone)', round(ios), GREY)], unit='%', maxv=100,
         note='share of mobile web page views, not of phones sold')
    day('tc-mobile-day.svg',
        'One normal day for a mobile developer: stand-up, building a screen, testing on real phones, fixing a crash report, preparing a store release',
        'A normal day for a mobile developer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'build a screen\nwith an assistant', 2.5, BLUE), ('12:00', 'lunch', 1, GREY),
         ('13:00', 'test on cheap\nand old phones', 1.5, ORANGE), ('14:30', 'fix a crash\nreport', 1.5, RED), ('16:00', 'store\nrelease', 1, GREEN)],
        'the phone is the hard part: slow networks, small batteries, and an app store between you and users')
    from svgkit import flowchart
    flowchart([('Programming Fundamentals, Git', 'data'), ('Mobile: what makes it different, the two platforms', 'prog'),
               ('Lifecycle, declarative UI, state, navigation', 'prog'), ('Offline data, networking, permissions', 'prog'),
               ('Performance, security, release', 'prog'), ('One framework deeply: Android, iOS, Flutter or React Native', 'fixed')],
              'tc-mobile-route.svg', 'The route through the vault for mobile: fundamentals, what makes mobile different, lifecycle and UI, offline data and networking, performance and release, then one framework deeply', OUT)


def lesson05():
    day('tc-game-day.svg',
        'One normal day for a game programmer: stand-up, building a double jump with the designer, fixing playtest bugs, a performance pass, a team playtest',
        'A normal day for a game programmer',
        [('10:00', 'stand-\nup', 0.5, GREY), ('10:30', 'build and tune\na double jump', 2, BLUE), ('12:30', 'lunch', 1, GREY),
         ('13:30', 'fix playtest\nbugs', 1.5, RED), ('15:00', 'make the level\nrun faster', 1.5, ORANGE), ('16:30', 'team\nplaytest', 1.5, GREEN)],
        'most of the job is feel and speed, judged by playing the game')
    laid2, laid2_us = 28, 33                  # GDC 2026 State of the Game Industry: laid off in the past two years
    neg = [(2024, 18), (2025, 30), (2026, 52)]  # think generative AI is having a negative impact on the industry
    assert laid2 < laid2_us and all(a[1] < b[1] for a, b in zip(neg, neg[1:]))
    bars('tc-gdc-layoffs.svg',
         'GDC 2026 State of the Game Industry: 28% of respondents were laid off in the past two years, 33% of US respondents',
         'Laid off in the past two years (GDC 2026 survey)',
         [('all respondents', laid2, RED), ('US respondents', laid2_us, RED)], unit='%', maxv=50,
         note='more than 2,300 game industry professionals answered')
    bars('tc-gdc-ai.svg',
         'GDC State of the Game Industry: the share of game developers who think generative AI is hurting the industry rose from 18% in 2024 to 30% in 2025 and 52% in 2026',
         'Think generative AI is hurting games (GDC survey)',
         [(f'{y} report', v, ORANGE) for y, v in neg], unit='%', maxv=60)
    from svgkit import flowchart
    flowchart([('Programming Fundamentals, maths for games', 'data'), ('Core game development 01-19: the 2D game', 'prog'),
               ('Build Rooftop Runner in one library', 'prog'), ('Core 20-31: 3D, physics, AI, multiplayer', 'prog'),
               ('One engine deeply: Godot, Unity or Unreal', 'prog'), ('Ship small games, finish them, put them on itch.io', 'fixed')],
              'tc-game-route.svg', 'The route through the vault for game development: fundamentals, the core 2D lessons, Rooftop Runner in one library, the 3D lessons, one engine deeply, then shipping small finished games', OUT)


DOT_HEAD = 'digraph { rankdir=LR; bgcolor="white"; pad=0.2; node [fontname="Helvetica", fontsize=12, shape=box, style="rounded,filled", fillcolor="#dbeafe"]; edge [color="#6b7280", fontname="Helvetica", fontsize=11];'


def lesson06():
    # BLS Occupational Outlook Handbook, 2025-35 edition (pages modified 30 Nov 2026)
    ds, swe, web, db = 35, 10, 5, 4
    assert ds > 3 * swe and swe > web > db
    bars('tc-bls-growth.svg',
         'US Bureau of Labor Statistics projections for 2025 to 2035: data scientists 35%, software developers 10%, web developers and digital designers 5%, database administrators and architects 4%',
         'Projected US job growth, 2025 to 2035 (BLS)',
         [('data scientists', ds, GREEN), ('software developers', swe, BLUE), ('web developers, designers', web, ORANGE),
          ('database admins, architects', db, GREY)], unit='%', maxv=40, note='projections from the 2025-35 edition, updated 30 November 2026')
    day('tc-ds-day.svg',
        'One normal day for a data scientist: stand-up, a question from the product team, cleaning and exploring data, checking an A/B test, presenting a finding',
        'A normal day for a data scientist',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'pin down the\nreal question', 1, GREEN), ('10:30', 'pull, clean and\nexplore the data', 1.5, BLUE),
         ('12:00', 'lunch', 1, GREY), ('13:00', 'check an\nA/B test', 2, ORANGE), ('15:00', 'present it\nto deciders', 2, GREEN)],
        'the job ends in a decision someone makes, not in a notebook')
    from svgkit import flowchart
    flowchart([('Programming Fundamentals (Python), Git', 'data'), ('Data Analysis: SQL, metrics, dashboards', 'prog'),
               ('Statistics: descriptive, inferential', 'prog'), ('Data Science: EDA, A/B tests, causal inference', 'prog'),
               ('Machine Learning: classical models, evaluation', 'prog'), ('Communicating findings to people who decide', 'fixed')],
              'tc-ds-route.svg', 'The route through the vault for data science: Python and Git, data analysis with SQL, statistics, the data science subject, classical machine learning, then communicating findings', OUT)


def lesson07():
    src = DOT_HEAD + """
      app [label="the bank app's\\ndatabase", fillcolor="#fef3c7"]; pay [label="payment\\nevents", fillcolor="#fef3c7"]; files [label="partner\\nCSV files", fillcolor="#fef3c7"];
      ingest [label="ingest\\n(copy it in)"]; wh [label="warehouse\\n(one clean store)", fillcolor="#d1fae5"]; tr [label="transform\\n(clean, join, check)"];
      dash [label="dashboards\\nfor managers", fillcolor="#e5e7eb"]; ml [label="models and\\nAI features", fillcolor="#e5e7eb"];
      app -> ingest; pay -> ingest; files -> ingest; ingest -> wh; wh -> tr; tr -> wh [label=" tidy tables"]; wh -> dash; wh -> ml; }"""
    save_dot(src, 'tc-de-pipeline.svg', 'A data pipeline: data from the app database, payment events and partner files is ingested into a warehouse, transformed into tidy tables, and used by dashboards and AI models', OUT)
    day('tc-de-day.svg',
        'One normal day for a data engineer: stand-up, a pipeline that failed overnight, building a new pipeline, a data quality check, a meeting with the data scientists',
        'A normal day for a data engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'fix last night\'s\nfailed load', 1.5, RED), ('11:00', 'start a new\npipeline', 1, BLUE),
         ('12:00', 'lunch', 1, GREY), ('13:00', 'finish it,\nwith tests', 2, BLUE), ('15:00', 'quality\nchecks', 1, ORANGE), ('16:00', 'meet the data\nscientists', 1, GREEN)],
        'good data engineering is invisible: the numbers are just there, correct, every morning')
    from svgkit import flowchart
    flowchart([('Programming Fundamentals (Python), Git', 'data'), ('Databases and SQL, data modelling', 'prog'),
               ('Data Engineering: warehouses, batch and streaming', 'prog'), ('Ingestion, Kafka, transformation with dbt', 'prog'),
               ('Orchestration, data quality, the cloud', 'prog'), ('Feeding AI: embeddings and retrieval data', 'fixed')],
              'tc-de-route.svg', 'The route through the vault for data engineering: Python and Git, databases and SQL, warehouses and streaming, ingestion and dbt, orchestration and quality, then feeding AI systems', OUT)


def lesson08():
    # Indeed Hiring Lab, 30 July 2025: machine learning engineer postings
    vs2020, vs_peak = 59, -47
    assert vs2020 > 0 > vs_peak
    bars('tc-ml-indeed.svg',
         'Indeed Hiring Lab: US machine learning engineer postings in early 2025 were 59% above early 2020 but 47% below their early 2022 peak',
         'US machine learning engineer postings, early 2025 (Indeed)',
         [('compared with early 2020', vs2020, GREEN), ('compared with the 2022 peak', vs_peak, RED)], unit='%', maxv=65,
         note='still far above before the pandemic, while most tech titles are below it')
    day('tc-ml-day.svg',
        'One normal day for a machine learning engineer: stand-up, preparing training data, launching and watching a training run, evaluating the model, shipping it behind an API',
        'A normal day for a machine learning engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'prepare the\ntraining data', 1.5, BLUE), ('11:00', 'launch a\ntraining run', 1, ORANGE),
         ('12:00', 'lunch', 1, GREY), ('13:00', 'evaluate: is it\nreally better?', 2, GREEN), ('15:00', 'ship it\nbehind an API', 2, BLUE)],
        'the model is one part; data, evaluation and serving are the rest')
    from svgkit import flowchart
    flowchart([('Python, maths: linear algebra, calculus, probability', 'data'), ('ML foundations, data tools, working with data', 'prog'),
               ('Model evaluation, classical ML', 'prog'), ('Deep learning: vision, sequences, NLP', 'prog'),
               ('Building and fine-tuning models', 'prog'), ('MLOps: serving and monitoring', 'fixed')],
              'tc-ml-route.svg', 'The route through the vault for machine learning engineering: Python and the maths, ML foundations and data, evaluation and classical ML, deep learning, building and fine-tuning, then MLOps', OUT)


def lesson09():
    src = DOT_HEAD + """
      swe [label="software engineer\\nbackend, APIs, tests,\\nproduction", fillcolor="#d1fae5"];
      llm [label="language model skills\\nprompts, RAG, tools,\\nagents, evals, cost", fillcolor="#fef3c7"];
      ai [label="AI engineer", fillcolor="#dbeafe"];
      swe -> ai [label=" most of the job"]; llm -> ai [label=" what's new"]; }"""
    save_dot(src, 'tc-ai-eng-mix.svg', 'An AI engineer is a software engineer who adds language model skills: prompts, retrieval, tools, agents, evaluation and cost control', OUT)
    day('tc-ai-eng-day.svg',
        'One normal day for an AI engineer: stand-up, improving a support assistant, running the evaluation set, cutting cost and latency, reviewing failures with the product team',
        'A normal day for an AI engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'improve the\nsupport assistant', 2.5, BLUE), ('12:00', 'lunch', 1, GREY),
         ('13:00', 'run the\neval set', 1, GREEN), ('14:00', 'cut cost\nand delay', 1.5, ORANGE), ('15:30', 'review failures\nwith product', 1.5, RED)],
        'the model is bought, not built; the work is making it reliable inside a real product')
    from svgkit import flowchart
    flowchart([('Software engineer basics: lesson 02 route', 'data'), ('How LLMs work, the model landscape, calling models', 'prog'),
               ('Prompts, structured output, RAG and embeddings', 'prog'), ('Tools, MCP and agents', 'prog'),
               ('Evals, safety, reliability, cost and latency', 'prog'), ('Fine-tuning and local models (when needed)', 'fixed')],
              'tc-ai-eng-route.svg', 'The route through the vault for AI engineering: software engineering first, then how LLMs work and calling them, prompts and RAG, tools and agents, evals and production, then fine-tuning and local models', OUT)


def lesson10():
    # ITJobsWatch, UK permanent jobs citing MLOps, six months to 9 December of each year (page updated 9 Dec 2026)
    perm = [(2024, 106), (2025, 202), (2026, 443)]
    assert perm[-1][1] / perm[0][1] > 4
    bars('tc-mlops-uk.svg',
         'ITJobsWatch: UK permanent job adverts mentioning MLOps in the six months to early December rose from 106 in 2024 to 202 in 2025 and 443 in 2026',
         'UK permanent job adverts mentioning MLOps (ITJobsWatch)',
         [(f'6 months to Dec {y}', v, GREEN) for y, v in perm], maxv=480,
         note='more than four times as many in two years; still a small share (0.36%) of all UK adverts')
    day('tc-mlops-day.svg',
        'One normal day for an AI infrastructure engineer: stand-up, an alert about slow answers, scaling GPU servers, rolling out a new model version safely, a cost review',
        'A normal day for an AI infrastructure engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'alert: answers\nare slow', 1.5, RED), ('11:00', 'add GPU\nservers', 1, ORANGE),
         ('12:00', 'lunch', 1, GREY), ('13:00', 'roll out the new\nmodel safely', 2, BLUE), ('15:00', 'GPU cost\nreview', 2, GREEN)],
        'the DevOps of AI: models are big, GPUs are scarce and expensive, and users notice every slow answer')
    from svgkit import flowchart
    flowchart([('Linux, networking, Docker (DevOps 01-03)', 'data'), ('CI/CD, observability, the cloud', 'prog'),
               ('Infrastructure as code, Kubernetes, SRE', 'prog'), ('ML basics and MLOps: tracking, serving, monitoring', 'prog'),
               ('GPUs: how they work, multi-GPU', 'prog'), ('Serving LLMs: local and open models, cost and latency', 'fixed')],
              'tc-mlops-route.svg', 'The route through the vault for AI infrastructure: Linux, networking and Docker, CI/CD and the cloud, infrastructure as code and SRE, MLOps, GPUs, then serving language models', OUT)


def lesson11():
    # BLS Occupational Outlook Handbook, 2025-35 edition
    arch, computer, admins = 8, 6, -4
    assert arch > computer > 0 > admins
    bars('tc-bls-infra.svg',
         'US Bureau of Labor Statistics projections for 2025 to 2035: computer network architects grow 8%, all computer jobs 6%, while network and computer systems administrators shrink 4%',
         'Projected US job change, 2025 to 2035 (BLS)',
         [('network architects', arch, GREEN), ('all computer jobs', computer, BLUE), ('systems administrators', admins, RED)],
         unit='%', maxv=10, note='the old hands-on admin job shrinks; designing and automating infrastructure grows')
    day('tc-devops-day.svg',
        'One normal day for a DevOps or site reliability engineer: stand-up, speeding up the deploy pipeline, a review of last week\'s outage, infrastructure changes in code, on-call handover',
        'A normal day for a DevOps engineer or SRE',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'speed up the\ndeploy pipeline', 2.5, BLUE), ('12:00', 'lunch', 1, GREY),
         ('13:00', 'review last\nweek\'s outage', 1, RED), ('14:00', 'change servers\nin code', 2, GREEN), ('16:00', 'on-call\nhandover', 1, ORANGE)],
        'the goal: every team ships safely, quickly, and nobody gets woken at 2 a.m.')
    from svgkit import flowchart
    flowchart([('How computers work, the physical layer', 'data'), ('Linux, networking, Docker', 'prog'),
               ('A VPS, CI/CD, secrets', 'prog'), ('Observability, the cloud', 'prog'),
               ('Infrastructure as code, Kubernetes', 'prog'), ('SRE and platform engineering', 'fixed')],
              'tc-devops-route.svg', 'The route through the vault for DevOps: how computers work, Linux, networking and Docker, a VPS with CI/CD and secrets, observability and the cloud, infrastructure as code and Kubernetes, then SRE and platform engineering', OUT)


def lesson12():
    sec, computer, alljobs = 21, 6, 3            # BLS 2025-35
    assert sec > 3 * computer and computer > alljobs
    bars('tc-bls-security.svg',
         'US Bureau of Labor Statistics projections for 2025 to 2035: information security analysts grow 21%, all computer jobs 6%, all jobs 3%',
         'Projected US job growth, 2025 to 2035 (BLS)',
         [('information security analysts', sec, GREEN), ('all computer jobs', computer, BLUE), ('all jobs', alljobs, GREY)],
         unit='%', maxv=25)
    ai, cloud, cant_find = 41, 36, 30            # ISC2 2025 Cybersecurity Workforce Study, 16,029 respondents
    assert ai > cloud > cant_find
    bars('tc-isc2-skills.svg',
         'ISC2 2025 Cybersecurity Workforce Study: AI was the most pressing skills need (41% of respondents), then cloud security (36%); 30% could not find people with the skills they needed',
         'What security teams are short of (ISC2 2025)',
         [('AI skills needed', ai, ORANGE), ('cloud security needed', cloud, BLUE), ('can\'t find skilled people', cant_find, RED)],
         unit='%', maxv=50, note='16,029 security professionals surveyed in 2025')
    day('tc-sec-day.svg',
        'One normal day for a security engineer: stand-up, checking overnight alerts, reviewing a new feature for security holes, testing an AI assistant against prompt injection, patching',
        'A normal day for a security engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'check the\nnight\'s alerts', 1.5, RED), ('11:00', 'review a new\nfeature', 1, BLUE),
         ('12:00', 'lunch', 1, GREY), ('13:00', 'attack the new\nAI assistant', 2, ORANGE), ('15:00', 'patch and\nwrite it up', 2, GREEN)],
        'think like an attacker, build like a defender, and write it down')
    src = DOT_HEAD + """
      sec [label="cyber security", fillcolor="#fef3c7"];
      red [label="red team\\n(attack, with permission)"]; blue [label="blue team\\n(detect and respond)"];
      app [label="application security\\n(secure the code)"]; cloud [label="cloud security"]; grc [label="governance, risk\\nand compliance"];
      ai [label="AI security\\n(agents, jailbreaks)", fillcolor="#d1fae5"];
      sec -> red; sec -> blue; sec -> app; sec -> cloud; sec -> grc; sec -> ai; }"""
    save_dot(src, 'tc-sec-areas.svg', 'The areas of cyber security: red team, blue team, application security, cloud security, governance risk and compliance, and the new area of AI security', OUT)
    from svgkit import flowchart
    flowchart([('Networking, Linux, programming basics', 'data'), ('Security fundamentals, cryptography', 'prog'),
               ('Network and web security, API security', 'prog'), ('Ethical hacking, attacks and threats', 'prog'),
               ('Security operations, cloud security', 'prog'), ('One area deeply: red, blue, appsec, cloud or GRC', 'fixed')],
              'tc-sec-route.svg', 'The route through the vault for cyber security: networking, Linux and programming, fundamentals and cryptography, network, web and API security, ethical hacking, security operations and cloud, then one area deeply', OUT)


def lesson13():
    v2023, v2024 = 600, 1070                     # NIBSS Instant Payment value, trillion naira
    vol2023, vol2024 = 9.7, 11.2                 # billion transactions processed by NIBSS
    assert v2024 / v2023 > 1.75 and vol2024 > vol2023
    bars('tc-nibss.svg',
         'NIBSS data: value moved through NIBSS Instant Payment rose from about 600 trillion naira in 2023 to about 1,070 trillion naira (1.07 quadrillion) in 2024',
         'Money moved by instant transfer in Nigeria (NIBSS, trillion naira)',
         [('2023', v2023, BLUE), ('2024', v2024, GREEN)], maxv=1200,
         note='transactions processed by NIBSS: 9.7 billion in 2023, 11.2 billion in 2024')
    day('tc-fintech-day.svg',
        'One normal day for a fintech engineer: stand-up, investigating a failed transfer, building a payment feature safely, reviewing fraud model alerts, a compliance check',
        'A normal day for a fintech engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'trace a failed\ntransfer', 1.5, RED), ('11:00', 'build a payment\nfeature', 1, BLUE),
         ('12:00', 'lunch', 1, GREY), ('13:00', 'finish it: retries,\nno double-charge', 1.5, BLUE), ('14:30', 'fraud alerts\nreview', 1.5, ORANGE), ('16:00', 'compliance\ncheck', 1, GREEN)],
        'every bug is somebody\'s money; correctness beats speed')
    from svgkit import flowchart
    flowchart([('Software engineer route (lesson 02), backend first', 'data'), ('Databases: transactions and ACID', 'prog'),
               ('APIs: idempotency and retries', 'prog'), ('Build a payment system (Backend 16)', 'prog'),
               ('Security: web, API, cryptography', 'prog'), ('Fraud and credit: data science and ML basics', 'fixed')],
              'tc-fintech-route.svg', 'The route through the vault for fintech: the software engineer route with backend first, database transactions, idempotent APIs, building a payment system, security, then data science and ML for fraud and credit', OUT)


def lesson14():
    before, after = 8, 50                        # public company transcripts mentioning the role, 2024 vs 2025 (AlphaSense, via WSJ)
    assert after > 6 * before
    bars('tc-fde-mentions.svg',
         'AlphaSense data reported by the Wall Street Journal: public company earnings-call transcripts mentioning forward deployed engineers rose from 8 in 2024 to 50 in 2025',
         'Company earnings calls mentioning forward deployed engineers',
         [('2024', before, BLUE), ('2025', after, GREEN)], maxv=60,
         note='Indeed job adverts for the role grew more than tenfold over the same years')
    day('tc-fde-day.svg',
        'One normal day for a forward deployed engineer: stand-up with the customer\'s team, connecting the AI product to their systems, a workshop with their staff, fixing what broke, reporting back to your own product team',
        'A normal day for a forward deployed engineer',
        [('9:00', 'stand-up at the\ncustomer', 0.5, GREY), ('9:30', 'connect the AI to\ntheir old systems', 2.5, BLUE), ('12:00', 'lunch', 1, GREY),
         ('13:00', 'workshop with\ntheir staff', 1.5, GREEN), ('14:30', 'fix what\nbroke', 1.5, RED), ('16:00', 'report to your\nproduct team', 1, ORANGE)],
        'half engineer, half consultant: you write code, but in someone else\'s building')
    src = DOT_HEAD + """
      vendor [label="AI company\\n(the product)", fillcolor="#dbeafe"]; fde [label="forward deployed\\nengineer", fillcolor="#fef3c7"];
      cust [label="customer: a bank,\\nhospital, government", fillcolor="#d1fae5"];
      vendor -> fde [label=" sends"]; fde -> cust [label=" makes it work inside"]; cust -> fde [label=" real problems"]; fde -> vendor [label=" what to build next"]; }"""
    save_dot(src, 'tc-fde-flow.svg', 'A forward deployed engineer goes from an AI company to a customer, makes the product work inside the customer\'s business, and brings what they learn back to the product team', OUT)
    from svgkit import flowchart
    flowchart([('Software engineer route, two or three years', 'data'), ('AI engineering: RAG, tools, agents, evals', 'prog'),
               ('Integration: APIs, databases, data pipelines', 'prog'), ('Security and the cloud: what customers fear', 'prog'),
               ('One industry\'s language: banking, health, oil and gas', 'prog'), ('Communication: workshops and writing', 'fixed')],
              'tc-fde-route.svg', 'The route to forward deployed engineering: two or three years of software engineering, AI engineering, integration skills, security and cloud, one industry, then communication', OUT)


def lesson15():
    src = DOT_HEAD + """
      users [label="users and the business\\nwhat they need, what pays", fillcolor="#d1fae5"];
      tech [label="AI and technology\\nwhat's possible, what it costs,\\nhow it fails", fillcolor="#fef3c7"];
      people [label="people\\nleading designers and\\nengineers without being their boss", fillcolor="#e5e7eb"];
      pm [label="AI product manager", fillcolor="#dbeafe"];
      users -> pm; tech -> pm; people -> pm; }"""
    save_dot(src, 'tc-aipm-mix.svg', 'An AI product manager combines three things: understanding users and the business, knowing what AI can and cannot do, and leading people without being their boss', OUT)
    day('tc-aipm-day.svg',
        'One normal day for an AI product manager: stand-up, talking to customers, reading the evaluation results with engineers, deciding what to cut, writing the plan for the next feature',
        'A normal day for an AI product manager',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'talk to\ncustomers', 1.5, GREEN), ('11:00', 'read evals with\nthe engineers', 1, ORANGE),
         ('12:00', 'lunch', 1, GREY), ('13:00', 'decide what\nto cut', 1.5, RED), ('14:30', 'write the plan for\nthe next feature', 2.5, BLUE)],
        'the job is deciding what gets built, and saying no to almost everything else')
    from svgkit import flowchart
    flowchart([('Using AI as a person first', 'data'), ('Software engineering: how teams build', 'prog'),
               ('Data analysis: metrics and A/B tests', 'prog'), ('AI engineering basics: how LLMs work, evals', 'prog'),
               ('Product skills: users, priorities, writing (not in the vault yet)', 'prog'), ('Ship one AI feature with a team', 'fixed')],
              'tc-aipm-route.svg', 'The route to AI product management: using AI yourself, how software teams build, metrics and A/B tests, AI engineering basics and evals, product skills (not in the vault yet), then shipping one AI feature with a team', OUT)


def lesson16():
    hw, swe = 161740, 134040                     # BLS median pay, May 2025, US dollars a year
    assert hw - swe == 27700
    bars('tc-hw-pay.svg',
         'US Bureau of Labor Statistics median pay in May 2025: computer hardware engineers 161,740 dollars a year, software developers 134,040 dollars',
         'US median pay, May 2025 (BLS, thousand dollars a year)',
         [('computer hardware engineers', round(hw / 1000, 1), GREEN), ('software developers', round(swe / 1000, 1), BLUE)], maxv=180,
         note='hardware engineers earn about 27,700 dollars more at the median; there are far fewer of them (76,100 jobs)')
    tech, eng, cs = 26400, 27300, 13400          # SIA and Oxford Economics, July 2023: jobs at risk of going unfilled by 2030
    assert tech + eng + cs == 67100
    bars('tc-chip-gap.svg',
         'Semiconductor Industry Association and Oxford Economics, 2023: about 67,000 US chip industry jobs could go unfilled by 2030: 27,300 engineers, 26,400 technicians and 13,400 computer scientists',
         'US chip jobs that could go unfilled by 2030 (SIA, 2023)',
         [('engineers', eng, GREEN), ('technicians', tech, ORANGE), ('computer scientists', cs, BLUE)], maxv=32000,
         note='67,100 in all: a projection made in 2023, not a count')
    day('tc-hw-day.svg',
        'One normal day for a chip design engineer: stand-up, writing hardware description code for a block of the chip, running simulations, reviewing timing results, a design review',
        'A normal day for a chip design engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'describe a chip\nblock in Verilog', 2.5, BLUE), ('12:00', 'lunch', 1, GREY),
         ('13:00', 'simulate: does\nit work?', 1.5, ORANGE), ('14:30', 'check timing\nand power', 1.5, RED), ('16:00', 'design\nreview', 1, GREEN)],
        'a bug in software is a patch; a bug in a chip can cost millions of dollars and months')
    from svgkit import flowchart
    flowchart([('Electricity, digital and analogue (Hardware 01-02)', 'data'), ('How computers work, data representation', 'prog'),
               ('Computer architecture: datapath, pipelining, caches', 'prog'), ('GPUs and parallel computing', 'prog'),
               ('Digital design and Verilog (not in the vault yet)', 'prog'), ('A degree in electrical or computer engineering, often a master\'s', 'fixed')],
              'tc-hw-route.svg', 'The route to chip engineering: electricity and digital logic, how computers work, computer architecture, GPUs, digital design and Verilog (not in the vault yet), and usually an electrical or computer engineering degree', OUT)


def lesson17():
    src = DOT_HEAD + """
      sense [label="sensors\\n(temperature, current,\\nposition)", fillcolor="#fef3c7"];
      mcu [label="microcontroller\\nrunning your code", fillcolor="#dbeafe"];
      act [label="actuators\\n(motor, relay, valve)", fillcolor="#d1fae5"];
      world [label="the machine and\\nthe world around it", fillcolor="#e5e7eb"];
      sense -> mcu [label=" readings"]; mcu -> act [label=" commands"]; act -> world; world -> sense [label=" changes"]; }"""
    save_dot(src, 'tc-embedded-loop.svg', 'An embedded system is a loop: sensors read the world, a microcontroller runs your code, actuators change the machine, and the sensors read the result', OUT)
    elec, mech, hw, electronics = 10, 11, 9, 4   # BLS 2025-35
    assert mech > elec > hw > electronics
    bars('tc-bls-eng.svg',
         'US Bureau of Labor Statistics projections for 2025 to 2035: mechanical engineers 11%, electrical engineers 10%, computer hardware engineers 9%, electronics engineers 4%',
         'Projected US job growth, 2025 to 2035 (BLS)',
         [('mechanical engineers', mech, GREEN), ('electrical engineers', elec, GREEN), ('computer hardware engineers', hw, BLUE),
          ('electronics engineers', electronics, ORANGE)], unit='%', maxv=14, note='all engineers 8%, all jobs 3%')
    day('tc-embedded-day.svg',
        'One normal day for an embedded engineer: stand-up, writing firmware for a sensor, debugging on the bench with an oscilloscope, a power-use test, a design review with the mechanical engineer',
        'A normal day for an embedded engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'write firmware\nfor a sensor', 2.5, BLUE), ('12:00', 'lunch', 1, GREY),
         ('13:00', 'debug on the bench\n(oscilloscope)', 1.5, RED), ('14:30', 'battery-life\ntest', 1.5, ORANGE), ('16:00', 'review with\nmechanical', 1, GREEN)],
        'code that runs on a small chip, with little memory, inside a machine that must not fail')
    from svgkit import flowchart
    flowchart([('Programming Fundamentals, then C', 'data'), ('Electricity, digital and analogue, embedded systems', 'prog'),
               ('Microcontrollers, communication protocols, IoT', 'prog'), ('Mechatronics: sensors, actuators, system models', 'prog'),
               ('Control theory: feedback and PID', 'prog'), ('Design and prototyping: build a real device', 'fixed')],
              'tc-embedded-route.svg', 'The route through the vault for embedded and mechatronics: programming then C, electricity and embedded systems, microcontrollers and protocols, mechatronics, control theory, then design and prototyping a real device', OUT)


def lesson18():
    share = [('China', 43.5), ('Japan', 9.7), ('United States', 8.4), ('South Korea', 8.4), ('Germany', 6.0)]   # IFR World Robotics 2025
    assert all(a[1] >= b[1] for a, b in zip(share, share[1:])) and sum(v for _, v in share) < 100
    bars('tc-ifr-stock.svg',
         'International Federation of Robotics, World Robotics 2025: of about 4.66 million industrial robots working in 2024, China had 43.5%, Japan 9.7%, the United States 8.4%, South Korea 8.4% and Germany 6.0%',
         'Where the world\'s factory robots are (IFR, 2024)',
         [(c, v, GREEN if c == 'China' else BLUE) for c, v in share], unit='%', maxv=50,
         note='about 4.66 million robots at work; 542,000 installed in 2024 alone')
    ai, robots, energy = 86, 58, 41              # WEF Future of Jobs 2025: share of employers expecting the technology to transform their business by 2030
    assert ai > robots > energy
    bars('tc-wef-robots.svg',
         'World Economic Forum Future of Jobs 2025: 86% of employers expect AI to transform their business by 2030, 58% expect robots and autonomous systems to, and 41% energy technologies',
         'Employers expecting a technology to transform their business by 2030 (WEF)',
         [('AI and information processing', ai, ORANGE), ('robots and autonomous systems', robots, GREEN), ('energy generation and storage', energy, BLUE)],
         unit='%', maxv=100)
    day('tc-robotics-day.svg',
        'One normal day for a robotics engineer: stand-up, tuning the arm\'s motion planner, testing on the real robot, debugging the camera\'s perception, a safety review',
        'A normal day for a robotics engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'tune the motion\nplanner in simulation', 2.5, BLUE), ('12:00', 'lunch', 1, GREY),
         ('13:00', 'test on the\nreal robot', 1.5, ORANGE), ('14:30', 'fix what the\ncamera misread', 1.5, RED), ('16:00', 'safety\nreview', 1, GREEN)],
        'works in simulation is the start; works on the real robot, every time, safely, is the job')
    from svgkit import flowchart
    flowchart([('Programming (Python, C++), maths: linear algebra', 'data'), ('Robotics: sensors, actuators, transforms, kinematics', 'prog'),
               ('Dynamics, control, motion planning', 'prog'), ('State estimation, localisation and SLAM', 'prog'),
               ('ROS, safety and real-time', 'prog'), ('Vision and learning: computer vision, deep learning', 'fixed')],
              'tc-robotics-route.svg', 'The route through the vault for robotics: programming and linear algebra, sensors, actuators and kinematics, dynamics, control and planning, localisation and SLAM, ROS and safety, then computer vision and learning', OUT)


def lesson19():
    ind, eng, alljobs = 12, 8, 3                 # BLS 2025-35
    assert ind > eng > alljobs
    bars('tc-bls-industrial.svg',
         'US Bureau of Labor Statistics projections for 2025 to 2035: industrial engineers 12%, all engineers 8%, all jobs 3%',
         'Projected US job growth, 2025 to 2035 (BLS)',
         [('industrial engineers', ind, GREEN), ('all engineers', eng, BLUE), ('all jobs', alljobs, GREY)], unit='%', maxv=15,
         note='the BLS has no "systems engineer" job; industrial engineering is its closest count')
    src = DOT_HEAD.replace('rankdir=LR', 'rankdir=TB') + """
      need [label="what the users need", fillcolor="#fef3c7"]; req [label="requirements"]; arch [label="architecture:\\nparts and interfaces"];
      parts [label="build the parts\\n(software, hardware, people)", fillcolor="#d1fae5"];
      integ [label="put them together\\nand test"]; valid [label="does it meet\\nthe need?", fillcolor="#fef3c7"];
      need -> req -> arch -> parts -> integ -> valid; valid -> need [label=" if not, back round", style=dashed]; }"""
    save_dot(src, 'tc-se-loop.svg', 'A systems engineer runs the whole loop: users\' needs become requirements, then an architecture of parts and interfaces, the parts are built, put together and tested, and checked against the original need', OUT)
    day('tc-se-day.svg',
        'One normal day for a systems engineer: stand-up, a requirements session with users, an interface meeting between two teams, a trade study, a test review',
        'A normal day for a systems engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'requirements\nwith users', 1.5, GREEN), ('11:00', 'interface: team A\nmeets team B', 1, BLUE),
         ('12:00', 'lunch', 1, GREY), ('13:00', 'trade study:\noption 1 or 2?', 2, ORANGE), ('15:00', 'test\nreview', 2, RED)],
        'nobody else owns the whole; the systems engineer does')
    from svgkit import flowchart
    flowchart([('Systems Engineering 01-04: thinking in systems', 'data'), ('Requirements, the lifecycle and the V-model', 'prog'),
               ('Architecture, interfaces, trade studies', 'prog'), ('Verification, validation, risk and failure', 'prog'),
               ('Operations research, simulation, reliability', 'prog'), ('Plus one domain: software, power, telecoms or manufacturing', 'fixed')],
              'tc-se-route.svg', 'The route through the vault for systems engineering: thinking in systems, requirements and the V-model, architecture and trade studies, verification and risk, operations research, simulation and reliability, then one domain', OUT)


def lesson20():
    xr, quest, next_year = 44.4, -42.3, 33.5     # IDC, 23 March 2026
    assert xr > next_year > 0 > quest
    bars('tc-idc-xr.svg',
         'IDC: worldwide XR device shipments grew 44.4% in 2025, driven by smart glasses, while shipments of Meta\'s Quest headsets fell 42.3%; IDC forecasts 33.5% growth in 2026',
         'XR devices shipped worldwide, change in 2025 (IDC)',
         [('all XR devices (mostly glasses)', xr, GREEN), ('Meta Quest headsets', quest, RED), ('forecast for 2026', next_year, BLUE)],
         unit='%', maxv=50, note='the growth moved from headsets to smart glasses')
    day('tc-xr-day.svg',
        'One normal day for an XR engineer: stand-up, building a training scene in a game engine, testing in the headset, fixing what makes users dizzy, a session with the client\'s trainers',
        'A normal day for an XR engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'build a training\nscene in Unity', 2.5, BLUE), ('12:00', 'lunch', 1, GREY),
         ('13:00', 'test in the\nheadset', 1, ORANGE), ('14:00', 'fix what makes\npeople dizzy', 1.5, RED), ('15:30', 'session with\nthe trainers', 1.5, GREEN)],
        'game development skills, with a body in the loop: frame rate and comfort are safety issues')
    from svgkit import flowchart
    flowchart([('Programming Fundamentals, maths: vectors and matrices', 'data'), ('Game development core: loop, input, 3D space', 'prog'),
               ('Computer graphics: transforms and rendering', 'prog'), ('Three.js in the browser, or one engine: Unity or Unreal', 'prog'),
               ('Performance: the 3D frame budget', 'prog'), ('XR itself: headsets, hand tracking, comfort (not in the vault yet)', 'fixed')],
              'tc-xr-route.svg', 'The route to XR engineering: programming and vector maths, the game development core and 3D space, computer graphics, Three.js or a game engine, the 3D frame budget, then XR itself (not in the vault yet)', OUT)


def lesson21():
    src = DOT_HEAD.replace('rankdir=LR', 'rankdir=TB') + """
      app [label="applications: chemistry, materials,\\nfinance, cryptography", fillcolor="#d1fae5"];
      alg [label="algorithms: Shor, Grover,\\nsimulation of molecules"];
      sw [label="software: languages, compilers,\\nerror correction", fillcolor="#dbeafe"];
      ctl [label="control electronics:\\nmicrowave pulses, cryogenics"];
      hw [label="the qubits: physics\\n(superconductors, ions, light)", fillcolor="#fef3c7"];
      app -> alg -> sw -> ctl -> hw; }"""
    save_dot(src, 'tc-quantum-stack.svg', 'The quantum computing stack: applications on top, then algorithms, software and error correction, control electronics, and the physical qubits at the bottom; each layer is a different job', OUT)
    day('tc-quantum-day.svg',
        'One normal day for a quantum software engineer: stand-up, writing a circuit, running it on a simulator, running it on real quantum hardware and comparing the noise, reading a new paper',
        'A normal day for a quantum software engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'write a\nquantum circuit', 2, BLUE), ('11:30', 'simulate it', 0.5, ORANGE),
         ('12:00', 'lunch', 1, GREY), ('13:00', 'run on real hardware:\nhow noisy?', 2, RED), ('15:00', 'read a\nnew paper', 2, GREEN)],
        'half engineering, half research: the field changes every few months')
    from svgkit import flowchart
    flowchart([('Maths: complex numbers, linear algebra, probability', 'data'), ('Programming (Python), algorithms', 'prog'),
               ('Theory of computation: P, NP and BQP', 'prog'), ('Quantum computing: qubits, gates, circuits (not in the vault yet)', 'prog'),
               ('Cryptography: why Shor matters, post-quantum', 'prog'), ('Usually a physics, maths or CS degree, often a PhD', 'fixed')],
              'tc-quantum-route.svg', 'The route to quantum computing: complex numbers, linear algebra and probability, programming and algorithms, the theory of computation, quantum computing itself (not in the vault yet), cryptography, and usually a physics, maths or computer science degree', OUT)


def lesson22():
    pv, bio, hydro, wind, total = 7.3, 2.6, 2.3, 1.9, 16.6   # IRENA-ILO Annual Review 2025, million jobs in 2024
    assert pv + bio + hydro + wind < total and pv > bio > hydro > wind
    bars('tc-irena-jobs.svg',
         'IRENA and ILO: 16.6 million people worked in renewable energy in 2024; solar PV employed 7.3 million, liquid biofuels 2.6 million, hydropower 2.3 million and wind 1.9 million',
         'Renewable energy jobs worldwide in 2024 (IRENA-ILO, millions)',
         [('solar PV', pv, ORANGE), ('liquid biofuels', bio, GREEN), ('hydropower', hydro, BLUE), ('wind', wind, BLUE)], maxv=8.5,
         note='16.6 million in all, up only 2.3% on 2023; China had 44% of them')
    day('tc-climate-day.svg',
        'One normal day for a climate tech software engineer: stand-up, forecasting tomorrow\'s solar output, fixing data from a mini-grid\'s meters, tuning battery charging, a call with field technicians',
        'A normal day for a climate tech software engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'forecast tomorrow\'s\nsolar output', 2, ORANGE), ('11:30', 'fix meter\ndata', 0.5, RED),
         ('12:00', 'lunch', 1, GREY), ('13:00', 'tune battery\ncharging', 2, GREEN), ('15:00', 'call with field\ntechnicians', 2, BLUE)],
        'software and data skills, applied to sun, wind, batteries and the grid')
    from svgkit import flowchart
    flowchart([('Programming, data analysis, statistics', 'data'), ('Electricity and embedded systems (meters, inverters)', 'prog'),
               ('IoT: devices that report from the field', 'prog'), ('Machine learning: forecasting and optimisation', 'prog'),
               ('Control and operations research: running the grid', 'prog'), ('Energy systems themselves (not in the vault yet)', 'fixed')],
              'tc-climate-route.svg', 'The route to climate tech: programming, data analysis and statistics, electricity and embedded systems, IoT, machine learning for forecasting, control and operations research, then energy systems (not in the vault yet)', OUT)


def lesson23():
    rows = [('software developers', 10, GREEN), ('QA analysts and testers', 6, BLUE),
            ('systems administrators', -4, RED), ('computer programmers', -7, RED)]   # BLS 2025-35
    assert [v for _, v, _ in rows] == sorted([v for _, v, _ in rows], reverse=True)
    bars('tc-bls-losing.svg',
         'US Bureau of Labor Statistics projections for 2025 to 2035: software developers grow 10%, QA analysts and testers 6%, while network and computer systems administrators shrink 4% and computer programmers 7%',
         'Projected US job change, 2025 to 2035 (BLS)',
         rows, unit='%', maxv=12, note='the jobs that only carry out instructions shrink; the ones that decide and design grow')
    src = DOT_HEAD + """
      a [label="systems administrator", fillcolor="#fee2e2"]; a2 [label="DevOps, cloud, SRE\\n(lesson 11)", fillcolor="#d1fae5"];
      b [label="manual tester", fillcolor="#fee2e2"]; b2 [label="test automation, QA engineer,\\nAI evals (lesson 09)", fillcolor="#d1fae5"];
      c [label="programmer who codes\\nto a written spec", fillcolor="#fee2e2"]; c2 [label="software engineer\\nwho designs (lesson 02)", fillcolor="#d1fae5"];
      d [label="pure frontend developer", fillcolor="#fee2e2"]; d2 [label="design engineer or\\nfull-stack (lesson 03)", fillcolor="#d1fae5"];
      a -> a2; b -> b2; c -> c2; d -> d2; }"""
    save_dot(src, 'tc-moves.svg', 'Where people in shrinking jobs can move: systems administrator to DevOps, cloud or SRE; manual tester to test automation or AI evaluation; programmer to software engineer; pure frontend to design engineer or full-stack', OUT)


def lesson24():
    rows = [('data scientists', 35, GREEN), ('research scientists (AI)', 22, GREEN), ('information security', 21, GREEN),
            ('health information technologists', 16, GREEN), ('industrial engineers', 12, BLUE), ('mechanical engineers', 11, BLUE),
            ('software developers', 10, BLUE), ('hardware engineers', 9, BLUE), ('network architects', 8, BLUE),
            ('aerospace engineers', 8, BLUE), ('biomedical engineers', 8, BLUE), ('web developers, designers', 5, ORANGE),
            ('database admins, architects', 4, ORANGE), ('systems administrators', -4, RED), ('computer programmers', -7, RED)]
    assert [v for _, v, _ in rows] == sorted([v for _, v, _ in rows], reverse=True)
    bars('tc-bls-all.svg',
         'Every US Bureau of Labor Statistics projection used in this subject, 2025 to 2035: data scientists 35%, computer and information research scientists 22%, information security analysts 21%, health information technologists 16%, industrial engineers 12%, mechanical engineers 11%, software developers 10%, hardware engineers 9%, network architects, aerospace engineers and biomedical engineers 8% each, web developers and designers 5%, database administrators and architects 4%, systems administrators minus 4%, computer programmers minus 7%',
         'Projected US job change, 2025 to 2035: all the BLS figures in this subject',
         rows, unit='%', maxv=40, note='all jobs: 3%; all computer jobs: 6%; all engineers: 8%')
    from svgkit import flowchart
    flowchart([('Try three areas: one small project each (2-3 weeks)', 'data'), ('Pick the one that kept you curious', 'prog'),
               ('Follow its route through the vault, in order', 'prog'), ('Build its proof project, finished and public', 'prog'),
               ('Get the first job: often the software engineer door', 'prog'), ('Aim for senior: own work end to end', 'fixed')],
              'tc-plan.svg', 'Making your plan: try three areas with one small project each, pick the one that kept you curious, follow its route through the vault, build its proof project, get the first job, then aim for senior', OUT)


def lesson25():
    now, later, upside = 630, 1800, 2300         # WEF and McKinsey, April 2024: space economy, billion US dollars
    assert later / now > 2.8 and upside > later
    bars('tc-space-economy.svg',
         'World Economic Forum and McKinsey, 2024: the global space economy was worth about 630 billion dollars in 2023 and could reach 1.8 trillion by 2035, or 2.3 trillion in an upside case',
         'The space economy (WEF and McKinsey, billion US dollars)',
         [('2023', now, BLUE), ('2035 forecast', later, GREEN), ('2035 upside case', upside, GREEN)], maxv=2500,
         note='most of the growth is in what satellites make possible: communications, navigation, Earth observation')
    src = DOT_HEAD + """
      sat [label="satellite\\n(sensors, radio,\\nflight software)", fillcolor="#fef3c7"];
      gs [label="ground station\\n(antennas, receivers)", fillcolor="#dbeafe"];
      data [label="data processing\\n(images, signals)", fillcolor="#dbeafe"];
      apps [label="services: maps, weather,\\nfarm and flood monitoring,\\ninternet, navigation", fillcolor="#d1fae5"];
      sat -> gs [label=" radio"]; gs -> sat [label=" commands"]; gs -> data -> apps; }"""
    save_dot(src, 'tc-space-chain.svg', 'A space system: the satellite talks by radio to a ground station, which sends it commands and passes its data on for processing into services like maps, weather, farm and flood monitoring, internet and navigation', OUT)
    day('tc-space-day.svg',
        'One normal day for a space systems engineer: stand-up, checking the satellite\'s health data, testing flight software on a model of the satellite, planning tomorrow\'s imaging passes, a design review',
        'A normal day for a space systems engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'check the\nsatellite\'s health', 1.5, RED), ('11:00', 'test flight\nsoftware', 1, BLUE),
         ('12:00', 'lunch', 1, GREY), ('13:00', 'test flight software\non the test bench', 1.5, BLUE), ('14:30', 'plan tomorrow\'s\nimaging passes', 1.5, ORANGE), ('16:00', 'design\nreview', 1, GREEN)],
        'nobody can fix a satellite once it\'s up: everything is tested twice on the ground')
    from svgkit import flowchart
    flowchart([('Maths and physics: vectors, calculus, gravity', 'data'), ('Astronomy: spaceflight, orbits, light', 'prog'),
               ('Rigid body dynamics and control theory', 'prog'), ('Embedded systems, radio, signal processing', 'prog'),
               ('Image processing and data: Earth observation', 'prog'), ('Systems engineering: the space industry\'s method', 'fixed')],
              'tc-space-route.svg', 'The route through the vault for space systems: maths and physics, astronomy and spaceflight, rigid body dynamics and control, embedded systems, radio and signal processing, image processing and data, then systems engineering', OUT)


def lesson26():
    hit, bme, alljobs = 16, 8, 3                 # BLS 2025-35
    assert hit > bme > alljobs
    bars('tc-bls-health.svg',
         'US Bureau of Labor Statistics projections for 2025 to 2035: health information technologists 16%, bioengineers and biomedical engineers 8%, all jobs 3%',
         'Projected US job growth, 2025 to 2035 (BLS)',
         [('health information technologists', hit, GREEN), ('biomedical engineers', bme, BLUE), ('all jobs', alljobs, GREY)],
         unit='%', maxv=20, note='biomedical engineers: 23,800 jobs; health information technologists: 42,000')
    src = DOT_HEAD + """
      ht [label="health tech", fillcolor="#fef3c7"];
      dev [label="medical devices\\n(monitors, pumps, implants)\\nembedded + signals"];
      img [label="medical imaging\\n(X-ray, scans)\\nimage processing + ML"];
      sw [label="health software and data\\n(records, telemedicine)\\nsoftware + privacy"];
      eq [label="hospital equipment\\n(install, maintain, repair)\\nclinical engineering"];
      ht -> dev; ht -> img; ht -> sw; ht -> eq; }"""
    save_dot(src, 'tc-health-areas.svg', 'The areas of biomedical and health tech: medical devices (embedded systems and signals), medical imaging (image processing and ML), health software and data (software and privacy), and hospital equipment (clinical engineering)', OUT)
    day('tc-health-day.svg',
        'One normal day for a medical device software engineer: stand-up, writing firmware for a heart monitor, filtering a noisy ECG signal, writing up a risk analysis, a review with a clinician',
        'A normal day for a medical device engineer',
        [('9:00', 'stand-\nup', 0.5, GREY), ('9:30', 'firmware for a\nheart monitor', 2.5, BLUE), ('12:00', 'lunch', 1, GREY),
         ('13:00', 'filter a noisy\nECG signal', 1.5, ORANGE), ('14:30', 'risk analysis:\nwhat if it fails?', 1.5, RED), ('16:00', 'review with\na clinician', 1, GREEN)],
        'a bug here can hurt a patient: everything is documented, tested and approved')
    from svgkit import flowchart
    flowchart([('Programming, maths, statistics', 'data'), ('Embedded systems and signal processing', 'prog'),
               ('Image processing and computer vision', 'prog'), ('Data, privacy and security for health records', 'prog'),
               ('Risk, reliability and safety (FMEA)', 'prog'), ('Biology, physiology and device rules (not in the vault yet)', 'fixed')],
              'tc-health-route.svg', 'The route to biomedical and health tech: programming, maths and statistics, embedded systems and signal processing, image processing and computer vision, data privacy and security, risk and reliability, then biology, physiology and device rules (not in the vault yet)', OUT)


if __name__ == '__main__':
    lesson01()
    lesson02()
    lesson03()
    lesson04()
    lesson05()
    lesson06()
    lesson07()
    lesson08()
    lesson09()
    lesson10()
    lesson11()
    lesson12()
    lesson13()
    lesson14()
    lesson15()
    lesson16()
    lesson17()
    lesson18()
    lesson19()
    lesson20()
    lesson21()
    lesson22()
    lesson23()
    lesson24()
    lesson25()
    lesson26()
