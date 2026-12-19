"""USAF Weathered livery (2026-12-18): our base livery with the patchwork of a front-line F-22 - panels re-coated at
different times, warmer and cooler, lighter and darker - and a metallic sheen of the paint in low sun. The user's
reference: an air-show photo from above (the standard scheme: our panel seams and camouflage land on it, checked by
projection, work/livery_photo_match).

Only per-panel tones are measured on the photo and painted onto our own texture (its grime, seams and decor stay):
no photo pixels go into the livery, the photographer's watermark area is left out and taken from the other side.

  1. Blender, through the camera fitted to the photo (work/livery_photo_match/cam.json: an orthographic camera from
     nine landmarks on the model): our skin's flat colour and a UV pass.
  2. The panels: the normal map's seams (+ the UV islands), cores 5 texels off the seams grown back over the skin.
  3. Our render aligned onto the photo locally (dense optical flow over the shared camouflage and panels).
  4. Per panel the photo / our colour ratio (linear light; the photo's overall light and cast divided out; measured
     only where samples cover a quarter of it - a few points at an edge painted a wing triangle 2026-12-18); small
     panels one tone, the large regions a field smoothed over the surface in 3D; kept subtle (user 2026-12-18): brightness 0.6..1.6,
     colour 0.82..1.22 of it; a panel bluer than paint can be is the sky at an edge - dropped. Hidden panels: the
     mirror panel's tone; the underside (a UV pass from straight below) +-12 % brightness, the rest as on the base.
  5. RoughMet: the paint 18 % smoother, metal +0.10 (max 0.7); the colour scaled so its diffuse part stays (Aerofly
     moves a metal texel's colour into its highlight): the sheen shows in the highlights and reflection only.

    uv run --with numpy --with scipy --with pillow --with opencv-python-headless --with openexr \\
        python3 livery_weathered_f22.py
    -> work/livery_sources/usaf_weathered/color.png, roughmet.png; then liveries_f22.py (the maps), ./build.sh
       previews, convert
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, 'work', 'livery_photo_match')
OUT = os.path.join(HERE, 'work', 'livery_sources', 'usaf_weathered')
TMP = os.path.join(WORK, 'tmp')
BLENDER = '/Applications/Blender.app/Contents/MacOS/Blender'
POSE = os.path.join(HERE, 'work', 'f22_pose.blend')
PHOTO = os.path.join(WORK, 'reference_top.webp')
COLOR = os.path.join(HERE, 'source', 'Liveries', 'Default', 'F-22A_Default.dds')
NORMAL = os.path.join(HERE, 'source', 'Textures', 'F-22A', 'f-22a_default_NRM.dds')
ROUGHMET = os.path.join(HERE, 'source', 'Liveries', 'Default', 'F-22A_Default_RoughMet.dds')
UVS = os.path.join(HERE, 'work', 'livery_template', 'uv_fuse.npz')
WATERMARK = (680, 990, 840, 1160)          # photo pixels: x0, y0, x1, y1
N, G = 6000, 1500                          # texture, tone grid
LUM, CHROMA = (0.6, 1.6), (0.82, 1.22)
UNDERSIDE = 0.12
SMOOTHER, METAL, METAL_MAX = 0.82, 0.10, 0.7
FIELD_VOXEL, FIELD_R, FIELD_SIGMA, FIELD_WMIN = 0.05, 0.9, 0.35, 4.0   # m, m, m, summed weight: broad tone only
# (10 cm carried the photo's smudges and the alignment's ripples onto a wing, 2026-12-18)


def texel_positions(out):
    """Inside Blender: every skin texel's place on the aircraft (EXR, GRID x GRID): the skin laid flat on its UVs,
    each corner carrying its world position, rendered from above - interpolated across the triangles by the GPU."""
    import bpy
    import numpy as np
    sc = bpy.context.scene
    co_l, pos_l = [], []
    for o in sc.objects:
        if o.type != 'MESH' or o.get('edm_material', '') != 'F22A_FUSE' or o.get('edm_anim_args', '') or not o.visible_get():
            continue
        me = o.data
        uvl = me.uv_layers.active
        if uvl is None:
            continue
        me.calc_loop_triangles()
        M = np.array(o.matrix_world)
        V = np.array([v.co[:] for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
        for t in me.loop_triangles:
            co_l += [uvl.data[i].uv[:] for i in t.loops]
            pos_l += [V[j] for j in t.vertices]
    co, pos = np.array(co_l), np.array(pos_l)
    me = bpy.data.meshes.new('flat')
    me.from_pydata([(u, v, 0.0) for u, v in co], [], [(i, i + 1, i + 2) for i in range(0, len(co), 3)])
    attr = me.color_attributes.new('P', 'FLOAT_COLOR', 'POINT')
    attr.data.foreach_set('color', np.c_[pos, np.ones(len(pos))].ravel())
    ob = bpy.data.objects.new('flat', me)
    for x in list(sc.objects):
        x.hide_render = True
    sc.collection.objects.link(ob)
    mat = bpy.data.materials.new('P')
    mat.use_nodes = True
    nt = mat.node_tree
    em = nt.nodes.new('ShaderNodeEmission')
    at = nt.nodes.new('ShaderNodeAttribute')
    at.attribute_name = 'P'
    nt.links.new(at.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs['Emission'], [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs['Surface'])
    me.materials.append(mat)
    cam = bpy.data.cameras.new('c')
    cam.type, cam.ortho_scale = 'ORTHO', 1.0
    co_ = bpy.data.objects.new('c', cam)
    sc.collection.objects.link(co_)
    sc.camera = co_
    co_.location = (0.5, 0.5, 5.0)
    sc.render.resolution_x = sc.render.resolution_y = G
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format, sc.render.image_settings.color_depth = 'OPEN_EXR', '32'
    sc.render.filter_size = 0.0
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


def blender_pass(mode, out):
    """Inside Blender (f22_pose.blend): render through the photo's camera - 'flat' our colour unlit, 'uv' the skin's
    UV, 'pos' its world position, 'below' the UV seen from straight below (EXR)."""
    if mode == 'texels':
        return texel_positions(out)
    import bpy
    import math
    import mathutils
    c = json.load(open(os.path.join(WORK, 'cam.json')))
    sc = bpy.context.scene
    img = bpy.data.images.load(COLOR)
    img.name = 'f-22a_default_swap'
    cam = bpy.data.cameras.new('c')
    cam.type, cam.ortho_scale, cam.sensor_fit, cam.clip_end = 'ORTHO', c['scale'], 'VERTICAL', 100
    co = bpy.data.objects.new('c', cam)
    sc.collection.objects.link(co)
    sc.camera = co
    R = mathutils.Matrix((c['X'], c['Y'], c['Z'])).transposed()
    co.matrix_world = mathutils.Matrix.Translation(mathutils.Vector(c['center']) + mathutils.Vector(c['Z']) * 30) @ R.to_4x4()
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1497
    if mode == 'below':          # the underside: straight up from below the whole aircraft
        cam.ortho_scale, cam.sensor_fit = 21.0, 'AUTO'
        co.matrix_world = mathutils.Matrix.Translation((1.9, 0.0, -30.0)) @ mathutils.Euler((math.pi, 0, 0)).to_matrix().to_4x4()
        sc.render.resolution_x = sc.render.resolution_y = 2000
    sc.view_settings.view_transform = 'Standard'
    sc.render.film_transparent = True
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        outn = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL']
        if not outn:
            continue
        em = nt.nodes.new('ShaderNodeEmission')
        skin = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.name.lower().startswith('f-22a_default')
                and not any(k in n.image.name.lower() for k in ('nrm', 'rough', 'damage'))]
        if mode == 'flat':
            if not skin:
                continue
            skin[0].image = img
            nt.links.new(skin[0].outputs['Color'], em.inputs['Color'])
        elif mode == 'pos' and 'FUSE' in m.name.upper():
            geo = nt.nodes.new('ShaderNodeNewGeometry')
            nt.links.new(geo.outputs['Position'], em.inputs['Color'])
        elif mode != 'pos' and 'FUSE' in m.name.upper():
            uvn, sep, com = (nt.nodes.new(t) for t in ('ShaderNodeUVMap', 'ShaderNodeSeparateXYZ', 'ShaderNodeCombineXYZ'))
            nt.links.new(uvn.outputs['UV'], sep.inputs[0])
            nt.links.new(sep.outputs[0], com.inputs[0])
            nt.links.new(sep.outputs[1], com.inputs[1])
            com.inputs[2].default_value = 1.0
            nt.links.new(com.outputs[0], em.inputs['Color'])
        else:
            em.inputs['Color'].default_value = (0, 0, 0, 1)
        nt.links.new(em.outputs['Emission'], outn[0].inputs['Surface'])
    if mode in ('uv', 'below', 'pos'):
        sc.render.image_settings.file_format, sc.render.image_settings.color_depth = 'OPEN_EXR', '32'
        sc.render.filter_size = 0.0
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


def main():
    import cv2
    import numpy as np
    import OpenEXR
    from PIL import Image
    from scipy import ndimage as nd
    from scipy.spatial import cKDTree
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    flat, uvx, below, posx, texx = (os.path.join(TMP, f) for f in ('flat.png', 'uv.exr', 'below.exr', 'pos.exr', 'texels.exr'))
    for mode, out in (('flat', flat), ('uv', uvx), ('below', below), ('pos', posx), ('texels', texx)):
        subprocess.run([BLENDER, '-b', POSE, '--python', os.path.abspath(__file__), '--', mode, out], check=True,
                       capture_output=True)
    lin = lambda a: np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    srgb = lambda a: np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(np.clip(a, 0, None), 1 / 2.4) - 0.055)

    # the panels
    d = np.load(UVS)
    uvt = d['uv']
    from PIL import ImageDraw
    cov = Image.new('L', (N, N), 0)
    dr = ImageDraw.Draw(cov)
    for t in uvt:
        dr.polygon([(u * N, (1 - v) * N) for u, v in t], fill=255)
    cov = np.asarray(cov) > 0
    nrm = np.asarray(Image.open(NORMAL).convert('RGB'), dtype=np.float32) / 255
    seam = nd.binary_closing(np.hypot(nrm[..., 0] * 2 - 1, nrm[..., 1] * 2 - 1) > 0.12, iterations=2) | ~cov
    core = nd.distance_transform_edt(~seam) > 5
    lab, _ = nd.label(core)
    _, idx = nd.distance_transform_edt(lab == 0, return_indices=True)
    P = lab[idx[0], idx[1]]
    P[~cov] = 0
    npan = P.max() + 1
    print('panels', npan - 1)

    # our render onto the photo
    photo8 = np.asarray(Image.open(PHOTO).convert('RGB'))
    photo = photo8.astype(np.float32) / 255
    rd = np.asarray(Image.open(flat).convert('RGBA'), dtype=np.float32) / 255
    uvp = OpenEXR.File(uvx).channels()['RGBA'].pixels[..., :3].astype(np.float32)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    pg = clahe.apply(cv2.cvtColor(photo8, cv2.COLOR_RGB2GRAY))
    rg = clahe.apply(cv2.cvtColor((rd[..., :3] * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY))
    rg[rd[..., 3] <= 0] = int(np.median(pg))
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(rg, pg, None)
    h, w = rg.shape
    gx, gy = np.meshgrid(np.arange(w), np.arange(h))
    sx, sy = (gx + flow[..., 0]).astype(np.float32), (gy + flow[..., 1]).astype(np.float32)
    wp = cv2.remap(photo, sx, sy, cv2.INTER_LINEAR)
    sky = np.median(np.r_[photo[:20].reshape(-1, 3), photo[:, :20].reshape(-1, 3)], 0)
    alb = lin(rd[..., :3])
    ok = (uvp[..., 2] > 0.5) & (rd[..., 3] > 0.99) & (alb.mean(2) > 0.03)
    ok &= np.linalg.norm(wp - sky, axis=2) > 0.09                 # sky
    ok &= ~(wp[..., 0] > wp[..., 1] * 1.3)                         # canopy gold, afterburner
    x0, y0, x1, y1 = WATERMARK
    ok &= ~((sx > x0) & (sx < x1) & (sy > y0) & (sy < y1))
    ok &= nd.distance_transform_edt(rd[..., 3] > 0.5) > 12          # off the silhouette (alignment worst there)
    r = lin(wp[ok]) / np.maximum(alb[ok], 0.01)
    r /= np.median(r, 0)                                            # the photo's overall light and cast
    pos3 = OpenEXR.File(posx).channels()['RGBA'].pixels[..., :3][ok].astype(np.float64)
    lr = np.log(np.clip(r, 0.05, 20))
    cx = np.clip((uvp[..., 0][ok] * G).astype(int), 0, G - 1)
    cy = np.clip(((1 - uvp[..., 1][ok]) * G).astype(int), 0, G - 1)
    num, cnt = np.zeros((G, G, 3)), np.zeros((G, G))
    np.add.at(num, (cy, cx), np.log(np.clip(r, 0.05, 20)))
    np.add.at(cnt, (cy, cx), 1)

    # tones
    k = N // G
    Ps = P[k // 2::k, k // 2::k]
    area = np.bincount(P.ravel(), minlength=npan)

    def clampt(logt):
        t = np.exp(logt)
        L = t.mean(-1, keepdims=True)
        return np.clip(t / L, *CHROMA) * np.clip(L, *LUM)
    const = np.full((npan, 3), np.nan)
    usefield = np.zeros(npan, bool)
    seen = np.zeros(npan, bool)
    for p, sl in enumerate(nd.find_objects(Ps), start=1):
        if sl is None:
            continue
        m = Ps[sl] == p
        c = cnt[sl] * m
        if c.sum() < 60 or (c > 0).sum() < 0.25 * m.sum():       # too few, or a corner of it only: not measured
            continue
        mean = (num[sl] * m[..., None]).sum((0, 1)) / c.sum()
        e = np.exp(mean)
        if e[2] / e[0] > 1.2:
            continue
        seen[p] = True
        const[p] = clampt(mean)
        if area[p] > 400000 and c.sum() > 400:
            usefield[p] = True                # a smooth field over the aircraft's surface (below), not one tone
    C = d['c']
    uvc = uvt.mean(1)
    tp = P[np.clip(((1 - uvc[:, 1]) * N).astype(int), 0, N - 1), np.clip((uvc[:, 0] * N).astype(int), 0, N - 1)]
    cn = np.bincount(tp, minlength=npan)
    cent = np.stack([np.bincount(tp, weights=C[:, i], minlength=npan) / np.maximum(cn, 1) for i in range(3)], 1)
    # the underside: panels seen from straight below (the dump's normals have either sign: the mesh is single-sided
    # with mixed winding - a wing's unmeasured upper triangle came out 'underside' by its normal, 2026-12-18)
    ub = OpenEXR.File(below).channels()['RGBA'].pixels
    hit = ub[..., 2] > 0.5
    bp = P[np.clip(((1 - ub[..., 1][hit]) * N).astype(int), 0, N - 1), np.clip((ub[..., 0][hit] * N).astype(int), 0, N - 1)]
    from_below = np.bincount(bp, minlength=npan) > 20
    tree = cKDTree(C)
    mirrored = 0
    for p in range(1, npan):
        if seen[p] or cn[p] == 0:
            continue
        _, j = tree.query(cent[p] * [1, -1, 1])
        if tp[j] != p and seen[tp[j]] and abs(cent[p][1]) > 0.05:
            const[p] = const[tp[j]]
            mirrored += 1
    un = np.isnan(const[:, 0])
    un[0] = False
    down = un & from_below
    rng = np.random.default_rng(22)
    const[down] = (1 + rng.uniform(-UNDERSIDE, UNDERSIDE, down.sum()))[:, None] * np.ones(3)
    const[un & ~down] = 1.0
    const[0] = 1.0
    print('panels measured %d (smooth regions %d), from the mirror %d, underside %d' % (seen.sum(), usefield.sum(), mirrored,
                                                                                       down.sum()))
    if os.environ.get('WEATHERED_DEBUG'):          # a map of where each panel's tone came from
        cat = np.zeros((npan, 3), np.uint8) + 200
        cat[seen] = (60, 200, 60)
        mirrored_ = (~seen) & ~np.isnan(const[:, 0])
        cat[usefield] = (60, 60, 220)
        cat[down] = (220, 60, 60)
        Image.fromarray(cat[P]).resize((2048, 2048), Image.NEAREST).save(os.path.join(TMP, 'categories.png'))
    T = const[P].astype(np.float32)
    # the large regions: the tone smoothed over the aircraft's surface in 3D (in texture space the field ran across
    # UV island borders - a straight step on a wing, 2026-12-18), the mirrored samples at half weight where the
    # direct ones are few; every texel takes its skin triangle's value
    tx = OpenEXR.File(texx).channels()['RGBA'].pixels          # G x G, rows top-down = v from 1 to 0
    tpos, tmask = tx[..., :3].astype(np.float64), tx[..., 3] > 0.5
    use_g = usefield[P[k // 2::k, k // 2::k]] & tmask
    q = tpos[use_g]
    vk = np.floor(pos3 / FIELD_VOXEL).astype(np.int64)
    _, inv, vn = np.unique(vk, axis=0, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    vp = np.stack([np.bincount(inv, weights=pos3[:, i]) for i in range(3)], 1) / vn[:, None]
    vl = np.stack([np.bincount(inv, weights=lr[:, i]) for i in range(3)], 1) / vn[:, None]
    lr_v = vl
    acc, wsum = np.zeros((len(q), 3)), np.zeros(len(q))
    for tree_, wt in ((cKDTree(vp), 1.0), (cKDTree(vp * [1, -1, 1]), 0.5)):
        dist, j = tree_.query(q, k=96, distance_upper_bound=FIELD_R)
        good = np.isfinite(dist)
        wgt = np.where(good, np.exp(-0.5 * (np.where(good, dist, 0) / FIELD_SIGMA) ** 2), 0) * wt
        jj = np.where(good, j, 0)
        acc += (wgt[..., None] * lr_v[jj]).sum(1)
        wsum += wgt.sum(1)
    blend = np.clip(wsum / FIELD_WMIN, 0, 1)[:, None]        # few samples near: toward the region's mean tone
    Tg = T[k // 2::k, k // 2::k].copy()
    Tg[use_g] = blend * clampt(acc / np.maximum(wsum, 1e-9)[:, None]) + (1 - blend) * Tg[use_g]
    upc = np.stack([np.asarray(Image.fromarray(Tg[..., i].astype(np.float32)).resize((N, N), Image.BILINEAR))
                    for i in range(3)], -1)
    T = np.where(usefield[P][..., None], upc, T)

    # the sheen, and the colour that keeps the diffuse part
    rm = np.asarray(Image.open(ROUGHMET).convert('RGB').resize((N, N), Image.BILINEAR), dtype=np.float32) / 255
    skin = P > 0
    m_old = rm[..., 2].copy()
    rm[..., 1] = np.where(skin, rm[..., 1] * SMOOTHER, rm[..., 1])
    rm[..., 2] = np.where(skin, np.clip(np.maximum(m_old, np.minimum(m_old + METAL, METAL_MAX)), 0, 1), m_old)
    keep = ((1 - 0.8 * m_old) / (1 - 0.8 * rm[..., 2]))[..., None]
    tex = np.asarray(Image.open(COLOR).convert('RGB'), dtype=np.float32) / 255
    out = srgb(np.clip(lin(tex) * T, 0, 1)) * keep       # (the pipeline scales the stored colour, so: after the tone)
    Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, 'color.png'))
    Image.fromarray((np.clip(rm, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, 'roughmet.png'))
    print('written', OUT)


if __name__ == '__main__':
    if '--' in sys.argv:
        blender_pass(*sys.argv[sys.argv.index('--') + 1:][:2])
    else:
        main()
