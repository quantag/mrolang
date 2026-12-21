"""MR(O) Script: glyph engine. Every sign is composed from three base strokes
(Fall = M, Turn = R, Seal = O) and a fixed set of marks. Output is SVG."""
import math

INK = '#1e1a15'
RED = '#a3311b'
SOFT = '#8a8174'
SW = 5.2          # main stroke width
MW = 3.6          # mark stroke width
TOP = 30          # crown zone starts here (slur zone above)
CY = TOP + 22     # crown mark centre
BY = TOP + 86     # body centre
WL = 168          # word line
H = 200           # canvas height of every sign


class G:
    def __init__(self, w, svg):
        self.w, self.svg = w, svg


def hcat(gs, gap=0):
    x, parts = 0, []
    for g in gs:
        parts.append(f'<g transform="translate({x:.1f},0)">{g.svg}</g>')
        x += g.w + gap
    return G(max(0, x - gap), ''.join(parts))


def line(x1, y1, x2, y2, w=SW, c=INK, extra=''):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{c}" stroke-width="{w}" stroke-linecap="round" {extra}/>')


def dot(x, y, r, c=INK, fill=True, w=MW):
    if fill:
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}"/>'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{c}" stroke-width="{w}"/>'


# ------------------------------------------------------------------ crown
def mark(ch, x):
    y = CY
    if ch == 'Z':
        return line(x, y - 9, x, y + 9, MW)
    if ch == 'X':
        return line(x - 9, y, x + 9, y, MW)
    if ch == 'Y':
        return line(x - 7, y + 7, x + 7, y - 7, MW)
    if ch == 'I':
        return dot(x, y, 2.6)
    if ch == 'P':
        return (f'<path d="M{x} {y-8} L{x+7} {y} L{x} {y+8} L{x-7} {y} Z" fill="none" '
                f'stroke="{INK}" stroke-width="{MW-0.6}" stroke-linejoin="round"/>')
    if ch == '*':
        return dot(x - 7, y + 3, 1.9) + dot(x, y + 3, 1.9) + dot(x + 7, y + 3, 1.9)
    raise ValueError(ch)


def crown(spec, cx, tie):
    n = len(spec)
    if n == 0:
        return ''
    xs = [cx - 11 * (n - 1) + 22 * i for i in range(n)]
    s = ''.join(mark(c, x) for c, x in zip(spec, xs))
    if tie is None:
        tie = 'one' if n > 1 else 'none'
    a, b = xs[0] - 9, xs[-1] + 9
    if tie in ('one', 'all'):
        y = CY - 17
        s += f'<path d="M{a} {y+5} V{y} H{b} V{y+5}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
    if tie == 'all':
        y = CY - 23
        s += line(a, y, b, y, 2.4)
    return s


def width_for(spec):
    n = max(1, len(spec))
    return max(96, 22 * (n - 1) + 62)


# ------------------------------------------------------------------ bodies
def turn_body(cx, angle, neg=False, sweep=False, k=1):
    r = 30
    t0 = math.radians(44)
    sx, sy = cx + r * math.cos(t0), BY - r * math.sin(t0)
    ex, ey = cx + r * math.cos(-t0), BY - r * math.sin(-t0)
    d = f'M{sx:.1f} {sy:.1f} A{r} {r} 0 1 0 {ex:.1f} {ey:.1f}'
    s = f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{SW}" stroke-linecap="round"/>'
    # barb at the end of travel (counter-clockwise on the page)
    th = -t0
    tx, ty = -math.sin(th), -math.cos(th)          # travel direction on screen
    for rot in (150, -150):
        a = math.radians(rot)
        bx = tx * math.cos(a) - ty * math.sin(a)
        byy = tx * math.sin(a) + ty * math.cos(a)
        s += line(ex, ey, ex + 11 * bx, ey + 11 * byy, SW - 1.2)
    if sweep:
        r2 = 40
        sx2, sy2 = cx + r2 * math.cos(t0), BY - r2 * math.sin(t0)
        ex2, ey2 = cx + r2 * math.cos(-t0), BY - r2 * math.sin(-t0)
        s += (f'<path d="M{sx2:.1f} {sy2:.1f} A{r2} {r2} 0 1 0 {ex2:.1f} {ey2:.1f}" fill="none" '
              f'stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>')
    if neg:
        s = f'<g transform="translate({2*cx},0) scale(-1,1)">{s}</g>'
    # angle sign sits inside, never mirrored
    if angle == 'pts':
        ys = [BY + 11 * (i - (k - 1) / 2) for i in range(k)]
        s += ''.join(dot(cx, y, 4.3) for y in ys)
    elif angle == 'open':
        s += dot(cx, BY, 5.5, fill=False, w=3)
    elif angle == 'n':
        s += dot(cx, BY - 11, 4.4) + dot(cx, BY + 1, 3.2) + dot(cx, BY + 11, 2.1)
    elif angle == 'seal':
        s += dot(cx, BY, 11, c=RED, fill=False, w=4.2)
    return s


