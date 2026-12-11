"""Livery template of the F-22A skin (1.0, stage 6, 2026-12-10): the layout of f_22a_default (4096 x 4096) with every
area named, for players who paint their own livery.

Two steps:
  1. in Blender (the exported model):  blender --background work/f22_exported.blend --python livery_template_f22.py -- dump
     -> work/livery_template/uv_fuse.npz: every skin triangle's UV, centre and normal (aircraft axes: x forward,
     y left, z up)
  2. here:  uv run --with numpy --with pillow --with scipy python3 livery_template_f22.py
     -> release/livery_kit/template/: f22_livery_base.png (the skin as the aircraft wears it: paint over it),
        f22_livery_guide.png (transparent: outlines, area names, hatched where one texel shows on two surfaces),
        f22_livery_preview.png (the two together, 2048, for the guide);
        release/livery_kit/kit/preview_f22.tif (the menu picture of a player's livery: ours, CUSTOM LIVERY)

Areas are named by where the triangle sits on the aircraft, not by the DCS object names (_26, _71 ...: nothing to
read). Hatched: texels drawn on two surfaces (the left and the right side, a fin's outer and inner skin, ...) -
lettering there reads mirrored on one of them.
"""
import os
import sys

A = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(A, 'work', 'livery_template')
NPZ = os.path.join(WORK, 'uv_fuse.npz')
OUT = os.path.join(A, 'release', 'livery_kit', 'template')
BASE = os.path.join(A, 'build', 'f22', 'f_22a_default_color.png')
PREVIEW = os.path.join(A, 'build', 'f22', 'preview_f22.tif')
KIT = os.path.join(A, 'release', 'livery_kit', 'kit')
SIZE = 4096
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'


def dump():
    """Blender: the skin triangles of the visible model (collection F-22A, material F22A_FUSE)."""
    import bpy
    import numpy as np
    uv, cen, nrm = [], [], []
    for o in bpy.data.objects:
        if o.type != 'MESH' or not o.data.uv_layers or 'F-22A' not in [c.name for c in o.users_collection]:
            continue
        slots = [s.material.name if s.material else '' for s in o.material_slots]
        if 'F22A_FUSE' not in slots:
            continue
        me = o.data
        me.calc_loop_triangles()
        uvl, M = me.uv_layers.active.data, o.matrix_world
        R = M.to_3x3()
        for t in me.loop_triangles:
            if slots[t.material_index] == 'F22A_FUSE':
                uv.append([tuple(uvl[k].uv) for k in t.loops])
                cen.append(tuple(M @ t.center))
                nrm.append(tuple((R @ t.normal).normalized()))
    os.makedirs(WORK, exist_ok=True)
    np.savez_compressed(NPZ, uv=np.array(uv, np.float32), c=np.array(cen, np.float32), n=np.array(nrm, np.float32))
    print('dumped %d skin triangles -> %s' % (len(uv), NPZ))


def area(c, n):
    """The name of the area a triangle (centre c, normal n; x forward, y left, z up) belongs to."""
    x, y, z = c
    side = 'LEFT' if y > 0 else 'RIGHT'
    up = n[2] > 0
    out = n[1] * (1 if y > 0 else -1) > 0           # facing away from the centreline
    if z > 0.75 and x < -1.5 and 1.3 < abs(y) < 3.3:
        return '%s FIN %s' % (side, 'OUTER' if out else 'INNER')
    if x < -4.0 and abs(y) > 1.3:
        return '%s STABILATOR %s' % (side, 'TOP' if up else 'BOTTOM')
    if abs(y) > 1.95 and x > -5.0:
        return '%s WING %s' % (side, 'TOP' if up else 'BOTTOM')
    if x > 6.3:
        return 'NOSE'
    if 0.8 < abs(y) < 1.95 and 0.8 < x < 5.6 and z < 0.45:
        return '%s INTAKE' % side
    if n[2] > 0.55:
        return 'FUSELAGE TOP'
    if n[2] < -0.55:
        return 'FUSELAGE BOTTOM'
    return '%s FUSELAGE SIDE' % side


