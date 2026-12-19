"""APU doors (2026-12-18): the two doors on the upper left fuselage ahead of the wing root that stand open while the
APU runs (photos and video of F-22s on the ground, the user's references; f-16.net 2005: the left wing root door
opens with the APU, on the ground and while taxiing).

  M_ApuInlet  the long door (elongated hexagon, 0.61 x 0.44 m), hinged at its aft end: the front edge lifts ~35 deg,
              a scoop open forward only (fan-shaped side cheeks: cool air, not the exhaust behind it)
  M_ApuVent   the hexagonal door with the painted diamond (0.43 x 0.29 m) over the APU exhaust: on curved arms from a
              pivot inside the opening it stands up almost vertical at its outboard edge, its outer face outboard;
              the hot gas rises out of the opening beside it (the light heat-resistant panel aft of it stays skin)

The DCS model has no such doors: they are painted on the skin texture (F-22A_Default.dds). Each door is cut out of the
skin along its painted seam (texel outline -> 3D through the skin's UVs, then the skin faces split by the planes
through each outline edge and the surface normal): the door is the skin itself, closed it looks as before. Under it a
cavity with walls and floor (the vent's with the exhaust outlet), the door gets thickness (an inner face, a rim, two
stiffeners), and each door is turned by a rotary actuator on its hinge shaft (a motor and gearbox in the structure at
the shaft's end, under the skin: the shaft with the knuckles / arms turns, nothing pushes on the door - user's choice
2026-12-18; the arms and cheeks are hinge and air guides, not drives)
the door; the cylinder turns and the rod slides as the door moves).

Geometry: ac_f22.EXTRA_OBJECTS -> build() during the export (Blender). Motion: make_f22 -> dynamics() / graphics()
from the parts' hinge data (export_parts carries 'aerofly_hinge' into parts.json)."""
import json
import math
try:
    import numpy as np            # the geometry (Blender); make_f22 needs only dynamics() / graphics()
except ImportError:
    np = None

TEX = 6000.0                   # F-22A_Default.dds texels (square)
SKIN = 'F22A_FUSE'
THICK = 0.018                  # door skin + frame
GAP_DEPTH = 0.012              # hinge line below the outer surface (the door edge clears the frame as it turns)
SAMPLE = 0.02                  # outline sampling for the walls and rims (m)
UV_DARK = (1375.0 / TEX, 1842.0 / TEX)      # the painted diamond: dark grey (cavity, arms, cheeks inside)
UV_PRIMER = (1376.0 / TEX, 1712.0 / TEX)    # light heat-resistant panel aft of the vent: light grey (door inside, rods)
UV_METAL = (1376.0 / TEX, 1712.0 / TEX)

# texel outlines (u, v along the dark seam line; v grows toward the nose), measured on F-22A_Default.dds
# (work/apu_doors: tex grid, marked render). hinge: 'aft' = across the door through its aftmost vertex,
# 'outboard' = along its outboard straight edge
DOORS = {
    'M_ApuInlet': dict(uv=[(1370.7, 2143.3), (1425.7, 2091.7), (1425.7, 2040.0), (1370.7, 1989.3), (1315.0, 2039.3),
                           (1314.3, 2092.7)],
                       hinge='aft', angle=35.0, depth=(0.30, 0.30), cheeks=True),
    'M_ApuVent': dict(uv=[(1375.0, 1896.0), (1411.7, 1868.3), (1411.7, 1816.7), (1374.3, 1786.7), (1340.0, 1816.7),
                          (1339.3, 1865.0)],
                      hinge='outboard', angle=88.0, depth=(0.18, 0.18), outlet=0.065,
                      # gooseneck arm, (along L inboard, along n) from the outboard edge on the skin, closed: from
                      # the pivot (under the skin, outboard of the opening) down, inboard under the door and up to it.
                      # Turned 88 deg the door stands 4.5 cm outboard of the opening, its lower edge on the skin
                      gooseneck=[(-0.025, -0.02), (-0.01, -0.045), (0.03, -0.05), (0.06, -0.035), (0.065, -0.018)]),
}
# (the vent's diamond is paint, not a hole: user's photos 2026-12-18. Photo in a hangar with an exhaust hood over the
# doors: the APU's hot gas rises out of the vent opening, the door standing up beside it as a shield; it swings on
# curved (gooseneck) arms from a pivot inside the opening and stands at its outboard edge, the lower part in the
# opening. The inlet has side cheeks: the air comes in from the front only, not the exhaust from behind.)
CHEEK_FILL = 0.97              # inlet cheeks: the fan's angle, this share of the opening angle
HINGE_IN = 0.06               # 'aft' hinge: this far ahead of the pointed aft end
OPEN_S = 2.5                   # seconds to open / close
DOOR_OPEN_FOR_APU = 0.95       # the APU starts once the doors are this far open
STEPS = 11                     # animation table points


