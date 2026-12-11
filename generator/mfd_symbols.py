"""Picture symbols of our MFD pages (avionics block G, 2026-11-22): the SMS page's front view of the stations and
bays (1.0, stage 4 - it replaced the BAY page's planform after the AOA X-Plane F-22's stores page) and a round N2
gauge (ENG page).

The game draws a picture on a display with texture_animation_rectangle: a rectangle of a texture, picked from a list
of source positions by a value (the SDK sample: display_source_light, an RGB sheet - the sprites are opaque and carry
their own background; source positions from the bottom left). Ours lie in the free corners of the display2 atlas's
colour map (the lower MFD, the UFDs and the ICP take only part of its 2048 x 2048), painted on the screens' own
background (BG, a constant), so that an opaque sprite does not show as a box.

Every variable element is a sprite of its own; its variants are cut from the picture drawn with that element in that
state. Elements must not overlap each other.

The layout is plain Python (make_f22 and the player's installer read it, without numpy); the drawing needs numpy - the
exporter in Blender (ac_f22.DISPLAY_SYMBOLS) and the offline preview."""
import math

ATLAS = 2048
# the screens' background, as make_f22 sets it (the DDI page fill GreenBackgroundColor and both render targets' clear):
# a colour the compressed texture keeps exactly (5-6-5 bits - in-game 2026-11-22 the F/A-18's 0.035 0.082 0.039 came
# out of the texture a step off and the sprites showed as boxes of another shade). Black since 2026-11-27 (the
# DDIs' green - the F/A-18's monochrome CRTs - did not go with the PMFD, the colour MPCD's near-black 0.03 clear; the
# F-22's six screens are colour LCDs on black): 1/31, 2/63, 1/31 = 0.032, as the PMFD was
BG = (1 / 31.0, 2 / 63.0, 1 / 31.0)
GREEN = (0.30, 1.00, 0.30)          # our pages' green (mfd_f22.GREEN)
DIM = (0.10, 0.34, 0.12)
SS = 3                              # supersampling


class Canvas:
    """RGB picture, row 0 at the bottom (the atlas's and the game's source positions)."""

    def __init__(self, w, h):
        global np
        import numpy as np
        self.w, self.h = w, h
        self.img = np.empty((h * SS, w * SS, 3), np.float32)
        self.img[:] = BG
        self.ys, self.xs = np.mgrid[0:h * SS, 0:w * SS].astype(np.float32)
        self.xs = (self.xs + 0.5) / SS
        self.ys = (self.ys + 0.5) / SS

    def paint(self, mask, colour):
        m = mask.astype(np.float32)[..., None]
        self.img[:] = self.img * (1 - m) + np.array(colour, np.float32) * m

    def _seg_dist(self, a, b):
        ax, ay = a
        bx, by = b
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy or 1e-9
        t = np.clip(((self.xs - ax) * dx + (self.ys - ay) * dy) / l2, 0.0, 1.0)
        return np.hypot(self.xs - (ax + t * dx), self.ys - (ay + t * dy)), t, math.sqrt(l2)

    def line(self, pts, width, colour, closed=False, dash=None):
        """Polyline; dash = (on, off) in pixels along each segment."""
        pts = list(pts) + ([pts[0]] if closed else [])
        mask = np.zeros(self.xs.shape, bool)
        for a, b in zip(pts[:-1], pts[1:]):
            d, t, length = self._seg_dist(a, b)
            m = d <= width / 2.0
            if dash:
                m &= ((t * length) % (dash[0] + dash[1])) < dash[0]
            mask |= m
        self.paint(mask, colour)

    def polygon(self, pts, colour):
        """Filled polygon (even-odd)."""
        inside = np.zeros(self.xs.shape, bool)
        n = len(pts)
        for i in range(n):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
            if y1 == y2:
                continue
            cond = (self.ys >= min(y1, y2)) & (self.ys < max(y1, y2))
            xc = x1 + (self.ys - y1) * (x2 - x1) / (y2 - y1)
            inside ^= cond & (self.xs < xc)
        self.paint(inside, colour)

    def capsule(self, a, b, width, colour, filled=True, edge=2.0):
        d, _, _ = self._seg_dist(a, b)
        self.paint((d <= width / 2.0) if filled else (np.abs(d - width / 2.0) <= edge / 2.0), colour)

    def arc(self, c, r_in, r_out, a_from, a_to, colour):
        """Ring sector between the angles (degrees, maths sense: 0 east, counter-clockwise), a_from > a_to clockwise."""
        dx, dy = self.xs - c[0], self.ys - c[1]
        r = np.hypot(dx, dy)
        ang = np.degrees(np.arctan2(dy, dx))
        lo, hi = min(a_from, a_to), max(a_from, a_to)
        rel = (ang - lo) % 360.0
        self.paint((r >= r_in) & (r <= r_out) & (rel <= hi - lo), colour)

    def result(self):
        return self.img.reshape(self.h, SS, self.w, SS, 3).mean(axis=(1, 3))


