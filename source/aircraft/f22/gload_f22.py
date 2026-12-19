"""Vision under g (2026-12-17): greyout, blackout and G-LOC.

The game has no screen effect an aircraft can drive (no post-processing, no gaze signal, a material's transparency does
not change in flight). What it can do: draw geometry. So the picture is darkened by shells of dark glass round the
pilot's eye, drawn for the pilot's camera only (ShowInside / ShowOutside), one at a time (InputHide): GREY_LEVELS
shells, each its own darkness - grey first (the colour fades: greyout), black at the end (blackout). A shell covers
everything the pilot sees, the HUD and the screens included (in-game test 2026-12-17: radius 0.12 m is seen by the camera; darkening by level measured from the screenshots, SHELL_RESPONSE).
No tunnel vision: the aircraft cannot know where the pilot looks, so the whole picture dims evenly.

The pilot (F-22: ATAGS full-coverage anti-g trousers, Combat Edge pressure breathing, the straining manoeuvre - all
taken as done): dimming from DIM_G, black at BLACK_G (our estimate: trained pilots with suit and straining hold ~9 g
with difficulty; relaxed, unprotected people dim from ~3-3.5 g; the suit adds 1-2 g, straining more - FAA, AFPAM 11-419,
Air & Space Forces on the Raptor's gear). The eye's blood supply lags the g: vision follows the g with VISION_ON_S going
dark (the oxygen held in the retina and brain) and VISION_OFF_S coming back. A long pull tires the pilot (FATIGUE: the
thresholds come down), a push just before a pull lowers them too (push-pull effect, PUSHPULL). Held black too long:
G-LOC - the pilot is out for GLOC_S (screen black, stick and pedals let go: the laws fly the aircraft, Auto-GCAS
pulls it off the ground), then sight comes back over WAKE_S. Negative g: nothing shown (a red veil was tried, 2026-12-17:
it came out dark, not red - every push darkened the picture; out, the user 2026-12-18). A push still lowers the
tolerance for the pull after it (push-pull).

Smooth (2026-12-18, the user: the steps of ~10 % showed as a staircase in the recording): a FINE shell is drawn with
the level's shell (two shells darken together - the stack went fully black in game), FINE - 1 of them splitting each
level's step: 56 levels of STEP each, x 8 steps of ~1.3 %. Pulsing while grey (the user asked for more than darker / lighter): one slow
even wave with the straining manoeuvre's breath every BREATH_S (the chest pressure drops in the breath, the pilot's
weakest moment under g), from the game's clock (a graphics_flasher triangle eased into a swell; its period is a
constant), strongest half way to black. A heartbeat flicker on top was tried and taken out (ragged, the user).

The FAIL page's G EFF key (failures_f22.py) switches all of it off (on at start).
"""
import math

GREY_LEVELS = 56            # shells 1 .. GREY_LEVELS; 0 = none; the deep ones with a DEEP shell behind (black at the last)
RADIUS = 0.12               # m round the eye (seen by the pilot's camera, in-game 2026-12-17)
DEEP_RADIUS = 0.125         # one shell lets FLOOR through even opaque (in-game): the levels darker than that are
                            # an opaque one with a second behind it
FINE = 8                    # sub-steps of a level: FINE - 1 fine shells
FINE_RADIUS = 0.135         # behind the level's shell: at 0.118 (in front of it) they were never seen - the recording of
                            # 2026-12-18 held flat for 1-1.5 s and then jumped a whole level (12 %); every shell that
                            # works is at 0.12 or further (the camera's near plane, likely)
SEGMENTS = (32, 16)         # around, pole to pole
STEP = 0.9                  # light from one level to the next: every level the same ratio, so the fine shells (that
                            # ratio split in FINE) carry on where a level ends. With the levels spaced by the eye's
                            # gamma (2026-12-18) the ratio ran 0.95 .. 0.8 against the fine shells' 0.9: the light
                            # jumped back up or down at every level's edge - the ragged look in the user's recording
GAMMA = 2.2                 # how the darkness grows with the vision value s: light (1 - s) ** GAMMA, as the eye sees it
                            # evenly (the dynamics turn s into a level, F22GVisLevelOf)
