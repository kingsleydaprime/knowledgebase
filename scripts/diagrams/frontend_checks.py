"""Draw the pictures for frontend 07-practices/05, The Four UI Checks, as small SVG files.

    python3 scripts/diagrams/frontend_checks.py      # run from the vault root

Every width in the lesson is worked out here from the page's CSS and asserted. The lesson's checks haven't been
run in a browser yet; when they are, put the measured numbers here and in the lesson together.
Output: frontend/images/fe-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, MUTED  # noqa: E402

OUT = os.path.join('frontend', 'images')

# ---------------------------------------------------------------- the page's numbers (lesson 00's CSS)

PHONE = 320            # CSS pixels: the narrowest phone width to support (WCAG 2.2 reflow, 1.4.10)
BODY_PAD = 24          # body { padding: 24px }
CARD_PAD = 24          # .card { padding: 24px }
CONTENT = PHONE - 2 * BODY_PAD - 2 * CARD_PAD
IMG = 600              # <img src="jollof.jpg" width="600">
PAGE = IMG + 2 * BODY_PAD + 2 * CARD_PAD
HIDDEN = PAGE - PHONE
assert CONTENT == 224
assert PAGE == 696 and HIDDEN == 376
assert IMG > CONTENT    # so the picture sticks out of the card and the page scrolls sideways


def graph(name, title, body, rankdir='LR'):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.3; ranksep=0.45;\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'fe-' + name + '.svg', title, OUT)


def four_checks():
    graph('four-checks', 'The four UI checks and what each one catches', f'''
      p [label="your page", fillcolor="{FILL['client']}"];
      a [label="1. a small phone\\n320 px wide"]; b [label="2. keyboard only\\nno mouse"];
      c [label="3. images turned off"]; d [label="4. other browsers\\nChrome, Firefox, Safari"];
      a2 [label="things too wide:\\nsideways scrolling, cut-off buttons", fillcolor="{FILL['bad']}"];
      b2 [label="things you can't reach\\nor can't see you're on", fillcolor="{FILL['bad']}"];
      c2 [label="missing alt text,\\nunreadable text on pictures", fillcolor="{FILL['bad']}"];
      d2 [label="features one browser\\ndoesn't have, or draws differently", fillcolor="{FILL['bad']}"];
      p -> a -> a2; p -> b -> b2; p -> c -> c2; p -> d -> d2;''')


def narrow_phone():
    """The 600 px picture inside a 320 px phone: the page grows to 696 px and 376 px of it is off screen."""
    k = 0.6                                    # drawing scale
    x0, y0 = 30, 60
    w, h = 480, 370
    s = Svg(w, h, f'A {IMG} px picture on a {PHONE} px phone: the page becomes {PAGE} px wide and {HIDDEN} px '
                  f'sits off the right edge')
    # the whole page, as wide as the picture forces it to be
    s.rect(x0, y0, PAGE * k, 220, '#f1f5f9', stroke=INK, width=1)
    # the card's content box and the picture
    s.rect(x0 + BODY_PAD * k, y0 + 14, (PAGE - 2 * BODY_PAD) * k, 190, 'white', stroke=MUTED, width=1)
    s.rect(x0 + (BODY_PAD + CARD_PAD) * k, y0 + 60, IMG * k, 90, '#fde68a', stroke=INK, width=1)
    s.text(x0 + (BODY_PAD + CARD_PAD) * k + 8, y0 + 110, f'jollof.jpg, width="{IMG}"', 13, anchor='start')
    s.text(x0 + (BODY_PAD + CARD_PAD) * k + 6, y0 + 40, "Mama Ada's Kitchen", 13, anchor='start', weight='bold')
    # the phone's screen
    s.rect(x0 - 4, y0 - 10, PHONE * k + 8, 240, 'none', stroke=PIX, width=3)
    s.text(x0 + PHONE * k / 2, y0 - 18, f'phone screen: {PHONE} px', 13, color=PIX, weight='bold')
    # the part off screen
    s.rect(x0 + PHONE * k + 4, y0 - 10, HIDDEN * k - 4, 240, RED, opacity=0.12)
    s.text(x0 + (PHONE + HIDDEN / 2) * k, y0 - 18, f'off screen: {HIDDEN} px', 13, color=RED, weight='bold')
    # widths underneath
    yb = y0 + 250
    s.line(x0, yb, x0 + PAGE * k, yb, MUTED)
    s.text(x0 + PAGE * k / 2, yb + 18, f'page width = {IMG} + 2 × {BODY_PAD} + 2 × {CARD_PAD} = {PAGE} px', 13)
    s.text(x0 + PAGE * k / 2, h - 12, f'Room for the picture on the phone: {PHONE} − 96 = {CONTENT} px', 12, color=MUTED)
    s.save('fe-narrow-phone.svg', OUT)


def tab_order():
    graph('tab-order', 'Pressing Tab: the browser visits the three Add buttons, then skips the Remove made from a span',
          f'''
      s [label="start of page", fillcolor="{FILL['client']}"];
      a [label="Add: Jollof rice\\n<button>", fillcolor="{FILL['ok']}"];
      b [label="Add: Fried plantain\\n<button>", fillcolor="{FILL['ok']}"];
      c [label="Add: Chapman\\n<button>", fillcolor="{FILL['ok']}"];
      r [label="Remove\\n<span onclick>\\nnever reached", fillcolor="{FILL['bad']}"];
      e [label="end of page", fillcolor="{FILL['client']}"];
      s -> a [label=" Tab"]; a -> b [label=" Tab"]; b -> c [label=" Tab"]; c -> e [label=" Tab"];
      c -> r [style=dashed, color="{RED}", fontcolor="{RED}", label=" skipped"];''')


def images_off():
    w, h = 760, 225
    s = Svg(w, h, 'Images turned off: the picture with alt text still says what it was; the banner with white '
                  'text and no background colour goes blank')
    # left: <img alt>
    s.rect(30, 40, 330, 170, 'white', stroke=INK, width=1)
    s.text(195, 30, '<img alt="Jollof rice with fried plantain">', 12, color=MUTED)
    s.rect(50, 60, 290, 110, '#f8fafc', stroke=MUTED, width=1)
    s.text(195, 120, 'Jollof rice with fried plantain', 14)
    s.text(195, 195, 'the alt text shows in its place', 12, color=GREEN, weight='bold')
    # right: white text on a background image, no background colour
    s.rect(400, 40, 330, 170, 'white', stroke=INK, width=1)
    s.text(565, 30, 'banner: white text on background-image', 12, color=MUTED)
    s.rect(420, 60, 290, 110, 'white', stroke=MUTED, width=1)
    s.text(565, 120, 'Free delivery in Yaba today', 14, color='#f8fafc')
    s.text(565, 195, 'white on white: nothing to read', 12, color=RED, weight='bold')
    s.save('fe-images-off.svg', OUT)


if __name__ == '__main__':
    four_checks(); narrow_phone(); tab_order(); images_off()