# ----------------------------------------------------------------------------------------------------- geometry
def _unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def _rot(axis, ang):
    """Rotation matrix about a unit axis (right hand)."""
    k = _unit(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K


class Skin:
    """The left upper skin's triangles (world) with their texel UVs, for outline mapping and surface projection."""

    def __init__(self, objs):
        tris, uvs = [], []
        for o in objs:
            if o.get('edm_material', '') != SKIN or o.get('edm_anim_args', ''):
                continue
            me = o.data
            uvl = me.uv_layers.active
            if uvl is None:
                continue
            M = np.array(o.matrix_world)
            co = np.array([v.co[:] for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
            me.calc_loop_triangles()
            for t in me.loop_triangles:
                P = co[list(t.vertices)]
                c = P.mean(0)
                if not (c[1] > 0.8 and c[2] > 0.2 and -1.0 < c[0] < 3.0):
                    continue
                tris.append(P)
                uvs.append([uvl.data[i].uv[:] for i in t.loops])
        self.T = np.array(tris)
        self.U = np.array(uvs) * TEX
        n = np.cross(self.T[:, 1] - self.T[:, 0], self.T[:, 2] - self.T[:, 0])
        self.N = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)

    def at_uv(self, q):
        a, b, c = self.U[:, 0], self.U[:, 1], self.U[:, 2]
        e0, e1, d = b - a, c - a, np.asarray(q, float) - a
        den = e0[:, 0] * e1[:, 1] - e0[:, 1] * e1[:, 0]
        with np.errstate(divide='ignore', invalid='ignore'):
            bv = (d[:, 0] * e1[:, 1] - d[:, 1] * e1[:, 0]) / den
            bw = (e0[:, 0] * d[:, 1] - e0[:, 1] * d[:, 0]) / den
        k = np.nonzero((bv >= -1e-6) & (bw >= -1e-6) & (bv + bw <= 1 + 1e-6))[0]
        if not len(k):
            raise SystemExit('apu doors: texel %s is not on the left upper skin' % (q,))
        k = k[0]
        P = self.T[k]
        return P[0] + bv[k] * (P[1] - P[0]) + bw[k] * (P[2] - P[0]), self.N[k]

    def project(self, p, n, miss=None):
        """p moved along n onto the skin (nearest hit within 5 cm); no hit: miss, or p itself."""
        T = self.T
        e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        p0 = np.asarray(p, float) + 0.05 * n
        pv = np.cross(-n, e2)
        det = (e1 * pv).sum(1)
        tv = p0 - T[:, 0]
        with np.errstate(divide='ignore', invalid='ignore'):
            uu = (tv * pv).sum(1) / det
            qv = np.cross(tv, e1)
            vv = (qv @ -n) / det
            tt = (qv * e2).sum(1) / det
        ok = (uu >= -1e-4) & (vv >= -1e-4) & (uu + vv <= 1 + 1e-4) & (tt > 0) & (tt < 0.1)
        if ok.any():
            return p0 - tt[ok].min() * n
        return np.asarray(p, float) if miss is None else miss


def _outline(skin, uvs):
    pts, nrm = zip(*[skin.at_uv(q) for q in uvs])
    P = np.array(pts)
    n = _unit(np.mean(nrm, axis=0))
    return P, n


def _planes(P, n):
    """Planes through each outline edge containing n, normals outward (the outline is convex)."""
    c = P.mean(0)
    out = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        m = _unit(np.cross(b - a, n))
        if (c - a) @ m > 0:
            m = -m
        out.append((a, m))
    return out


def _inside(p, planes, eps=0.0):
    return all((p - a) @ m < -eps for a, m in planes)


def _span(planes, o, d, margin):
    """Where the line o + t d runs inside the outline (kept margin m from its edges): (t0, t1) or None."""
    ts = [t for t in np.arange(-0.6, 0.6, 0.002) if _inside(o + t * d, planes, margin)]
    return (min(ts), max(ts)) if ts else None


def _loop(skin, P, n):
    """The outline sampled every SAMPLE m along its straight 3D edges, laid on the skin along n (stays in the edge's
    cut plane: the plane contains n)."""
    out = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        k = max(1, int(math.ceil(np.linalg.norm(b - a) / SAMPLE)))
        for j in range(k):
            out.append(skin.project(a + (b - a) * j / k, n))
    return np.array(out)


def _cut(bm_objs, planes, P, n, keep_inside):
    """Split every skin mesh along the planes, take the faces inside the outline out. bm_objs: [(object, bmesh in
    world coordinates)]. Returns [(object, bmesh of the inside faces)] (keep_inside) and removes them from the skin."""
    import bmesh
    lo, hi = P.min(0) - 0.04, P.max(0) + 0.04
    c = P.mean(0)
    pieces = []
    for o, bm in bm_objs:
        def near():
            # faces whose box overlaps the outline's (a large triangle can span the door with every corner outside)
            out = []
            for f in bm.faces:
                V = np.array([v.co[:] for v in f.verts])
                if np.all(V.max(0) > lo) and np.all(V.min(0) < hi) and abs((V.mean(0) - c) @ n) < 0.3:
                    out.append(f)
            return out
        if not near():
            continue
        for a, m in planes:
            fs = near()
            geom = list({e for f in fs for e in f.edges}) + list({v for f in fs for v in f.verts}) + fs
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=a.tolist(), plane_no=m.tolist())
        bm.faces.index_update()
        inside = [f for f in bm.faces if _inside(np.array(f.calc_center_median()), planes, 1e-5) and
                  abs((np.array(f.calc_center_median()) - c) @ n) < 0.1]
        # every corner of a taken face must be on the outline or inside it (a face the planes did not split: an error)
        stray = [f for f in inside if not all(_inside(np.array(v.co), planes, -1e-4) for v in f.verts)]
        if stray:
            raise SystemExit('apu doors: %d faces cross the outline after the cut' % len(stray))
        if not inside:
            continue
        if keep_inside:
            cp = bm.copy()
            keep = {f.index for f in inside}
            cp.faces.ensure_lookup_table()
            bmesh.ops.delete(cp, geom=[f for f in cp.faces if f.index not in keep], context='FACES')
            pieces.append((o, cp))
        bmesh.ops.delete(bm, geom=inside, context='FACES')
    return pieces


def _mesh_from(o_src, verts, faces, uvs, name):
    """A copy of the skin object (its material and DCS properties: exported as the skin) with new geometry in world
    coordinates."""
    import bpy
    import bmesh
    from mathutils import Matrix
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    layer = bm.loops.layers.uv.new(o_src.data.uv_layers.active.name)
    for f, fuv in zip(faces, uvs):
        try:
            face = bm.faces.new([vs[i] for i in f])
        except ValueError:
            continue
        for loop, uv in zip(face.loops, fuv):
            loop[layer].uv = uv
    me = bpy.data.meshes.new(name)
    for mat in o_src.data.materials:
        me.materials.append(mat)
    bmesh.ops.transform(bm, matrix=Matrix(o_src.matrix_world).inverted(), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    ob = o_src.copy()
    ob.data = me
    ob.name = name
    for key in ('edm_anim_args', 'edm_anim_nodes'):
        if key in ob:
            del ob[key]
    return ob


class Builder:
    """Flat lists of world vertices / faces / constant UVs, turned into one object."""

    def __init__(self):
        self.v, self.f, self.uv = [], [], []

    def quad(self, a, b, c, d, uv, facing=None):
        """Quad a-b-c-d; if facing is given, wound so its normal points along it."""
        if facing is not None and np.cross(np.subtract(b, a), np.subtract(d, a)) @ facing < 0:
            a, b, c, d = a, d, c, b
        i = len(self.v)
        self.v += [tuple(a), tuple(b), tuple(c), tuple(d)]
        self.f.append([i, i + 1, i + 2, i + 3])
        self.uv.append([uv] * 4)

    def tri(self, a, b, c, uv, facing=None):
        if facing is not None and np.cross(np.subtract(b, a), np.subtract(c, a)) @ facing < 0:
            b, c = c, b
        i = len(self.v)
        self.v += [tuple(a), tuple(b), tuple(c)]
        self.f.append([i, i + 1, i + 2])
        self.uv.append([uv] * 3)

    def strip(self, top, bot, uv, facing_fn, closed=True):
        """Walls between two equal loops; facing_fn(midpoint) -> wanted normal."""
        k = len(top)
        for i in range(k if closed else k - 1):
            j = (i + 1) % k
            mid = (top[i] + top[j] + bot[i] + bot[j]) / 4
            self.quad(top[i], top[j], bot[j], bot[i], uv, facing_fn(mid))

    def cylinder(self, a, b, r, uv, seg=10, caps=True):
        d = _unit(np.subtract(b, a))
        e1 = _unit(np.cross(d, [0.0, 0.0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0.0, 0.0]))
        e2 = np.cross(d, e1)
        ring = [r * (math.cos(t) * e1 + math.sin(t) * e2) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)]
        A = [np.asarray(a) + q for q in ring]
        B = [np.asarray(b) + q for q in ring]
        for i in range(seg):
            j = (i + 1) % seg
            self.quad(A[i], A[j], B[j], B[i], uv, (ring[i] + ring[j]) / 2)
        if caps:
            for i in range(seg):
                j = (i + 1) % seg
                self.tri(np.asarray(a), A[j], A[i], uv, -d)
                self.tri(np.asarray(b), B[i], B[j], uv, d)

    def box(self, c, ax, half, uv):
        """Box at c, axes ax (3 unit vectors), half sizes."""
        c = np.asarray(c, float)
        x, y, z = [np.asarray(a, float) * h for a, h in zip(ax, half)]
        for s in (1, -1):
            for u, v, w in ((x, y, z), (y, z, x), (z, x, y)):
                f = c + s * u
                self.quad(f - v - w, f + v - w, f + v + w, f - v + w, uv, s * u)

    def obj(self, src, name):
        return _mesh_from(src, self.v, self.f, self.uv, name)


def _door_frame(P, n, hinge):
    """Hinge point H, axis k (rotation +angle lifts the door along +n), L = from the hinge into the door."""
    c = P.mean(0)
    if hinge == 'aft':
        i = int(np.argmin(P[:, 0]))            # aftmost vertex; the hinge line HINGE_IN ahead of it, where the door
        L = _unit(c - P[i] - ((c - P[i]) @ n) * n)     # has width for its knuckles (the tip behind it dips into the
        k = _unit(np.cross(n, L))                      # cavity as the door opens)
        H = P[i] + HINGE_IN * L
    else:                                      # outboard straight edge: the two outline vertices of largest y
        i, j = sorted(np.argsort(-P[:, 1])[:2])
        k = _unit(P[j] - P[i])
        H = (P[i] + P[j]) / 2
        L = _unit(np.cross(k, n))
        if (c - H) @ L < 0:
            L = -L
    if np.cross(k, L) @ n < 0:
        k = -k
    return H, k, L


def build(objs):
    """Cut both doors out of the skin; return the new objects (doors, cavities, actuators)."""
    import bmesh
    from mathutils import Matrix
    skin = Skin(objs)
    out = []
    # the skin meshes once, in world coordinates, cut for both doors, written back at the end
    holders = []
    for o in objs:
        if o.get('edm_material', '') != SKIN or o.get('edm_anim_args', '') or o.get('aerofly_part'):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.transform(bm, matrix=o.matrix_world, verts=bm.verts)
        holders.append((o, bm))
    for part, d in DOORS.items():
        P, n = _outline(skin, d['uv'])
        planes = _planes(P, n)
        pieces = _cut(holders, planes, P, n, True)
        if not pieces:
            raise SystemExit('apu doors: %s cut nothing' % part)
        H, k, L = _door_frame(P, n, d['hinge'])
        ang = math.radians(d['angle'])
        if 'gooseneck' in d:                     # pivot inside the opening, the door on curved arms
            Pv = H + d['gooseneck'][0][0] * L + d['gooseneck'][0][1] * n
        else:                                    # a plain hinge just under the skin
            Pv = H - GAP_DEPTH * n
        top = _loop(skin, P, n)
        c = P.mean(0)
        # the door: the cut skin, an inner face, a rim, stiffeners, hinge knuckles or arms, cheeks, the shaft
        door_objs = []
        for o, cp in pieces:
            me = o.data.copy()
            bmesh.ops.transform(cp, matrix=Matrix(o.matrix_world).inverted(), verts=cp.verts)
            # the inner face: the outer faces again, reversed, THICK in, primer
            inner = cp.copy()
            cp.to_mesh(me)
            cp.free()
            ob = o.copy()
            ob.data = me
            ob.name = part + '_Skin_' + o.name
            for key in ('edm_anim_args', 'edm_anim_nodes'):
                if key in ob:
                    del ob[key]
            door_objs.append(ob)
            bmesh.ops.transform(inner, matrix=o.matrix_world, verts=inner.verts)
            bmesh.ops.translate(inner, vec=(-THICK * n).tolist(), verts=inner.verts)
            bmesh.ops.reverse_faces(inner, faces=inner.faces, flip_multires=False)
            uvl = inner.loops.layers.uv.active
            for f in inner.faces:
                for lp in f.loops:
                    lp[uvl].uv = UV_PRIMER
            bmesh.ops.transform(inner, matrix=Matrix(o.matrix_world).inverted(), verts=inner.verts)
            me2 = o.data.copy()
            inner.to_mesh(me2)
            inner.free()
            ob2 = o.copy()
            ob2.data = me2
            ob2.name = part + '_Inner_' + o.name
            for key in ('edm_anim_args', 'edm_anim_nodes'):
                if key in ob2:
                    del ob2[key]
            door_objs.append(ob2)
        src = pieces[0][0]
        B = Builder()
        bot = top - THICK * n
        B.strip(top, bot, UV_PRIMER, lambda m: _unit(m - c - ((m - c) @ n) * n))           # rim, outward
        # stiffeners under the door along L (two, at a third of the width each side), 12 mm deep, 6 mm thick
        side = _unit(np.cross(n, L))
        span = np.abs((P - c) @ side).max()
        ext = (P - H) @ L
        for s in (-span / 3, span / 3):
            o_ = H + ((c - H) @ side + s) * side
            t = _span(planes, o_, L, 0.025)
            if t is None or t[1] - t[0] < 0.08:
                continue
            p0, p1 = o_ + max(t[0], 0.02) * L, o_ + t[1] * L
            mid = (p0 + p1) / 2
            half = np.linalg.norm(p1 - p0) / 2
            B.box(mid - (THICK + 0.006) * n, (_unit(p1 - p0), side, n), (half, 0.003, 0.006), UV_PRIMER)
        # hinge knuckles on the door (at both ends of the hinge line)
        hs = _span(planes, H + 0.015 * L, k, 0.008)     # (an edge hinge lies on the outline itself)
        if hs is None:
            raise SystemExit('apu doors: %s hinge line outside the door' % part)
        hk = np.array(hs)
        def seat(q, r):
            """A knuckle centre on the hinge line, but at least r + 4 mm under the local skin (the hinge line is
            straight, the skin curves across it: a knuckle on the line poked out of the closed door)."""
            sk = skin.project(q + GAP_DEPTH * n, n)
            return q - max(0.0, (q - (sk - (r + THICK * 0.5) * n)) @ n) * n
        ends = (hk.min() + 0.03, hk.max() - 0.03)
        if 'gooseneck' in d:
            # two curved arms (12 x 12 mm bar) from the pivot down round under the door's outboard part, up to it;
            # (along L, along n) from the outboard edge on the skin
            path = d['gooseneck']
            for t in ends:
                pts = [H + t * k + a * L + b * n for a, b in path]
                for a_, b_ in zip(pts[:-1], pts[1:]):
                    seg = _unit(b_ - a_)
                    B.box((a_ + b_) / 2, (seg, k, _unit(np.cross(seg, k))), (np.linalg.norm(b_ - a_) / 2 + 0.005,
                                                                             0.006, 0.006), UV_DARK)
                B.cylinder(pts[0] - 0.01 * k, pts[0] + 0.01 * k, 0.008, UV_METAL, seg=8)     # arm boss on the pin
        else:
            for t in (hk.min() + 0.015, hk.max() - 0.015):
                q = seat(H + t * k, 0.007)
                B.cylinder(q - 0.012 * k, q + 0.012 * k, 0.007, UV_METAL, seg=8)
        if d.get('cheeks'):
            # side cheeks: a sector (fan) on each straight side, centred on the hinge axis - turning with the door it
            # slides along itself through the slot at the opening's side edge: closed it hangs in the cavity, open it
            # fills the side gap between the skin and the door. Only the straight sides (parallel to L): elsewhere
            # the opening's edge runs across the fan's path. The front stays open (the air comes in there); at the
            # hinge end the gap is a few millimetres.
            nv = len(P)
            for i in range(nv):
                j = (i + 1) % nv
                e = P[j] - P[i]
                if abs(_unit(e) @ L) < 0.95:
                    continue
                out_dir = _unit(np.cross(e, n))
                if (c - P[i]) @ out_dir > 0:
                    out_dir = -out_dir
                lat = ((P[i] + P[j]) / 2 - Pv) @ k                  # the side's place along the hinge axis
                C = Pv + lat * k - 0.004 * out_dir                  # on the axis, just inside the edge
                # the door's edge (inner face) lies delta off the axis plane (the skin curves across the door): the
                # fan hangs from that edge; in polar terms about the axis its top is atan2(delta, x) and it is
                # alpha deep, so turning (the angle grows, the radius stays) slides it along itself
                mid = skin.project((P[i] + P[j]) / 2, n) - THICK * n
                delta = (mid - C) @ n
                x0, x1 = sorted(((P[i] - Pv) @ L, (P[j] - Pv) @ L))
                x0, x1 = x0 + 0.01, x1 - 0.01
                alpha = ang * CHEEK_FILL
                xs = np.linspace(x0, x1, 8)
                fs = np.linspace(0.0, 1.0, 10)

                def at(x, f, off=0.0):
                    rho, top = math.hypot(x, delta), math.atan2(delta, x)
                    phi = top - alpha * f
                    return C + off * out_dir + rho * (math.cos(phi) * L + math.sin(phi) * n)
                for t, (uv, face) in enumerate(((UV_PRIMER, out_dir), (UV_DARK, -out_dir))):
                    off = -0.004 * t
                    for a, b in zip(xs[:-1], xs[1:]):
                        for f0, f1 in zip(fs[:-1], fs[1:]):
                            B.quad(at(a, f0, off), at(b, f0, off), at(b, f1, off), at(a, f1, off), uv, face)
                # edges: the two arcs (front, aft ends) and the lower edge
                for x, sgn in ((x0, -1.0), (x1, 1.0)):
                    for f0, f1 in zip(fs[:-1], fs[1:]):
                        B.quad(at(x, f0), at(x, f1), at(x, f1, -0.004), at(x, f0, -0.004), UV_PRIMER, sgn * L)
                for a, b in zip(xs[:-1], xs[1:]):
                    B.quad(at(a, 1.0), at(b, 1.0), at(b, 1.0, -0.004), at(a, 1.0, -0.004), UV_PRIMER, -n)
        door_objs.append(B.obj(src, part + '_Frame'))
        for ob in door_objs:
            ob['aerofly_part'] = part
            ob['aerofly_hinge'] = json.dumps(dict(pivot=[round(float(x), 5) for x in Pv],
                                                  axis=[round(float(x), 6) for x in k],
                                                  angle=[[round(s, 3), round(ang * s, 5)] for s in np.linspace(0, 1, STEPS)]))
        out += door_objs
        # cavity: walls from the outline down (depth along L from d['depth'][0] at the hinge end... to [1]), floor
        Bc = Builder()
        dep = np.array([np.interp((p - H) @ L, [ext.min(), ext.max()], [d['depth'][1], d['depth'][0]])
                        if d['hinge'] == 'aft' else d['depth'][0] for p in top])
        inset = 0.015
        botc = np.array([p - dd * n + inset * _unit(c - p - ((c - p) @ n) * n) for p, dd in zip(top, dep)])
        Bc.strip(top - 0.002 * n, botc, UV_DARK, lambda m: _unit(c - m - ((c - m) @ n) * n))
        fc = botc.mean(0)
        for i in range(len(botc)):
            Bc.tri(fc, botc[i], botc[(i + 1) % len(botc)], UV_DARK, n)
        # frame knuckle and actuator clevis in the cavity
        if 'gooseneck' in d:
            Bc.cylinder(Pv + (hk.min() + 0.01) * k, Pv + (hk.max() - 0.01) * k, 0.005, UV_METAL, seg=8)   # pin
            for t in ends:
                Bc.box(Pv + (t + 0.02) * k - 0.012 * n, (L, k, n), (0.012, 0.006, 0.016), UV_DARK)        # brackets
        else:
            q = seat(H + (hk.min() + hk.max()) / 2 * k, 0.007)
            Bc.cylinder(q - 0.02 * k, q + 0.02 * k, 0.007, UV_METAL, seg=8)
        if d.get('outlet'):
            # the APU exhaust's outlet in the floor: a short round duct, its rim
            r = d['outlet']
            oc = botc.mean(0) + 0.01 * L
            Bc.cylinder(oc, oc + 0.05 * n, r, UV_DARK, seg=16, caps=False)
            Bc.cylinder(oc + 0.05 * n, oc + 0.056 * n, r + 0.006, UV_METAL, seg=16, caps=False)
            Bc.cylinder(oc + 0.002 * n, oc + 0.003 * n, r - 0.002, UV_DARK, seg=16, caps=True)       # inside, dark
        # the rotary actuator: its housing on the shaft's end, in the structure beyond the opening (under the skin:
        # the end with more room above it), as large as that room allows
        best = None
        for sgn, t0 in ((1.0, hk.max()), (-1.0, hk.min())):
            hits = [skin.project(Pv + (t0 + sgn * u) * k, n, miss=False) for u in np.arange(0.0, 0.1, 0.01)]
            if any(h is False for h in hits):
                continue
            room = min((h - Pv) @ n for h in hits)
            if best is None or room > best[0]:
                best = (room, sgn, t0)
        if best is not None and best[0] - 0.003 >= 0.008:
            room, sgn, t0 = best
            rh = min(0.02, room - 0.003)
            a0, a1 = t0 + sgn * 0.004, t0 + sgn * 0.075
        else:
            # no room under the skin beyond the opening: a slim drive on the shaft inside the hinge span, within the
            # closed door's thickness (seen only when it opens)
            rh = 0.007
            a0, a1 = (hk.min() + hk.max()) / 2 - 0.02, (hk.min() + hk.max()) / 2 + 0.02
            sgn = 1.0
        Bc.cylinder(Pv + a0 * k, Pv + a1 * k, rh, UV_DARK, seg=14)                                          # motor, gearbox
        Bc.cylinder(Pv + a1 * k, Pv + (a1 + sgn * 0.012) * k, rh * 0.7, UV_METAL, seg=14)                   # end cap
        cav = Bc.obj(src, part + '_Cavity')
        out.append(cav)                 # no aerofly_part: the static fuselage
        print('apu doors: %s %d skin pieces, %.2f x %.2f m, hinge %s, %.0f deg; rotary actuator %.0f mm on the shaft'
              % (part, len(pieces), np.ptp((P - c) @ L), 2 * span, d['hinge'], d['angle'], rh * 2000))
    for o, bm in holders:
        bmesh.ops.transform(bm, matrix=Matrix(o.matrix_world).inverted(), verts=bm.verts)
        bm.to_mesh(o.data)
        bm.free()
    return out


# ------------------------------------------------------------------------------------------------ configs (make_f22)
def dynamics(ns, anchor):
    """F22ApuDoor 0..1: the doors open as the APU is called (before it spools) and close once it has run down."""
    obj, dyn, D = ns['obj'], ns['dyn'], ns['D']

    def o(type_, name, **f):
        D[name] = obj(dyn, type_, name, anchor, **f)
        return name + '.Output'

    spun = o('logic_greater', 'F22ApuDoorSpun', Input0='APUN1.Output', Input1='0.02')
    want = o('maximum', 'F22ApuDoorWant', Inputs=' F22ApuDemand.Output %s ' % spun)
    o('servoclassic', 'F22ApuDoor', Input=want, Speed=1.0 / OPEN_S, P1=1.0, Position=0.0)
    # the APU turns only once its inlet stands open (user 2026-12-19: its whine began before the doors moved): the
    # demand reaches APUN1 (make_f22) through the doors; switched off, it runs down and the doors close behind it
    o('logic_greater', 'F22ApuDoorOpen', Input0='F22ApuDoor.Output', Input1='%g' % DOOR_OPEN_FOR_APU)
    o('product', 'F22ApuSpinCmd', Inputs=' F22ApuDemand.Output F22ApuDoorOpen.Output ')
    D['APUN1'].find('Input').value = 'F22ApuSpinCmd.Output'


def graphics(ns):
    g, published, body, parts = ns['g'], ns['published'], ns['body'], ns['parts']
    if not all(d in parts for d in DOORS):
        print('WARNING apu doors: parts not exported yet (./build.sh export) - the doors stay painted')
        return
    pts = lambda tab: ' %s ' % ' '.join('(%.4f %.5f)' % (a, b) for a, b in tab)
    g('graphics_input', 'GfxF22ApuDoor', InputID=('uint32', published('F22ApuDoor')))
    for name in DOORS:
        h = parts[name].get('hinge')
        if h is None:
            raise SystemExit('apu doors: part %s has no hinge (export)' % name)
        g('graphics_linear_interpolation', name + '_Angle', Input='GfxF22ApuDoor.Output', Map=pts(h['angle']))
        g('graphics_rotation', name + '_Turn', Input=name + '_Angle.Output', Axis=h['axis'], Pivot=h['pivot'])
        g('rigidbodygraphics', name, GeometryList=' %s ' % name, **body('Fuselage'), InputTransform=name + '_Turn.Output')