# ------------------------------------------------------------------------------------------------ SMS front view
# (1.0, stage 4: the mock-up of 2026-12-08) the aircraft from behind, as the pilot sees it - left wing on the left:
# the wing line, under each top key its station (pylon, LAU-128 rails, tank 'FT', two AIM-120C), below the fuselage
# with the side bays (AIM-9X, door) and the main bay (six AIM-120C, doors). Missiles: green = the selected kind, dim =
# the other kind, grey = held over a tank (inhibited); amber brackets = the JETT page's marks (short TANK, full PYL).
# In page units (0 .. 1024, y up); the pictures at half that (FV page units an atlas pixel: the DDI windows are 390 px
# for 1024 units, so the atlas is still finer than the screen). Every element is a sprite of its own, cut from the
# picture drawn with it in that state; the station elements are one set for all four stations. Elements must not
# overlap each other, and all of them lie between the side keys' label rows (y ~894 / 704 / 512 / 324 / 134, labels
# up to x ~110 from each edge; the top keys' at x ~130 320 512 700 890 - measured on the Hornet's page captures)
FV = 2
GREY = (0.36, 0.38, 0.36)
AMBER = (0.91, 0.76, 0.30)
LW = 3.0                                 # line width, page units
WING_Y = 866
ST_X = {'LO': 130, 'LI': 320, 'RI': 700, 'RO': 890}
WING_SPANS = ((44, 452), (572, 980))     # the wing line: FvWing pieces side by side (spans of whole pieces)
PYL_TOP, RAIL_Y, RAIL_HW = 862, 844, 50
MSL_DX, MSL_Y, MSL_R = 34, 812, 12
TANK_Y, TANK_R = 754, 29
# the fuselage: the sides from the wing roots' height down to the main bay's floor (left side, mirrored about 512)
BODY_TOP, BODY_BOT = (160, 700), (282, 540)
BAY_DOOR_X, BAY_DOOR_LEN = 292, 40       # the main bay's doors hang from its edges when open
B120_Y, B120_X = 582, (332, 404, 476, 548, 620, 692)
B9_AT = (250, 650)
SIDE_DOOR_Y = (560, 610)                 # the side bay's door on the fuselage side, below its AIM-9X
# element rectangles (x, y, w, h), page units: the stations' about the station's x (and a missile's about its centre)
EL = {'FvWing': (0, 862, 136, 8), 'FvTop': (-54, 836, 108, 26), 'FvStem': (-8, 786, 16, 50), 'FvTank': (-36, 722, 72, 64), 'FvMsl': (-20, -20, 40, 40),
      'FvMarkL': (-64, 722, 10, 140), 'FvMarkR': (54, 722, 10, 140),
      'FvBayC': (278, 494, 468, 52), 'FvSideL': (150, 538, 128, 168), 'FvSideR': (746, 538, 128, 168),
      # the selected kind's box round its key label, 120 (right column, key 1) and 9X (key 2): the game's own menu box
      # sat ~2 px right of the vertical figures and cut into them (the user, 1.0, 2026-12-10); ours is centred on them
      # (in game, 2026-12-10, second look: the figures span x ~960 .. 976 - the first box's 6-unit left strip covered
      # their left edges; '120' rows ~731 .. 838, '9X' ~589 .. 645, keys 1 / 2 of the right column). Drawn as four
      # thin strips (sel_strips), last on the page: the label inside stays the menu's. Third look (same day): the lines
      # 24 units apart are 19 px on screen, the figures 15.5 px, sitting 1.25 px left of the box's middle and the 9X
      # 4 px high - moved, not resized (the place is the config's, the size the atlas's)
      # (its left 1.6 units lie over FvMarkR's empty margin - the mark's line is at x <= 950 - and the box is drawn last)
      'SelBox120': (952.4, 730, 28, 116), 'SelBox9x': (952.4, 585, 28, 72)}
