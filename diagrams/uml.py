"""
uml.py — tiny UML renderer for the IS-FUNDAMENTOS design units.

Every diagram is declared in specs.py with explicit coordinates (the same
layout students reproduce in Astah). Each diagram renders to:

  out/<name>.svg       standalone, light theme (wiki + Astah reference)
  out/<name>.frag.svg  class-based markup themed by design-system CSS (slides)

Standard library only.
"""

import html
import math
import re

MONO_W = 0.6          # JetBrains Mono advance width (em)
NAME_W = 0.62         # Inter semibold, generous average (em)
FS = 12.5             # member font size
FS_NAME = 13.5        # class name font size
LINE = 17             # member line height
PAD = 10


def esc(s):
    return html.escape(str(s), quote=True)


# Optional translator for the displayed text (set by specs.py --lang en). Widths are measured on the
# translated text so that boxes fit the English notation.
TR = None


def text_w(s, fs, w=MONO_W):
    if TR:
        s = TR(s)
    return len(s.lstrip('*_^')) * fs * w


def member(s, x, y):
    """Member line. Prefixes: '*' new in this version (highlighted), '_' static (underlined),
    '^' abstract (italic)."""
    new = '*' in s[:2]
    static = '_' in s[:2]
    abstract = '^' in s[:2]
    body = s.lstrip('*_^')
    return '<text class="u-mem%s" x="%.1f" y="%.1f" xml:space="preserve"%s%s>%s</text>' % (
        ' u-new' if new else '', x, y, ' text-decoration="underline"' if static else '',
        ' font-style="italic"' if abstract else '', esc(body))


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------

def clip(box, p, origin=None):
    """Point where the ray from origin (default: centre) towards p leaves the box."""
    x, y, w, h = box
    cx, cy = origin if origin else (x + w / 2, y + h / 2)
    if origin:
        # distance to each side from the (shifted) origin
        dx, dy = p[0] - cx, p[1] - cy
        ts = []
        if dx > 0: ts.append((x + w - cx) / dx)
        if dx < 0: ts.append((x - cx) / dx)
        if dy > 0: ts.append((y + h - cy) / dy)
        if dy < 0: ts.append((y - cy) / dy)
        t = min(t for t in ts if t >= 0) if ts else 0
        return cx + dx * t, cy + dy * t
    dx, dy = p[0] - cx, p[1] - cy
    if dx == 0 and dy == 0:
        return cx, cy
    tx = (w / 2) / abs(dx) if dx else math.inf
    ty = (h / 2) / abs(dy) if dy else math.inf
    t = min(tx, ty)
    return cx + dx * t, cy + dy * t


def ell_clip(box, p):
    """Point where the segment from the ellipse centre towards p leaves the ellipse inscribed in box."""
    x, y, w, h = box
    c = (x + w / 2, y + h / 2)
    dx, dy = p[0] - c[0], p[1] - c[1]
    t = 1 / (math.hypot(dx / (w / 2), dy / (h / 2)) or 1)
    return c[0] + dx * t, c[1] + dy * t


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1
    return dx / d, dy / d


# ---------------------------------------------------------------------------
# Diagram
# ---------------------------------------------------------------------------