GREY = 0.25                 # tint of the first shells (washed-out grey) x the square root of their light
# the game's darkening against a shell's opacity (screenshots 2026-12-17, levels 0 / 8 / 16 / 24 / 32, sky and runway
# averaged, linear light): (opacity, light left). 0.3 interpolated by the shape of the measured ones
SHELL_RESPONSE = [(0.0, 1.0), (0.3, 0.525), (0.595, 0.21), (0.836, 0.085), (0.934, 0.05), (1.0, 0.035)]
FLOOR = SHELL_RESPONSE[-1][1]

DIM_G, BLACK_G = 8.5, 10.5  # vision: first dimming / black (fresh pilot, no push before). 7.5 / 10 greyed every 4 s
                            # turn at 9 g to level ~20 of 32 (model run): a trained pilot with the gear holds 9 g for
                            # ~15 s without losing sight (the centrifuge standard); fatigue takes him down after
VISION_ON_S, VISION_OFF_S = 2.5, 0.8     # (back 1.5: coming out of it took too long, the user 2026-12-18)
VISION_BACK_MIN = 0.4       # coming back at least this fast (vision a second): the slow first-order tail held the
                            # picture a little grey for seconds before it cleared (the user 2026-12-18: 5 4 3 2 . . . 1)
FATIGUE_FROM_G = 6.0        # a pull over it tires the pilot
FATIGUE_RATE = 0.02         # g of tolerance lost a second per g over FATIGUE_FROM_G (9 g: ~1 g in 17 s)
FATIGUE_MAX = 1.5
FATIGUE_BACK_S = 60.0       # rests back with this time constant
PUSHPULL_GAIN = 0.5         # g of tolerance lost per g of push before
PUSHPULL_MAX = 1.5
PUSHPULL_ON_S, PUSHPULL_OFF_S = 1.0, 8.0
GLOC_VISION = 0.9           # vision this dark ...
GLOC_HOLD_S = 1.5           # ... this long: G-LOC
GLOC_S = 12.0               # out (absolute incapacitation, about this long in the centrifuge studies)
WAKE_S = 1.5                # then sight comes back (time constant; 3.0 too long, the user 2026-12-18)
GLOC_FADE_S = 1.0           # going out: the last levels in about a second (0.2 popped to black)
# the pulse (2026-12-18, the user: the heartbeat's short flashes on the breath's dips read as ragged and random, the
# light / dark swing too strong): one slow even wave with the straining manoeuvre's breath, the triangle eased into a
# sine-like swell (darker half the cycle, lighter the other), one level deep half way to black. The heartbeat is out
# hearing (the user 2026-12-18): deep in the grey the cockpit's noise (engines heard inside, the wind, the buffet's
# rattle) fades and the pilot's own breath stays - in a G-LOC heavy breathing until sight is back
HEAR_LOSS = [(0.25, 0.0), (0.6, 0.45), (0.9, 0.75), (1.0, 0.85)]   # vision value -> share of the noise gone (-16.5 dB at
                            # black; 0.5 .. 0.9 -> 0.65: the cockpit only 1-2 dB down through the grey, in game 2026-12-18)
BREATH_OUT_G = 9.0          # breath as at this g while out and coming back (gload_mix_f22's map)
BREATH_BOOST = 0.4          # the breath this much louder at black (x (1 + BOOST x vision))
BREATH_S = 3.0              # the straining manoeuvre's breath (every ~3 s)
BREATH_LEVELS = 0.7         # levels (x STEP) darker at the wave's top, half way to black (~7 %; was 2.5 levels of
                            # the gamma ones + a heartbeat)
BREATH_SHAPE = [(0.0, 0.0), (0.25, 0.146), (0.5, 0.5), (0.75, 0.854), (1.0, 1.0)]   # eased: 0.5 - 0.5 cos


def _opacity_for(t):
    """Shell opacity that leaves light t, from SHELL_RESPONSE (log of the light linear between the points)."""
    pts = SHELL_RESPONSE
    if t <= pts[-1][1]:
        return 1.0
    for (a0, t0), (a1, t1) in zip(pts, pts[1:]):
        if t1 <= t <= t0:
            f = (math.log(t) - math.log(t0)) / (math.log(t1) - math.log(t0))
            return a0 + f * (a1 - a0)
    return 0.0