N_VAR = {'FvWing': 1, 'FvTop': 3, 'FvStem': 2, 'FvTank': 2, 'FvMsl': 4, 'FvMarkL': 3, 'FvMarkR': 3, 'FvBayC': 3, 'FvSideL': 9,
         'FvSideR': 9, 'SelBox120': 2, 'SelBox9x': 2}
SEL_T = 2                                # a box strip's thickness, atlas pixels (4 page units: the line 2 in)


def sel_strips(name):
    """The four strips of a selection box: [(key, (x, y, w, h) crop in sprite pixels)]."""
    w, h = int(EL[name][2] // FV), int(EL[name][3] // FV)
    t = SEL_T
    return [('B', (0, 0, w, t)), ('T', (0, h - t, w, t)), ('L', (0, t, t, h - 2 * t)), ('R', (w - t, t, t, h - 2 * t))]
MSL_COL = (None, GREEN, DIM, GREY)


def _fx(x):
    """The fuselage's right half mirrored from its left: x about 512."""
    return 1024 - x


def _side_x(y):
    """The left fuselage side's x at height y."""
    (x0, y0), (x1, y1) = BODY_TOP, BODY_BOT
    return x0 + (y0 - y) / (y0 - y1) * (x1 - x0)


def _text(cv, text, c, h, colour):
    """Stroke text (ground_f22's glyphs) centred on c, cap height h."""
    from ground_f22 import _glyph_strokes
    segs, w = _glyph_strokes(text)
    k = h / 6.0
    for a, b in segs:
        cv.line([(c[0] + (a[0] - w / 2) * k, c[1] + (a[1] - 3) * k), (c[0] + (b[0] - w / 2) * k, c[1] + (b[1] - 3) * k)],
                1.1 * k, colour)


class _Page:
    """A canvas over a page rectangle (page units in, FV page units a pixel)."""

    def __init__(self, x, y, w, h):
        self.cv, self.x, self.y = Canvas(int(w // FV), int(h // FV)), x, y

    def p(self, pt):
        return ((pt[0] - self.x) / FV, (pt[1] - self.y) / FV)

    def line(self, pts, colour, width=LW, closed=False, dash=None):
        self.cv.line([self.p(q) for q in pts], width / FV, colour, closed=closed,
                     dash=tuple(d / FV for d in dash) if dash else None)

    def ring(self, c, r, colour, width=LW):
        self.cv.capsule(self.p(c), self.p(c), 2 * r / FV, colour, filled=False, edge=width / FV)

    def text(self, s, c, h, colour):
        _text(self.cv, s, self.p(c), h / FV, colour)


def _missile(pg, c, state):
    """A missile seen from behind: the body's ring and its four fins (the mock-up's symbol)."""
    col = MSL_COL[state]
    if not col:
        return
    pg.ring(c, MSL_R, col, 2.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            pg.line([(c[0] + sx * MSL_R * 0.74, c[1] + sy * MSL_R * 0.74), (c[0] + sx * MSL_R * 1.42, c[1] + sy * MSL_R * 1.42)],
                    col, 2.2)


def _station(pg, x, s):
    """One station at x: s = dict(top 0 none / 1 pylon / 2 pylon + rails, stem 0 / 1 (the tank pylon down to its tank),
    tank 0 / 1, msl (left, right) 0 .. 3, mark 0 / 1 TANK / 2 PYL)."""
    if s.get('top', 0) == 0:
        pg.line([(x, PYL_TOP), (x, PYL_TOP - 14)], DIM, 2.0, dash=(3, 3))
    else:
        pg.line([(x, PYL_TOP), (x, EL['FvTop'][1])], GREEN, 4.0)       # (on to the stem's element)
        if s['top'] == 2:
            pg.line([(x - RAIL_HW, RAIL_Y), (x + RAIL_HW, RAIL_Y)], GREEN, 5.0)
    if s.get('stem'):
        pg.line([(x, EL['FvTop'][1] + 1), (x, TANK_Y + TANK_R)], GREEN, 4.0)
    if s.get('tank'):
        pg.ring((x, TANK_Y), TANK_R, GREEN, 2.8)
        pg.text('FT', (x, TANK_Y), 14, GREEN)
    for side, st in zip((-1, 1), s.get('msl', (0, 0))):
        _missile(pg, (x + side * MSL_DX, MSL_Y), st)
    m = s.get('mark', 0)
    if m:
        y0, y1 = 724, (TANK_Y + TANK_R + 2 if m == 1 else PYL_TOP - 2)
        for sx in (-1, 1):
            xe = x + sx * 59
            pg.line([(xe + sx * -4, y0), (xe, y0), (xe, y1), (xe + sx * -4, y1)], AMBER, 2.5)


def _fuselage(pg, s):
    """s = dict(bay_c / bay_l / bay_r 0 shut / 1 moving / 2 open, b9 (left, right) 0 .. 2, b120 [6] 0 .. 2)."""
    for mirror in (False, True):
        f = (lambda q: (_fx(q[0]), q[1])) if mirror else (lambda q: q)
        door = s.get('bay_r' if mirror else 'bay_l', 0)
        ya, yb = SIDE_DOOR_Y
        pg.line([f(BODY_TOP), f((_side_x(yb), yb))], GREEN)
        pg.line([f((_side_x(ya), ya)), f(BODY_BOT)], GREEN)
        if door == 0:
            pg.line([f((_side_x(yb), yb)), f((_side_x(ya), ya))], GREEN)
        elif door == 1:
            pg.line([f((_side_x(yb), yb)), f((_side_x(ya), ya))], GREEN, dash=(6, 5))
        else:                            # swung out from its top hinge
            pg.line([f((_side_x(yb), yb)), f((_side_x(yb) - 44, yb - 22))], GREEN)
        _missile(pg, f(B9_AT), s.get('b9', (0, 0))[1 if mirror else 0])
    c = s.get('bay_c', 0)
    a, b = BODY_BOT, (_fx(BODY_BOT[0]), BODY_BOT[1])
    if c == 0:
        pg.line([a, b], GREEN)
    elif c == 1:
        pg.line([a, b], GREEN, dash=(8, 6))
    else:
        pg.line([a, (BAY_DOOR_X, a[1])], GREEN)
        pg.line([(_fx(BAY_DOOR_X), a[1]), b], GREEN)
        for x in (BAY_DOOR_X, _fx(BAY_DOOR_X)):
            pg.line([(x, a[1]), (x, a[1] - BAY_DOOR_LEN)], GREEN)
    for x, st in zip(B120_X, s.get('b120', [0] * 6)):
        _missile(pg, (x, B120_Y), st)


def fv_variant(name, k):
    """The picture of an element's variant k (rows from the bottom)."""
    x, y, w, h = EL[name]
    if name in ('FvBayC', 'FvSideL', 'FvSideR'):
        pg = _Page(x, y, w, h)
        if name == 'FvBayC':
            _fuselage(pg, dict(bay_c=k))
        else:
            side = 'l' if name == 'FvSideL' else 'r'
            _fuselage(pg, {'bay_' + side: k % 3, 'b9': (k // 3, k // 3)})
        return pg.cv.result()
    if name == 'FvWing':
        pg = _Page(x, y, w, h)
        pg.line([(-10, WING_Y), (w + 10, WING_Y)], GREEN)
        return pg.cv.result()
    if name == 'FvMsl':
        pg = _Page(x, y, w, h)
        _missile(pg, (0, 0), k)
        return pg.cv.result()
    if name in ('SelBox120', 'SelBox9x'):
        pg = _Page(x, y, w, h)
        if k:
            i = SEL_T * FV / 2.0          # the line in the middle of the strips
            pg.line([(x + i, y + i), (x + w - i, y + i), (x + w - i, y + h - i), (x + i, y + h - i)], GREEN, 2.5, closed=True)
        return pg.cv.result()
    pg = _Page(x, y, w, h)                # a station's element about x 0
    key = {'FvTop': 'top', 'FvStem': 'stem', 'FvTank': 'tank', 'FvMarkL': 'mark', 'FvMarkR': 'mark'}[name]
    _station(pg, 0, {key: k})
    return pg.cv.result()


def fv_overlaps():
    """Every pair of placed elements that overlap (page rectangles): [] when the layout is good."""
    rects = []
    for st, x in ST_X.items():
        for n in ('FvTop', 'FvStem', 'FvTank', 'FvMarkL', 'FvMarkR'):
            ex, ey, w, h = EL[n]
            rects.append((n + st, x + ex, ey, w, h))
        for side in (-1, 1):
            ex, ey, w, h = EL['FvMsl']
            rects.append(('FvMsl%s%d' % (st, side), x + side * MSL_DX + ex, MSL_Y + ey, w, h))
    for n in ('FvBayC', 'FvSideL', 'FvSideR', 'SelBox120', 'SelBox9x'):
        rects.append((n,) + EL[n])
    for x0, x1 in WING_SPANS:
        assert (x1 - x0) % EL['FvWing'][2] == 0
        for x in range(x0, x1, EL['FvWing'][2]):
            rects.append(('FvWing%d' % x, x, EL['FvWing'][1], EL['FvWing'][2], EL['FvWing'][3]))
    for i, x in enumerate(B120_X):
        ex, ey, w, h = EL['FvMsl']
        rects.append(('FvB120_%d' % i, x + ex, B120_Y + ey, w, h))
    out = []
    for i, a in enumerate(rects):
        for b in rects[i + 1:]:
            if a[1] < b[1] + b[3] and b[1] < a[1] + a[3] and a[2] < b[2] + b[4] and b[2] < a[2] + a[4]:
                out.append((a[0], b[0]))
    return out


# ------------------------------------------------------------------------------------------------ N2 gauge
DIAL = 140
N2_STEPS = [0, 10, 20, 30, 40, 50, 55, 60, 64, 68, 72, 76, 80, 84, 87, 90, 92, 94, 96, 98, 99, 100]
N2_FULL = 100.0                          # 0 .. 100 % over 270 deg, from 7:30 clockwise (the arc full at 100 %: a
                                         # 100 .. 110 % end nothing could fill was dead space)


def dial(value):
    cv = Canvas(DIAL, DIAL)
    c = (DIAL / 2.0, DIAL / 2.0)
    start = 225.0
    cv.arc(c, 57, 63, start, start - 270.0, DIM)        # (the figure inside: '100' at 30 is 81 wide)
    if value > 0:
        cv.arc(c, 57, 63, start, start - 270.0 * value / N2_FULL, GREEN)
    for v in range(0, 101, 10):
        a = math.radians(start - 270.0 * v / N2_FULL)
        r0 = 64 if v != 100 else 63
        r1 = 68 if v != 100 else 70
        cv.line([(c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a)), (c[0] + r1 * math.cos(a), c[1] + r1 * math.sin(a))],
                2.5 if v == 100 else 1.5, GREEN)
    return cv.result()


def n2_index_map():
    """N2 (0 .. 1.1) -> the dial variant: step map for linear_interpolation (halfway between the steps)."""
    pts = ['(0.0 0.0)']
    for k in range(1, len(N2_STEPS)):
        mid = (N2_STEPS[k - 1] + N2_STEPS[k]) / 200.0
        pts += ['(%.4f %d.0)' % (mid - 0.0005, k - 1), '(%.4f %d.0)' % (mid, k)]
    pts.append('(1.2 %d.0)' % (len(N2_STEPS) - 1))
    return ' %s ' % ' '.join(pts)


# ------------------------------------------------------------------------------------------------ the atlas
# free corners of display2 (ac_f22 DISPLAYS regions, bottom-left pixels): A x 1612 .. 2048 the whole height
# (the left UFD ends at 1600); B x 0 .. 850, y 680 .. 1220 (between the ICP scratchpad and the lower MFD)
DIAL_AT = (1616, 8)                      # 3 columns of 140, upwards
B_AT, B_W, B_TOP = (4, 684), 846, 1216


def layout():
    """{sprite: dict(src=[(x, y) per variant], size=(w, h) atlas pixels)}."""
    out = {'N2': dict(src=[(DIAL_AT[0] + DIAL * (k % 3), DIAL_AT[1] + DIAL * (k // 3)) for k in range(len(N2_STEPS))],
                      size=(DIAL, DIAL))}
    x, y, row_h = B_AT[0], B_AT[1], 0
    for name, n in N_VAR.items():
        w, h = int(EL[name][2] // FV), int(EL[name][3] // FV)
        src = []
        for _ in range(n):
            if x + w > B_AT[0] + B_W:
                x, y, row_h = B_AT[0], y + row_h + 4, 0
            src.append((x, y))
            x += w + 4
            row_h = max(row_h, h)
        out[name] = dict(src=src, size=(w, h))
    assert y + row_h <= B_TOP, 'atlas region B overflow'
    return out


def variants(name):
    """The pictures of a sprite's variants (index = the game's value)."""
    if name == 'N2':
        return [dial(v) for v in N2_STEPS]
    return [fv_variant(name, k) for k in range(N_VAR[name])]


def paint(atlas):
    """Paint every sprite into an atlas array (rows from the bottom, ATLAS x ATLAS x 3, 0..1)."""
    lay = layout()
    for name, d in lay.items():
        w, h = d['size']
        for (sx, sy), pic in zip(d['src'], variants(name)):
            atlas[sy:sy + h, sx:sx + w] = pic[:h, :w]
    return atlas