class Diagram:
    def __init__(self, name, w, h, title=''):
        self.name, self.w, self.h, self.title = name, w, h, title
        self.nodes = {}
        self.ellipses = set()
        self.parts = []      # (z, svg) — edges first, nodes on top
        self.edges = []

    # ----- nodes -------------------------------------------------------------
    def cls(self, key, x, y, name=None, attrs=(), ops=(), stereo=None, tone='n',
            w=None, underline=False, italic=False, note=None, compact=False):
        """Class / object / table box. tone: n (neutral) or k1..k5 header tint."""
        name = name or key
        lines_a = list(attrs)
        lines_o = list(ops)
        width = max([text_w(name, FS_NAME, NAME_W)] +
                    ([text_w('«%s»' % stereo, 11.5, NAME_W)] if stereo else []) +
                    [text_w(s, FS) for s in lines_a + lines_o]) + 2 * PAD + 6
        width = max(width, 96) if w is None else w
        head_h = 26 + (14 if stereo else 0)
        a_h = (len(lines_a) * LINE + 10) if (lines_a or not compact) else 0
        o_h = (len(lines_o) * LINE + 10) if lines_o else (0 if compact else 8)
        h = head_h + a_h + o_h
        self.nodes[key] = (x, y, width, h)
        g = ['<g class="u-node u-%s">' % tone,
             '<rect class="u-box" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4"/>' % (x, y, width, h),
             '<path class="u-head" d="M%.1f %.1f h%.1f v%.1f h-%.1f z"/>' % (x + .5, y + .5, width - 1, head_h - .5, width - 1)]
        ty = y + 17
        if stereo:
            g.append('<text class="u-stereo" x="%.1f" y="%.1f" text-anchor="middle">«%s»</text>' % (x + width / 2, ty - 1, esc(stereo)))
            ty += 14
        deco = ' text-decoration="underline"' if underline else ''
        ital = ' font-style="italic"' if italic else ''
        g.append('<text class="u-name" x="%.1f" y="%.1f" text-anchor="middle"%s%s>%s</text>' % (x + width / 2, ty + 1, deco, ital, esc(name)))
        yy = y + head_h
        if a_h:
            g.append('<line class="u-sep" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (x, yy, x + width, yy))
            for i, s in enumerate(lines_a):
                g.append(member(s, x + PAD, yy + 17 + i * LINE))
            yy += a_h
        if lines_o or not compact:
            g.append('<line class="u-sep" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (x, yy, x + width, yy))
            for i, s in enumerate(lines_o):
                g.append(member(s, x + PAD, yy + 17 + i * LINE))
        g.append('</g>')
        self.parts.append((2, ''.join(g)))
        if note:
            self.note(x, y + h + 8, note, w=width)
        return self

    def actor(self, key, x, y, name):
        """Stick figure; (x, y) is the head centre."""
        self.nodes[key] = (x - 22, y - 12, 44, 72)
        self.parts.append((2,
            '<g class="u-actor"><circle cx="%.1f" cy="%.1f" r="9"/>'
            '<path d="M%.1f %.1f v24 M%.1f %.1f h30 M%.1f %.1f l-12 18 M%.1f %.1f l12 18"/>'
            '<text class="u-label" x="%.1f" y="%.1f" text-anchor="middle">%s</text></g>'
            % (x, y, x, y + 9, x - 15, y + 17, x, y + 33, x, y + 33, x, y + 66, esc(name))))
        return self

    def usecase(self, key, x, y, name, w=None, h=44, tone='k1'):
        """Use case ellipse; the width follows the name when w is None."""
        w = w or max(150, text_w(name, FS_NAME, NAME_W) * .96 + 46)
        self.nodes[key] = (x, y, w, h)
        self.ellipses.add(key)
        self.parts.append((2,
            '<g class="u-node u-%s"><ellipse class="u-box u-uc" cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f"/>'
            '<text class="u-name" x="%.1f" y="%.1f" text-anchor="middle">%s</text></g>'
            % (tone, x + w / 2, y + h / 2, w / 2, h / 2, x + w / 2, y + h / 2 + 5, esc(name))))
        return self

    def package(self, key, x, y, w, h, name, tone='k1', body=''):
        self.nodes[key] = (x, y, w, h)
        self.parts.append((1,
            '<g class="u-node u-%s"><path class="u-box" d="M%.1f %.1f h%.1f v-18 h-%.1f z"/>'
            '<rect class="u-box u-pkg" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>'
            '<path class="u-head" d="M%.1f %.1f h%.1f v-17 h-%.1f z"/>'
            '<text class="u-name" x="%.1f" y="%.1f">%s</text>%s</g>'
            % (tone, x, y, 120, 120, x, y, w, h, x + .5, y, 119, 119, x + 10, y - 4, esc(name), body)))
        return self

    def note(self, x, y, text, w=None, key=None, tone=''):
        """Note; w defaults to the longest line. tone 'red' = exceptions note (L,P,A)."""
        lines = text.split('\n')
        w = w or max(text_w(l, FS) for l in lines) + 30
        h = len(lines) * 16 + 14
        if key:
            self.nodes[key] = (x, y, w, h)
        self.parts.append((3,
            '<g class="u-note%s"><path d="M%.1f %.1f h%.1f l10 10 v%.1f h-%.1f z"/>%s</g>'
            % (' u-red' if tone == 'red' else '', x, y, w - 10, h - 10, w, ''.join(
                '<text class="u-mem" x="%.1f" y="%.1f" xml:space="preserve">%s</text>' % (x + 9, y + 18 + i * 16, esc(l)) for i, l in enumerate(lines)))))
        return self

    def seg(self, p1, p2):
        """Plain association segment between two explicit points."""
        self.parts.append((1, '<path class="u-edge" d="M%.1f %.1f L%.1f %.1f"/>' % (p1[0], p1[1], p2[0], p2[1])))
        return self

    def anchor(self, a, b, pa=None, pb=None):
        """Dashed note anchor between two nodes (or explicit points)."""
        A, B = self.nodes[a], self.nodes[b]
        ca, cb = (A[0] + A[2] / 2, A[1] + A[3] / 2), (B[0] + B[2] / 2, B[1] + B[3] / 2)
        p1 = pa or clip(A, cb)
        p2 = pb or clip(B, ca)
        self.parts.append((1, '<path class="u-dash" d="M%.1f %.1f L%.1f %.1f"/>' % (p1[0], p1[1], p2[0], p2[1])))
        return self

    def table(self, key, x, y, name, cols, tone='k1'):
        """Modelo Mini table: 'Nombre (c1, c2, …)'. cols: (text, flag) with flag 'pk' (red underline),
        'uk' (blue dashed underline) or ''; a trailing '!' in the text marks a nullable column."""
        cw = FS * MONO_W
        if TR:                                   # underlines are positioned on the displayed (translated) text
            name, cols = TR(name), [(TR(c), f) for c, f in cols]
        line = name + ' (' + ', '.join(c for c, _ in cols) + ')'
        w = len(line) * cw + 2 * PAD + 4
        h = 34
        self.nodes[key] = (x, y, w, h)
        tx, ty = x + PAD + 2, y + 22
        g = ['<g class="u-node u-%s">' % tone,
             '<rect class="u-box u-tblbox" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4"/>' % (x, y, w, h),
             '<text class="u-tbl" x="%.1f" y="%.1f" xml:space="preserve"><tspan class="u-tname">%s</tspan>%s</text>'
             % (tx, ty, esc(name), esc(line[len(name):]))]
        pos = len(name) + 2
        for c, flag in cols:
            n = len(c.rstrip('!'))
            if flag in ('pk', 'uk'):
                g.append('<line class="u-%s" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>'
                         % (flag, tx + pos * cw, ty + 4, tx + (pos + n) * cw, ty + 4))
            pos += len(c) + 2
        g.append('</g>')
        self.parts.append((2, ''.join(g)))
        return self

    def tag(self, x, y, text, tone='k1'):
        """Rounded label pill (e.g. table names over a conceptual model)."""
        w = text_w(text, 12, NAME_W) + 18
        self.parts.append((3,
            '<g class="u-tag u-%s"><rect x="%.1f" y="%.1f" width="%.1f" height="22" rx="11"/>'
            '<text x="%.1f" y="%.1f" text-anchor="middle">%s</text></g>' % (tone, x, y, w, x + w / 2, y + 15.5, esc(text))))
        return self

    def text(self, x, y, s, cls='u-label', anchor='start'):
        self.parts.append((3, '<text class="%s" x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % (cls, x, y, anchor, esc(s))))
        return self

    # ----- edges -------------------------------------------------------------
    def edge(self, a, b, kind='assoc', ra='', ma='', rb='', mb='', label='', arrow='',
             via=(), da=(0, 0), db=(0, 0), lpos=.5, loff=(0, -8), aclass=None, flip=False):
        """kind: assoc | nav (open arrow at b) | comp (diamond at a) | agg | gen (triangle at b)
                 | real (dashed, triangle at b) | dep (dashed, open arrow at b) | link (object link)
                 | fk (table reference)"""
        A, B = self.nodes[a], self.nodes[b]
        ca = (A[0] + A[2] / 2 + da[0], A[1] + A[3] / 2 + da[1])
        cb = (B[0] + B[2] / 2 + db[0], B[1] + B[3] / 2 + db[1])
        pts_mid = list(via)
        first_t = pts_mid[0] if pts_mid else cb
        last_f = pts_mid[-1] if pts_mid else ca
        pa = clip(A, first_t if pts_mid else cb, ca) if not pts_mid else self._clip_from(A, da, first_t)
        pb = clip(B, last_f if pts_mid else ca, cb) if not pts_mid else self._clip_from(B, db, last_f)
        if not pts_mid:
            if a in self.ellipses:
                pa = ell_clip(A, cb)
            if b in self.ellipses:
                pb = ell_clip(B, ca)
        pts = [pa] + pts_mid + [pb]
        dashed = kind in ('dep', 'real')
        d = 'M' + ' L'.join('%.1f %.1f' % p for p in pts)
        extra = ' u-dash' if dashed else (' u-fkl' if kind == 'fkg' else '')
        out = ['<path class="u-edge%s" d="%s"/>' % (extra, d)]
        # end decorations
        ub = unit(pts[-2], pts[-1])
        ua = unit(pts[1], pts[0])
        if kind in ('nav', 'dep', 'fk'):
            out.append(self._open_arrow(pb, ub))
        if kind == 'fkg':
            out.append(self._open_arrow(pb, ub).replace('class="u-edge"', 'class="u-edge u-fkl"'))
        if kind in ('gen', 'real'):
            out.append(self._triangle(pb, ub))
        if kind in ('comp', 'agg'):
            out.append(self._diamond(pa, unit(pts[0], pts[1]), filled=(kind == 'comp')))
        # end labels
        def on_tb(p, N):
            return (abs(p[1] - N[1]) < .6 or abs(p[1] - N[1] - N[3]) < .6) and N[0] + 2 < p[0] < N[0] + N[2] - 2
        if ra or ma:
            out.append(self._end_labels(pa, ua, ra, ma, flip, on_tb(pa, A)))
        if rb or mb:
            out.append(self._end_labels(pb, ub, rb, mb, not flip, on_tb(pb, B)))
        # association name
        if label:
            seg = self._point_at(pts, lpos)
            s = esc(label)
            if arrow == '>':
                s += ' ▶'
            elif arrow == '<':
                s = '◀ ' + s
            out.append('<text class="u-label u-assoc" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (seg[0] + loff[0], seg[1] + loff[1], s))
        if aclass:
            m = self._point_at(pts, .5)
            C = self.nodes[aclass]
            pc = clip(C, m)
            out.append('<path class="u-edge u-dash" d="M%.1f %.1f L%.1f %.1f"/>' % (m[0], m[1], pc[0], pc[1]))
        self.parts.append((1, ''.join(out)))
        return self

    def _clip_from(self, N, d, target):
        """Orthogonal exit: leave the box straight towards the first/last bend."""
        x, y, w, h = N[0] + d[0], N[1] + d[1], N[2], N[3]
        tx, ty = target
        if x <= tx <= x + w:
            return (tx, y + h) if ty > y + h else (tx, y)
        if y <= ty <= y + h:
            return (x + w, ty) if tx > x + w else (x, ty)
        return clip((x, y, w, h), target)

    @staticmethod
    def _point_at(pts, t):
        segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
        total = sum(lens) or 1
        goal = total * t
        for (a, b), L in zip(segs, lens):
            if goal <= L:
                k = goal / (L or 1)
                return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
            goal -= L
        return pts[-1]

    @staticmethod
    def _open_arrow(p, u, size=11):
        px, py = -u[1], u[0]
        b = (p[0] - u[0] * size, p[1] - u[1] * size)
        return '<path class="u-edge" d="M%.1f %.1f L%.1f %.1f L%.1f %.1f"/>' % (
            b[0] + px * 5.5, b[1] + py * 5.5, p[0], p[1], b[0] - px * 5.5, b[1] - py * 5.5)

    @staticmethod
    def _triangle(p, u, size=15):
        px, py = -u[1], u[0]
        b = (p[0] - u[0] * size, p[1] - u[1] * size)
        return '<path class="u-tri" d="M%.1f %.1f L%.1f %.1f L%.1f %.1f z"/>' % (
            p[0], p[1], b[0] + px * 8, b[1] + py * 8, b[0] - px * 8, b[1] - py * 8)

    @staticmethod
    def _diamond(p, u, filled):
        # u points outward from the owning box; diamond sits on the box border
        px, py = -u[1], u[0]
        m = (p[0] + u[0] * 9, p[1] + u[1] * 9)
        e = (p[0] + u[0] * 18, p[1] + u[1] * 18)
        return '<path class="%s" d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f z"/>' % (
            'u-dfill' if filled else 'u-tri', p[0], p[1], m[0] + px * 6, m[1] + py * 6, e[0], e[1], m[0] - px * 6, m[1] - py * 6)

    @staticmethod
    def _end_labels(p, u, role, mult, flip, tb=False):
        """u: unit direction travelling into the end point (towards the box)."""
        out = []

        def put(cls, q, anchor, text):
            out.append('<text class="%s" x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % (cls, q[0], q[1], anchor, esc(text)))

        if (tb and abs(u[1]) <= .8) or (not tb and .3 <= abs(u[1]) <= .8):   # slanted entry through top / bottom
            y = p[1] - 6 if u[1] > 0 else p[1] + 15
            side = 1 if u[0] > 0 else -1         # away from the incoming line
            if role: put('u-role', (p[0] + 7 * side, y), 'start' if side > 0 else 'end', role)
            if mult: put('u-mult', (p[0] - 7 * side, y), 'end' if side > 0 else 'start', mult)
        elif abs(u[0]) > .8:                     # horizontal entry
            x = p[0] - u[0] * 7
            anchor = 'end' if u[0] > 0 else 'start'
            top, bottom = (p[1] - 6, p[1] + 15)
            if flip:
                top, bottom = bottom, top
            if role: put('u-role', (x, top), anchor, role)
            if mult: put('u-mult', (x, bottom), anchor, mult)
        elif abs(u[1]) > .8:                     # vertical entry
            y = p[1] - u[1] * 13 + 4
            r_side, m_side = (1, -1) if not flip else (-1, 1)
            if role: put('u-role', (p[0] + 7 * r_side, y), 'start' if r_side > 0 else 'end', role)
            if mult: put('u-mult', (p[0] + 7 * m_side, y), 'start' if m_side > 0 else 'end', mult)
        else:                                    # diagonal entry
            px, py = -u[1], u[0]
            sgn = -1 if flip else 1
            base = (p[0] - u[0] * 18, p[1] - u[1] * 18)

            def anchor(vx):
                return 'middle' if abs(vx) < .35 else ('start' if vx > 0 else 'end')
            if role: put('u-role', (base[0] + px * 11 * sgn, base[1] + py * 11 * sgn + 4), anchor(px * sgn), role)
            if mult: put('u-mult', (base[0] - px * 11 * sgn, base[1] - py * 11 * sgn + 4), anchor(-px * sgn), mult)
        return ''.join(out)

    # ----- output -------------------------------------------------------------
    def markup(self):
        body = ''.join(s for _, s in sorted(self.parts, key=lambda t: t[0]))
        x0, y0, x1, y1 = self.bounds(body)
        return ('<svg class="uml" xmlns="http://www.w3.org/2000/svg" viewBox="%d %d %d %d" role="img" aria-label="%s">%s</svg>'
                % (x0, y0, x1 - x0, y1 - y0, esc(self.title or self.name), body))

    def bounds(self, body, pad=14):
        """Tight viewBox around everything drawn (boxes, edge points, text with estimated width)."""
        xs, ys = [], []
        for (x, y, w, h) in self.nodes.values():
            xs += [x, x + w]; ys += [y, y + h]
        for m in re.finditer(r'd="([^"]+)"', body):
            nums = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', m.group(1))]
            if m.group(1).lstrip().startswith('M') and not re.search(r'[hvlz]', m.group(1)):
                xs += nums[0::2]; ys += nums[1::2]
        for m in re.finditer(r'<text([^>]*)>([^<]*)<', body):
            attrs = m.group(1)
            mx, my = re.search(r' x="([\d.-]+)"', attrs), re.search(r' y="([\d.-]+)"', attrs)
            if not (mx and my):
                continue
            ma = re.search(r'text-anchor="(\w+)"', attrs)
            x, y, anc, t = float(mx.group(1)), float(my.group(1)), ma.group(1) if ma else 'start', html.unescape(m.group(2))
            w = len(TR(t) if TR else t) * 7.4
            l = x - w if anc == 'end' else (x - w / 2 if anc == 'middle' else x)
            xs += [l, l + w]; ys += [y - 13, y + 4]
        if not xs:
            return 0, 0, self.w, self.h
        return (int(min(xs) - pad), int(min(ys) - pad), int(max(xs) + pad), int(max(ys) + pad))


# ---------------------------------------------------------------------------
# Sequence diagrams (Astah / puzzle_final style)
# ---------------------------------------------------------------------------

class Sequence:
    """The interaction starts at an actor and unfolds from its lifeline with nested numbering
    (1, 1.1, 1.1.1 …), activation bars and a red L,P,A note anchored to message 1.

    participants: (key, label, tone); tone 'actor' draws a stick figure, k1..k5 / n tint the head.
                  A 4th item 'new' marks an object created during the interaction.
    steps:
      ('call', a, b, text[, ret[, inner]])  numbered synchronous message; ret = return variable;
                                             a == b is a call to self
      ('new', a, b, text)                    numbered «create» message; b's head is drawn there
      ('frag', kind, guard, inner)           loop / opt
    lpa: text of the red exceptions note ('L,P,A' + one line per exception).
    """
    TOP = 16
    BAR = 10

    def __init__(self, name, participants, steps, lpa=None, title='', gap=150):
        self.name, self.title, self.lpa = name, title, lpa
        self.parts = []
        self.order = [p[0] for p in participants]
        self.label = {p[0]: p[1] for p in participants}
        self.tone = {p[0]: p[2] for p in participants}
        self.created = {p[0] for p in participants if len(p) > 3 and p[3] == 'new'}
        self.labels = {}
        self._number(steps, '', [0])
        self.headw = {k: (max(text_w(self.label[k], 12.5, NAME_W) + 10, 70) if self.tone[k] == 'actor'
                          else max(text_w(self.label[k], FS_NAME, NAME_W) + 26, 96)) for k in self.order}
        self._layout(steps, gap)
        self.y = self.TOP + 76
        self.active = {k: 0 for k in self.order}
        self.first = None
        self.newy = {}
        self._steps(steps, depth=0, owner=None)
        self.h = int(self.y + 34)

    # ----- numbering & horizontal layout -------------------------------------
    def _number(self, steps, prefix, counter):
        for st in steps:
            if st[0] in ('call', 'new'):
                counter[0] += 1
                num = prefix + str(counter[0])
                ret = st[4] if st[0] == 'call' and len(st) > 4 and st[4] else None
                txt = ('«create» ' if st[0] == 'new' else '') + st[3]
                self.labels[id(st)] = '%s: %s%s' % (num, ret + ' = ' if ret else '', txt)
                if st[0] == 'call' and len(st) > 5:
                    self._number(st[5], num + '.', [0])
            elif st[0] == 'frag':
                self._number(st[3], prefix, counter)

    def _msgs(self, steps):
        for st in steps:
            if st[0] in ('call', 'new'):
                yield st
                if st[0] == 'call' and len(st) > 5:
                    yield from self._msgs(st[5])
            elif st[0] == 'frag':
                yield from self._msgs(st[3])

    def _layout(self, steps, gap):
        idx = {k: i for i, k in enumerate(self.order)}
        x = [0.0] * len(self.order)
        x[0] = max(self.headw[self.order[0]] / 2, 50) + 20
        for i in range(1, len(x)):
            a, b = self.order[i - 1], self.order[i]
            x[i] = x[i - 1] + max(gap, (self.headw[a] + self.headw[b]) / 2 + 34)
        need = []
        for st in self._msgs(steps):
            lw = text_w(self.labels[id(st)], 12)
            a, b = idx[st[1]], idx[st[2]]
            if a == b:
                if a + 1 < len(x):
                    need.append((a, a + 1, lw + 64))
            elif st[0] == 'new':
                need.append((min(a, b), max(a, b), lw + self.headw[st[2]] / 2 + 30))
            else:
                need.append((min(a, b), max(a, b), lw + 34))
        for _ in range(3):
            for i, j, d in need:
                if x[j] - x[i] < d:
                    delta = d - (x[j] - x[i])
                    for k in range(j, len(x)):
                        x[k] += delta
        self.x = {k: x[i] for i, k in enumerate(self.order)}
        self.w = int(x[-1] + self.headw[self.order[-1]] / 2 + 30)

    # ----- drawing ------------------------------------------------------------
    def _bar_edge(self, k, toward):
        """x where a message leaves/enters k's activation bar, on the side facing `toward`."""
        off = self.BAR / 2 + max(self.active[k] - 1, 0) * 5
        return self.x[k] + (off if toward > self.x[k] else -self.BAR / 2) if self.active[k] else self.x[k]

    def _arrowhead(self, x, y, dirn, open_=False):
        if open_:
            return '<path class="u-edge" d="M%.1f %.1f l%.1f -5 M%.1f %.1f l%.1f 5"/>' % (x, y, -10 * dirn, x, y, -10 * dirn)
        return '<path class="u-dfill" d="M%.1f %.1f l%.1f -5 v10 z"/>' % (x, y, -10 * dirn)

    def _steps(self, steps, depth, owner):
        for st in steps:
            kind = st[0]
            if kind == 'call':
                self._call(st, depth)
            elif kind == 'new':
                self._new(st)
            elif kind == 'frag':
                self._frag(st, depth, owner)

    def _call(self, st, depth):
        a, b = st[1], st[2]
        inner = st[5] if len(st) > 5 else []
        label = self.labels[id(st)]
        self.y += 34
        y = self.y
        top_level = self.first is None
        if top_level:
            self.first = (a, b, y)
            self.active[a] += 1
            self.bar_a = (a, y)
        if a == b:
            x0 = self._bar_edge(a, self.x[a] + 1)
            self.parts.append('<path class="u-edge" d="M%.1f %.1f h30 v18 h-24"/>' % (x0, y))
            self.parts.append(self._arrowhead(self.x[a] + self.BAR / 2 + 5 * self.active[a], y + 18, -1))
            self.parts.append('<text class="u-msg" x="%.1f" y="%.1f">%s</text>' % (x0 + 36, y + 4, esc(label)))
            self.y += 18
            y_bar = y + 18
        else:
            x0 = self._bar_edge(a, self.x[b])
            dirn = 1 if self.x[b] > self.x[a] else -1
            x1 = self.x[b] - dirn * self.BAR / 2
            self.parts.append('<path class="u-edge" d="M%.1f %.1f H%.1f"/>' % (x0, y, x1))
            self.parts.append(self._arrowhead(x1, y, dirn))
            self.parts.append('<text class="u-msg" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % ((x0 + x1) / 2, y - 6, esc(label)))
            y_bar = y
        self.active[b] += 1
        level = self.active[b]
        if top_level and self.lpa:
            self._lpa(a, b, y)
        self._steps(inner, 0, b)
        self.y += 16 if inner else 14
        bx = self.x[b] - self.BAR / 2 + (level - 1) * 5
        self.parts.insert(0, '<rect class="u-act" x="%.1f" y="%.1f" width="%d" height="%.1f"/>' % (bx, y_bar, self.BAR, self.y - y_bar))
        self.active[b] -= 1
        if top_level:
            self.y += 8
            ax = self.x[a] - self.BAR / 2
            self.parts.insert(0, '<rect class="u-act" x="%.1f" y="%.1f" width="%d" height="%.1f"/>' % (ax, y, self.BAR, self.y - y))
            self.active[a] -= 1

    def _lpa(self, a, b, y):
        lines = self.lpa.split('\n')
        w = max(text_w(l, 12) for l in lines) + 30
        h = len(lines) * 16 + 14
        left = self.x[a] + 22
        nx = left if left + w < self.x[b] - 14 else self.x[b] + 16
        ny = y + 22
        mid = (self.x[a] + self.x[b]) / 2
        self.parts.append('<path class="u-dash" d="M%.1f %.1f L%.1f %.1f"/>' % (min(max(mid, nx + 12), nx + w - 12), ny, mid, y + 2))
        self.parts.append('<g class="u-note u-red"><path d="M%.1f %.1f h%.1f l10 10 v%.1f h-%.1f z"/>%s</g>'
                          % (nx, ny, w - 10, h - 10, w, ''.join(
                              '<text class="u-mem%s" x="%.1f" y="%.1f" xml:space="preserve">%s</text>'
                              % (' u-lpa' if i == 0 else '', nx + 9, ny + 18 + i * 16, esc(l)) for i, l in enumerate(lines))))
        self.y = ny + h + 4

    def _new(self, st):
        a, b = st[1], st[2]
        self.y += 40
        y = self.y
        x0 = self._bar_edge(a, self.x[b])
        dirn = 1 if self.x[b] > self.x[a] else -1
        hw = self.headw[b]
        x1 = self.x[b] - dirn * hw / 2
        self.parts.append('<path class="u-dash" d="M%.1f %.1f H%.1f"/>' % (x0, y, x1))
        self.parts.append(self._arrowhead(x1, y, dirn, open_=True))
        self.parts.append('<text class="u-msg" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % ((x0 + x1) / 2, y - 6, esc(self.labels[id(st)])))
        self.newy[b] = y - 15
        self.y += 16

    def _span(self, steps, owner):
        keys = {owner} if owner else set()
        right = []
        for st in self._msgs(steps):
            keys.update((st[1], st[2]))
            if st[0] == 'call' and st[1] == st[2]:
                right.append(self.x[st[1]] + 40 + text_w(self.labels[id(st)], 12))
            if st[0] == 'new':
                right.append(self.x[st[2]] + self.headw[st[2]] / 2)
        xs = [self.x[k] for k in keys]
        return min(xs), max(xs + [r - 50 for r in right])

    def _frag(self, st, depth, owner):
        _, kind, guard, inner = st
        lo, hi = self._span(inner, owner)
        x1, x2 = lo - 62 + depth * 9, hi + 66 - depth * 9
        top = self.y + 22
        self.y = top + 12
        self._steps(inner, depth + 1, owner)
        self.y += 18
        bottom = self.y
        lw = text_w(kind, 11.5, NAME_W) + 18
        gw = text_w('[%s]' % guard, 11.5) + 10
        self.parts.insert(0, '<g class="u-frag"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></g>' % (x1, top, x2 - x1, bottom - top))
        # labels on top of lifelines and activation bars, so they stay readable
        self.parts.append(''.join([
            '<g class="u-frag"><path d="M%.1f %.1f h%.1f v12 l-7 7 h-%.1f z"/>' % (x1, top, lw, lw - 7),
            '<text class="u-fk" x="%.1f" y="%.1f">%s</text>' % (x1 + 7, top + 13.5, kind),
            '<rect class="u-gbg" x="%.1f" y="%.1f" width="%.1f" height="15" rx="3"/>' % (x1 + lw + 3, top + 2.5, gw),
            '<text class="u-guard" x="%.1f" y="%.1f">[%s]</text></g>' % (x1 + lw + 8, top + 14, esc(guard))]))
        self.y += 2

    def markup(self):
        head = []
        for k in self.order:
            x, lab, tone = self.x[k], self.label[k], self.tone[k]
            if tone == 'actor':
                t = self.TOP
                head.append('<g class="u-actor"><circle cx="%.1f" cy="%.1f" r="8"/>'
                            '<path d="M%.1f %.1f v20 M%.1f %.1f h26 M%.1f %.1f l-11 15 M%.1f %.1f l11 15"/>'
                            '<text class="u-label u-aname" x="%.1f" y="%.1f" text-anchor="middle">%s</text></g>'
                            % (x, t + 8, x, t + 16, x - 13, t + 23, x, t + 36, x, t + 36, x, t + 66, esc(lab)))
                y0 = t + 72
            else:
                w = self.headw[k]
                t = self.newy.get(k, self.TOP)
                head.append('<g class="u-node u-%s"><rect class="u-box" x="%.1f" y="%.1f" width="%.1f" height="30" rx="4"/>'
                            '<path class="u-head" d="M%.1f %.1f h%.1f v29 h-%.1f z"/>'
                            '<text class="u-name" x="%.1f" y="%.1f" text-anchor="middle">%s</text></g>'
                            % (tone, x - w / 2, t, w, x - w / 2 + .5, t + .5, w - 1, w - 1, x, t + 20, esc(lab)))
                y0 = t + 30
            head.insert(0, '<line class="u-life" x1="%.1f" y1="%.1f" x2="%.1f" y2="%d"/>' % (x, y0, x, self.h - 10))
        return ('<svg class="uml" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="%s">%s%s%s</svg>'
                % (self.w, self.h, esc(self.title or self.name), ''.join(h for h in head if 'u-life' in h),
                   ''.join(self.parts), ''.join(h for h in head if 'u-life' not in h)))


# ---------------------------------------------------------------------------
# Standalone (light) stylesheet — mirrors the slide classes in eci-slides.css
# ---------------------------------------------------------------------------

LIGHT_CSS = """
.uml{font-family:Inter,Segoe UI,Arial,sans-serif;background:#fff}
.uml text{fill:#1d1d1f}
.u-box{fill:#fff;stroke:#2b2f3a;stroke-width:1.2}
.u-head{fill:#eef1f6;stroke:none}
.u-k1 .u-head{fill:#d8ecff}.u-k2 .u-head{fill:#d9f5e3}.u-k3 .u-head{fill:#ffe7cc}
.u-k4 .u-head{fill:#efe2ff}.u-k5 .u-head{fill:#ffdfe0}
.u-sep{stroke:#2b2f3a;stroke-width:1}
.u-name{font-weight:700;font-size:13.5px}
.u-stereo{font-size:11.5px;fill:#555 !important}
.u-mem,.u-msg,.u-role,.u-mult,.u-guard{font-family:'JetBrains Mono',Consolas,monospace;font-size:12.5px}
.u-msg{font-size:12px}.u-ret{fill:#555 !important}
.u-new{fill:#b4235a !important;font-weight:700}
.u-role,.u-mult{font-size:11.5px;fill:#333 !important}
.u-label{font-size:12px;font-weight:600}
.u-assoc{font-style:italic;font-weight:500}
.u-edge{fill:none;stroke:#2b2f3a;stroke-width:1.3}
.u-dash{stroke-dasharray:6 4;fill:none;stroke:#2b2f3a;stroke-width:1.2}
.u-tri{fill:#fff;stroke:#2b2f3a;stroke-width:1.3}
.u-dfill{fill:#2b2f3a;stroke:#2b2f3a}
.u-actor circle,.u-actor path{fill:none;stroke:#2b2f3a;stroke-width:1.6}
.u-note path{fill:#fff8d6;stroke:#a68b2c}
.u-tag rect{fill:#1f6feb}.u-tag text{fill:#fff !important;font-size:12px;font-weight:700}
.u-k2.u-tag rect{fill:#1a7f37}.u-k3.u-tag rect{fill:#c25e00}.u-k4.u-tag rect{fill:#7c3aed}
.u-frag rect{fill:none;stroke:#2b2f3a;stroke-width:1.1}.u-frag path{fill:#eef1f6;stroke:#2b2f3a;stroke-width:1.1}
.u-fk{font-size:11.5px;font-weight:700}.u-guard{font-size:11.5px;fill:#333 !important}
.u-life{stroke:#2b2f3a;stroke-dasharray:5 5;stroke-width:1}
.u-pkg{fill:#fcfcfd}
.u-act{fill:#fff;stroke:#2b2f3a;stroke-width:1.1}
.u-frag rect.u-gbg{fill:#fff;stroke:none}
.u-note.u-red path{fill:#ffd9d9;stroke:#c0392b}.u-lpa{font-weight:700}
.u-aname{font-size:12.5px;font-weight:700}
.u-tbl{font-family:'JetBrains Mono',Consolas,monospace;font-size:12.5px}.u-tname{font-weight:700}
.u-pk{stroke:#e0241b;stroke-width:1.5}.u-uk{stroke:#2f6fe0;stroke-width:1.5;stroke-dasharray:4 3}
.u-fkl{stroke:#1f9d3a !important}
.u-k1 .u-uc{fill:#d8ecff}.u-k2 .u-uc{fill:#d9f5e3}.u-k3 .u-uc{fill:#ffe7cc}.u-k4 .u-uc{fill:#efe2ff}.u-k5 .u-uc{fill:#ffdfe0}
.u-k1 .u-tblbox{fill:#eef6ff}.u-k2 .u-tblbox{fill:#effbf3}.u-k3 .u-tblbox{fill:#fff4e6}
"""


def standalone(markup, title=''):
    inner = markup.replace('<svg class="uml" ', '<svg class="uml" ', 1)
    style = ('<style>@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700'
             '&amp;family=JetBrains+Mono:wght@400;700&amp;display=swap");' + LIGHT_CSS.replace('\n', '') + '</style>')
    head_end = inner.index('>') + 1
    bg = '<rect width="100%" height="100%" fill="#ffffff"/>'
    return '<?xml version="1.0" encoding="utf-8"?>\n' + inner[:head_end] + style + bg + inner[head_end:]