def fall_body(cx):
    s = (f'<path d="M{cx-24} {BY-28} L{cx} {BY+30} L{cx+24} {BY-28}" fill="none" stroke="{INK}" '
         f'stroke-width="{SW}" stroke-linecap="round" stroke-linejoin="round"/>')
    s += line(cx - 27, BY + 30, cx + 27, BY + 30)
    return s


def seal_body(cx):
    return dot(cx, BY, 30, c=RED, fill=False, w=SW + 0.8)


# ------------------------------------------------------------------ letters
def R(spec='', angle=None, k=1, neg=False, tie=None, sweep=False):
    w = width_for(spec)
    cx = w / 2
    return G(w, crown(spec, cx, tie) + turn_body(cx, angle, neg, sweep, k))


def M(spec='', tie=None):
    w = width_for(spec)
    cx = w / 2
    return G(w, crown(spec, cx, tie) + fall_body(cx))


def O(spec='', tie=None):
    w = width_for(spec)
    cx = w / 2
    return G(w, crown(spec, cx, tie) + seal_body(cx))


# ------------------------------------------------------------------ auxiliary signs
def hook(keys):
    """classical condition: dashed hook with one key per preceding Fall"""
    w = 40
    s = (f'<path d="M8 {BY+30} V{BY-30} H32" fill="none" stroke="{INK}" stroke-width="2.6" '
         f'stroke-dasharray="5 4" stroke-linecap="round"/>')
    for i, kbit in enumerate(keys):
        y = BY - 12 + 15 * i
        if kbit is None:
            s += line(17, y, 27, y, 2.6)
        elif isinstance(kbit, str):
            s += (f'<text x="22" y="{y+7}" text-anchor="middle" font-family="EB Garamond" '
                  f'font-style="italic" font-size="22" fill="{INK}">{kbit}</text>')
        else:
            s += dot(22, y, 5.4) if kbit else dot(22, y, 4.8, fill=False, w=2.8)
    return G(w, s)


def slot(name):
    w = 78
    s = (f'<rect x="10" y="{BY-34}" width="58" height="68" rx="9" fill="none" stroke="{INK}" '
         f'stroke-width="2.4" stroke-dasharray="6 4"/>'
         f'<text x="39" y="{BY+11}" text-anchor="middle" font-family="EB Garamond" font-style="italic" '
         f'font-size="34" fill="{INK}">{name}</text>')
    return G(w, s)


def mirror():
    w = 22
    s = line(8, BY - 40, 8, BY + 40, 2.2) + line(14, BY - 40, 14, BY + 40, 2.2)
    return G(w, s)


def bind():
    w = 34
    return G(w, line(7, BY - 6, 27, BY - 6, 3) + line(7, BY + 6, 27, BY + 6, 3))


def ctrl(g):
    """quantum control: seed and solid brackets around the controlled text"""
    pre = dot(9, BY, 5.5) + line(9, BY, 24, BY, 2.6)
    br = lambda x, d: (f'<path d="M{x+d*8} {BY-44} H{x} V{BY+44} H{x+d*8}" fill="none" '
                       f'stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>')
    s = pre + br(26, 1) + f'<g transform="translate(32,0)">{g.svg}</g>' + br(32 + g.w + 6, -1)
    return G(g.w + 46, s)


def power(g, label):
    """repetition: slur above with the count"""
    s = g.svg
    a, b = 6, g.w - 14
    s += (f'<path d="M{a} 22 Q{(a+b)/2} 2 {b} 22" fill="none" stroke="{INK}" stroke-width="2.4" '
          f'stroke-linecap="round"/>')
    s += (f'<text x="{b+3}" y="20" font-family="EB Garamond" font-style="italic" font-size="22" '
          f'fill="{INK}">{label}</text>')
    return G(g.w + 6, s)