def render():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    from scipy import ndimage
    d = np.load(NPZ)
    uv, cen, nrm = d['uv'], d['c'], d['n']
    # the DCS skin is two-sided: nearly every triangle has a twin on the same spot facing the other way, on the same
    # texels (135 000 pairs). Only the outer one names the area (else every texel is "top" and "bottom" at once): of
    # a twin pair the one facing away from the aircraft's axis (a line along x at the wings' mid height, behind
    # x -4 m at the stabilators')
    key = np.round(cen / 0.002).astype(np.int64)
    order = np.lexsort(key.T[::-1])
    keep = np.ones(len(cen), bool)
    axis = np.stack([cen[:, 0], np.zeros(len(cen)), np.where(cen[:, 0] < -4.0, 0.29, 0.17)], 1)
    out = np.einsum('ij,ij->i', nrm, cen - axis)
    same = np.all(key[order][1:] == key[order][:-1], axis=1)
    for j in np.nonzero(same)[0]:
        a, b = order[j], order[j + 1]
        if keep[a] and keep[b] and np.dot(nrm[a], nrm[b]) < -0.9:
            keep[a if out[a] < out[b] else b] = False
    uv, cen, nrm = uv[keep], cen[keep], nrm[keep]
    print('skin triangles: %d (%d inward twins left out)' % (len(uv), (~keep).sum()))
    names = [area(c, n) for c, n in zip(cen, nrm)]
    labels = sorted(set(names))
    idx = {a: i for i, a in enumerate(labels)}
    lab = np.array([idx[a] for a in names])
    R = 1024                                         # coverage and label placement on a 1024 grid, drawn at 4096
    cover = np.zeros((len(labels), R, R), bool)
    for i in range(len(labels)):
        im = Image.new('L', (R, R), 0)
        dr = ImageDraw.Draw(im)
        for t in uv[lab == i]:
            dr.polygon([(u * R, (1 - v) * R) for u, v in t], fill=255)
        cover[i] = np.asarray(im) > 0
    shared = cover.sum(0) > 1
    # the guide: thin outlines of every triangle edge on the island borders, a soft fill per area, hatching, names
    k = SIZE / R
    guide = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
    hue = [((37 * i) % 360) for i in range(len(labels))]
    import colorsys
    cols = [tuple(int(255 * v) for v in colorsys.hsv_to_rgb(h / 360.0, 0.75, 1.0)) for h in hue]
    fill = np.zeros((R, R, 4), np.uint8)
    for i in range(len(labels)):
        m = cover[i] & ~shared
        fill[m] = cols[i] + (48,)
    yy, xx = np.mgrid[0:R, 0:R]
    hatch = shared & (((xx + yy) // 3) % 2 == 0)
    fill[hatch] = (255, 0, 0, 110)
    guide = Image.fromarray(fill, 'RGBA').resize((SIZE, SIZE), Image.NEAREST)
    # island borders: the edge of each area's coverage
    edge = Image.new('L', (SIZE, SIZE), 0)
    border = np.zeros((R, R), bool)
    for i in range(len(labels)):
        border |= cover[i] & ~ndimage.binary_erosion(cover[i])
    edge = Image.fromarray((border * 255).astype(np.uint8)).resize((SIZE, SIZE), Image.NEAREST)
    line = Image.new('RGBA', (SIZE, SIZE), (255, 255, 255, 200))
    guide.paste(line, (0, 0), edge)
    dr = ImageDraw.Draw(guide)
    font = ImageFont.truetype(FONT, 46)
    small = ImageFont.truetype(FONT, 30)
    placed, boxes, fonts, seen = [], [], {}, []
    for i, name in [(i, a) for i, a in enumerate(labels)] * 2:
        # first pass on the area's own texels; an area left without a name (all of it hatched: the stabilators) then
        # gets it on its shared ones
        if name in placed:
            continue
        m = cover[i] & ~shared if not any(n_ == name for _, n_ in seen) else cover[i]
        seen.append((i, name))
        if not m.any():
            m = cover[i]
        comp, n = ndimage.label(m)
        if not n:
            continue
        sizes = ndimage.sum(m, comp, range(1, n + 1))
        # the two biggest pieces of the area get its name (a wing's skin is one big island and a few strips)
        for rank, j in enumerate(np.argsort(sizes)[::-1][:2]):
            if sizes[j] < (400 if rank == 0 else 1500):
                continue
            piece = comp == j + 1
            # inside the piece: the point deepest in it (distance transform), not the centroid (may fall outside)
            dist = ndimage.distance_transform_edt(piece)
            py, px = np.unravel_index(np.argmax(dist), dist.shape)
            # the name stays inside its piece (in game 2026-12-10: a stabilator's name ran onto the fin beside it):
            # the biggest size, from 46 down, whose box lies on the piece
            box = None
            for size in range(46 if rank == 0 else 30, 13, -2):
                f = fonts.setdefault(size, ImageFont.truetype(FONT, size))
                w = dr.textlength(name, font=f)
                x0, y0 = px * k - w / 2, py * k - f.size / 2
                b = (x0 - 8, y0 - 6, x0 + w + 8, y0 + f.size + 8)
                r0, r1 = max(int(b[1] / k), 0), min(int(b[3] / k) + 1, R)
                c0, c1 = max(int(b[0] / k), 0), min(int(b[2] / k) + 1, R)
                if c0 < c1 and r0 < r1 and piece[r0:r1, c0:c1].mean() > 0.97:
                    box = b
                    break
            if box is None or any(box[0] < b[2] and b[0] < box[2] and box[1] < b[3] and b[1] < box[3] for b in boxes):
                continue                                 # (too small a piece, or over another name)
            boxes.append(box)
            dr.rectangle(box, fill=(0, 0, 0, 170))
            dr.text((x0, y0), name, font=f, fill=cols[i] + (255,))
            placed.append(name)
    # (no legend on the sheet: every corner of it is skin - in game its words lay on the fins; LIVERIES.md explains)
    os.makedirs(OUT, exist_ok=True)
    guide.save(os.path.join(OUT, 'f22_livery_guide.png'), optimize=True)
    base = Image.open(BASE).convert('RGB')
    assert base.size == (SIZE, SIZE), base.size
    base.save(os.path.join(OUT, 'f22_livery_base.png'), optimize=True)
    prev = base.convert('RGBA')
    prev.alpha_composite(guide)
    prev.convert('RGB').resize((2048, 2048), Image.LANCZOS).save(os.path.join(OUT, 'f22_livery_preview.png'), optimize=True)
    # the menu picture of a player's livery (the kit cannot render the aircraft): ours with CUSTOM LIVERY on it
    pv = Image.open(PREVIEW).convert('RGBA')
    dp = ImageDraw.Draw(pv)
    pf = ImageFont.truetype(FONT, 230)
    dp.text((260, 3420), 'CUSTOM LIVERY', font=pf, fill=(235, 235, 235, 255))
    os.makedirs(KIT, exist_ok=True)
    pv.save(os.path.join(KIT, 'preview_f22.tif'), compression='tiff_adobe_deflate')
    print('areas: %s' % ', '.join(labels))
    print('shared texels: %.1f %% of the painted skin' % (100.0 * shared.sum() / max(cover.any(0).sum(), 1)))
    print('written: %s' % OUT)


if __name__ == '__main__':
    if 'dump' in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else False:
        dump()
    else:
        render()
