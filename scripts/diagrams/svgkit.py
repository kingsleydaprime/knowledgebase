"""Shared SVG drawing helpers for the diagram scripts in this folder. No libraries needed."""
import os
import re
import subprocess

INK = '#1f2933'        # text and outlines
GRID = '#cbd2d9'       # grid lines
PIX = '#3b82f6'        # lit pixels
PIX2 = '#93c5fd'       # mirrored / secondary pixels
TRUE = '#dc2626'       # the true (ideal) shape
ACCENT = '#059669'     # constructions, results
BG = '#ffffff'


def subscripts(s):
    """Draw maths names like x_k, d_lower, y_0 with a real lowered subscript instead of the underscore."""
    parts = re.split(r'(?<![A-Za-z0-9])([A-Za-z])_([A-Za-z0-9]+)', s)
    out = [parts[0]]
    for i in range(1, len(parts), 3):
        base, sub, rest = parts[i], parts[i + 1], parts[i + 2]
        out.append(f'{base}<tspan dy="0.3em" font-size="75%">{sub}</tspan>')
        if rest:   # the text after the subscript goes back up to the normal line
            out.append(f'<tspan dy="-0.3em">{rest}</tspan>')
    return ''.join(out)


class Svg:
    subscripts = False   # a diagram script sets Svg.subscripts = True to turn x_k into x with subscript k

    def __init__(self, w, h, title):
        self.w, self.h, self.parts = w, h, []
        self.title = title

    def add(self, s):
        self.parts.append(s)

    def line(self, x1, y1, x2, y2, color=INK, width=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                 f'stroke="{color}" stroke-width="{width}"{d}/>')

    def rect(self, x, y, w, h, fill, stroke='none', width=1, opacity=1):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{width}" fill-opacity="{opacity}"/>')

    def circle(self, x, y, r, fill, stroke='none'):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}"/>')

    def text(self, x, y, s, size=13, color=INK, anchor='middle', weight='normal'):
        s = str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        if self.subscripts:
            s = subscripts(s)
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" '
                 f'text-anchor="{anchor}" font-weight="{weight}" '
                 f'font-family="system-ui, sans-serif">{s}</text>')

    def path(self, d, color, width=2, fill='none', dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="{fill}"{da}/>')

    def save(self, name, out):
        os.makedirs(out, exist_ok=True)
        body = '\n'.join(self.parts)
        title = self.title.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
               f'width="{self.w}" height="{self.h}" role="img">\n<title>{title}</title>\n'
               f'<rect width="100%" height="100%" rx="8" fill="{BG}"/>\n{body}\n</svg>\n')
        with open(os.path.join(out, name), 'w') as f:
            f.write(svg)
        print(f'{name}: {len(svg)} bytes')


FONT = 'Helvetica,Arial,sans-serif'


def save_dot(src, name, title, out):
    svg = subprocess.run(['dot', '-Tsvg'], input=src, capture_output=True, text=True, check=True).stdout
    svg = re.sub(r'<\?xml.*?\?>\s*', '', svg)
    svg = re.sub(r'<!DOCTYPE.*?>\s*', '', svg, flags=re.S)
    svg = re.sub(r'<!--.*?-->\s*', '', svg, flags=re.S)
    svg = svg.replace(' xmlns:xlink="http://www.w3.org/1999/xlink"', '')
    svg = re.sub(r'<title>[^<]*</title>\s*', '', svg)            # node ids, not useful
    svg = svg.replace('<svg ', '<svg role="img" ', 1)
    title = title.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    svg = re.sub(r'(<svg[^>]*>)', lambda m: m.group(1) + '\n<title>' + title + '</title>', svg, count=1)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name), 'w') as f:
        f.write(svg)
    print(f'{name}: {len(svg)} bytes')


def flowchart(stages, name, title, out, rankdir='TB', notes=None):
    """stages: list of (label, kind) where kind is 'prog', 'fixed' or 'data'. notes: optional edge labels."""
    fills = {'prog': '#dbeafe', 'fixed': '#e5e7eb', 'data': '#d1fae5'}
    lines = [f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.3; ranksep=0.3;',
             f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", color="{INK}", penwidth=1.2, width=3.2];',
             f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151"];']
    for i, (label, kind) in enumerate(stages):
        lines.append(f'n{i} [label="{label}", fillcolor="{fills[kind]}"];')
    for i in range(len(stages) - 1):
        lab = f' [label="  {notes[i]}"]' if notes and notes[i] else ''
        lines.append(f'n{i} -> n{i + 1}{lab};')
    lines.append('}')
    save_dot('\n'.join(lines), name, title, out)
