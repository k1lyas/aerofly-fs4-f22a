"""F-22 stores built from references (REFERENCES.md): AIM-120C, AIM-9X Block II, 600 gal ferry tank and its pylon.

Geometry in store axes: x forward from the nose tip (x = 0) aft to x = -L, y left, z up; placed() moves it onto the
aircraft. UV layout of a store texture: the body of revolution takes u 0 .. BODY_U (nose .. tail) and v = angle / 2 pi
around (0 left side, 0.25 top, 0.5 right, 0.75 bottom); u > SWATCH_U holds swatches for fins, lugs and dark parts.

Each store has a full map set (Maps): colour, height (Aerofly bump), gloss, metal - painted in metres on the body
(seams, hatches with rivet rings, filler caps, stencils in a 5x7 stencil font, bands), plus soft weathering (mottling,
streaks aft along the flow, darker seams). Arrays are rows bottom-up as Blender / aerofly_tex.save_png.
"""
import math
try:
    import numpy as np
except ImportError:                # make_f22.py (system python) reads only the layout constants
    np = None

BODY_U, SWATCH_U = 0.84, 0.86
SW_FIN, SW_METAL, SW_DARK = (0.93, 0.28), (0.93, 0.69), (0.93, 0.91)      # swatch centres (u, v)
SW_ABL, SW_PLUG = (0.93, 0.80), (0.93, 0.58)       # nozzle exit cone (ablative), closures / antenna windows


# ---------------------------------------------------------------------------------------------- shapes
def strip_layout(size, strips):
    """Texture layout of a body cut into `strips` lengthwise pieces stacked up the texture (more pixels along a
    long thin body): -> (block height, row pad, rows around, column pad, body columns per strip)."""
    bh = size // strips
    return bh, 4, bh - 8, 4, int(size * BODY_U) - 8