def grey_seen(k):
    """Light meant to be left at grey level k (1 .. GREY_LEVELS; the last black)."""
    return 0.0 if k >= GREY_LEVELS else STEP ** k


def level_of(s):
    """The level for vision value s (0 clear .. 1 black): light (1 - s) ** GAMMA."""
    if s >= 1.0:
        return float(GREY_LEVELS)
    return min(GREY_LEVELS - 1.0, GAMMA * math.log(1.0 - s) / math.log(STEP))


def glass():
    """ac EXTRA_GLASS: material -> write_glass_textures arguments."""
    out = {}
    plain = dict(reflection=0.0, size=16, inner_reflection=0.0)
    for k in range(1, GREY_LEVELS + 1):
        seen = grey_seen(k)
        g = GREY * math.sqrt(seen)
        out['gshell%02d' % k] = dict(tint=(g, g, g), opacity=_opacity_for(max(seen, FLOOR)), **plain)
        if seen < FLOOR:
            out['gdeep%02d' % k] = dict(tint=(0.0, 0.0, 0.0), opacity=_opacity_for(seen / FLOOR), **plain)
    return out


def darken():
    """ac EXTRA_DARKEN: the fine shells, material -> light left. As glass they did nothing in the game (opacity 0.006 ..
    0.043, below what the glass shader draws, likely; at 0.118 and behind the level's shell at 0.135 alike - the user
    2026-12-18: as smooth as the first 32-level test). The engine's darken shader (shader hint darken) instead: no
    blending threshold if it multiplies (test 2026-12-18)."""
    return {'gfine%d' % j: STEP ** (j / float(FINE)) for j in range(1, FINE)}


def parts():
    """(part, material, radius, (signal, from, to)): shown while the signal is in [from, to) - the level index
    (graphics GfxF22GVisLevel: 0 .. GREY_LEVELS) or its fraction (GfxF22GVisFrac, the fine shells)."""
    lvl, frac = 'GfxF22GVisLevel', 'GfxF22GVisFrac'
    out = [('GShell%02d' % k, 'gshell%02d' % k, RADIUS, (lvl, k, k + 1)) for k in range(1, GREY_LEVELS + 1)]
    out += [('GDeep%02d' % k, 'gdeep%02d' % k, DEEP_RADIUS, (lvl, k, k + 1)) for k in range(1, GREY_LEVELS + 1)
            if grey_seen(k) < FLOOR]
    out += [('GFine%d' % j, 'gfine%d' % j, FINE_RADIUS, (frac, j / float(FINE), (j + 1) / float(FINE))) for j in range(1, FINE)]
    return out


def _sphere(eye, r):
    nu, nv = SEGMENTS
    verts = []
    for j in range(nv + 1):
        th = math.pi * j / nv
        for i in range(nu):
            ph = 2 * math.pi * i / nu
            verts.append((eye[0] + r * math.sin(th) * math.cos(ph), eye[1] + r * math.sin(th) * math.sin(ph),
                          eye[2] + r * math.cos(th)))
    faces = []
    for j in range(nv):
        for i in range(nu):
            a, b = j * nu + i, j * nu + (i + 1) % nu
            c, d = b + nu, a + nu
            for f in ((a, b, c), (a, c, d)):
                p = [verts[x] for x in f]
                if len({tuple(round(v, 6) for v in q) for q in p}) < 3:
                    continue        # the poles' degenerate triangles
                u = [p[1][m] - p[0][m] for m in range(3)]
                w = [p[2][m] - p[0][m] for m in range(3)]
                nrm = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
                ctr = [sum(q[m] for q in p) / 3 for m in range(3)]
                if sum(nrm[m] * (eye[m] - ctr[m]) for m in range(3)) < 0:
                    f = (f[0], f[2], f[1])          # facing the eye: seen from inside
                faces.append(f)
    return verts, faces


