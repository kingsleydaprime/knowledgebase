"""Check the sums in lessons 01 to 09 of Nigerian Studies, then draw their pictures.

    python3 scripts/diagrams/nigerian_people.py

Run from the vault root. Output: nigerian-studies/images/{bef,col,one,nat,trd,soc,nrm,reo,now}-*.svg. The maps are drawn from
rounded longitudes and latitudes, so they show about where a place is, and no more.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import society_kit as K  # noqa: E402
from society_kit import (BLUE, GREEN, GREY, INK, ORANGE, PURPLE, RED, arrow, bars, box, chain, columns, cycle, person, tick,  # noqa: E402
                         timeline, words)


class Svg(K.Svg):
    def poly(self, pts, fill, stroke='none', width=1.6):
        self.add(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')


HOME = 'nigerian-studies/'
K.OUT = OUT = HOME + 'images'
WATER, LAND = '#bae6fd', '#fef9e7'
OUTLINE = [(2.72, 6.37), (2.75, 7.9), (2.72, 9.0), (3.1, 9.1), (3.6, 10.0), (3.6, 11.6), (4.1, 12.5), (4.1, 13.5), (5.3, 13.85), (6.4, 13.6), (7.0, 13.0), (7.8, 13.3), (8.9, 12.85), (9.6, 12.8), (10.1, 13.25), (11.5, 13.35),
           (12.3, 13.1), (13.1, 13.55), (13.6, 13.7), (14.2, 12.75), (14.6, 12.2), (14.6, 11.6), (14.2, 11.25), (13.6, 10.8), (13.25, 10.1), (13.2, 9.55), (12.75, 8.7), (12.2, 8.4), (11.8, 7.4), (11.35, 6.65), (10.5, 7.05),
           (10.1, 7.0), (9.7, 6.5), (9.2, 6.45), (8.8, 5.8), (8.5, 4.8), (7.5, 4.4), (6.7, 4.35), (6.1, 4.28), (5.5, 5.0), (5.05, 5.8), (4.4, 6.35), (3.6, 6.4)]
NIGER = [(3.6, 11.6), (4.4, 10.7), (4.6, 9.9), (4.8, 9.0), (5.8, 8.65), (6.75, 7.8), (6.75, 6.6), (6.5, 5.5), (6.1, 4.3)]
BENUE = [(13.1, 9.4), (12.45, 9.2), (11.0, 8.5), (9.8, 8.0), (8.5, 7.75), (6.75, 7.8)]
SPLIT = [(2.72, 9.0), (3.9, 9.05), (4.4, 8.4), (5.0, 8.1), (5.6, 7.6), (6.4, 7.2), (6.75, 7.05), (7.3, 6.95), (8.0, 6.9), (8.8, 6.7), (9.2, 6.45)]


def P(lon, lat, x=30, y=20, k=42):
    return x + (lon - 2.5) * k, y + (14.0 - lat) * k


def land(s, fill=LAND, **k):
    s.poly([P(*p, **k) for p in OUTLINE], fill, INK, 2.2)
    for r in (NIGER, BENUE):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(*p, **k) for p in r), '#38bdf8', 4)


def spot(s, lon, lat, name, c=RED, side='start', dy=5):
    x, y = P(lon, lat)
    s.circle(x, y, 5.5, c, INK), s.text(x + (9 if side == 'start' else -9 if side == 'end' else 0), y + dy, name, size=14, color=INK, anchor=side, weight='700')


def save(s, n):
    s.save(n + '.svg', OUT)


def table(name, title, head, rows, W=760, first=170, rh=52, size=14):
    """A table: coloured head cells, a bold first column, wrapped text."""
    n = len(head) - 1
    w = (W - 20 - first) / n
    s = Svg(W, 20 + 38 + rh * len(rows) + 10, title)
    for j, h in enumerate(head):
        x = 10 if j == 0 else 10 + first + (j - 1) * w
        s.rect(x, 14, (first if j == 0 else w) - 4, 34, [GREY, BLUE, GREEN, ORANGE, PURPLE][j]), words(s, x + (first if j == 0 else w) / 2 - 2, 31, h, w, 15, '#ffffff', '700')
    for i, r in enumerate(rows):
        y = 54 + rh * i
        for j, t in enumerate(r):
            x, ww = (10, first) if j == 0 else (10 + first + (j - 1) * w, w)
            s.rect(x, y, ww - 4, rh - 4, '#f8fafc' if j else '#f1f5f9', '#cbd5e1', 1.2), words(s, x + ww / 2 - 2, y + rh / 2 - 2, t, ww - 16, size, INK, '700' if j == 0 else 'normal')
    save(s, name)


def scale(name, title, left, right):
    """A balance with a list on each side. left, right: (heading, [items])."""
    s = Svg(720, 96 + 36 * max(len(left[1]), len(right[1])), title)
    s.line(110, 30, 610, 30, INK, 5), s.poly([(360, 30), (346, 56), (374, 56)], GREY, INK, 1.6)
    for x, (h, L), c in ((185, left, GREEN), (535, right, RED)):
        s.line(x, 30, x, 44, INK, 2.4), s.rect(x - 165, 44, 330, 30, c), words(s, x, 59, h, 320, 15, '#ffffff', '700')
        for i, t in enumerate(L):
            box(s, x - 165, 80 + 36 * i, 330, 32, t, c, 13.5)
    save(s, name)


def share(name, title, parts, W=720, unit='', total=None):
    """One bar cut into parts to scale. parts: (label, value, colour, text)."""
    s = Svg(W, 130, title)
    whole = total or sum(p[1] for p in parts)
    x = 20
    for i, (t, v, c, show) in enumerate(parts):
        w = (W - 40) * v / whole
        s.rect(x, 44, w, 44, c, INK, 1.4), words(s, x + w / 2, 66, show, max(w, 40), 15, '#ffffff', '700'), words(s, x + w / 2, 24 if i % 2 else 106, t, max(w + 60, 120), 13.5, c, '700')
        x += w
    save(s, name)


def before():
    columns('bef-evidence', 'Three kinds of evidence', [('spoken', ORANGE, ['stories of elders', 'praise songs']), ('dug up', GREEN, ['pots, tools, beads', 'bones and walls']), ('written', BLUE, ['letters in Arabic', "travellers' books"])], W=640)
    s = Svg(600, 450, 'Early places in what is now Nigeria')
    land(s)
    for lon, lat, n, c, side in ((8.0, 9.5, 'Nok', ORANGE, 'start'), (7.0, 6.0, 'Igbo-Ukwu', RED, 'middle'), (4.55, 7.48, 'Ife', RED, 'start'), (5.62, 6.34, 'Benin', RED, 'middle'), (4.3, 9.0, 'Old Oyo', BLUE, 'middle'), (8.52, 12.0, 'Kano', BLUE, 'start'), (7.6, 13.0, 'Katsina', BLUE, 'middle'),
                             (7.7, 11.07, 'Zaria', BLUE, 'start'), (12.3, 12.6, 'Bornu', BLUE, 'middle')):
        spot(s, lon, lat, n, c, side, 5 if side != 'middle' else -11 if n == 'Benin' else 22)
    s.text(P(6.0, 8.95)[0], P(6.0, 8.95)[1], 'Niger', size=13, color='#0284c7'), s.text(P(10.6, 8.75)[0], P(10.6, 8.75)[1], 'Benue', size=13, color='#0284c7'), save(s, 'bef-map')
    timeline('bef-time', 'Art and power before 1800', [('1500 BCE', 'Nok clay heads begin', ORANGE), ('9th century', 'Igbo-Ukwu bronzes', RED), ('11th century', 'Ife is a great city', GREEN), ('14th century', 'Benin grows strong', PURPLE), ('near 1600', 'Bornu at its height', BLUE), ('1804', 'the Sokoto jihad', INK)])
    chain('bef-wax', 'Lost-wax casting', [('1. shape', 'model it in wax'), ('2. cover', 'wrap it in clay'), ('3. heat', 'the wax runs out'), ('4. pour', 'metal fills the space')], h=84)
    columns('bef-ex1', 'What three finds tell us', [('iron tools', GREY, ['they farmed well']), ('foreign beads', BLUE, ['they traded far']), ('a rich grave', ORANGE, ['some had more wealth'])], W=640)
    s = Svg(680, 230, 'Checks and balances in Oyo')
    for x, h, t, c in ((20, 'Alaafin', 'the king', ORANGE), (260, 'Oyo Mesi', 'seven chiefs, led by the Bashorun', BLUE), (500, 'Ogboni', 'respected elders', GREEN)):
        box(s, x, 80, 160, 84, t, c, 14, h)
    arrow(s, 256, 122, 186, 122, RED, 3), arrow(s, 496, 122, 426, 122, RED, 3), words(s, 220, 40, 'choose him, and can reject him', 200, 14, RED, '700'), words(s, 460, 40, 'watch them', 160, 14, RED, '700'), words(s, 340, 200, 'nobody is without a check', 500, 15, GREY, '700'), save(s, 'bef-oyo')
    s = Svg(640, 330, 'How an Igbo village decided')
    box(s, 230, 128, 180, 74, 'talks until it agrees', RED, 14, 'village assembly')
    for x, y, h, t, c in ((20, 20, 'elders', 'heads of families', ORANGE), (440, 20, 'titled people', 'earned respect', PURPLE), (20, 236, 'age grades', 'work and order', BLUE), (440, 236, "women's groups", 'markets, marriages', GREEN)):
        box(s, x, y, 180, 74, t, c, 14, h)
    for a in ((204, 90, 240, 124), (436, 90, 400, 124), (204, 240, 240, 206), (436, 240, 400, 206)):
        arrow(s, *a, INK, 2.4)
    save(s, 'bef-igbo')
    table('bef-ex2', 'Three ways to share power', ['', 'Hausa states', 'Oyo', 'most Igbo villages'], [['the head', 'Sarki', 'Alaafin', 'no single head'], ['a limit on power', 'custom and Islamic law', 'the Oyo Mesi can reject him', 'everybody must agree'], ['central rule', 'strong', 'strong, but checked', 'weak']], first=150)
    s = Svg(700, 210, 'Trade across the Sahara')
    s.rect(230, 20, 240, 160, '#fde68a', INK, 1.6), words(s, 350, 100, 'Sahara', 200, 18, '#92400e', '700'), box(s, 20, 50, 160, 100, 'cloth, leather, kola nuts, enslaved people', GREEN, 14, 'from the south'), box(s, 520, 50, 160, 100, 'salt, horses, books, glass', BLUE, 14, 'from the north')
    arrow(s, 190, 60, 510, 60, GREEN, 4), arrow(s, 510, 140, 190, 140, BLUE, 4), save(s, 'bef-trade')
    chain('bef-ex3', 'Two effects of the slave trade', [('say it', 'young adults were taken'), ('explain', 'they farmed and raised children'), ('result', 'food and crafts suffered'), ('say it', 'Europeans paid in guns'), ('explain', 'armed groups raided neighbours'), ('result', 'war and distrust spread')], h=80, rows=2, W=700, colors=[BLUE, GREEN, RED])


def colonial():
    columns('col-why', 'Why Britain came', [('trade', GREEN, ['palm oil for soap', 'buyers for cloth']), ('rivals', RED, ['France and Germany', 'Berlin, 1884–85']), ('mission', BLUE, ['a new faith', 'end the slave trade'])], W=640)
    timeline('col-time', 'From Lagos to amalgamation', [('1861', 'Lagos becomes a colony', RED), ('1886', 'a company gets a charter', ORANGE), ('1897', 'Benin is burned', RED), ('1900', 'two protectorates', BLUE), ('1903', 'Kano and Sokoto fall', RED), ('1906', 'Lagos joins the South', BLUE), ('1914', 'North and South joined', GREEN)])
    chain('col-chain', 'Indirect rule', [('governor', 'British'), ('resident', 'British, "advises"'), ('ruler', 'emir, oba or warrant chief'), ('people', 'pay and obey')], h=84, colors=[RED, RED, ORANGE, GREEN], note='Orders go down, and taxes go up.')
    table('col-three', 'Indirect rule in three places', ['', 'North', 'West', 'East'], [['who ruled before', 'emirs over large areas', 'obas, checked by chiefs', 'village assemblies'], ['what Britain did', 'used the emirs', 'gave obas more power', 'made warrant chiefs'], ['result', 'it worked', 'it worked in part', 'it failed']], first=150)
    chain('col-ex1', "The Women's War", [('long causes', 'warrant chiefs, tax, falling prices'), ('the spark', 'women are counted at Oloko'), ('the war', 'marches; about 55 women killed'), ('results', 'warrant chiefs ended; no tax on women')], h=104, colors=[ORANGE, RED, PURPLE, GREEN])
    s = Svg(700, 220, 'The colonial economy')
    box(s, 20, 60, 180, 90, 'palm oil, cocoa, groundnuts, cotton, tin', GREEN, 14, 'Nigeria'), box(s, 500, 60, 180, 90, 'soap, chocolate, cloth, tools', BLUE, 14, 'British factories'), arrow(s, 208, 80, 492, 80, GREEN, 4), arrow(s, 492, 132, 208, 132, BLUE, 4), words(s, 350, 56, 'raw materials: cheap', 260, 15, GREEN, '700'), words(s, 350, 160, 'finished goods: dear', 260, 15, BLUE, '700'), save(s, 'col-economy')
    share('col-ex2', 'Who gets the 9 shillings', [('the farmer', 2, GREEN, '2'), ('ships, factories and traders', 7, BLUE, '7')])
    scale('col-balance', 'Weighing colonial rule', ('gained', ['railways, ports and roads', 'schools and hospitals', 'one border, one official language']), ('lost', ['self-rule', 'wealth sent abroad', 'respect for own culture', 'uneven North and South']))
    chain('col-ex3', 'Answering "to what extent"', [('1. agree', 'railways, schools, ports'), ('2. disagree', 'built for exports'), ('3. weigh', 'who gained most?'), ('4. judge', 'only to a small extent')], h=84)


def one():
    s = Svg(600, 450, 'The amalgamation of 1914')
    land(s)
    i = OUTLINE.index((2.72, 9.0))
    j = OUTLINE.index((9.2, 6.45))
    s.poly([P(*p) for p in OUTLINE[i:j + 1] + SPLIT[::-1][1:-1]], '#fde68a', INK, 2), s.poly([P(*p) for p in SPLIT + OUTLINE[j + 1:] + OUTLINE[:i]], '#bbf7d0', INK, 2)
    for r in (NIGER, BENUE):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(*p) for p in r), '#38bdf8', 4)
    s.path('M ' + ' L '.join('%.1f %.1f' % P(*p) for p in SPLIT), RED, 4)
    words(s, *P(8.6, 10.9), 'Northern Protectorate', 240, 17, INK, '700'), words(s, *P(4.5, 7.5), 'Southern Protectorate', 110, 15, INK, '700'), spot(s, 3.45, 6.5, 'Lagos', RED, 'start', 1), words(s, 470, 430, 'joined on 1 January 1914', 240, 14, RED, '700'), save(s, 'one-1914')
    chain('one-const', 'What each constitution added', [('1922 Clifford', 'first elections'), ('1946 Richards', 'three regions'), ('1951 Macpherson', 'law-making houses in the regions'), ('1954 Lyttelton', 'a federation, with premiers'), ('1960', 'independence'), ('1963', 'a republic, with a president')], h=86, rows=2)
    columns('one-ex1', 'Which constitution?', [('Clifford 1922', BLUE, ['(b) first elections']), ('Richards 1946', GREEN, ['(a) three regions']), ('Lyttelton 1954', ORANGE, ['(c) a federation']), ('1963', PURPLE, ['(d) no more crown'])])
    timeline('one-road', 'The road to independence and after', [('1946', 'three regions', BLUE), ('1953', "Enahoro's motion", ORANGE), ('1957', 'East and West rule at home', GREEN), ('1959', 'the North too', GREEN), ('1960', 'independence', RED), ('1963', 'republic', RED), ('1967', '12 states, then war', INK)])
    columns('one-ex2', '1960 and 1963', [('1 October 1960', BLUE, ['head of state: the Queen', 'last court: London']), ('1 October 1963', GREEN, ['head of state: a president', 'last court: Lagos'])], W=600)
    s = Svg(720, 270, 'From 3 regions to 36 states')
    for i, (y, n, t) in enumerate(((1946, 3, 'regions'), (1963, 4, 'regions'), (1967, 12, 'states'), (1976, 19, 'states'), (1987, 21, 'states'), (1991, 30, 'states'), (1996, 36, 'states'))):
        x, c = 26 + 98 * i, ORANGE if n < 5 else GREEN
        s.rect(x, 230 - 5.2 * n, 74, 5.2 * n, c, INK, 1.4), s.text(x + 37, 222 - 5.2 * n, str(n), size=17, color=c, weight='700'), s.text(x + 37, 248, str(y), size=14), s.text(x + 37, 264, t, size=12, color=GREY)
    save(s, 'one-states')
    n = (12, 19, 21, 30, 36)
    d = [b - a for a, b in zip(n, n[1:])]
    assert d == [7, 2, 9, 6] and n[-1] / n[0] == 3 and round((774 - 6) / 36, 1) == 21.3 and 1960 - 1914 == 46
    bars('one-ex3', 'New states', [('1976', 7, BLUE), ('1987', 2, BLUE), ('1991', 9, RED), ('1996', 6, BLUE)], left=90, W=520)


def nation():
    s = Svg(620, 270, 'State and nation')
    s.add(f'<circle cx="230" cy="135" r="120" fill="#dbeafe" stroke="{BLUE}" stroke-width="3"/><circle cx="390" cy="135" r="120" fill="#dcfce7" fill-opacity=".6" stroke="{GREEN}" stroke-width="3"/>')
    words(s, 178, 60, 'state', 90, 18, BLUE, '700'), words(s, 170, 140, 'land|government|laws, army', 100, 15), words(s, 442, 60, 'nation', 90, 18, GREEN, '700'), words(s, 452, 140, 'belonging|history|hope', 100, 15), words(s, 310, 135, 'both', 70, 15, RED, '700'), save(s, 'nat-state')
    s = Svg(620, 250, 'Three legs')
    s.rect(120, 40, 380, 40, '#fde68a', INK, 2.4), words(s, 310, 60, 'one nation', 300, 18, INK, '700')
    for x, h, t, c in ((130, 'feeling', 'trust and symbols', BLUE), (260, 'fairness', 'a share and a say', GREEN), (390, 'function', 'water, light, safety', ORANGE)):
        box(s, x, 84, 100, 140, t, c, 14, h)
    save(s, 'nat-legs')
    chain('nat-ex1', 'From uneven services to weak unity', [('gap', 'fewer schools and roads here'), ('feeling', '"we are strangers"'), ('leaders', 'promise to help "our people" only'), ('result', 'trust falls')], h=88, colors=[ORANGE, ORANGE, RED, RED])
    chain('nat-rrr', 'The three Rs', [('reconciliation', 'make peace between people'), ('rehabilitation', 'help people start again'), ('reconstruction', 'repair what was broken')], h=84, W=680)
    s = Svg(720, 220, 'Tools of unity')
    for i, (h, t, c) in enumerate((('NYSC', 'graduates serve far from home', GREEN), ('federal character', 'no group dominates', BLUE), ('new states', 'smaller groups govern', ORANGE), ('Abuja', 'a capital for all', PURPLE), ('Unity Schools', 'children from every state', RED), ('symbols', 'flag, anthem, team', GREY))):
        box(s, 14 + 236 * (i % 3), 16 + 100 * (i // 3), 222, 86, t, c, 14, h)
    save(s, 'nat-tools')
    scale('nat-ex2', 'The NYSC', ('strong points', ['learn another language and place', 'friends and marriages across groups', 'teachers where there are none']), ('weak points', ['some serve near home by favour', 'some places are not safe', 'only graduates, only one year']))
    assert 72 / 6 == 12 and 12 - 9 == 3 and 90 / 6 == 15 and .13 * 2000 == 260
    bars('nat-ex3', 'Posts filled by each zone', [(z, 9 if z == 'South-South' else 12, RED if z == 'South-South' else GREEN) for z in ('North-West', 'North-East', 'North-Central', 'South-West', 'South-East', 'South-South')], left=130, W=560, note='An equal share is 12.')


def trade():
    s = Svg(680, 250, 'Kinds of trade')
    box(s, 270, 14, 140, 44, 'trade', INK, 17), box(s, 90, 100, 160, 44, 'home trade', GREEN, 15), box(s, 430, 100, 160, 44, 'foreign trade', BLUE, 15)
    arrow(s, 300, 60, 190, 98, INK), arrow(s, 380, 60, 490, 98, INK)
    for x, h, t, c, p in ((14, 'wholesale', 'large, to shops', GREEN, 150), (174, 'retail', 'small, to you', GREEN, 190), (354, 'imports', 'come in', BLUE, 490), (514, 'exports', 'go out', BLUE, 530)):
        box(s, x, 176, 150, 60, t, c, 14, h), arrow(s, p, 146, x + 75, 174, INK)
    save(s, 'trd-kinds')
    s = Svg(660, 200, 'The balance of trade')
    for x, d, t, r, c in ((20, 26, 'exports are heavier', 'surplus (+)', GREEN), (350, -26, 'imports are heavier', 'deficit (−)', RED)):
        s.line(x + 40, 76 + d, x + 250, 76 - d, INK, 5), s.poly([(x + 145, 76), (x + 127, 120), (x + 163, 120)], GREY, INK, 1.6)
        for u, v, w, f in ((40, d, 'exports', GREEN), (250, -d, 'imports', RED)):
            s.rect(x + u - 38, 76 + v - 36, 76, 32, f, INK, 1.4), words(s, x + u, 76 + v - 20, w, 74, 13, '#ffffff', '700')
        words(s, x + 145, 144, t, 260, 14), words(s, x + 145, 172, r, 260, 18, c, '700')
    save(s, 'trd-balance')
    assert abs(85.13 - 67.35 - 17.78) < 1e-9 and round(100 * 47.43 / 85.13, 1) == 55.7 and round(100 * 12.36 / 85.13, 1) == 14.5
    bars('trd-ex1', 'Trade in goods, 2025', [('exports', 85.13, GREEN, '₦85.13 trillion'), ('imports', 67.35, RED, '₦67.35 trillion')], left=90, W=640)
    share('trd-ex2', 'Exports of 2025', [('crude oil', 47.43, INK, '55.7%'), ('gas and oil products', 25.34, GREY, '29.8%'), ('non-oil goods', 12.36, GREEN, '14.5%')])
    s = Svg(660, 230, 'Value climbs with every step')
    for i, (t, h, c) in enumerate((('cocoa beans', 40, '#92400e'), ('cocoa butter', 90, ORANGE), ('chocolate', 160, RED))):
        x = 40 + 210 * i
        s.rect(x, 200 - h, 150, h, c, INK, 1.6), s.text(x + 75, 220, t, size=15, weight='700')
        if i < 2:
            arrow(s, x + 156, 150, x + 204, 150, INK, 3), words(s, x + 180, 132, 'work', 60, 13, GREY)
    save(s, 'trd-value')
    assert 24000 - 9000 == 15000 and 15 / 24 == .625
    share('trd-ex3', 'A pair of shoes at ₦24,000', [('materials', 9, GREY, '₦9,000'), ('value added: wages, rent, profit', 15, GREEN, '₦15,000')])
    s = Svg(700, 160, 'Three positions')
    s.line(40, 60, 660, 60, INK, 4)
    for x, h, t, c in ((110, 'dependent', 'others decide', RED), (350, 'self-reliant', 'trades by choice', GREEN), (590, 'shut off', 'refuses to trade', RED)):
        s.circle(x, 60, 13, c, INK), words(s, x, 30, h, 200, 17, c, '700'), words(s, x, 98, t, 200, 14)
    tick(s, 350, 134), save(s, 'trd-line')
    timeline('trd-policy', 'Policies for self-reliance', [('1972', 'first indigenisation decree', BLUE), ('1976', 'Operation Feed the Nation', GREEN), ('1977', 'second decree', BLUE), ('1980', 'Green Revolution', GREEN), ('1986', 'SAP', RED), ('2010', 'Local Content Act', PURPLE)])
    scale('trd-ex4', 'A ban on imported rice', ('for', ['farmers and mills get customers', 'money and jobs stay here']), ('against', ['the price jumps if supply is short', 'smugglers get rich']))
    assert 18 - 24 == -6 and 35 / 50 == .7 and 3500 - 2200 == 1300


def justice():
    s = Svg(720, 116, 'Five parts of social justice')
    for i, (h, t, c) in enumerate((('rights', 'life, dignity, fair trial', BLUE), ('access', 'school, clinic, water', GREEN), ('equity', 'more help to those behind', ORANGE), ('participation', 'a say in decisions', PURPLE), ('diversity', 'nobody shut out', RED))):
        box(s, 10 + 142 * i, 12, 132, 92, t, c, 13.5, h)
    save(s, 'soc-parts')
    s = Svg(720, 300, 'Equal boxes and fair boxes')
    for x0, title, give in ((20, 'equality: one box each', (1, 1, 1)), (380, 'equity: boxes by need', (0, 1, 2))):
        for (x, k), n, sh in zip(((60, 1.5), (160, 1.17), (260, .84)), give, (BLUE, GREEN, ORANGE)):
            for b in range(n):
                s.rect(x0 + x - 28, 250 - 30 * (b + 1), 56, 30, '#d9a066', INK, 1.6)
            person(s, x0 + x, 250 - 30 * n, k, sh)
            sees = 92 * k + 30 * n > 128
            tick(s, x0 + x, 36, sees)
        for i in range(17):
            s.line(x0 + 10 + 20 * i, 124, x0 + 10 + 20 * i, 250, '#94a3b8', 4)
        s.line(x0, 130, x0 + 336, 130, '#64748b', 6), s.line(x0, 250, x0 + 336, 250, INK, 2.4), words(s, x0 + 168, 276, title, 330, 16, INK, '700')
    save(s, 'soc-fence')
    columns('soc-ex1', 'Equality or equity', [('equality: the same', BLUE, ['(a) one person, one vote', '(d) one speed limit']), ('equity: by need', GREEN, ['(b) extra lessons', '(c) a ramp'])], W=560)
    s = Svg(700, 230, 'Growth and development')
    for x, r, t, pl in ((130, 44, 'before', (12, 12, 12)), (480, 74, 'growth without development', (26, 7, 7))):
        s.add(f'<ellipse cx="{x}" cy="96" rx="{r}" ry="{r * .62:.0f}" fill="{ORANGE}" stroke="{INK}" stroke-width="2.4"/>'), words(s, x, 96, 'soup', 90, 15, '#ffffff', '700')
        for i, p in enumerate(pl):
            s.add(f'<ellipse cx="{x - 80 + 80 * i}" cy="180" rx="32" ry="9" fill="#e2e8f0" stroke="{INK}" stroke-width="1.6"/>'), s.circle(x - 80 + 80 * i, 180 - p / 3, p / 1.6, ORANGE)
        words(s, x, 214, t, 300, 15, INK, '700')
    arrow(s, 230, 96, 370, 96, INK, 3), words(s, 300, 74, 'a bigger pot', 130, 14, GREY), save(s, 'soc-pot')
    bars('soc-poverty', 'Poor in several ways, 2022', [('rural areas', 72, RED, '72%'), ('towns', 42, ORANGE, '42%'), ('all Nigeria', 62.9, BLUE, '62.9%')], top=100, left=110, W=600)
    assert round(133 / .629) == 211 and round(100 * 86 / 133) == 65 and 133 - 86 == 47
    share('soc-ex2', 'Where the 133 million live', [('the North', 86, ORANGE, '86 million'), ('the South', 47, BLUE, '47 million')])
    cycle('soc-cycle', 'Justice feeds development', [('fair chances', 'school, health'), ('able people', 'trained and healthy'), ('better work', 'more is made'), ('more income', 'for all and the state'), ('more services', 'reach more people')], middle='each turn lifts more people')
    assert round(100 * 21 / 469, 1) == 4.5 and 469 / 2 == 234.5
    bars('soc-ex3', 'Women in the National Assembly', [('now', 21, RED, '21'), ('at half', 235, GREEN, 'about 235')], left=80, W=600)
    columns('soc-policies', 'Policies for social justice', [('school', BLUE, ['free basic education', 'student loans']), ('work', GREEN, ['minimum wage', '₦70,000 a month']), ('health', ORANGE, ['health insurance']), ('rights', PURPLE, ['disability law 2019', 'legal aid'])])
    chain('soc-ex4', 'An essay plan', [('1. define', 'both ideas'), ('2. for', 'skills, health, peace'), ('3. against', 'growth came without justice'), ('4. judge', 'growth is not development')], h=84)
    assert 12 / 25 == .48 and 70000 * 12 == 840000 and round(.12 * 5000) == 600


def norms():
    s = Svg(660, 190, 'Individual and society')
    person(s, 100, 140, 1.1, BLUE)
    for i, c in enumerate((GREEN, ORANGE, PURPLE, RED)):
        person(s, 480 + 45 * i, 140, .9, c, i % 3)
    arrow(s, 420, 60, 170, 60, GREEN, 3.4), arrow(s, 170, 118, 420, 118, BLUE, 3.4), words(s, 295, 40, 'language, rules, care', 240, 15, GREEN, '700'), words(s, 295, 142, 'work, ideas, example', 240, 15, BLUE, '700'), words(s, 100, 168, 'the individual', 200, 15, INK, '700'), words(s, 548, 168, 'the society', 200, 15, INK, '700'), save(s, 'nrm-two')
    table('nrm-chain', 'From value to sanction', ['', 'value', 'norm', 'sanction'], [['at home', 'respect', 'greet elders first', '"Who raised you?"'], ['at school', 'honesty', "don't copy", 'you fail'], ['in the state', 'life', "don't kill", 'prison']], first=120, rh=46)
    s = Svg(700, 270, 'Four kinds of norms')
    for i, (h, t, c) in enumerate((('folkways', 'people stare', BLUE), ('mores', 'people are angry', GREEN), ('taboos', 'people are horrified', ORANGE), ('laws', 'police and court', RED))):
        hh = 80 + 48 * i
        s.rect(20 + 168 * i, 256 - hh, 156, hh, c, INK, 1.8), words(s, 98 + 168 * i, 256 - hh + 22, h, 150, 17, '#ffffff', '700'), words(s, 98 + 168 * i, 256 - hh + 52, t, 146, 14, '#ffffff')
    words(s, 150, 40, 'if you break it...', 260, 15, GREY, '700'), save(s, 'nrm-four')
    columns('nrm-ex1', 'Sorted', [('folkway', BLUE, ['(a) white clothes']), ('more', GREEN, ['(c) no insults to mourners']), ('taboo', ORANGE, ['(d) the forbidden food']), ('law', RED, ['(b) income tax'])])
    table('nrm-ex2', 'Four sanctions', ['', 'formal: an authority', 'informal: ordinary people'], [['positive', '(a) a medal', '(d) praise from an aunt'], ['negative', '(c) a fine', '(b) nobody greets the cheat']], first=120, W=640)
    s = Svg(640, 380, 'Agents of socialisation')
    person(s, 320, 236, 1.1, RED)
    for x, y, h, t, c in ((20, 20, 'family', 'language, manners', ORANGE), (230, 14, 'school', 'rules, reading', BLUE), (440, 20, 'friends', 'slang, courage', GREEN), (20, 280, 'religion', 'meaning, conduct', PURPLE), (230, 296, 'media', 'new ideas', RED), (440, 280, 'work', 'skill, duty', GREY)):
        box(s, x, y, 180, 70, t, c, 14, h)
    for a in ((160, 94, 280, 160), (320, 88, 320, 122), (480, 94, 360, 160), (160, 276, 280, 220), (320, 292, 320, 246), (480, 276, 360, 220)):
        arrow(s, *a, INK, 2.4)
    save(s, 'nrm-agents')
    chain('nrm-ex3', 'Judging a custom', [('1. purpose', 'keep land in the family'), ('2. helps', "the husband's relatives"), ('3. harms', 'the widow and children'), ('4. values', 'dignity comes first')], h=84, note='5. Judge: the custom should change.')


def reorient():
    s = Svg(620, 250, 'Moral and national values')
    s.add(f'<circle cx="230" cy="125" r="112" fill="#fef3c7" stroke="{ORANGE}" stroke-width="3"/><circle cx="390" cy="125" r="112" fill="#dcfce7" fill-opacity=".6" stroke="{GREEN}" stroke-width="3"/>')
    words(s, 180, 56, 'moral', 90, 17, ORANGE, '700'), words(s, 176, 130, 'faithful to a friend', 90, 15), words(s, 440, 56, 'national', 90, 17, GREEN, '700'), words(s, 446, 130, 'standing for the anthem', 90, 15), words(s, 310, 126, 'honesty|justice|life', 80, 15, RED, '700'), save(s, 'reo-two')
    s = Svg(740, 226, 'The seven national ethics')
    for i, (h, t) in enumerate((('discipline', 'arrive on time'), ('integrity', 'return extra change'), ('dignity of labour', 'greet the cleaner'), ('social justice', 'speak up for others'), ('religious tolerance', 'let others pray'), ('self-reliance', 'try to mend it first'), ('patriotism', 'pay tax, vote'))):
        x = 10 + 182 * (i % 4) + (91 if i > 3 else 0)
        box(s, x, 12 + 106 * (i // 4), 172, 94, t, (BLUE, GREEN, ORANGE, PURPLE, RED)[i % 5], 14, h)
    save(s, 'reo-seven')
    columns('reo-ex1', 'The missing ethic', [('dignity of labour', ORANGE, ['(a) ashamed of his work']), ('integrity', GREEN, ['(b) changes a date']), ('tolerance', RED, ['(c) refuses a tenant']), ('discipline', BLUE, ['(d) always at midnight'])])
    timeline('reo-time', 'Campaigns for better values', [('1981', 'Ethical Revolution', BLUE), ('1984', 'War Against Indiscipline', RED), ('1987', 'MAMSER', GREEN), ('1993', 'NOA', PURPLE), ('2009', 're-branding', ORANGE), ('2016', 'Change Begins With Me', GREEN)])
    table('reo-ex2', 'WAI and MAMSER', ['', 'WAI, 1984', 'MAMSER, 1987'], [['aim', 'orderly habits', 'self-reliance, rights'], ['tool', 'soldiers and punishment', 'meetings, radio, drama'], ['weak point', 'faded with the fear', 'military men taught democracy']], first=130, W=660)
    s = Svg(700, 190, 'What lasts')
    box(s, 20, 20, 190, 60, 'a slogan alone', RED, 15), arrow(s, 216, 50, 440, 50, RED, 3), words(s, 328, 32, 'some months', 200, 14, GREY), box(s, 450, 20, 230, 60, 'old habits return', RED, 15)
    box(s, 20, 110, 190, 60, 'example, fair rules, reward', GREEN, 15), arrow(s, 216, 140, 440, 140, GREEN, 3), words(s, 328, 122, 'years', 200, 14, GREY), box(s, 450, 110, 230, 60, 'a new habit', GREEN, 15), save(s, 'reo-lasts')
    assert 8 / 5 == 1.6 and 2 / 5 == .4 and 6 / 4 == 1.5
    bars('reo-ex3', 'Expected bribes', [('8 desks', 1.6, RED), ('2 desks', .4, GREEN)], left=90, W=560)
    chain('reo-ex4', 'A campaign in six steps', [('1. aim', 'halve the litter in 8 weeks'), ('2. reason', 'no bin near the sellers'), ('3. message', 'short and friendly'), ('4. easy', '6 bins, emptied daily'), ('5. example', 'leaders clean first'), ('6. check', 'count the bags')], h=78, rows=2, W=700)


def today():
    s = Svg(620, 330, 'Four areas that act on one another')
    B = {'politics': (20, 20, BLUE, 'elections, laws'), 'economy': (400, 20, GREEN, 'prices, jobs'), 'security': (20, 220, RED, 'safety of life'), 'culture': (400, 220, ORANGE, 'film, music, faith')}
    for h, (x, y, c, t) in B.items():
        box(s, x, y, 200, 84, t, c, 14.5, h)
    for a in ((226, 62, 394, 62), (226, 262, 394, 262), (120, 110, 120, 214), (500, 110, 500, 214), (226, 110, 394, 214), (394, 110, 226, 214)):
        arrow(s, *a, INK, 2.2), arrow(s, a[2], a[3], a[0], a[1], INK, 2.2)
    save(s, 'now-four')
    table('now-power', 'Power moves down', ['', 'before', 'after'], [['local government money', 'through the governors', 'straight to 774 councils (court, 2024)'], ['police', 'one federal force', 'federal and state police (December 2026)']], first=170, W=700, rh=58)
    assert abs(55.5 + 27.8 + 16.7 - 100) < 1e-9
    share('now-gdp', 'The economy in 2024', [('services', 55.5, BLUE, '55.5%'), ('agriculture', 27.8, GREEN, '27.8%'), ('industry', 16.7, ORANGE, '16.7%')])
    assert round(20000 * 1.1392) == 22784 and round(50000 * 1.15) == 57500 and 16 / 64 == .25
    bars('now-ex1', 'The same basket', [('November 2025', 20000, BLUE, '₦20,000'), ('November 2026', 22784, RED, '₦22,784')], left=130, W=640)
    s = Svg(600, 450, 'Where the main problems are')
    land(s)
    for lon, lat, t, w in ((12.0, 11.6, 'North-East: insurgency', 130), (6.3, 12.1, 'North-West: bandits, kidnapping', 150), (8.4, 8.9, 'North-Central: fights over land', 150), (7.95, 6.1, 'South-East: separatists', 100), (5.6, 5.55, 'South-South: oil theft', 100), (4.35, 7.6, 'South-West: kidnapping', 100)):
        x, y = P(lon, lat)
        s.add(f'<rect x="{x - w / 2:.0f}" y="{y - 21:.0f}" width="{w}" height="42" rx="7" fill="#ffffff" fill-opacity=".92" stroke="{RED}" stroke-width="1.6"/>'), words(s, x, y, t, w - 8, 12.5, INK, '700')
    save(s, 'now-security')
    columns('now-ex2', 'Insecurity', [('causes', ORANGE, ['no jobs, poverty', 'weak policing', 'guns, open borders']), ('effects', RED, ['empty farms, dear food', 'closed schools', 'people flee']), ('remedies', GREEN, ['trained, paid police', 'news shared with people', 'work and fair courts'])], W=680)
    s = Svg(720, 116, 'Culture today')
    for i, (h, t, c) in enumerate((('film', '2,500 a year (2021)', BLUE), ('music', 'a Grammy for Tems, 2025', PURPLE), ('returned art', '119 Benin Bronzes, 2025', ORANGE), ('fashion', 'ankara, adire, aso-oke', GREEN))):
        box(s, 10 + 177 * i, 12, 167, 92, t, c, 14, h)
    save(s, 'now-culture')
    chain('now-ex3', 'Five checks', [('1. who?', 'no name'), ('2. where?', 'no link'), ('3. when?', '"tomorrow"'), ('4. who else?', 'nobody'), ('5. why?', 'to scare you')], h=76, note="Verdict: don't share.")
    chain('now-answer', 'A current affairs answer', [('1. name', 'the development'), ('2. date', 'and one figure'), ('3. explain', 'a cause, an effect'), ('4. link', 'to an older theme')], h=84)


def used():
    want, have = set(), {f for f in os.listdir(OUT) if not f.startswith('g1')}
    for f in sorted(os.listdir(HOME)):
        if f.endswith('.md'):
            want |= set(re.findall(r'\(images/([\w-]+\.svg)\)', open(HOME + f).read()))
    assert want == have, (sorted(want - have), sorted(have - want))
    print(f'{len(want)} pictures, all used')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in (before, colonial, one, nation, trade, justice, norms, reorient, today):
        f()
    used()