def word(gs, gap=10, each=False, pairs=False, label=None):
    g = hcat(gs, gap)
    pad = 6
    s = f'<g transform="translate({pad},0)">{g.svg}</g>'
    w = g.w + 2 * pad
    s += line(3, WL, w - 3, WL, 2.6)
    c = w / 2
    if each:
        for dx in (-11, 0, 11):
            s += line(c + dx, WL, c + dx, WL + 11, 2.2)
    if pairs:
        s += line(c - 12, WL, c - 12, WL + 11, 2.2) + line(c + 12, WL, c + 12, WL + 11, 2.2)
        s += f'<path d="M{c-12} {WL+11} Q{c} {WL+26} {c+12} {WL+11}" fill="none" stroke="{INK}" stroke-width="2.2"/>'
    if label:
        s += (f'<text x="{c+20}" y="{WL+16}" font-family="EB Garamond" font-style="italic" font-size="18" '
              f'fill="{INK}">{label}</text>')
    return G(w, s)


def block(*gs):
    """a syllable: its letters set close in one block"""
    return hcat(list(gs), gap=-10)


def svg(g, scale=0.42, crop=(0, H), cls=''):
    y0, y1 = crop
    h = y1 - y0
    return (f'<svg class="gl {cls}" xmlns="http://www.w3.org/2000/svg" width="{g.w*scale:.1f}" '
            f'height="{h*scale:.1f}" viewBox="0 {y0} {g.w:.1f} {h}">{g.svg}</svg>')


# ------------------------------------------------------------------ the vocabulary
def mix(neg=False):  return R('Y', 'pts', 2, neg)
def mark_(neg=False): return R('Z', 'pts', 1, neg)
def read():          return M('Z')
def check():         return M('ZZ')
def mixo():          return hcat([M('X'), hook([1]), R('Z', 'pts', 1)], gap=-6)
def link():          return block(R('IX', 'open'), R('ZX', 'open', neg=True))
def had():           return block(mark_(), mix())
def cphase():        return block(R('ZI', 'open'), R('IZ', 'open'), R('ZZ', 'open', neg=True))

def spread(neg=False): return word([mix(neg)], each=True)
def read_all():      return word([read()], each=True)
def parity():        return word([M('Z*')])
def zero_mark():     return word([R('Z*', 'n', tie='all')])
def mark_O():        return word([R('Z*', 'seal', tie='all')])
def O_bit():         return word([O('*X')])
def evolve():        return word([R('P', 'open', sweep=True)])
def iqft():          return word([had(), cphase()], each=False, pairs=True)


def reflect_of(inner_neg, inner):
    """reflect(A) = inv(A) zero_mark A"""
    return [inner_neg, zero_mark(), inner]


def cond(keys, g):
    return hcat([hook(keys), g], -4)
def O_bits():        return word([O('*X')], each=True)
def turn_O(P='Y'):   return word([R('Z*' + P, 'seal', tie='all')])


# ------------------------------------------------------------------ tasks
def verdict(kind):
    """the closing mark of a task: where the answer meets the classical world"""
    w, cx = 40, 20
    if kind == 'sample':
        return G(w, line(cx - 11, BY + 12, cx + 11, BY + 12, 3))
    s = dot(cx, BY, 13, c=RED, fill=False, w=4)
    if kind == 'verified':
        s += dot(cx, BY, 4.6, c=RED)
    elif kind == 'estimate':
        s += dot(cx, BY, 4.6, c=RED, fill=False, w=2.4)
    elif kind == 'classical':
        s += line(cx - 6, BY, cx + 6, BY, 3, RED)
    return G(w, s)


def task(g, kind='verified'):
    """a task: the phrase under the Return, an arc that leads from the last sign
    back to the first, closed by the verdict"""
    a, b, y = 12, g.w - 8, WL + 13
    s = g.svg
    s += (f'<path d="M{b} {y} Q{(a+b)/2:.1f} {y+38} {a} {y}" fill="none" stroke="{INK}" '
          f'stroke-width="2.6" stroke-linecap="round"/>')
    s += line(a, y, a + 11, y + 1, 2.6) + line(a, y, a + 4, y + 11, 2.6)
    v = verdict(kind)
    s += f'<g transform="translate({g.w + 4},0)">{v.svg}</g>'
    return G(g.w + 4 + v.w, s)