def shells(mesh_object, eye):
    """Synthetic mesh objects (ac EXTRA_OBJECTS), one part each."""
    out = []
    for name, mat, r, _ in parts():
        verts, faces = _sphere(eye, r)
        o = mesh_object(name, verts, faces, [[(0.5, 0.5)] * 3 for _ in faces], mat)
        o['aerofly_part'] = name
        out.append(o)
    return out


def dynamics(ns, anchor):
    """The pilot's vision and consciousness from F22GLoad (make_f22.py, after it). Publishes F22GVisIndex (the shell
    shown), F22PilotAwake (0 while out), F22PilotPitch / Roll / Yaw (the pilot's stick and pedals, let go while out) and
    the hearing: F22GHear, F22GBreathLoad, F22GBreathBoost (make_f22.py's cockpit sounds, engine_sound_f22)."""
    obj, dyn, D = ns['obj'], ns['dyn'], ns['D']

    def o(type_, name, **f):
        D[name] = obj(dyn, type_, name, anchor, **f)
        return name + '.Output'

    def lag(name, src, on_s, off_s, lo=0.0, hi=1.0, down_min=0.0):
        """First order towards src, on_s rising, off_s falling (an integral of the gap, each side its own rate).
        down_min: falling at least this fast (a second) until within a step of it, then quickly in - no long tail."""
        gap = o('mixlinear', name + 'Gap', Input0=src, Input1=name + '.Output', Weight0=1.0, Weight1=-1.0)
        up = o('maximum', name + 'Up', Inputs=' %s 0.0 ' % gap)
        down = o('minimum', name + 'Down', Inputs=' %s 0.0 ' % gap)
        if down_min:
            # min(gap / off_s, max(gap x 20, -down_min)): the first order where it is faster, else down_min, the last
            # 1 / 20 of down_min with a 0.05 s time constant
            near = o('linear', name + 'DownNear', Input=down, Scaling=20.0)
            floor = o('maximum', name + 'DownFloor', Inputs=' %s %.3f ' % (near, -down_min))
            first = o('linear', name + 'DownFirst', Input=down, Scaling=1.0 / off_s)
            down = o('minimum', name + 'DownRate', Inputs=' %s %s ' % (first, floor))
            off_s = 1.0
        rate = o('mixlinear', name + 'Rate', Input0=up, Input1=down, Weight0=1.0 / on_s, Weight1=1.0 / off_s)
        return o('integral_clamped', name, Input=rate, Range=' %.1f %.1f ' % (lo, hi), Value=0.0)

    gz = 'F22GLoad.Output'
    pts = lambda p: ' %s ' % ' '.join('(%.4f %.4f)' % q for q in p)
    on = o('variable', 'F22GEffOn', Value='1.0')
    # fatigue: grows with the pull over FATIGUE_FROM_G, rests back slowly
    over = o('linear', 'F22GFatigueOver', Input=gz, Scaling=FATIGUE_RATE, Offset=-FATIGUE_RATE * FATIGUE_FROM_G)
    over = o('maximum', 'F22GFatigueGain', Inputs=' %s 0.0 ' % over)
    rate = o('mixlinear', 'F22GFatigueRate', Input0=over, Input1='F22GFatigue.Output', Weight0=1.0,
             Weight1=-1.0 / FATIGUE_BACK_S)
    fatigue = o('integral_clamped', 'F22GFatigue', Input=rate, Range=' 0.0 %.1f ' % FATIGUE_MAX, Value=0.0)
    # push-pull: a push lowers the tolerance for the pull after it
    push = o('linear_interpolation', 'F22GPushIn', Input=gz,
             Map=pts([(-PUSHPULL_MAX / PUSHPULL_GAIN, PUSHPULL_MAX), (0.0, 0.0)]))
    pushpull = lag('F22GPushPull', push, PUSHPULL_ON_S, PUSHPULL_OFF_S, 0.0, PUSHPULL_MAX)
    # vision: the g as the eye feels it (the g + what fatigue and push-pull took), its target darkness, the lag
    felt = o('mixlinear', 'F22GFelt0', Input0=gz, Input1=fatigue, Weight0=1.0, Weight1=1.0)
    felt = o('mixlinear', 'F22GFelt', Input0=felt, Input1=pushpull, Weight0=1.0, Weight1=1.0)
    target = o('linear_interpolation', 'F22GVisionTarget0', Input=felt, Map=pts([(DIM_G, 0.0), (BLACK_G, 1.0)]))
    # (no clearing while out: the g falls the moment the stick goes, and the sight came back for a moment before the
    # black of the G-LOC caught up - a flash of light at every G-LOC, model run 2026-12-18)
    target = o('maximum', 'F22GVisionTarget', Inputs=' %s F22Gloc.Output ' % target)
    vision = lag('F22GVision', target, VISION_ON_S, VISION_OFF_S, down_min=VISION_BACK_MIN)
    # G-LOC: black long enough - out for GLOC_S, the stick and pedals let go
    dark = o('logic_greater', 'F22GDark', Input0=vision, Input1='%.2f' % GLOC_VISION)
    dark_held = o('logic_confirm_delay', 'F22GDarkHeld', Input=dark, TimeUp=GLOC_HOLD_S, TimeDown=0.0001, Threshold=0.5)
    start = o('logic_and', 'F22GlocStart', Inputs=' %s %s ' % (dark_held, on))
    o('variable', 'F22Gloc', Value='0.0')
    o('event_value', 'F22GlocOn', Input='1.0', Events=' F22Gloc.Set ')
    o('event_value', 'F22GlocOff', Input='0.0', Events=' F22Gloc.Set ')
    o('event_edge_rising', 'F22GlocStarted', Input=start, Events=' F22GlocOn.Trigger ', Value=1.0, Threshold=0.5)
    over_ = o('logic_confirm_delay', 'F22GlocOver', Input='F22Gloc.Output', TimeUp=GLOC_S, TimeDown=0.0001, Threshold=0.5)
    off_ = o('logic_invert', 'F22GEffOff', Input=on)
    end = o('logic_or', 'F22GlocEnd', Inputs=' %s %s ' % (over_, off_))
    o('event_edge_rising', 'F22GlocEnded', Input=end, Events=' F22GlocOff.Trigger ', Value=1.0, Threshold=0.5)
    awake = o('linear', 'F22PilotAwake', Input='F22Gloc.Output', Scaling=-1.0, Offset=1.0)
    for axis, src in (('Pitch', 'ElevatorInput.Output'), ('Roll', 'AileronInput.Output'), ('Yaw', 'RudderPedals.Output')):
        o('product', 'F22Pilot' + axis, Inputs=' %s %s ' % (src, awake))
    # sight: black while out, back over WAKE_S
    out_ = lag('F22GlocDark', 'F22Gloc.Output', GLOC_FADE_S, WAKE_S, down_min=VISION_BACK_MIN)
    seen = o('maximum', 'F22GVisionShown', Inputs=' %s %s ' % (vision, out_))
    # the level shown (0 clear .. GREY_LEVELS black; 0 when switched off): s turned into levels as the eye sees it
    # (level_of: light (1 - s) ** GAMMA), sampled densely towards black
    ss = sorted({round(1.0 - (1.0 - i / 40.0) ** 2, 5) for i in range(41)} - {1.0})
    index = o('linear_interpolation', 'F22GVisLevelOf', Input=seen,
              Map=pts([(x, level_of(x)) for x in ss] + [(1.0, float(GREY_LEVELS))]))
    o('product', 'F22GVisIndex', Inputs=' %s %s ' % (index, on))
    # the pulses' depth: strongest half way to black (4 x s x (1 - s)), none when clear or black
    rest = o('linear', 'F22GVisRest', Input=seen, Scaling=-1.0, Offset=1.0)
    mid = o('product', 'F22GVisMid', Inputs=' %s %s %s 4.0 ' % (seen, rest, on))
    o('linear', 'F22GBreathDepth', Input=mid, Scaling=BREATH_LEVELS)
    # hearing: F22GHear (1 = all) on the cockpit's noise, F22GBreathLoad (the g the breath loops follow: kept up while
    # out), F22GBreathBoost on the breath
    loss = o('linear_interpolation', 'F22GHearLoss0', Input=seen, Map=pts(HEAR_LOSS))
    loss = o('product', 'F22GHearLoss', Inputs=' %s %s ' % (loss, on))
    o('linear', 'F22GHear', Input=loss, Scaling=-1.0, Offset=1.0)
    out_g = o('linear', 'F22GBreathOutG', Input=out_, Scaling=BREATH_OUT_G)
    o('maximum', 'F22GBreathLoad', Inputs=' %s %s ' % (gz, out_g))
    boost = o('product', 'F22GBreathBoost0', Inputs=' %s %s ' % (seen, on))
    o('linear', 'F22GBreathBoost', Input=boost, Scaling=BREATH_BOOST, Offset=1.0)
    # the heart, the ears' pressure (by F22GVisionOn: the vision value, 0 when switched off) and the ringing once on
    # waking from a G-LOC (F22GWakeRing rises as the pilot comes to, the dark still fading) - gload_mix_f22, make_f22.py
    o('product', 'F22GVisionOn', Inputs=' %s %s ' % (seen, on))
    fading = o('logic_greater', 'F22GWakeFading', Input0=out_, Input1='0.3')
    o('logic_invert', 'F22GlocNot', Input='F22Gloc.Output')
    o('logic_and', 'F22GWakeRing', Inputs=' %s F22GlocNot.Output ' % fading)