def strip_uv(x, a, length, size, strips):
    """(u, v) of the body point x metres from the nose, angle a (0 left, pi/2 top), strip by `x` itself."""
    bh, pr, na, pc, bw = strip_layout(size, strips)
    cx = x * strips * bw / length
    j = min(int(cx // bw), strips - 1)
    return j, (pc + cx - j * bw) / size, (j * bh + pr + (a / (2 * math.pi)) * na) / size


def revolve(prof, length, radius, seg, n_axial=2, strips=1, size=2048):
    """Body of revolution: prof [(x / length, r / radius)] nose (0) .. tail (1); smooth, phase 0 = left side.
    strips > 1: the Maps(strips=...) layout (rings added at the strip ends, each face in its strip)."""
    xs = sorted({p[0] for p in prof} | set(np.linspace(0, 1, n_axial)) | set(np.linspace(0, 1, strips + 1)))
    px, pr = zip(*prof)
    rings = [(x, float(np.interp(x, px, pr))) for x in xs]
    verts, faces, uvs = [], [], []
    for x, r in rings:
        for k in range(seg + 1):
            a = 2 * math.pi * k / seg
            verts.append((-x * length, r * radius * math.cos(a), r * radius * math.sin(a)))
    for i in range(len(rings) - 1):
        for k in range(seg):
            a, b = i * (seg + 1) + k, (i + 1) * (seg + 1) + k
            faces.append((a, a + 1, b + 1, b))
            if strips == 1:
                u0, u1 = BODY_U * rings[i][0], BODY_U * rings[i + 1][0]
                uvs.append(((u0, k / seg), (u0, (k + 1) / seg), (u1, (k + 1) / seg), (u1, k / seg)))
            else:
                xm = (rings[i][0] + rings[i + 1][0]) / 2 * length
                j = strip_uv(xm, 0.0, length, size, strips)[0]
                bh, pr, na, pc, bw = strip_layout(size, strips)
                uu = lambda xf: (pc + xf * length * strips * bw / length - j * bw) / size
                vv = lambda kk: (j * bh + pr + kk / seg * na) / size
                u0, u1 = uu(rings[i][0]), uu(rings[i + 1][0])
                uvs.append(((u0, vv(k)), (u0, vv(k + 1)), (u1, vv(k + 1)), (u1, vv(k))))
    return verts, faces, uvs, {'smooth': True}


def plate(root_le, root_te, tip_le, tip_te, r_root, r_tip, thick, angle, uv=SW_FIN, n_span=3):
    """Fin / wing: trapezoid at `angle` about the x axis (0 = up), root on the body at radius r_root, tip at r_tip.
    Diamond-wedge section: rounded leading edge, flat middle, sharp trailing edge."""
    c, s = math.cos(angle), math.sin(angle)
    out, nrm = np.array([0.0, -s, c]), np.array([0.0, c, s])
    # chordwise stations (fraction, half-thickness factor): rounded LE, flat, tapered TE
    st = [(0.0, 0.0), (0.02, 0.55), (0.07, 0.9), (0.18, 1.0), (0.70, 1.0), (0.92, 0.45), (1.0, 0.1)]
    verts = []
    for j in range(n_span + 1):
        t = j / n_span
        le, te, r = root_le + (tip_le - root_le) * t, root_te + (tip_te - root_te) * t, r_root + (r_tip - r_root) * t
        for f, h in st:
            x = le + (te - le) * f
            for side in (1, -1):
                verts.append(tuple(np.array([x, 0.0, 0.0]) + out * r + nrm * side * thick / 2 * h))
    ns = len(st)
    vi = lambda j, i, sd: (j * ns + i) * 2 + sd
    faces = []
    for j in range(n_span):
        for i in range(ns - 1):
            faces.append((vi(j, i, 0), vi(j, i + 1, 0), vi(j + 1, i + 1, 0), vi(j + 1, i, 0)))
            faces.append((vi(j, i, 1), vi(j + 1, i, 1), vi(j + 1, i + 1, 1), vi(j, i + 1, 1)))
        faces.append((vi(j, ns - 1, 0), vi(j, ns - 1, 1), vi(j + 1, ns - 1, 1), vi(j + 1, ns - 1, 0)))   # TE
    top = [vi(n_span, i, 0) for i in range(ns)] + [vi(n_span, i, 1) for i in range(ns)][::-1]
    faces.append(tuple(top[::-1]))
    root = [vi(0, i, 0) for i in range(ns)] + [vi(0, i, 1) for i in range(ns)][::-1]
    faces.append(tuple(root))                         # closed piece (sunk in the body), so its outside is defined
    return verts, faces, [tuple(uv for _ in f) for f in faces], {'smooth': False}


def box(x0, x1, half_w, z0, z1, angle, uv=SW_METAL):
    """Lug / raceway / panel: a box from radius z0 to z1 at `angle` about the x axis."""
    c, s = math.cos(angle), math.sin(angle)
    out, side = np.array([0.0, -s, c]), np.array([0.0, c, s])
    vs = [tuple(np.array([x, 0, 0]) + out * z + side * w) for x in (x0, x1) for z in (z0, z1) for w in (-half_w, half_w)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    f = [q[::-1] for q in f]
    return vs, f, [tuple(uv for _ in q) for q in f], {'smooth': False}


def merge(parts):
    """-> verts, faces, uvs, smooth flag per face."""
    verts, faces, uvs, smooth = [], [], [], []
    for v, f, u, o in parts:
        n = len(verts)
        verts += [tuple(map(float, p)) for p in v]
        faces += [tuple(i + n for i in q) for q in f]
        uvs += list(u)
        smooth += list(o['smooth']) if isinstance(o['smooth'], list) else [o['smooth']] * len(f)
    return verts, faces, uvs, smooth


# ---------------------------------------------------------------------------------------------- 5x7 stencil font
_FONT = {
    'A': '01110 10001 10001 11111 10001 10001 10001', 'B': '11110 10001 10001 11110 10001 10001 11110',
    'C': '01110 10001 10000 10000 10000 10001 01110', 'D': '11100 10010 10001 10001 10001 10010 11100',
    'E': '11111 10000 10000 11110 10000 10000 11111', 'F': '11111 10000 10000 11110 10000 10000 10000',
    'G': '01110 10001 10000 10111 10001 10001 01111', 'H': '10001 10001 10001 11111 10001 10001 10001',
    'I': '01110 00100 00100 00100 00100 00100 01110', 'J': '00111 00010 00010 00010 00010 10010 01100',
    'K': '10001 10010 10100 11000 10100 10010 10001', 'L': '10000 10000 10000 10000 10000 10000 11111',
    'M': '10001 11011 10101 10101 10001 10001 10001', 'N': '10001 10001 11001 10101 10011 10001 10001',
    'O': '01110 10001 10001 10001 10001 10001 01110', 'P': '11110 10001 10001 11110 10000 10000 10000',
    'Q': '01110 10001 10001 10001 10101 10010 01101', 'R': '11110 10001 10001 11110 10100 10010 10001',
    'S': '01111 10000 10000 01110 00001 00001 11110', 'T': '11111 00100 00100 00100 00100 00100 00100',
    'U': '10001 10001 10001 10001 10001 10001 01110', 'V': '10001 10001 10001 10001 10001 01010 00100',
    'W': '10001 10001 10001 10101 10101 10101 01010', 'X': '10001 10001 01010 00100 01010 10001 10001',
    'Y': '10001 10001 10001 01010 00100 00100 00100', 'Z': '11111 00001 00010 00100 01000 10000 11111',
    '0': '01110 10001 10011 10101 11001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110',
    '2': '01110 10001 00001 00010 00100 01000 11111', '3': '11111 00010 00100 00010 00001 10001 01110',
    '4': '00010 00110 01010 10010 11111 00010 00010', '5': '11111 10000 11110 00001 00001 10001 01110',
    '6': '00110 01000 10000 11110 10001 10001 01110', '7': '11111 00001 00010 00100 01000 01000 01000',
    '8': '01110 10001 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 00010 01100',
    '-': '00000 00000 00000 11111 00000 00000 00000', '/': '00000 00001 00010 00100 01000 10000 00000',
    '.': '00000 00000 00000 00000 00000 01100 01100', ' ': '00000 00000 00000 00000 00000 00000 00000',
}


def _noise(h, w, cell, rng):
    """Smooth value noise, cell size in pixels (rows, cols), roughly -1 .. 1."""
    ch, cw = max(int(cell[0]), 1), max(int(cell[1]), 1)
    g = rng.uniform(-1, 1, (h // ch + 3, w // cw + 3))
    yi, xi = np.arange(h) / ch, np.arange(w) / cw
    y0, x0 = np.floor(yi).astype(int), np.floor(xi).astype(int)
    fy, fx = (yi - y0)[:, None], (xi - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[y0][:, x0], g[y0][:, x0 + 1]
    c, d = g[y0 + 1][:, x0], g[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


# ---------------------------------------------------------------------------------------------- the F-22 skin's wear
# Weathering borrowed from the mod's own skin (F-22A_Default): a clean patch of the wing underside (~3 x 3 m) gives
# the paint tone and the pattern of mottles, streaks and grain; its thin panel lines and small markings are blurred
# away and the contrast clipped. The pattern is laid on the stores at the skin's own scale (SKIN_PXM pixels per metre),
# mirrored and offset per store so it does not visibly repeat.
SKIN = {'detail': None, 'colour': None}
SKIN_PXM = 210.0
SKIN_REGION = (2280, 2140, 2890, 2720)      # x0, y0, x1, y1 in the 6000 px texture, rows top-down


def _boxblur(a, r):
    r = int(r)
    if r < 1:
        return a
    out = a
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[axis] = (r + 1, r)
        c = np.cumsum(np.pad(out, pad, mode='reflect'), axis=axis)
        hi = np.take(c, np.arange(2 * r + 1, c.shape[axis]), axis=axis)
        lo = np.take(c, np.arange(0, c.shape[axis] - 2 * r - 1), axis=axis)
        out = (hi - lo) / (2 * r + 1)
    return out


def set_skin(rgb_topdown, region=SKIN_REGION):
    """rgb_topdown: the skin texture (rows top-down, float 0..1)."""
    x0, y0, x1, y1 = region
    crop = np.asarray(rgb_topdown[y0:y1, x0:x1, :3], np.float32)
    lum = crop.mean(axis=2)
    # only the fine grain: the skin's larger tone patches are the F-22's sawtooth RAM panels - wrong on a tank or a
    # missile (seen as stepped patches on the stores, 2026-12-08); Maps.weather adds its own soft mottling
    mid = _boxblur(lum, 7)
    grain = np.clip(lum - mid, -0.02, 0.02) / max(float(lum.mean()), 1e-3)
    SKIN['detail'] = (1.0 + 0.6 * grain).astype(np.float32)
    SKIN['colour'] = tuple(float(c) for c in np.median(crop.reshape(-1, 3), axis=0))


def skin_detail(xm, sm, seed):
    """Detail factor (~1) at metres xm (along, row vector) and sm (around / up, column vector)."""
    d = SKIN['detail']
    h, w = d.shape
    rng = np.random.default_rng(seed)
    ox, oy = rng.uniform(0, 4 * w), rng.uniform(0, 4 * h)
    mirror = lambda t, n: np.abs(((t % (2 * n)) + 2 * n) % (2 * n) - n).astype(int).clip(0, n - 1)
    cols = mirror(np.asarray(xm) * SKIN_PXM + ox, w)
    rows = mirror(np.asarray(sm) * SKIN_PXM + oy, h)
    return d[rows, cols]


# ---------------------------------------------------------------------------------------------- maps
class Maps:
    """Texture set painted in metres on a body of length L, radius R: x from the nose, angle a (0 left side,
    pi/2 top). Row = v, column = u (rows bottom-up as Blender, v = row / size)."""

    def __init__(self, length, radius, base, gloss, size=2048, seed=1, strips=1):
        """strips > 1: painted on a long canvas (rows around, columns along), cut into strips stacked up the
        texture by result() - revolve(strips=...) lays the UVs the same way."""
        self.L, self.R, self.n, self.k = length, radius, size, strips
        if strips == 1:
            self.na, self.vw = size, size
            self.px_x = size * BODY_U / length             # pixels per metre along the body
        else:
            bh, pr, self.na, pc, bw = strip_layout(size, strips)
            self.vw = strips * bw + 2 * pc
            self.px_x = strips * bw / length
        self.base, self.gloss0 = np.array(base, np.float32), gloss
        self.col = np.empty((self.na, self.vw, 3), np.float32)
        self.col[:] = base
        self.h = np.full((self.na, self.vw), 0.5, np.float32)
        self.gloss = np.full((self.na, self.vw), gloss, np.float32)
        self.metal = np.zeros((self.na, self.vw), np.float32)
        self.rng = np.random.default_rng(seed)
        self.fin_wear = 0.03
        self.px_a = self.na / (2 * math.pi * radius)       # pixels per metre around (at radius R)
        self.body = (slice(0, self.na), slice(0, min(int(self.px_x * length) + 2, self.vw)))
        self.sw = None
        self.seams = []

    # coordinates
    def u(self, x):
        return x * self.px_x

    def v(self, a):
        return (a % (2 * math.pi)) / (2 * math.pi) * self.na

    def _grid(self, x0, x1, a0, a1):
        """Pixel rows / cols covering x0..x1, angle a0..a1 (unwrapped: rows wrap around, angles stay continuous)."""
        c0, c1 = int(max(self.u(min(x0, x1)) - 1, 0)), int(min(self.u(max(x0, x1)) + 2, self.body[1].stop))
        r0 = int(math.floor(a0 / (2 * math.pi) * self.na)) - 1
        r1 = int(math.ceil(a1 / (2 * math.pi) * self.na)) + 1
        rr = np.arange(r0, r1)
        cols = np.arange(c0, max(c1, c0 + 1))
        xs = (cols + 0.5) / self.px_x
        As = (rr + 0.5) / self.na * 2 * math.pi
        return rr % self.na, cols, xs[None, :], As[:, None]

    # painting primitives (metres / radians)
    def band(self, x0, x1, colour=None, dh=0.0, gloss=None):
        c = slice(int(self.u(x0)), max(int(self.u(x1)), int(self.u(x0)) + 1))
        if colour is not None:
            self.col[:, c] = colour
        if dh:
            self.h[:, c] += dh
        if gloss is not None:
            self.gloss[:, c] = gloss

    def seam(self, x, depth=0.12, w=0.003, dark=0.75):
        self.seams.append(x)
        self.band(x - w / 2, x + w / 2, dh=-depth)
        c = slice(int(self.u(x - w)), int(self.u(x + w)) + 1)
        self.col[:, c] *= dark

    def ellipse(self, x, a, rx, ra_m, colour=None, dh=0.0, ring=None, gloss=None, metal=None):
        """Filled ellipse (rx along x, ra_m around, metres) or a ring of width `ring`; anti-aliased edges."""
        span = (ra_m + 0.01) / self.R
        rows, cols, X, A = self._grid(x - rx - 0.01, x + rx + 0.01, a - span, a + span)
        d = np.sqrt(((X - x) / rx) ** 2 + ((A - a) * self.R / ra_m) ** 2)
        k = min(rx, ra_m)
        pix = 1.0 / self.px_x
        if ring is None:
            w = np.clip(0.5 - (d - 1.0) * k / pix, 0, 1)
        else:
            w = np.clip(0.5 - (np.abs(d - 1.0) * k - ring / 2) / pix, 0, 1)
        self._apply(rows, cols, w, colour, dh, gloss, metal)

    def rect(self, x0, x1, a0, a1, colour=None, dh=0.0, outline=None, gloss=None, metal=None):
        rows, cols, X, A = self._grid(x0, x1, a0, a1)
        m = (X >= min(x0, x1)) & (X <= max(x0, x1)) & (A >= a0) & (A <= a1)
        if outline:
            w = outline
            inner = (X >= min(x0, x1) + w) & (X <= max(x0, x1) - w) & (A >= a0 + w / self.R) & (A <= a1 - w / self.R)
            m = m & ~inner
        self._apply(rows, cols, m, colour, dh, gloss, metal)

    def rivets(self, pts, r=0.0035, dh=0.06):
        for x, a in pts:
            self.ellipse(x, a, r, r, dh=dh)
            self.ellipse(x, a, r * 1.3, r * 1.3, ring=r * 0.5, colour=None, dh=-dh * 0.5)

    def text(self, s, x, a, h, colour=(0.08, 0.08, 0.08), side=1, weight=0.55):
        """Stencil text, letter height h (m), from x (nose side) aft over its width, centred on angle a. side 1: read
        on the left side (+y) of the store (runs aft, up = +z), -1: on the right side - there the angle runs down, so
        the text turns half round in the map (runs toward the nose, up = +z), read from outside; turning it over
        (flipping one axis) mirrored it (2026-12-10, right-wing AIM-120 and a tank's NO STEP read backwards). Stroke
        letters (ground_f22.GLYPHS, as the ramp vehicles), anti-aliased - the 5x7 block letters read as pixels."""
        from ground_f22 import _glyph_strokes
        unit = h / 6.0
        hw = weight * unit
        pix = max(1.0 / self.px_x, 2 * math.pi * self.R / self.na)
        segs, width = _glyph_strokes(s)
        gx = (lambda g: x + g * unit) if side > 0 else (lambda g: x + (width - g) * unit)
        for (ax, ay), (bx, by) in segs:
            pa, pb = (gx(ax), (ay - 3) * unit), (gx(bx), (by - 3) * unit)
            pad = hw + 2 * pix
            za, zb = min(pa[1], pb[1]) - pad, max(pa[1], pb[1]) + pad
            a0, a1 = sorted((a + side * za / self.R, a + side * zb / self.R))
            rows, cols, X, A = self._grid(min(pa[0], pb[0]) - pad, max(pa[0], pb[0]) + pad, a0, a1)
            Z = side * (A - a) * self.R
            dx, dz = pb[0] - pa[0], pb[1] - pa[1]
            L2 = dx * dx + dz * dz
            t = np.clip(((X - pa[0]) * dx + (Z - pa[1]) * dz) / L2, 0, 1) if L2 > 0 else 0.0
            d = np.hypot(X - (pa[0] + t * dx), Z - (pa[1] + t * dz))
            self._apply(rows, cols, np.clip(0.5 - (d - hw) / pix, 0, 1), colour, 0.0, None, None)

    def stain(self, x, a, length, width, colour, strength=0.5, gloss=None):
        """Run-off stain from (x, a) aft over `length` (fuel at a filler cap, grime behind a fastener): fades
        aft and sideways (Gaussian `width`, metres)."""
        span = 3 * width / self.R
        rows, cols, X, A = self._grid(x, x + length, a - span, a + span)
        t = np.clip((X - x) / length, 0, 1)
        w = strength * (1 - t) ** 1.5 * np.exp(-(((A - a) * self.R) / (width * (1 + 1.5 * t))) ** 2) * (X >= x)
        self._apply(rows, cols, w, colour, 0.0, gloss, None)

    def wear(self, chips=120, streak=0.06, tone=0.03, scuffs=(), seed_chips=None):
        """Service wear over the body: a tone per panel (between the seams), flow streaks aft (darker underneath),
        paint chips (primer grey, more at seams and ends), scuff lines [(x0, x1, angle, half width rad)] - where
        hangers and handling gear rub, bare metal showing."""
        rng = self.rng
        n, stop = self.na, self.body[1].stop
        if self.seams and tone:
            xs = [0.0] + sorted(self.seams) + [self.L]
            for x0, x1 in zip(xs[:-1], xs[1:]):
                c = slice(int(self.u(x0)), max(int(self.u(x1)), int(self.u(x0)) + 1))
                self.col[:, c] *= 1.0 + tone * rng.uniform(-1, 1)
        if streak:
            v = (np.arange(n) + 0.5) / n
            bottom = np.clip(-np.sin(v * 2 * math.pi), 0, 1)[:, None]
            st = _noise(n, stop, (max(0.012 * self.px_a, 2), max(0.45 * self.px_x, 4)), rng)
            st2 = _noise(n, stop, (max(0.004 * self.px_a, 1), max(0.15 * self.px_x, 2)), rng)
            k = np.clip(0.6 * st + 0.4 * st2, 0, 1) * (0.5 + 0.5 * bottom)
            self.col[:, :stop] *= (1.0 - streak * k)[..., None]
            self.gloss[:, :stop] *= 1.0 - 0.5 * streak * k
        near = sorted(self.seams) + [0.02, self.L - 0.02]
        for i in range(chips):
            x = (near[i % len(near)] + rng.normal(0, 0.03)) if i % 2 and near else rng.uniform(0, self.L)
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(0.0012, 0.0045) * (1.0 + 0.6 * rng.random())
            self.ellipse(min(max(x, 0.0), self.L), a, r * rng.uniform(0.6, 1.6), r, colour=(0.36, 0.37, 0.38),
                         dh=-0.04, gloss=0.25)
        for x0, x1, a, hw in scuffs:
            for _ in range(int(14 * (x1 - x0)) + 3):
                aa = a + rng.uniform(-hw, hw)
                xa = rng.uniform(x0, x1)
                xb = min(xa + rng.uniform(0.04, 0.35), x1)
                w = rng.uniform(0.0006, 0.0018) / self.R
                self.rect(xa, xb, aa - w, aa + w, (0.50, 0.51, 0.53), dh=-0.03, gloss=0.6, metal=0.5)

    def plain(self, x0, x1, colour, gloss, metal=0.0):
        """Repaint x0..x1 flat after the wear: a glass dome at the nose, where the rows of the map meet at a point -
        chips, streaks and weather there drew light rays fanning from the tip (AIM-9X seeker, 2026-12-10)."""
        c = slice(int(self.u(x0)), max(int(self.u(x1)), int(self.u(x0)) + 1))
        self.col[:, c] = colour
        self.h[:, c] = 0.5
        self.gloss[:, c] = gloss
        self.metal[:, c] = metal

    def _apply(self, rows, cols, m, colour, dh, gloss, metal):
        """m: mask (bool) or coverage 0..1 - blended."""
        w = m.astype(np.float32)
        if not w.any():
            return
        sub = np.ix_(rows, cols)
        if colour is not None:
            c = self.col[sub]
            self.col[sub] = c * (1 - w[..., None]) + np.array(colour, np.float32) * w[..., None]
        if dh:
            self.h[sub] = self.h[sub] + dh * w
        if gloss is not None:
            self.gloss[sub] = self.gloss[sub] * (1 - w) + gloss * w
        if metal is not None:
            self.metal[sub] = self.metal[sub] * (1 - w) + metal * w

    def weather(self, amount=1.0, grime_bottom=0.05):
        """Paint wear: the F-22 skin's pattern (set_skin) at `amount` of its contrast, the underside a little
        dirtier; darker areas also less glossy. Without the skin: soft value noise."""
        n = self.na
        stop = self.body[1].stop
        v = (np.arange(n) + 0.5) / n
        bottom = np.clip(-np.sin(v * 2 * math.pi), 0, 1)[:, None]          # 1 at the bottom (v 0.75)
        if SKIN['detail'] is not None:
            xm = ((np.arange(stop) + 0.5) / self.px_x)[None, :]
            sm = ((np.arange(n) + 0.5) / self.px_a)[:, None]
            seed = int(self.rng.integers(1 << 30))
            det = skin_detail(xm, sm, seed)
            # the texture wraps around the body at v 0: cross-fade the last tenth into the pattern's start, no seam
            circ = n / self.px_a
            t = np.clip((sm - 0.9 * circ) / (0.1 * circ), 0, 1)
            t = t * t * (3 - 2 * t)
            det = det * (1 - t) + skin_detail(xm, sm - circ, seed) * t
            det = det + 0.04 * _noise(n, stop, (max(0.25 * self.px_a, 2), max(0.6 * self.px_x, 2)), self.rng)
        else:
            det = 1.0 + 0.04 * _noise(n, stop, (n / 6, n / 10), self.rng)
        shade = 1.0 + amount * (det - 1.0) - grime_bottom * bottom
        self.col[self.body] *= shade[..., None]
        self.gloss[self.body] *= np.clip(1.0 + 1.5 * amount * (det - 1.0) - grime_bottom * bottom, 0.5, 1.2)
        self.h[self.body] += 0.08 * amount * (det - 1.0)

    def swatches(self, fin, metal=(0.42, 0.43, 0.45), dark=(0.10, 0.10, 0.11), fin_gloss=None):
        n = self.n
        s0 = int(n * SWATCH_U)
        rng = self.rng
        if self.k > 1:                                     # the swatch column of the final texture, apart
            self.sw = (np.empty((n, n - s0, 3), np.float32), np.full((n, n - s0), self.gloss0, np.float32),
                       np.zeros((n, n - s0), np.float32))
            col, gl, mt = self.sw
            s0c = slice(0, n - s0)
        else:
            col, gl, mt = self.col, self.gloss, self.metal
            s0c = slice(s0, n)
        if SKIN['detail'] is not None:
            det = skin_detail(((np.arange(n - s0) + 0.5) / self.px_x)[None, :], ((np.arange(n) + 0.5) / self.px_x)[:, None],
                              int(rng.integers(1 << 30)))
            fine = (det - 1.0) / 0.04
        else:
            fine = _noise(n, n - s0, (12, 12), rng)
        col[:, s0c] = np.array(fin, np.float32) * (1 + self.fin_wear * fine)[..., None]
        if fin_gloss is not None:
            gl[:, s0c] = fin_gloss
        pr = slice(int(n * 0.56), int(n * 0.60))
        col[pr, s0c] = (0.80, 0.75, 0.60)
        gl[pr, s0c] = 0.5
        ar = slice(int(n * 0.78), int(n * 0.82))
        col[ar, s0c] = np.array((0.30, 0.15, 0.09), np.float32) * (1 + 0.25 * fine[ar])[..., None]
        gl[ar, s0c] = 0.15
        col[ar, s0c] *= np.linspace(1.5, 0.3, ar.stop - ar.start, dtype=np.float32)[:, None, None]   # lip .. deep
        mr = slice(int(n * 0.6), int(n * 0.78))
        col[mr, s0c] = metal
        gl[mr, s0c] = 0.6
        mt[mr, s0c] = 1.0
        dr = slice(int(n * 0.82), n)
        col[dr, s0c] = dark
        gl[dr, s0c] = 0.3

    def result(self):
        if self.k == 1:
            return {'colour': np.clip(self.col, 0, 1), 'height': np.clip(self.h, 0, 1),
                    'gloss': np.clip(self.gloss, 0, 1), 'metal': np.clip(self.metal, 0, 1)}
        n = self.n
        bh, pr, na, pc, bw = strip_layout(n, self.k)
        out = {'colour': np.empty((n, n, 3), np.float32), 'height': np.full((n, n), 0.5, np.float32),
               'gloss': np.full((n, n), self.gloss0, np.float32), 'metal': np.zeros((n, n), np.float32)}
        out['colour'][:] = self.base
        rows = np.arange(-pr, bh - pr) % na                 # wrapped around: pad rows repeat the other edge
        for j in range(self.k):
            cols = np.clip(np.arange(j * bw - pc, j * bw + bw + pc), 0, self.vw - 1)
            sub = np.ix_(rows, cols)
            dst = (slice(j * bh, (j + 1) * bh), slice(0, bw + 2 * pc))
            for key, arr in (('colour', self.col), ('height', self.h), ('gloss', self.gloss), ('metal', self.metal)):
                out[key][dst] = arr[sub]
        if self.sw is not None:
            s0 = int(n * SWATCH_U)
            out['colour'][:, s0:], out['gloss'][:, s0:], out['metal'][:, s0:] = self.sw
        return {k: np.clip(v, 0, 1) for k, v in out.items()}


# ---------------------------------------------------------------------------------------------- paint
LIGHT_GREY = (0.74, 0.75, 0.77)          # missile bodies, light gull grey
WHITE = (0.86, 0.86, 0.85)
RADOME = (0.90, 0.89, 0.85)
YELLOW = (0.82, 0.64, 0.10)               # live warhead band
BROWN = (0.36, 0.22, 0.12)                # live rocket motor band
TANK_GREY = (0.55, 0.57, 0.60)            # tank (photos: lighter than the skin)
PYLON_GREY = (0.60, 0.62, 0.65)
TOP, BOTTOM, LEFT, RIGHT = math.pi / 2, 3 * math.pi / 2, 0.0, math.pi


def _skin_tone(k, fallback):
    """The skin's paint (set_skin) scaled by k - the tank and pylon wear the airframe grey (photos: a touch lighter)."""
    c = SKIN['colour']
    return tuple(min(k * x, 1.0) for x in c) if c is not None else fallback


# ---------------------------------------------------------------------------------------------- stores
def lathe(prof, seg, uv, smooth=True, vband=None):
    """Surface of revolution through [(x from the nose, r)] in any order (cavities, faces); one flat swatch uv, or
    v running over vband (v0, v1) along the profile (a shaded swatch: the nozzle darker deep inside).
    Same ring phases as revolve(), so rings at equal (x, r) weld to the body."""
    verts, faces, uvs = [], [], []
    for x, r in prof:
        for k in range(seg + 1):
            a = 2 * math.pi * k / seg
            verts.append((-x, r * math.cos(a), r * math.sin(a)))
    for i in range(len(prof) - 1):
        for k in range(seg):
            a, b = i * (seg + 1) + k, (i + 1) * (seg + 1) + k
            faces.append((a, a + 1, b + 1, b))
            if vband:
                v0 = vband[0] + (vband[1] - vband[0]) * i / (len(prof) - 1)
                v1 = vband[0] + (vband[1] - vband[0]) * (i + 1) / (len(prof) - 1)
                uvs.append(((uv[0], v0), (uv[0], v0), (uv[0], v1), (uv[0], v1)))
            else:
                uvs.append((uv, uv, uv, uv))
    return verts, faces, uvs, {'smooth': smooth}


def disk(x, angle, r_body, rad, up, seg=16, uv=SW_METAL):
    """Round boss on a body of revolution: a short cylinder at x (store axes, x < 0 aft) standing radially at
    `angle` (0 = up), from r_body - 0.003 to r_body + up; flat top."""
    c, s = math.cos(angle), math.sin(angle)
    out, side = np.array([0.0, -s, c]), np.array([0.0, c, s])
    ax = np.array([1.0, 0.0, 0.0])
    verts = []
    for rr in (r_body - 0.003, r_body + up):
        for k in range(seg):
            t = 2 * math.pi * k / seg
            verts.append(tuple(np.array([x, 0, 0]) + out * rr + ax * rad * math.cos(t) + side * rad * math.sin(t)))
    faces = [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
    faces += [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
    return verts, faces, [tuple(uv for _ in f) for f in faces], {'smooth': False}


def fairing(secs, angle, r0, uv=SW_METAL, smooth=False):
    """Strip fairing along a body: sections [(x, height above r0, half width)], rounded six-point section, out at
    `angle` (0 = up). Ends closed."""
    c, s = math.cos(angle), math.sin(angle)
    out, side = np.array([0.0, -s, c]), np.array([0.0, c, s])
    verts = []
    for x, h, w in secs:
        for sy, sz in ((w, 0.0), (w, 0.65 * h), (0.55 * w, h), (-0.55 * w, h), (-w, 0.65 * h), (-w, 0.0)):
            verts.append(tuple(np.array([x, 0, 0]) + out * (r0 + sz) + side * sy))
    n = 6
    faces = []
    for i in range(len(secs) - 1):
        for k in range(n):
            a, b = i * n + k, (i + 1) * n + k
            a1, b1 = i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n
            faces.append((a, b, b1, a1))
    faces.append(tuple(range(n))[::-1])
    last = (len(secs) - 1) * n
    faces.append(tuple(range(last, last + n)))
    return verts, faces, [tuple(uv for _ in f) for f in faces], {'smooth': smooth}


def aft_disc(L, zc, rad, t, uv, seg=16):
    """Thin disc on the aft face (x = -L), centre at height zc, standing out t."""
    verts = []
    for x in (-L + 0.001, -L - t):
        for k in range(seg):
            a = 2 * math.pi * k / seg
            verts.append((x, rad * math.cos(a), zc + rad * math.sin(a)))
    faces = [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
    faces += [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
    return verts, faces, [tuple(uv for _ in f) for f in faces], {'smooth': False}


def t_hanger(x, R, uv=SW_METAL):
    """Rail hanger (T shoe) on top: a post and the flange that runs in the launcher's T slot."""
    return [box(-x + 0.025, -x - 0.025, 0.009, R - 0.003, R + 0.017, 0.0, uv),
            box(-x + 0.028, -x - 0.028, 0.024, R + 0.017, R + 0.025, 0.0, uv)]


def aim120c(fins=True):
    """AIM-120C-5/7 after the 100Polar drawings (Commons, CC BY-SA 4.0: side view AIM-120C5.svg, rear view): white
    radome with a small tip, guidance / armament / rocket motor / control sections; four clipped wings and four
    moving fins (X), each fin on its actuator hub ("anchor wheel") with a gap to the body; the rocket nozzle - flat
    aft face, ablative exit cone deep into the body, throat closure; the data-link cable raceway along the bottom
    ending in the aft antenna housing with its window; T-shoe hangers at 2.37 / 3.29 m; umbilical receptacle."""
    L, R = 3.657, 0.0889
    seg = 48
    radome = [(0.0, 0.0), (0.0015, 0.10), (0.004, 0.16), (0.010, 0.226), (0.0248, 0.387), (0.0397, 0.533),
              (0.0545, 0.650), (0.0693, 0.752), (0.0841, 0.839), (0.0989, 0.912), (0.1137, 0.956), (0.1285, 0.99),
              (0.1354, 1.0)]
    k_aft = 0.92                                                     # radius fraction where the aft face starts
    prof = radome + [(0.994, 1.0), (0.997, 0.985), (0.9993, 0.955), (1.0, k_aft)]
    parts = [revolve(prof, L, R, seg=seg, n_axial=10, strips=3)]
    # aft face (flat ring) and the nozzle: exit cone from its lip down to the throat, the closure disc
    r_lip = 0.066
    parts.append(lathe([(L, k_aft * R), (L, r_lip)], seg, SW_METAL, smooth=False))
    parts.append(lathe([(L, r_lip), (L - 0.004, r_lip - 0.002), (L - 0.05, 0.055), (L - 0.12, 0.040),
                        (L - 0.19, 0.027), (L - 0.23, 0.021), (L - 0.26, 0.020)], seg, SW_ABL, vband=(0.781, 0.819)))
    for k in range(12):                                             # aft closure bolts round the nozzle
        a = 2 * math.pi * (k + 0.5) / 12
        b = aft_disc(L, 0.0, 0.0042, 0.002, SW_METAL, seg=8)
        parts.append(([(p[0], p[1] + 0.0745 * math.cos(a), p[2] + 0.0745 * math.sin(a)) for p in b[0]], b[1], b[2],
                      b[3]))
    parts.append(lathe([(L - 0.26, 0.020), (L - 0.262, 0.0)], seg, SW_PLUG, smooth=False))
    tip = 0.2235
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        if fins:                                                     # (without: as moved on a trailer deck)
            parts.append(plate(-1.721, -2.022, -1.955, -2.022, R, tip, 0.010, a))               # wings (fixed)
        parts.append(box(-1.705, -2.030, 0.010, R - 0.003, R + 0.006, a, SW_METAL))            # wing root rail
        if fins:
            parts.append(plate(-3.323, -3.649, -3.479, -3.649, R + 0.005, tip, 0.009, a))      # fins, 5 mm gap
        parts.append(disk(-3.525, a, R, 0.027, 0.006, uv=SW_DARK))                            # actuator hub
        parts.append(box(-3.47, -3.58, 0.006, R + 0.004, R + 0.011, a, SW_METAL))              # fin root shaft
    for x in (2.37, 3.29):
        parts += t_hanger(x, R)
    # data-link raceway along the bottom (control section and on to the antenna housing at the tail), painted as the
    # body (SW_FIN: the body's grey - in bare metal it read as a black rail in game, 2026-12-10)
    parts.append(fairing([(-1.36, 0.0, 0.010), (-1.42, 0.013, 0.016)] +
                         [(-x, 0.013, 0.016) for x in np.linspace(1.5, 3.36, 6)] +
                         [(-3.40, 0.024, 0.030), (-3.655, 0.024, 0.030)], math.pi, R - 0.004, uv=SW_FIN))
    parts.append(aft_disc(L, -(R + 0.008), 0.015, 0.003, SW_PLUG))                           # its antenna window
    parts.append(box(-1.44, -1.56, 0.014, R - 0.003, R + 0.010, 0.0, SW_DARK))                # umbilical receptacle
    m = Maps(L, R, LIGHT_GREY, 0.55, seed=120, strips=3)
    m.band(0.0, 0.495, RADOME, gloss=0.7)
    m.band(0.0, 0.006, (0.45, 0.45, 0.47), gloss=0.4)                                         # radome tip
    for x in (0.495, 0.532, 0.973, 1.36, 3.38, 3.48):
        m.seam(x)
    m.band(1.58, 1.61, YELLOW)
    m.band(2.22, 2.25, BROWN)
    m.band(3.60, 3.657, (0.62, 0.62, 0.63), gloss=0.3)
    for side, a in ((1, LEFT), (-1, RIGHT)):
        m.rect(3.40, 3.62, a - 0.35, a + 0.35, outline=0.004, dh=-0.08)                       # control section cover
        m.rivets([(xx, a + d) for xx in (3.405, 3.615) for d in np.linspace(-0.3, 0.3, 4)], r=0.004)
        m.text('AIM-120C-7', 2.6, a + side * 0.12, 0.024, side=side)
        m.text('SERNO CC04420', 2.6, a - side * 0.12, 0.016, side=side)
        m.text('GUIDANCE SECTION', 0.62, a - side * 0.10, 0.012, side=side)
        m.text('GUIDED MISSILE WGU-44/B', 0.62, a + side * 0.10, 0.012, side=side)
        m.text('CONTROL SECTION', 3.42, a - side * 0.25, 0.010, side=side)    # clear of the fin hubs at 45 deg
        m.text('LIFT HERE', 1.27, a + side * 0.0, 0.014, side=side)
        m.text('LIFT HERE', 3.05, a + side * 0.0, 0.014, side=side)
        m.ellipse(2.05, a + side * 0.0, 0.022, 0.022, colour=(0.08, 0.08, 0.08))              # C/G mark
        m.ellipse(2.05, a, 0.017, 0.017, ring=0.004, colour=(0.85, 0.85, 0.85))
        m.rivets([(xx, a + d) for xx in (0.51, 0.955, 1.375, 3.395) for d in np.linspace(-1.3, 1.3, 9)])
    m.fin_wear = 0.015
    m.weather(amount=0.35, grime_bottom=0.02)
    m.wear(chips=140, streak=0.07, scuffs=[(2.2, 2.5, TOP, 0.25), (3.15, 3.42, TOP, 0.25), (1.3, 3.4, BOTTOM, 0.15)])
    m.swatches(LIGHT_GREY, fin_gloss=0.5)
    return merge(parts), m.result(), L


def saddle_hanger(x, R, half_ang=0.9, length=0.06, uv=SW_METAL, seg=10):
    """AIM-9 style hanger: a saddle band round the top of the body (+-half_ang about the top), 6 mm thick, and the
    T shoe on it."""
    verts = []
    for xx in (-x + length / 2, -x - length / 2):
        for rr in (R - 0.001, R + 0.006):
            for k in range(seg + 1):
                a = math.pi / 2 - half_ang + 2 * half_ang * k / seg
                verts.append((xx, rr * math.cos(a), rr * math.sin(a)))
    n = seg + 1
    q = lambda e, s, k: (e * 2 + s) * n + k
    faces = []
    for k in range(seg):
        faces += [(q(0, 1, k), q(0, 1, k + 1), q(1, 1, k + 1), q(1, 1, k)),        # outer
                  (q(0, 0, k + 1), q(0, 0, k), q(1, 0, k), q(1, 0, k + 1)),        # inner
                  (q(0, 0, k), q(0, 0, k + 1), q(0, 1, k + 1), q(0, 1, k)),        # front
                  (q(1, 0, k + 1), q(1, 0, k), q(1, 1, k), q(1, 1, k + 1))]        # rear
    for k in (0, seg):
        faces.append((q(0, 0, k), q(0, 1, k), q(1, 1, k), q(1, 0, k)))
    band = (verts, faces, [tuple(uv for _ in f) for f in faces], {'smooth': False})
    return [band] + t_hanger(x, R + 0.004, uv)


def aim9x():
    """AIM-9X Block II after the Commons side photo (AIM-9X Block II Sidewinder, 1529 px, measured 2.12 mm/px):
    seeker dome with its retaining ring, fixed forward canards, the bolted ring behind them, saddle hangers with
    T shoes at 1.06 / 1.85 / 2.46 m (the forward one the umbilical's, orange cover), the raceway under the body
    with its fasteners, the control section: an actuator fairing ahead of each tail fin, the fin on its hub with a
    gap, lobed aft end and the nozzle with the four thrust-vector jet vanes in the exhaust."""
    L, R = 3.02, 0.0635
    seg = 40
    rd = 0.62                                                       # seeker dome radius / R, then a tangent cone
    dome = [((rd - rd * math.cos(t)) * R / L, rd * math.sin(t)) for t in np.linspace(0, math.radians(80), 9)]
    cone = [(dome[-1][0] + (0.06 - dome[-1][0]) * t, dome[-1][1] + (1.0 - dome[-1][1]) * (1 - (1 - t) ** 1.6))
            for t in np.linspace(0, 1, 9)[1:]]
    prof = dome + cone + [(0.995, 1.0), (0.9985, 0.95), (1.0, 0.90)]
    parts = [revolve(prof, L, R, seg=seg, n_axial=8, strips=3)]
    r_exit = 0.044
    parts.append(lathe([(L, 0.90 * R), (L, r_exit)], seg, SW_METAL, smooth=False))
    parts.append(lathe([(L, r_exit), (L - 0.03, 0.040), (L - 0.09, 0.030), (L - 0.14, 0.018), (L - 0.16, 0.016)],
                       seg, SW_ABL, vband=(0.781, 0.819)))
    parts.append(lathe([(L - 0.16, 0.016), (L - 0.161, 0.0)], seg, SW_PLUG, smooth=False))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        parts.append(plate(-0.27, -0.52, -0.47, -0.52, R, R + 0.075, 0.006, a))                 # canards (fixed)
        parts.append(box(-0.26, -0.53, 0.008, R - 0.003, R + 0.004, a, SW_METAL))              # canard root rail
        parts.append(plate(-2.77, -2.99, -2.90, -2.97, R + 0.012, 0.175, 0.007, a))           # tail fins, gap
        parts.append(fairing([(-2.60, 0.0, 0.006), (-2.66, 0.011, 0.014), (-2.95, 0.011, 0.014),
                              (-3.00, 0.016, 0.017), (-3.018, 0.012, 0.015)], a, R - 0.003, uv=SW_FIN))  # actuator fairing, body colour
        parts.append(disk(-2.88, a, R + 0.011, 0.018, 0.004, uv=SW_DARK))                     # fin hub
        # jet vane in the exhaust, on the fin's shaft line
        c, s = math.cos(a), math.sin(a)
        out, nrm = np.array([0.0, -s, c]), np.array([0.0, c, s])
        vv = []
        for xx in (-L + 0.035, -L - 0.012):
            for rr in (r_exit - 0.002, 0.013):
                for t in (-0.0022, 0.0022):
                    vv.append(tuple(np.array([xx, 0, 0]) + out * rr + nrm * t))
        vf = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        parts.append((vv, vf, [tuple(SW_DARK for _ in f) for f in vf], {'smooth': False}))
    for x in (1.06, 1.85, 2.46):
        parts += saddle_hanger(x, R)
    parts.append(box(-1.12, -1.20, 0.012, R + 0.003, R + 0.016, 0.0, SW_DARK))              # umbilical receptacle
    parts.append(fairing([(-0.53, 0.0, 0.008), (-0.58, 0.010, 0.013)] +
                         [(-x, 0.010, 0.013) for x in np.linspace(0.65, 2.62, 6)] +
                         [(-2.70, 0.0, 0.008)], math.pi, R - 0.003, uv=SW_FIN))              # raceway (bottom), body colour
    m = Maps(L, R, WHITE, 0.55, seed=9, strips=3)
    m.band(0.0, 0.026, (0.10, 0.11, 0.13), gloss=0.95)                 # seeker dome window
    m.band(0.026, 0.034, (0.25, 0.25, 0.26), gloss=0.5)                # dome retaining ring
    m.band(0.034, 0.53, (0.58, 0.58, 0.56), gloss=0.35)                # guidance section (rough grey)
    m.band(0.53, 0.62, (0.30, 0.30, 0.31), gloss=0.45)                 # bolted ring behind the canards
    m.band(0.62, 1.00, (0.66, 0.67, 0.68), gloss=0.45)                 # guidance control electronics
    m.band(0.94, 0.965, YELLOW)
    m.band(1.30, 1.35, BROWN)
    for x in (0.034, 0.53, 0.62, 1.00, 2.60):
        m.seam(x, w=0.0025)
    for xx in (0.55, 0.60):
        m.rivets([(xx, a) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)], r=0.004, dh=0.10)
    m.rivets([(xx, BOTTOM + d) for xx in np.arange(0.70, 2.60, 0.16) for d in (-0.16, 0.16)], r=0.0028)
    for side, a in ((1, LEFT), (-1, RIGHT)):
        m.text('AIM-9X-2', 1.45, a + side * 0.10, 0.034, side=side)
        m.text('GUIDED MISSILE', 1.45, a - side * 0.28, 0.012, side=side)
        m.text('ROCKET MOTOR MK 139', 2.05, a - side * 0.05, 0.012, side=side)
        m.text('GUIDANCE UNIT', 0.66, a + side * 0.05, 0.010, side=side)
        m.text('CONTROL SECTION', 2.64, a + side * 0.0, 0.009, side=side)
        m.rect(0.70, 0.88, a - 0.45, a + 0.45, outline=0.003, dh=-0.06)                     # access cover
        m.rivets([(xx, a + d) for xx in (0.705, 0.875) for d in np.linspace(-0.4, 0.4, 4)], r=0.003)
        m.rivets([(xx, a + d) for xx in (1.005, 2.605) for d in np.linspace(-1.2, 1.2, 7)], r=0.003)
    m.ellipse(1.16, TOP, 0.035, 0.012, colour=(0.85, 0.35, 0.10))       # umbilical cover (orange)
    m.fin_wear = 0.015
    m.weather(amount=0.35, grime_bottom=0.02)
    m.wear(chips=120, streak=0.07, scuffs=[(x - 0.05, x + 0.05, TOP, 0.5) for x in (1.06, 1.85, 2.46)])
    m.plain(0.0, 0.026, (0.10, 0.11, 0.13), 0.95)                      # seeker dome: clean glass
    m.plain(0.026, 0.034, (0.25, 0.25, 0.26), 0.5)                     # its retaining ring
    m.swatches((0.80, 0.81, 0.82), fin_gloss=0.5)
    return merge(parts), m.result(), L


def tank600():
    """600 gal tank from the Akela Freedom three-view and photos: 6.7 x 0.85 m, ogive nose 0.40 L with a pointed
    cap, cylinder 0.40 .. 0.66 L, convex aft taper to 0.53 D at 0.94 L, short end cylinder, flat base. Top: two lugs
    on a raised panel, three red filler caps, the aft sway hook; sides: five oval access hatches with rivet rings;
    underneath: the two black cradle stripes with their stencil."""
    L, R = 6.70, 0.425
    ln = 0.40
    rho = (1.0 + (ln * L / R) ** 2) / 2.0
    nose = []
    for t in np.linspace(0.0, 1.0, 22):
        x = t * ln * L / R
        nose.append((t * ln, max(math.sqrt(max(rho ** 2 - (ln * L / R - x) ** 2, 0.0)) + 1.0 - rho, 0.0)))
    nose[0] = (0.0, 0.0)
    nose.insert(1, (0.003, 0.03))
    aft = [(0.66 + 0.28 * t, 1.0 - 0.47 * t ** 1.8) for t in np.linspace(0, 1, 13)]
    prof = nose + aft[1:] + [(0.97, 0.525), (0.998, 0.515), (1.0, 0.47), (1.0, 0.0)]
    parts = [revolve(prof, L, R, seg=72, n_axial=14, strips=2)]
    parts.append(box(-0.44 * L, -0.62 * L, 0.11, R - 0.01, R + 0.008, 0.0, uv=SW_FIN))         # strongback panel
    for f in TANK_LUGS:                       # suspension lugs: a loop each (hole across), on a base plate
        x = -f * L
        parts.append(box(x + 0.045, x - 0.045, 0.028, R + 0.006, R + 0.014, 0.0, SW_METAL))
        for dxp in (0.022, -0.022):
            parts.append(box(x + dxp + 0.009, x + dxp - 0.009, 0.010, R + 0.012, R + 0.060, 0.0, SW_METAL))
        parts.append(box(x + 0.031, x - 0.031, 0.010, R + 0.048, R + 0.064, 0.0, SW_METAL))
    xc = -0.53 * L                            # fuel and air couplings between the lugs, mating with the pylon
    for dxc, rad in ((0.07, 0.030), (-0.07, 0.020)):
        parts.append(disk(xc + dxc, 0.0, R + 0.008, rad + 0.008, 0.012, uv=SW_METAL))
        parts.append(disk(xc + dxc, 0.0, R + 0.020, rad, 0.022, uv=SW_DARK))
    for f in (0.35, 0.632, 0.714):            # filler caps: a raised cap with its folding handle
        parts.append(disk(-f * L, 0.0, R, 0.052, 0.008, seg=20, uv=SW_PLUG))
        parts.append(box(-f * L + 0.035, -f * L - 0.035, 0.006, R + 0.007, R + 0.014, 0.0, SW_METAL))
    for f in (0.40, 0.66):                    # sway-brace pads on the shoulders, fore and aft of the lugs
        for a in (0.62, -0.62):
            parts.append(box(-f * L + 0.06, -f * L - 0.06, 0.05, R - 0.004, R + 0.003, a, SW_FIN))
    parts.append(fairing([(-0.935 * L, 0.0, 0.018), (-0.950 * L, 0.06, 0.026), (-0.985 * L, 0.095, 0.03),
                          (-0.995 * L, 0.06, 0.026)], 0.0, 0.50 * R, SW_METAL))                 # aft sway fitting
    parts.append(box(-0.962 * L, -0.978 * L, 0.034, 0.50 * R + 0.07, 0.50 * R + 0.105, 0.0, SW_DARK))   # its hook
    parts.append(aft_disc(L, 0.12 * R, 0.016, 0.07, SW_METAL, seg=12))                      # vent tube
    parts.append(aft_disc(L, 0.12 * R, 0.010, 0.072, SW_DARK, seg=12))                      # its bore
    parts.append(disk(-0.90 * L, math.pi, 0.60 * R, 0.025, 0.010, seg=12, uv=SW_METAL))      # drain valve
    m = Maps(L, R, _skin_tone(1.05, TANK_GREY), 0.32, seed=600, strips=2)
    m.band(0.0, 0.012 * L, (0.42, 0.43, 0.45), gloss=0.5)                                   # nose cap
    for f in (0.0845, 0.40, 0.66, 0.94):
        m.seam(f * L, depth=0.18, w=0.006)
    m.band(0.995 * L, L, (0.40, 0.41, 0.43))
    # access hatches (sides): oval, groove outline, rivet ring
    for side, a in ((1, LEFT), (-1, RIGHT)):
        for f in (0.364, 0.43, 0.53, 0.629, 0.716):
            x = f * L
            m.ellipse(x, a, 0.075, 0.12, ring=0.006, dh=-0.12, colour=(0.45, 0.46, 0.48))
            m.rivets([(x + 0.098 * math.cos(t), a + 0.145 * math.sin(t) / R) for t in np.linspace(0, 2 * math.pi, 16,
                                                                                                 endpoint=False)])
        m.text('FUEL TANK 600 GAL', 0.47 * L, a + side * 0.55, 0.05, side=side)
        m.text('JP-8', 0.47 * L, a + side * 0.38, 0.05, side=side)
        m.text('NO STEP', 0.20 * L, a + side * 0.75, 0.035, side=side)
    # top: filler caps (red, white ring), raised-panel outline, rivet rows along the panel
    for f in (0.35, 0.632, 0.714):
        m.ellipse(f * L, TOP, 0.065, 0.065, colour=(0.68, 0.07, 0.05), dh=0.08, gloss=0.6)
        m.ellipse(f * L, TOP, 0.045, 0.045, ring=0.006, colour=(0.85, 0.85, 0.82))
        m.ellipse(f * L, TOP, 0.012, 0.012, colour=(0.2, 0.2, 0.2))
    m.rect(0.44 * L, 0.62 * L, TOP - 0.11 / R, TOP + 0.11 / R, outline=0.006, dh=-0.1)
    # bottom: cradle stripes and their stencil
    for f in (0.456, 0.60):
        m.rect(f * L - 0.025, f * L + 0.025, BOTTOM - 0.55, BOTTOM + 0.55, (0.04, 0.04, 0.04))
    m.text('CRADLE SUPPORT POSITION', 0.47 * L, BOTTOM - 0.62, 0.03, side=1)
    m.text('EMPTY TANK ONLY', 0.50 * L, BOTTOM - 0.72, 0.03, side=1)
    # rivet lines along the seams
    for f in (0.40, 0.66):
        m.rivets([(f * L + 0.02, a) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)], r=0.003)
    m.fin_wear = 0.04
    m.weather(amount=1.0, grime_bottom=0.05)
    for f in (0.35, 0.632, 0.714):                                  # fuel run-off from the filler caps
        for a in (TOP + 0.05, TOP - 0.07):
            m.stain(f * L + 0.03, a, 0.9, 0.025, (0.30, 0.27, 0.20), strength=0.35, gloss=0.55)
    m.wear(chips=350, streak=0.09, scuffs=[(0.44 * L, 0.62 * L, TOP, 0.12), (0.45 * L, 0.61 * L, BOTTOM, 0.5)])
    m.swatches(_skin_tone(1.05, TANK_GREY))
    return merge(parts), m.result(), L


STORES = {'aim120': aim120c, 'aim9x': aim9x, 'tank': tank600, 'aim120bare': lambda: aim120c(fins=False)}
MASS = {'aim120': 157.0, 'aim9x': 85.0}

# wing underside along the pylon line (y 3.17, sampled from the model): x -> z
WING_UNDERSIDE = [(1.84, 0.170), (1.60, 0.162), (1.24, 0.159), (1.00, 0.154), (0.64, 0.150), (0.28, 0.152),
                  (-0.08, 0.157), (-0.44, 0.164), (-0.80, 0.172), (-1.16, 0.181), (-1.52, 0.193), (-1.88, 0.207)]
# placement, from the bottom-view photo of an F-22 with both tanks, by the aircraft's own landmarks (not by scale): the
# wing leading edge crosses the tank at 0.35 L on one side and 0.56 L on the other (the oblique view shifts them in
# opposite directions) - 0.46 L on average; the pylon starts at the leading edge (0.48 .. 0.50 L) and runs to ~0.97 L.
# The model's leading edge over the tank is at x 1.9 -> tank nose at 1.9 + 0.46 x 6.7 = 5.0 (AK 06-4108 photo: ~5.2)
TANK_NOSE_X = 5.00
TANK_TOP_Z = -0.14            # pylon height ~0.2 m (ramp photo) .. 0.35 m (AK photo): ~0.28 m under the wing
TANK_LUGS = (0.467, 0.594)    # lug positions, fraction of the tank length


def rod(a, b, r, seg=8, uv=SW_METAL):
    """Closed cylinder from point a to point b (aircraft or store axes)."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    e1 = np.cross(d, [0.0, 0.0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0.0, 0.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(d, e1)
    verts = [tuple(c + r * (math.cos(2 * math.pi * k / seg) * e1 + math.sin(2 * math.pi * k / seg) * e2))
             for c in (a, b) for k in range(seg)]
    faces = [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
    faces += [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
    return verts, faces, [tuple(uv for _ in f) for f in faces], {'smooth': False}


def sway_braces(y, xs, zb, half_w, tank_top_z, R=0.425, ang=0.70):
    """Sway braces of a store rack: at each x a pair of screw rods from the pylon's lower edges down and out onto
    the store's shoulders (+-ang from its top), a lock nut on each and a round pad on the store."""
    zc = tank_top_z - R
    parts = []
    for x in xs:
        for sd in (1, -1):
            n = np.array([0.0, sd * math.sin(ang), math.cos(ang)])
            pad = np.array([x, y, zc]) + n * (R - 0.002)          # on the skin (it stood 6 mm off)
            top = np.array([x, y + sd * (half_w - 0.01), zb + 0.035])
            parts.append(rod(top, pad + n * 0.012, 0.010))
            nut = top + (pad - top) * 0.35
            parts.append(rod(nut - (pad - top) * 0.04, nut + (pad - top) * 0.04, 0.016, seg=6, uv=SW_DARK))
            parts.append(rod(pad, pad + n * 0.012, 0.030, seg=12))
    return parts


def blade_profile(le=0.12, flat=0.85, te_half=0.05, n_le=8, n_te=5):
    """Pylon section, upper half: [(chord fraction from the leading edge, half thickness / max)] - an elliptic nose
    over `le`, flat sides to `flat` (the launcher adapters bolt on them), a straight taper to a blunt trailing edge
    (te_half of the thickness)."""
    pts = [(le * (1 - math.cos(t)), math.sin(t)) for t in np.linspace(0, math.pi / 2, n_le + 1)]
    pts += [(flat, 1.0)]
    pts += [(flat + (1 - flat) * t, 1.0 - (1.0 - te_half) * t) for t in np.linspace(0, 1, n_te + 1)[1:]]
    return pts


def blade_body(y, levels, prof, uvp):
    """Pylon blade from stacked sections: levels [(x leading edge, x trailing edge, half thickness, z(x))] bottom
    to top; prof from blade_profile. Smooth sides, flat caps. Aircraft axes at lateral y."""
    ring = [(f, h) for f, h in prof] + [(f, -h) for f, h in prof[::-1][1:-1]]
    n = len(ring)
    verts, uvv = [], []
    for xl, xt, hw, zf in levels:
        for f, h in ring:
            x = xl + (xt - xl) * f
            z = zf(x)
            verts.append((x, y + h * hw, z))
            uvv.append(uvp(x, z))
    faces = []
    for i in range(len(levels) - 1):
        for k in range(n):
            a, b = i * n + k, (i + 1) * n + k
            a1, b1 = i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n
            faces.append((a, a1, b1, b))
    faces.append(tuple(range(n)))
    last = (len(levels) - 1) * n
    faces.append(tuple(range(last, last + n))[::-1])
    smooth = [True] * (len(faces) - 2) + [False, False]
    return verts, faces, [tuple(uvv[i] for i in f) for f in faces], smooth


def squircle_body(y, secs, uvp, p=6.0, n=32):
    """Streamlined beam: sections [(x, half width, half height, z centre)] of a superellipse |y/W|^p + |z/H|^p = 1,
    nose first; flat end caps. Aircraft axes at lateral y."""
    verts, uvv = [], []
    for x, W, H, zc in secs:
        for k in range(n):
            t = 2 * math.pi * k / n
            c, s_ = math.cos(t), math.sin(t)
            verts.append((x, y + W * math.copysign(abs(c) ** (2 / p), c), zc + H * math.copysign(abs(s_) ** (2 / p), s_)))
            uvv.append(uvp(x, verts[-1][2]))
    faces = []
    for i in range(len(secs) - 1):
        for k in range(n):
            a, b = i * n + k, (i + 1) * n + k
            a1, b1 = i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n
            faces.append((a, b, b1, a1))
    faces.append(tuple(range(n))[::-1])
    last = (len(secs) - 1) * n
    faces.append(tuple(range(last, last + n)))
    smooth = [True] * (len(faces) - 2) + [False, False]
    return verts, faces, [tuple(uvv[i] for i in f) for f in faces], smooth


def pylon(y, tank_top_z, x_front=2.30, x_top_front=1.60, x_rear=-1.37, half_w=0.07, dx=0.0, underside=None,
          braces_apart=False):
    """Wing pylon of the ferry tank (photo AK 06-4108, Steel Oxide model): a low blade (~0.35 m) from the wing
    underside to a straight bottom lying on the tank - flat sides (the launcher adapters bolt on them), elliptic
    nose, tapered tail, the foot flared into the rack housing; a raked nose over the tank's front seam; sway braces
    fore and aft of the lugs, the rack hook openings; the rear end square with the wing hinge fitting. Aircraft axes at
    lateral y; planar side UVs (u along x, v up) into its own texture. dx moves it along x (the outer station),
    underside: that station's wing line. Returns (geometry, maps)."""
    x_front, x_top_front, x_rear = x_front + dx, x_top_front + dx, x_rear + dx
    wx, wz = zip(*sorted(underside or WING_UNDERSIDE))
    top = lambda x: float(np.interp(x, wx, wz)) + 0.01
    zb = tank_top_z + 0.003
    length, height = x_front - x_rear, top(x_rear) - zb
    uvp = lambda x, z: (BODY_U * (x_front - x) / length, 0.05 + 0.9 * (z - zb) / height)
    # blade: raked leading edge (x_front at the foot .. x_top_front at the wing), straight trailing edge, flat sides,
    # the foot flared into the rack housing (sway braces on its edges)
    levels = []
    for t in (0.0, 0.04, 0.10, 0.18, 0.30, 0.55, 0.80, 1.0):
        flare = 1.0 + 0.30 * max(0.0, 1.0 - t / 0.18) ** 2
        levels.append((x_front + (x_top_front - x_front) * t, x_rear, half_w * flare,
                       (lambda tt: (lambda x: zb + tt * (top(x) - zb)))(t)))
    v, f, u, sm = blade_body(y, levels, blade_profile(), uvp)
    body = (v, f, u, {'smooth': sm})
    parts = [body]
    lugs = [TANK_NOSE_X + dx - f * 6.70 for f in TANK_LUGS]
    # fore and aft of the lugs, under the foot: the foot's nose reaches the tank's front seam (x 2.30; it stopped at
    # 1.80, behind the front lug - its hook and the front braces hung in the air ahead of the pylon, 2026-12-10)
    braces = sway_braces(y, [lugs[0] + 0.12, lugs[1] - 0.24], zb, half_w * 1.3, tank_top_z)
    if not braces_apart:
        parts += braces
    for xl in lugs:                                                     # rack hook openings over the lugs
        v, f, u, o = box(xl + 0.05, xl - 0.05, 0.02, 0.0, 0.006, math.pi, SW_DARK)
        parts.append(([(px, py + y, pz + zb + 0.001) for px, py, pz in v], f, u, o))
    v, f, u, o = box(x_rear + 0.12, x_rear + 0.02, 0.03, 0.0, 0.08, 0.0)        # wing hinge fitting
    parts.append(([(px, py + y, pz + top(x_rear) - 0.06) for px, py, pz in v], f, u, o))
    # texture: side view of the blade (u along x from the nose, v up), panel lines, fasteners, stencil
    m = Maps(length, 0.5, _skin_tone(1.0, PYLON_GREY), 0.35, size=1024, seed=7)
    pu = lambda x: BODY_U * (x_front - x) / length * m.n
    pv = lambda z: (0.05 + 0.9 * (z - zb) / height) * m.n
    m.col[:, :] = _skin_tone(1.0, PYLON_GREY)
    for xp in (1.35 + dx, 0.40 + dx, -0.55 + dx):                        # panel joints
        c = int(pu(xp))
        m.h[:, c - 1:c + 2] -= 0.12
        m.col[:, c - 1:c + 2] *= 0.8
    r = int(pv(zb + 0.07))
    m.h[r - 1:r + 2, :int(m.n * BODY_U)] -= 0.1
    m.col[r - 1:r + 2, :int(m.n * BODY_U)] *= 0.85
    for xp in np.arange(1.55 + dx, x_rear + 0.1, -0.11):                   # fastener rows
        for zp in (zb + 0.10, top(xp) - 0.04):
            cc, rr = int(pu(xp)), int(pv(zp))
            if 0 <= cc < m.n - 2 and 2 <= rr < m.n - 2:
                m.h[rr - 1:rr + 2, cc - 1:cc + 2] += 0.07
                m.col[rr - 1:rr + 2, cc - 1:cc + 2] *= 0.88
    c0, c1, r0, r1 = int(pu(0.30 + dx)), int(pu(-0.20 + dx)), int(pv(zb + 0.08)), int(pv(zb + 0.18))  # access panel
    m.h[r0:r1, c0:c0 + 2] -= 0.1
    m.h[r0:r1, c1 - 2:c1] -= 0.1
    m.h[r0:r0 + 2, c0:c1] -= 0.1
    m.h[r1 - 2:r1, c0:c1] -= 0.1
    m.body = (slice(0, m.n), slice(0, int(m.n * BODY_U) + 2))
    m.fin_wear = 0.04
    m.weather(amount=1.0, grime_bottom=0.0)
    m.wear(chips=90, streak=0.06, tone=0.0)
    m.swatches(_skin_tone(1.0, PYLON_GREY))
    if braces_apart:        # (1.0, 2026-12-09: a part of their own - gone with the tank, not left in the air)
        return merge(parts), m.result(), merge(braces)
    return merge(parts), m.result()


def placed(kind, nose, axis_dir=(1.0, 0.0, 0.0), roll=0.0):
    """Store geometry in aircraft axes: nose tip at `nose`, body axis along axis_dir (forward), rolled by `roll`.
    -> verts, faces, uvs, smooth, maps, length"""
    (verts, faces, uvs, smooth), maps, L = STORES[kind]()
    v = np.array(verts)
    c, s = math.cos(roll), math.sin(roll)
    v = v @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    d = np.array(axis_dir, float)
    d /= np.linalg.norm(d)
    pitch = math.atan2(d[2], math.hypot(d[0], d[1]))
    yaw = math.atan2(d[1], d[0])
    cp, sp, cy, sy = math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw)
    Ry = np.array([[cp, 0, -sp], [0, 1, 0], [sp, 0, cp]])
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    v = v @ Ry.T @ Rz.T + np.array(nose)
    return [tuple(p) for p in v], faces, uvs, smooth, maps, L


# ---------------------------------------------------------------------------------------------- wing stations (1.0)
# Four underwing stations (RESEARCH_1_0 §4; official «F-22 Weapons Carriage Capability» front view), each loaded with
# a tank (TANK), two AIM-120 on the missile pylon (2x120) or a tank with two AIM-120 on the tank pylon's sides (T+120 -
# in the game those missiles fire once the tank is gone, the user's choice 2026-12-08). Inner station = the DCS pylon
# (y 3.17); the outer one at y 4.48 by the hatch rows under the wing (0b), 1.05 m aft: there the leading edge is at
# x 0.78 (1.94 inboard, Blender ray test 2026-12-08) - the pylon nose stays 3 cm behind it and its rear clear of the
# flaperon hinge (~ -2.45).
WING_UNDERSIDE_OUT = [(0.78, 0.118), (0.6, 0.118), (0.4, 0.118), (0.2, 0.119), (0.0, 0.121), (-0.2, 0.123),
                      (-0.4, 0.130), (-0.6, 0.140), (-0.8, 0.149), (-1.0, 0.160), (-1.2, 0.172), (-1.4, 0.183),
                      (-1.6, 0.194), (-1.8, 0.206), (-2.0, 0.220), (-2.2, 0.233), (-2.4, 0.250)]
OUTER_DX = -1.05
# name -> (lateral y, x shift, wing line)
WING_STATIONS = {'LI': (3.173, 0.0, None), 'LO': (4.48, OUTER_DX, WING_UNDERSIDE_OUT),
                 'RI': (-3.177, 0.0, None), 'RO': (-4.48, OUTER_DX, WING_UNDERSIDE_OUT)}
# LAU-128A/A rail launcher (F-15 family, Marvin MRL): 106.05 x 6.06 x 3.62 in, 85.4 lb (NSN 1440-01-316-1238); shape
# after the LAU-128 maintenance photo (JBLE 081016-F-3077W-003): a long box, top edges chamfered, rows of fasteners,
# latched covers, the dark rail channel along the bottom, the front end sloping down to the rail
LAU_L, LAU_H, LAU_W = 2.694, 0.154, 0.092
LAU_MASS = 38.7
LAU_NOSE_AHEAD = 0.95          # the missile's nose ahead of the rail's front end (F-15C photos)
# Two launcher fits (the user's MSFS 2024 references, 2026-12-08; the same fits as F-15C / F/A-18E/F / Tornado):
#  T+120 - the tank pylon itself takes a LAU-128 bolted to each of its side walls: the rail's back on the wall, the
#          missile held by its inner side (lugs facing the pylon), right under the wing, its X fins passing over the
#          tank's shoulders. TANK is the same pylon without the rails.
#  2x120 - a separate missile pylon: a deep blade raked forward, a launcher beam along its foot, two LAU-128 hanging
#          under the beam's edges, the missiles below with their noses well ahead of the leading edge (YF-22 test
#          photos, MSFS close-up).
# Lowest wing underside over each station's side-missile band (x over the missile, y = missile axis +- 0.16), Blender
# ray test on the model 2026-12-08: LI outer side 0.141 (inner 0.153), LO outer side 0.097 at x -2.21 (flaperon
# fairing; inner 0.125). The missile's upper fin tips stay 2 cm under it; the tank top 1 cm under the lower inner tip.
SIDE_UNDER = {'LI': 0.141, 'RI': 0.141, 'LO': 0.097, 'RO': 0.097}
PYLON_HW = 0.07                                 # tank pylon half width (its flat side wall)
ADAPTER_T = 0.012                               # launcher adapter plate on the pylon wall (F-15 style), estimate
SIDE_Y = PYLON_HW + ADAPTER_T + LAU_H + 0.02 + 0.0889       # missile axis off the pylon's centre line
FIN_TIP = 0.2235 / math.sqrt(2.0)               # AIM-120 fin tip offset along y and z (X fins)
SIDE_RAIL_FRONT = 1.55                          # rail front (inner station), behind the pylon's raked nose (1.60)
MP_RAIL_Y = 0.21                                # missile pylon: rails under the beam's edges
MP_DEPTH = 0.28                                 # missile pylon: wing to the beam's top (MSFS close-up ~ 0.3 m)
MP_BEAM_H = 0.07


def _station(st):
    y, dx, under = WING_STATIONS[st]
    pts = sorted(under or WING_UNDERSIDE)

    def at(x):                                   # (numpy-free: make_f22.py places the stations' bodies from this)
        if x <= pts[0][0]:
            return pts[0][1]
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            if x <= x1:
                return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
        return pts[-1][1]
    return y, dx, at


# (1.0, 2026-12-09) the tank pylon 8 cm longer - its rails, missiles and tank that much lower: with the leading-edge
# flaps at their full 20 deg down the outer AIM-120C's fins cut into them (measured in Blender on the exported model,
# every vertex both ways: clash at 0, 2.8 / 3.1 cm clear at 5 cm, 5.8 / 6.1 cm at 8 cm - the user's choice)
SIDE_DROP = 0.08
# ... and its leading edge raked back at the wing (m off x_top_front): its top ran forward under the leading-edge flap,
# which cut 24 - 30 cm of it at 20 deg down (measured as above; 28 / 34 cm trimmed clear it by 3 cm, + 2 cm margin)
PYLON_LEF_TRIM = {'LI': 0.30, 'RI': 0.30, 'LO': 0.36, 'RO': 0.36}
MP_LEF_TRIM = {'LI': 0.32, 'RI': 0.32, 'LO': 0.38, 'RO': 0.38}        # (the 2x120 missile pylon's: 30 / 36 cm clear by 3 cm)


def side_layout(st):
    """T+120 / TANK: -> (rail front x, missile axis z, [missile y left, right], tank top z)."""
    y, dx, under = _station(st)
    axis = SIDE_UNDER[st] - 0.02 - FIN_TIP - SIDE_DROP
    tip_y = SIDE_Y - FIN_TIP
    sag = 0.425 - math.sqrt(0.425 ** 2 - tip_y ** 2)          # tank surface under its top at the fin tip's y
    return SIDE_RAIL_FRONT + dx, axis, [y + SIDE_Y, y - SIDE_Y], axis - FIN_TIP - 0.01 + sag


def missile_pylon_layout(st):
    """2x120: -> (rail front x, beam top z, missile axis z, [rail y left, right])."""
    y, dx, under = _station(st)
    beam_top = min(under(1.62 + dx + (-2.57) * i / 19) for i in range(20)) - MP_DEPTH
    axis = beam_top - MP_BEAM_H - LAU_H - 0.02 - 0.0889
    return 2.02 + dx, beam_top, axis, [y + MP_RAIL_Y, y - MP_RAIL_Y]


def lau128():
    """LAU-128A/A in its own axes: x forward from the front end (0) aft to -L, y left, z up from the rail top (0)
    down to -H. The section is unrolled around like a body of revolution (Maps angle: 0 left, pi/2 top, pi right,
    3 pi/2 bottom) so the painting primitives work on it."""
    L, H, W = LAU_L, LAU_H, LAU_W
    c, cb = 0.022, 0.008                                  # top / bottom chamfers
    hw = W / 2
    # section from the left side's middle, over the top, down the right side, along the bottom, back up
    sec = [(hw, -H / 2), (hw, -c), (hw - c, 0.0), (-hw + c, 0.0), (-hw, -c), (-hw, -H + cb), (-hw + cb, -H),
           (hw - cb, -H), (hw, -H + cb), (hw, -H / 2)]
    seg = [math.dist(sec[i], sec[i + 1]) for i in range(len(sec) - 1)]
    per = sum(seg)
    vs = [0.0]
    for d in seg:
        vs.append(vs[-1] + d / per)
    # rings along x: the front slopes from the rail (bottom) up to full height over 0.32 m, the aft end a short taper
    xr = [0.0, 0.02, 0.08, 0.16, 0.24, 0.32, 0.5, 1.2, 2.0, L - 0.10, L - 0.03, L]
    hf = lambda x: 0.42 + 0.58 * min(x / 0.32, 1.0) ** 0.8 if x < 0.32 else (1.0 if x < L - 0.10 else
                                                                               1.0 - 0.12 * (x - L + 0.10) / 0.10)
    verts, faces, uvs = [], [], []
    n = len(sec)
    for x in xr:
        k = hf(x)
        for (py, pz) in sec:
            verts.append((-x, py * (0.9 if x == 0.0 else 1.0), -H + (pz + H) * k))
    for i in range(len(xr) - 1):
        for j in range(n - 1):
            a, b = i * n + j, (i + 1) * n + j
            faces.append((a, a + 1, b + 1, b))
            u0, u1 = BODY_U * xr[i] / L, BODY_U * xr[i + 1] / L
            uvs.append(((u0, vs[j]), (u0, vs[j + 1]), (u1, vs[j + 1]), (u1, vs[j])))
    capf = tuple(range(n - 1))
    last = (len(xr) - 1) * n
    capr = tuple(last + j for j in range(n - 1))[::-1]
    faces += [capf[::-1], capr[::-1]]
    uvs += [tuple(SW_METAL for _ in capf), tuple(SW_METAL for _ in capr)]
    parts = [(verts, faces, uvs, {'smooth': False})]
    # the rail channel's two lips under the box, the umbilical block at the front, the aft detent housing
    def at(piece, dy=0.0, dz=0.0):
        v, f, u, o = piece
        return [(px, py + dy, pz + dz) for px, py, pz in v], f, u, o
    # the lips in pieces: the gaps are the hanger entry slots (AIM-120 hangers 1.42 / 2.34 m behind the front)
    cuts = [0.12, 1.32, 1.39, 2.24, 2.31, L - 0.06]
    for side in (1, -1):
        for x0, x1 in zip(cuts[0::2], cuts[1::2]):
            parts.append(at(box(-x0, -x1, 0.008, 0.0, 0.016, 0.0, uv=SW_DARK), side * 0.030, -H - 0.016))
    parts.append(at(box(-0.47, -0.53, 0.011, 0.0, 0.012, 0.0, uv=SW_DARK), 0.0, -H - 0.012))        # umbilical arm
    parts.append(at(box(-0.36, -0.62, 0.012, 0.0, 0.020, 0.0, uv=SW_METAL), 0.050, -H - 0.010))     # its housing
    parts.append(at(box(-(L - 0.34), -(L - 0.12), 0.012, 0.0, 0.020, 0.0, uv=SW_METAL), -0.050, -H - 0.010))  # detent
    for side in (1, -1):                                  # latched covers, raised 2 mm on both sides
        for x0 in (0.45, 1.05, 1.75):
            v, f, u, o = box(-x0, -x0 - 0.42, 0.040, hw - 0.001, hw + 0.002, -side * math.pi / 2, uv=SW_FIN)
            parts.append(at((v, f, u, o), 0.0, -H / 2))
    # paint: gull grey, panel joints, fastener rows along both chamfers, latched covers on the sides, stencil
    R = per / (2 * math.pi)
    m = Maps(L, R, (0.56, 0.57, 0.59), 0.35, size=1024, seed=128)
    SIDE_L, SIDE_R = 2 * math.pi * vs[0], 2 * math.pi * 0.5
    for xj in (0.32, 0.93, 1.62, 2.30):
        m.seam(xj, depth=0.10, w=0.003)
    for a_ in (2 * math.pi * vs[1], 2 * math.pi * vs[4]):              # rows on the upper edges of both sides
        m.rivets([(xx, a_ - 0.12 if a_ < math.pi else a_ + 0.12) for xx in np.arange(0.36, L - 0.08, 0.075)],
                 r=0.0028)
    for side, a in ((1, SIDE_L + 0.02), (-1, SIDE_R)):
        for x0 in (0.45, 1.05, 1.75):                                     # covers with their latches
            m.rect(x0, x0 + 0.42, a - 0.32, a + 0.32, outline=0.004, dh=-0.08)
            m.rect(x0 + 0.17, x0 + 0.25, a - 0.06, a + 0.06, (0.70, 0.70, 0.70), dh=0.06, metal=0.8, gloss=0.6)
        # aft of the last cover (1.75 .. 2.17, raised 2 mm: it hid the stencil's start) and its 2.30 joint
        m.text('LAU-128A/A', 2.34, a + side * 0.05, 0.025, side=side)
        m.text('AIM-9 / AIM-120', 2.34, a - side * 0.35, 0.014, side=side)
    m.rect(0.12, L - 0.06, 2 * math.pi * 0.70, 2 * math.pi * 0.80, (0.12, 0.12, 0.13), gloss=0.5)   # rail channel
    m.weather(amount=0.8, grime_bottom=0.06)
    m.wear(chips=90, streak=0.06, scuffs=[(0.12, L - 0.06, 2 * math.pi * 0.75, 0.25)])
    m.swatches((0.56, 0.57, 0.59))
    return merge(parts), m.result(), L


def _section_body(y, secs, uvp):
    """Closed body from x sections [(x, z top, z bottom, half width)], each the pylon's six-point section (flat
    sides, bevelled foot); planar side UVs uvp(x, z). Aircraft axes at lateral y."""
    verts, uvv = [], []
    for x, zt, zb, w in secs:
        bev = min(0.03, 0.3 * (zt - zb))
        for py, pz in ((w, zt), (w, zb + bev), (0.6 * w, zb), (-0.6 * w, zb), (-w, zb + bev), (-w, zt)):
            verts.append((x, y + py, pz))
            uvv.append(uvp(x, pz))
    n = 6
    faces = []
    for i in range(len(secs) - 1):
        for k in range(n - 1):
            a, b = i * n + k, (i + 1) * n + k
            faces.append((a, b, b + 1, a + 1))
        a, b = i * n + n - 1, (i + 1) * n + n - 1
        faces.append((a, b, (i + 1) * n, i * n))
    faces.append(tuple(range(n))[::-1])
    last = (len(secs) - 1) * n
    faces.append(tuple(range(last, last + n)))
    return verts, faces, [tuple(uvv[i] for i in f) for f in faces], {'smooth': False}


def missile_pylon(st, trim=None):
    """2x120 missile pylon (MSFS 2024 close-up, YF-22 test photos): a flat-sided blade with an elliptic nose and a
    tapered tail, leading and trailing edges raked forward down to the launcher beam, its foot flared into it; the
    beam streamlined (superellipse section 0.52 x 0.07 m, ogive nose, tapered tail), the two LAU-128 under its
    edges. -> (geometry, maps)."""
    y, dx, under = _station(st)
    front, beam_top, axis, ys = missile_pylon_layout(st)
    wt = lambda x: under(x) + 0.01
    # (the top of the leading edge raked back off the leading-edge flap's hinge: MP_LEF_TRIM, measured as PYLON_LEF_TRIM)
    trim = MP_LEF_TRIM[st] if trim is None else trim
    xf_top, xf_bot, xr_top, xr_bot = 1.62 + dx - trim, 2.02 + dx, -0.95 + dx, -0.55 + dx
    zb = beam_top - MP_BEAM_H
    length, height = 2.20 + dx - (-0.82 + dx), wt(xr_top) - zb
    uvp = lambda x, z: (BODY_U * (2.20 + dx - x) / length, 0.05 + 0.9 * (z - zb) / height)
    # blade: flat-sided section, leading edge raked forward down to the beam, trailing edge raked the same way,
    # its foot flared into the beam
    levels = []
    for t in (0.0, 0.05, 0.12, 0.22, 0.40, 0.70, 1.0):
        flare = 1.0 + 0.45 * max(0.0, 1.0 - t / 0.22) ** 2
        zf = (lambda tt: (lambda x: beam_top - 0.012 + tt * (wt(x) - beam_top + 0.012)))(t)
        levels.append((xf_bot + (xf_top - xf_bot) * t, xr_bot + (xr_top - xr_bot) * t, 0.06 * flare, zf))
    v, f, u, sm = blade_body(y, levels, blade_profile(le=0.15, flat=0.62, te_half=0.08), uvp)
    blade = (v, f, u, {'smooth': sm})
    # beam: a streamlined launcher adapter - superellipse section 0.52 x 0.07 m, ogive nose, tapered tail
    zc = beam_top - MP_BEAM_H / 2 - 0.002
    secs = []
    for t in np.linspace(0, 1, 9):                                          # nose 0.38 m
        k = math.sqrt(t * (2 - t))
        secs.append((2.20 + dx - 0.38 * t, 0.04 + 0.22 * k, 0.010 + 0.025 * k, zc))
    for x in np.linspace(1.82 + dx, -0.40 + dx, 6)[1:]:
        secs.append((x, 0.26, MP_BEAM_H / 2, zc))
    for t in np.linspace(0, 1, 8)[1:]:                                      # tail 0.42 m to a narrow end
        k = t ** 1.4
        secs.append((-0.40 + dx - 0.42 * t, 0.26 - 0.20 * k, MP_BEAM_H / 2 - 0.022 * k, zc + 0.010 * k))
    v, f, u, sm = squircle_body(y, secs, uvp)
    beam = (v, f, u, {'smooth': sm})
    m = Maps(length, 0.5, _skin_tone(1.0, PYLON_GREY), 0.35, size=1024, seed=12)
    pu = lambda x: int(BODY_U * (2.20 + dx - x) / length * m.n)
    pv = lambda z: int((0.05 + 0.9 * (z - zb) / height) * m.n)
    for xp in (1.40 + dx, 0.55 + dx, -0.30 + dx):                        # panel joints
        c = pu(xp)
        m.h[:, c - 1:c + 2] -= 0.12
        m.col[:, c - 1:c + 2] *= 0.8
    for zj in (beam_top, beam_top + 0.07):
        r = pv(zj)
        m.h[r - 1:r + 2, :int(m.n * BODY_U)] -= 0.1
        m.col[r - 1:r + 2, :int(m.n * BODY_U)] *= 0.85
    for xp in np.arange(1.70 + dx, -0.75 + dx, -0.10):                  # fastener rows
        for zp in (beam_top + 0.10, wt(xp) - 0.04, zb + 0.035):
            cc, rr = pu(xp), pv(zp)
            if 0 <= cc < m.n - 2 and 2 <= rr < m.n - 2:
                m.h[rr - 1:rr + 2, cc - 1:cc + 2] += 0.07
                m.col[rr - 1:rr + 2, cc - 1:cc + 2] *= 0.88
    m.fin_wear = 0.04
    m.weather(amount=1.0, grime_bottom=0.0)
    m.wear(chips=90, streak=0.06, tone=0.0)
    m.swatches(_skin_tone(1.0, PYLON_GREY))
    return merge([blade, beam]), m.result()


def _lau_on_side(lv, front, y_wall, axis, side):
    """LAU-128 turned on its side: its back (top) on a pylon side wall at y_wall, the rail facing out, centred on
    the missile axis height. side +1: the pylon's left wall."""
    return [(px + front, y_wall + side * (-pz), axis + side * py) for px, py, pz in lv]


def side_adapter(front, y_wall, axis, side):
    """Launcher adapter on a pylon side wall: a plate along the rail (taller than it, two bolt rows) and two clamp
    blocks over the launcher's back at its ends. Aircraft axes."""
    parts = []
    x0, x1 = front - 0.10, front - LAU_L + 0.15
    y0, y1 = (y_wall, y_wall + side * ADAPTER_T)
    v, f, u, o = box(x0, x1, 0.062, 0.0, ADAPTER_T + 0.001, -side * math.pi / 2, SW_FIN)
    parts.append(([(px, py + y_wall - side * 0.001, pz + axis) for px, py, pz in v], f, u, o))
    for xb in np.linspace(x0 - 0.06, x1 + 0.06, 7):
        for zb in (axis + 0.054, axis - 0.054):
            parts.append(rod((xb, y1, zb), (xb, y1 + side * 0.005, zb), 0.006, seg=6, uv=SW_METAL))
    for xc in (front - 0.18, front - LAU_L + 0.25):
        v, f, u, o = box(xc + 0.04, xc - 0.04, 0.058, 0.0, 0.032, -side * math.pi / 2, SW_METAL)
        parts.append(([(px, py + y1, pz + axis) for px, py, pz in v], f, u, o))
    return merge(parts)


def under_clamps(front, top, yr):
    """Two clamp blocks holding a LAU-128 under the missile pylon's beam, over its ends. Aircraft axes."""
    parts = []
    for xc in (front - 0.18, front - LAU_L + 0.25):
        v, f, u, o = box(xc + 0.04, xc - 0.04, LAU_W / 2 + 0.008, -0.035, 0.002, 0.0, SW_METAL)
        parts.append(([(px, py + yr, pz + top) for px, py, pz in v], f, u, o))
    return merge(parts)


def wing_station_stores(st, cfg):
    """Review / build geometry of one wing station in a fit: 'TANK', 'T+120' (tank pylon with side rails) or
    '2x120' (missile pylon) - dicts name, material, geo (verts, faces, uvs, smooth), maps; aircraft axes."""
    y, dx, under = _station(st)
    out = []
    (lv, lf, lu, ls), lm, _ = lau128()
    if cfg in ('TANK', 'T+120'):
        front, axis, ys, tank_top = side_layout(st)
        geo, pm, braces = pylon(y, tank_top, x_top_front=1.60 - PYLON_LEF_TRIM[st], dx=dx, underside=WING_STATIONS[st][2],
                                half_w=PYLON_HW, braces_apart=True)
        out.append(dict(name='Pylon' + st, material='store_pylon', geo=geo, maps=pm))
        out.append(dict(name='Braces' + st, material='store_pylon', geo=braces, maps=pm))
        v, f, u, sm, mp, L = placed('tank', (TANK_NOSE_X + dx, y, tank_top - 0.425))
        out.append(dict(name='Tank' + st, material='store_tank', geo=(v, f, u, sm), maps=mp))
        if cfg == 'T+120':
            for k, (yr, side) in enumerate(zip(ys, (1, -1))):
                out.append(dict(name='Rail%s%d' % (st, k), material='store_lau128',
                                geo=(_lau_on_side(lv, front, y + side * (PYLON_HW + ADAPTER_T), axis, side), lf, lu,
                                     ls), maps=lm))
                out.append(dict(name='RailAd%s%d' % (st, k), material='store_pylon',
                                geo=side_adapter(front, y + side * PYLON_HW, axis, side), maps=pm))
                v, f, u, sm, mp, L = placed('aim120', (front + LAU_NOSE_AHEAD, yr, axis), roll=side * math.pi / 2)
                out.append(dict(name='Aim120%s%d' % (st, k), material='store_aim120', geo=(v, f, u, sm), maps=mp))
    elif cfg == '2x120':
        front, beam_top, axis, ys = missile_pylon_layout(st)
        geo, pm = missile_pylon(st)
        out.append(dict(name='MslPylon' + st, material='store_pylon', geo=geo, maps=pm))
        top = beam_top - MP_BEAM_H
        for k, yr in enumerate(ys):
            out.append(dict(name='MslRail%s%d' % (st, k), material='store_lau128',
                            geo=([(px + front, py + yr, pz + top) for px, py, pz in lv], lf, lu, ls), maps=lm))
            out.append(dict(name='MslRailCl%s%d' % (st, k), material='store_pylon', geo=under_clamps(front, top, yr),
                            maps=pm))
            v, f, u, sm, mp, L = placed('aim120', (front + LAU_NOSE_AHEAD, yr, axis))
            out.append(dict(name='MslAim120%s%d' % (st, k), material='store_aim120', geo=(v, f, u, sm), maps=mp))
    return out


# ---------------------------------------------------------------------------------------------- on the aircraft
# DCS model connectors (F-22A.EDM, Aerofly axes) of the stations: 1 / 11 side bays (AIM-9X on the LAU-141 trapeze),
# 3-5 / 7-9 main bay (AIM-120C on LAU-142), 2 / 10 the wing pylons (ferry tanks)
CONN = {'Pylon1': (2.548, 1.344, -0.152), 'Pylon11': (2.548, -1.336, -0.148), 'Pylon2': (-0.136, 3.173, -0.14),
        'Pylon10': (-0.15, -3.177, -0.133), 'Pylon3': (2.278, 0.699, -0.441), 'Pylon4': (2.278, 0.473, -0.441),
        'Pylon5': (2.279, 0.237, -0.441), 'Pylon7': (2.279, -0.23, -0.441), 'Pylon8': (2.279, -0.471, -0.441),
        'Pylon9': (2.28, -0.7, -0.442)}
# the six AMRAAMs in the main bay (body axis centre x, shift outboard, axis z), fitted to the mod's bay by clash tests
# against the airframe with the doors shut (offline, Blender): nothing through the doors, no two missiles touching.
# Staggered as on the photos of the open bay - the middle missile of each three 0.225 m ahead (the bay is 3.99 m for a
# 3.66 m missile); the axis 0.09 m under the hardpoints, as the mod's own attach points (0.10 / 0.11 down). Left over:
# the lugs 10 mm into the launchers (as held), the middle missiles' nose top 45 mm into the sloping front roof, the
# outer missiles' upper wing corner 86 mm into the structure by the bay wall (the mod's bay is tight for six)
MAIN_BAY = {'Pylon3': (2.525, 0.09, -0.535), 'Pylon4': (2.75, 0.02, -0.53), 'Pylon5': (2.525, 0.0, -0.535),
            'Pylon7': (2.525, 0.0, -0.535), 'Pylon8': (2.75, 0.02, -0.53), 'Pylon9': (2.525, 0.09, -0.535)}
# side-bay connector frames on the stowed rail (EDM, Aerofly axes): forward X and the DCS 'up' Y, tilted ~50 deg
# inboard - the AIM-9X hangs along -Y and is rolled with it, at the connector (the mod's attach point {-0.02, -0.043}
# in that frame put the tail fins 66 mm into the rail's aft end): 85 mm down Y, clear of the rail (clash tests)
AIM9_FRAME = {'Pylon1': ((0.991, -0.002, -0.003), (0.0, -0.759, 0.638)),
              'Pylon11': ((0.991, 0.001, -0.001), (0.0, 0.758, 0.639))}
AIM9_DROP = 0.085
# side-bay launch rails (EDM nodes, arguments): the AIM-9X rides the rail
AIM9_RAIL = {'Pylon1': ('63,62', '601'), 'Pylon11': ('36,35', '602')}
TANK_MASS = 236.0 + 1814.0          # empty tank and pylon (est.) + 600 US gal of JP-8
TANK_FUEL = 1814.0


def tank_hull(st):
    """Convex low-poly hull of a wing station's tank (collision)."""
    import stations_f22
    g = stations_f22.geometry(st)
    nx, y, zc = g['tank_nose']
    L, R = 6.70, 0.425
    prof = [(0.0, 0.05), (0.1, 0.45), (0.25, 0.85), (0.40, 1.0), (0.66, 1.0), (0.94, 0.53), (1.0, 0.5)]
    v, f, u, o = revolve(prof + [(1.0, 0.0)], L, R, seg=12)
    return [(nx + p[0], y + p[1], zc + p[2]) for p in v], f


def aircraft_stores():
    """Every store object on the aircraft: dicts name, part, material, verts, faces, uvs, smooth, maps, nodes, args
    (part 'A_<nodes>__S' rides that animation chain; the tanks' part carries the tank and its pylon)."""
    out = []

    def add(name, part, mat, geo, maps, nodes='', args=''):
        v, f, u, sm = geo
        out.append(dict(name=name, part=part, material=mat, verts=v, faces=f, uvs=u, smooth=sm, maps=maps,
                        nodes=nodes, args=args))

    for st in ('Pylon3', 'Pylon4', 'Pylon5', 'Pylon7', 'Pylon8', 'Pylon9'):
        y0 = CONN[st][1]
        cx, shift, za = MAIN_BAY[st]
        v, f, u, sm, mp, L = placed('aim120', (cx + 3.657 / 2, y0 + shift * (1 if y0 > 0 else -1), za))
        add('StoreAim120' + st, 'Stores_AIM120_' + st, 'store_aim120', (v, f, u, sm), mp)     # each its own (weapons_f22)
    for st, side in (('Pylon1', 'L'), ('Pylon11', 'R')):
        nodes, args = AIM9_RAIL[st]
        X, Y = (np.array(a) / np.linalg.norm(a) for a in AIM9_FRAME[st])
        c = np.array(CONN[st]) - AIM9_DROP * Y
        v, f, u, sm, mp, L = placed('aim9x', tuple(c + X * 3.02 / 2), axis_dir=tuple(X), roll=math.atan2(-Y[1], Y[2]))
        add('StoreAim9' + side, 'A_%s__S' % nodes.replace(',', '_'), 'store_aim9x', (v, f, u, sm), mp, nodes, args)
    # (1.0) the four wing stations (stations_f22): every piece twice - '<part>K' drawn on its console while it holds,
    # '<part>' on its own body once it is off; a missile three times - 'XMslP' on its pylon's body, gone with it. The tank pylon, its side rails (T+120) and the missile pylon (2x120) are
    # parts of their own (one pylon body carries whichever is fitted); the missiles of both fits, by place
    import stations_f22
    for st in stations_f22.ST:
        parts = {}
        for d in wing_station_stores(st, 'T+120') + wing_station_stores(st, '2x120'):
            nm = d['name']
            if nm.startswith('Tank'):
                key = 'STank' + st
            elif nm.startswith('Pylon'):
                key = 'STPylon' + st
            elif nm.startswith('Braces'):       # (the tank pylon's sway braces: on while the tank hangs)
                key = 'STBraces' + st
            elif nm.startswith(('RailAd', 'Rail')) and not nm.startswith('RailCl'):
                key = 'SRails' + st
            elif nm.startswith(('MslPylon', 'MslRail')):
                key = 'SMPylon' + st
            elif nm.startswith('MslAim120'):
                key = 'XMsl_%sU%s' % (st, nm[-1])
            elif nm.startswith('Aim120'):
                key = 'XMsl_%sS%s' % (st, nm[-1])
            else:
                raise ValueError(nm)
            parts.setdefault(key, []).append(d)
        for key, ds in parts.items():
            held = ('Stores_' + key).replace('XMsl_', 'XMslK_') if key.startswith('XMsl_') else 'Stores_%sK%s' % (key[:-2], key[-2:])
            copies = [(held, 'K'), ('Stores_' + key, '')]
            if key.startswith('XMsl_'):     # (and a third: drawn on its pylon's body when the pylon goes with it)
                copies.append((('Stores_' + key).replace('XMsl_', 'XMslP_'), 'P'))
            for d in ds:
                for part, tag in copies:
                    add('Store%s%s%s' % (d['name'], tag, '' if not key.startswith('XMsl') else key[-2:]), part, d['material'],
                        d['geo'], d['maps'])
    return out