def graphics(ns):
    """The shells: drawn for the pilot's camera only. The level (F22GVisIndex) plus the breath's wave
    (from the game's clock GfxLightTime); its whole part picks the level's shell, its fraction the fine shell."""
    g, published, body = ns['g'], ns['published'], ns['body']
    pts = lambda p: ' %s ' % ' '.join('(%.4f %.4f)' % q for q in p)
    g('graphics_input', 'GfxF22GVisIndex', InputID=('uint32', published('F22GVisIndex')))
    level = 'GfxF22GVisIndex.Output'
    for name, period, shape, sign in (('Breath', BREATH_S, BREATH_SHAPE, 1.0),):
        g('graphics_input', 'GfxF22G%sDepth' % name, InputID=('uint32', published('F22G%sDepth' % name)))
        g('graphics_flasher', 'GfxF22G%sTri' % name, InputTime='GfxLightTime.Output', Function='Triangle', Period=period,
          Phase=0.0, Minimum=0.0, Maximum=1.0)
        g('graphics_linear_interpolation', 'GfxF22G%sShape' % name, Input='GfxF22G%sTri.Output' % name, Map=pts(shape))
        g('graphics_product', 'GfxF22G%s' % name, Input0='GfxF22G%sShape.Output' % name, Input1='GfxF22G%sDepth.Output' % name)
        g('graphics_mix', 'GfxF22GVisWith%s' % name, Input0=level, Input1='GfxF22G%s.Output' % name, Weight0=1.0, Weight1=sign)
        level = 'GfxF22GVisWith%s.Output' % name
    # kept in its range: 0 .. GREY_LEVELS (black stays black)
    g('graphics_linear_interpolation', 'GfxF22GVisLevel', Input=level,
      Map=pts([(-100.0, 0.0), (0.0, 0.0), (GREY_LEVELS, GREY_LEVELS), (300.0, GREY_LEVELS)]))
    saw = []
    for k in range(0, GREY_LEVELS):
        saw += [(k, 0.0), (k + 0.9999, 0.9999)]
    saw.append((GREY_LEVELS, 0.0))
    g('graphics_linear_interpolation', 'GfxF22GVisFrac', Input='GfxF22GVisLevel.Output', Map=pts(saw))
    for name, _, _, (sig, lo, hi) in parts():
        g('graphics_linear_interpolation', name + 'Hide', Input=sig + '.Output',
          Map=' (-1.0 1.0) (%.5f 1.0) (%.5f 0.0) (%.5f 0.0) (%.5f 1.0) (300.0 1.0) ' % (lo - 0.0001, lo, hi - 0.0002, hi - 0.0001))
        g('rigidbodygraphics', name, GeometryList=' %s ' % name, ShowInside=('uint32', ' CameraPilot '),
          ShowOutside=('uint32', '0'), InputHide=name + 'Hide.Output', **body('Fuselage'))
