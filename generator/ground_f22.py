"""Ground equipment on the ramp (0.9.3; 1.0 changes at the end of this note).

Shown only after a ground start with both engines off (cold & dark, before engine start), modelled after photos of
F-22s on the ramp:

  boarding ladder   hooked on the left cockpit sill; 1.5 s into the canopy's closing it is laid down and dragged to
                    the power cart
  wheel chocks      yellow, a pair per wheel joined by a rope; pulled out sideways when the parking brake is released
  intake covers     red plugs with REMOVE BEFORE FLIGHT pushed into the ducts, two handles; when the APU starts they are
                    pulled straight out along the duct and laid on the ramp beside the intakes
  exhaust covers    black padded plugs deep in the open (parked) nozzles at the throat, rigid handles; pulled straight
                    out aft and laid behind the tail
  probe covers      red sleeves on the two nose probes with their streamers; control surface locks across the
                    flaperons' and ailerons' side gaps and under the flaperon / stabilator gap; the hook's safety pin
                    (all go with the intake covers)
  RBF streamers     gear pins in the gear locks (nose, main) and yellow seeker caps on the AIM-9X (when loaded): go with
                    the chocks
  munitions trailer two AIM-120C and two AIM-9X on it with the CLEAN load, empty with a load that carries them
  power cart        the DCS model's own ground power cart (Grinnelli, GPL-3; ac_f22.py _ground_cart), outside the wing
                    span, our hose from it along the ramp to a receptacle under the fuselage behind the nose gear bay
                    (the DCS hose ran into the side bay, through the AIM-9X) - real external power: with the battery
                    switch on it feeds the aircraft (the F/A-18's ExternalPower chain, which the donor drives from the
                    APU only); when the APU has run 3 s the hose is unplugged and coiled on the cart
  extinguisher, tool cart   stay where they are, outside the wing span

Everything removed stays on the ramp. Releasing the parking brake takes all of it off the aircraft at once (ladder,
covers, hose too), so nothing is left hanging when the aircraft rolls.

How it stands still (test 2026-11-27, in game): the ground items are graphics on one `fixed_body` - a body held in the
world where it was placed at the start (the stock glider winch's chassis type; no Group field - none in stock). The
aircraft taxis away from them; nothing collides with the aircraft, so the tall items stand outside the wing span and
the low ones out of the wheel tracks (in game 2026-11-27 the power cart under the wing tip and the tool cart beside
the ferry tank were swept by the wing when taxiing: both outside the span now). Items on the aircraft (covers, streamers) are drawn on the fuselage; a cover's
removal is a second copy on the fixed body, shown from the moment it moves.

The ground at the start is the plane under the contact spheres (f22.tmc ContactSpheres): 2 deg against the aircraft's
x axis - everything standing on it is sheared onto it (ground_z). Placement from the export pose (ray casts,
2026-11-27): intake opening corners and lip, the cockpit side under the sill, nose chine, nozzle flap edges, gear.

Removal motions are graphics transforms on a progress 0..1 per item (integrated in the dynamics, latched: nothing comes
back). In the first 2 s of a flight the progress jumps to the state the start preset implies (APU running, canopy
closed: covers and ladder already down).

1.0 (2026-12-07..11): the intake / exhaust plugs and the chocks are laid beside the tool cart once pulled (nothing
left round the aircraft or in the jet blast; carrying them along paths was tried and dropped); the AIM-9X seeker caps
come off with the intake plugs at the APU start; everything is hidden once airborne. New on the fixed body: the R-11
refueller, the MJ-1C lift truck, a second MHU-141 trailer and two missile stands (with the bays empty they hold the
full internal load). Ground refuelling (refuel_f22): a second set drawn on the fuselage (Ground_Rf*: R-11 without its
hanging nozzle, hose into the right main gear well, extinguisher, tool cart, chocks, ground wire), standing on the
plane of the wheels - a radar altimeter sees terrain only, not an airport's runway model (Courchevel, 2026-12-11).
"""
import math


# ---------------------------------------------------------------------------------------------- the ground at the start
_NOSE = (5.983, -1.613 - 0.294)            # f22.tmc ContactSpheres (bottoms), make_f22_meta.py
_MAIN = (-0.462, -1.266 - 0.411)
SLOPE_SPHERES = (_NOSE[1] - _MAIN[1]) / (_NOSE[0] - _MAIN[0])  # dz / dx, ~ -0.036 (2 deg nose up)
# The ground under the aircraft as it rests on its wheels (1.0.1, 2026-12-17). The contact spheres' plane (2 deg nose
# up) is where the aircraft stands as it is loaded - right for the fixed body (1.0's ramp items) - but it settles on its
# wheels: the plane through the three wheels' contact points, from the struts and tyres (a test build at Bergen, four
# weights): each wheel's contact = its hub (f22.tmd wheel R0) - its radius + its tyre's squash (load / K) + the strut -
# the nose leg's slide (JointNoseGearLower, m), a main leg's trailing link turned up (JointLeft/RightGearLower, rad) x
# its arm (WHEEL_ARM, the hub 0.596 m aft of the pivot). The geometry stands on that plane at the reference weight
# (27.9 t, full tanks, clean: slide 3.7 cm, link 3.24 deg, squash 2.7 / 3.3 cm); live, configs turns and lifts all of it
# by what the struts say now (2.4 cm/m of slope between 21.8 and 38.8 t - 15 cm at 12 m out).
# (A first try that day took the plane from radar altimeters - the terrain under Bergen's ramp model, tilted 0.8 deg
# against it: the extinguisher hung, the R-11 sank. The struts' plane matched what was seen.)
WHEEL_HUB = {'N': (5.983, -1.4125, 0.293564), 'M': (-0.4616, -1.2269, 0.410979)}    # x, hub z, radius
WHEEL_ARM = 0.596
REF_STRUT = {'N': 0.037 + 0.027, 'M': WHEEL_ARM * math.sin(math.radians(3.24)) + 0.0329}  # slide/link + squash, m
_CN = WHEEL_HUB['N'][1] - WHEEL_HUB['N'][2] + REF_STRUT['N']
_CM = WHEEL_HUB['M'][1] - WHEEL_HUB['M'][2] + REF_STRUT['M']
# (in game 2026-12-17, 7 airports: near right; the forward items a little high, the aft ones a little low - the nose
# wheel's contact read high, its tyre squash load / K being an estimate: the live plane's nose lowered by NOSE_TRIM)
NOSE_TRIM = 0.015
PLANE_X0, PLANE_Z0 = WHEEL_HUB['M'][0], _CM                       # the main wheels' contact line (the pivot, live)
PLANE_BASE = WHEEL_HUB['N'][0] - WHEEL_HUB['M'][0]
SLOPE = (_CN - _CM) / PLANE_BASE                                    # ~ -0.011: 0.6 deg nose up at the reference


def ground_z(x):
    return PLANE_Z0 + SLOPE * (x - PLANE_X0)


FIXED_R0 = (0.0, 0.0, ground_z(0.0))       # the fixed body (and its radar altimeter) under the aircraft
LADDER_AFTER_S, CANOPY_RATE = 1.5, 0.1      # s into the canopy's closing; the canopy servo's speed (CanopySequence)

# ---------------------------------------------------------------------------------------------- placement (left side;
# the right mirrors y)
# intake opening (front projection) corners, x on the lip: inboard bottom, outboard bottom, outboard top, inboard top
INTAKE = [(5.78, 0.46, -0.53), (5.38, 1.09, -0.60), (5.89, 1.52, 0.13), (6.40, 0.97, 0.28)]
LIP_PLANE = (6.631, -0.568, 1.083)          # x = a + b y + c z through the four corners (2 cm)
# a plug pushed in (2026-11-27, as the real ones: recessed, pulled out by two handles); the duct keeps the
# opening's front projection 20 cm in (ray casts)
COVER_RECESS, COVER_INSET, COVER_DEPTH = 0.18, 0.012, 0.30
COVER_SPOT = (5.75, 3.50)                  # laid on the ramp out of the intake (ahead of a ferry tank, clear of the hose)
# exhaust: the nozzle between the sidewalls (inner faces y 0.123 / 1.202) and the flaps as parked open (make_f22
# NOZZLE_PARKED 0.7 x NOZZLE_OPEN 0.52 rad about the hinges; ray casts with the plates turned so: the inner surfaces at
# x -5.45 z -0.291 / 0.901, at -5.10 z -0.158 / 0.731 - the nozzle widens aft): a wedge plug 2 cm inside them
# (in-game 2026-11-27: as the reference - a padded panel filling the nozzle at that depth, rigid handles left and right)
# 2026-11-28 (reference photos): deep in, at the throat where the vectoring flaps begin - ray casts of the parked
# nozzle (work/f22_pose.blend: the exported blend's plates do not take the pose): the flaps' inner surfaces at x -4.60
# z 0.022 / 0.509 (the narrowest), at -4.75 z -0.025 / 0.562; the sidewalls y 0.143 / 1.182. Face at -4.75, back at
# the throat, 1.5 cm inside all round
EXHAUST_Y, EXHAUST_X = (0.158, 1.167), (-4.75, -4.60)
EXHAUST_Z = {'aft': (-0.010, 0.547), 'fwd': (0.037, 0.494)}
EXHAUST_SPOT = (-8.00, 1.90)               # behind the tail
# (1.0, 2026-12-08, the user's choice, as the power hose onto its cart): an item is pulled off the aircraft as before,
# held a moment, then it is at once laid beside the tool cart (TOOLCART_AT), outboard of the right wing tip - no
# carry across half the ramp, nothing left lying around the aircraft or in the jet blast. Centres (x, y) of each
# footprint on the ramp. (Tried and dropped the same day: carried there along paths round the wheels, the left plugs
# round the nose and under the tail - set down, waiting and picked up again first, then in one flow, pairs meeting
# on the way: "looks bad" both times)
STOW = {'CoverL': (-0.55, -8.20), 'CoverR': (-0.55, -9.60),
        'ExhaustL': (-3.85, -8.20), 'ExhaustR': (-3.85, -9.25),
        'ChockN': (-2.20, -9.45), 'ChockL': (-2.20, -10.02), 'ChockR': (-2.20, -10.62)}
STOW_HOLD, STOW_AT = 0.20, 0.60           # held after the pull (share of the item's time), then laid at this share
# the plugs (1.0, 2026-12-10, the user's choice): in their ducts until COVER_STOW (a share of COVER_S, 2 s: one second
# after the APU starts turning), then at once beside the tool cart (STOW). (Drawn out, turned and laid on the ramp
# first - twice in game 2026-12-09 still seen through the aircraft: dropped.)
COVER_STOW = 0.50
# the face is 1.0 m wide, 0.56 m tall: its texture drawn in a band of that height (text and border not squashed)
EXHAUST_BAND = (0.5 - 0.28, 0.5 + 0.28)
EXHAUST_FLAP_TE = -5.45                    # the parked flaps' trailing edges (x)
# nose probes (ray-cast bumps, 2026-11-27): root and tip of the left probe's outer line
PROBE = ((9.10, 0.622, -0.062), (9.315, 0.605, -0.088))
PROBE_CAP_R, PROBE_CAP = 0.022, (0.07, 0.05)   # m: sleeve radius, from 7 cm behind the tip to 5 cm beyond
# ladder: rails at x, from the foot on the ground (y) to the sill (y, z); the chine (y 0.82 at z 0.35) cleared by 5 cm
LADDER_X = (6.87, 7.33)                    # (1.0, 2026-12-09: 15 cm forward of 6.72 / 7.18 - the left intake plug, drawn
                                           # straight out of its duct, swept through the rails; hooks on the sill as before)
LADDER_FOOT_Y, LADDER_TOP = 2.05, (0.645, 0.84)
# (1.0.1, 2026-12-17: (0.72, 0.70) until then - on the fixed body, which stands as the aircraft is loaded on its contact
# spheres; the aircraft then settles nose down, its sill ~0.29 m lower at the ladder, so it hooked right in game. On
# the fuselage the hooks hung 17 cm under the sill. Ray casts at x 6.95-7.25: the side's skin ends at z 0.87, y 0.57
# (the canopy rail above it): the top 6 cm out from the skin at z 0.84, the hooks over the edge.)
LADDER_RAIL_R, LADDER_STEP = 0.022, 0.28
LADDER_AWAY = (0.0, 2.6)                   # laid flat outward, then dragged out to lie beside the power cart (m)
# wheels at the start (export pose): centre x, y, radius, tyre width
WHEELS = {'N': (5.985, 0.0, 0.294, 0.18), 'L': (-0.462, 1.598, 0.411, 0.307), 'R': (-0.462, -1.598, 0.411, 0.307)}
CHOCK_H, CHOCK_L, CHOCK_GAP = 0.15, 0.22, 0.02
CHOCK_OUT = {'N': 0.8, 'L': 0.9, 'R': -0.9}  # pulled sideways (m, +y left)
# RBF streamers: attachment points (pin at the top, ribbon hanging down)
# gear lock pins, in the locks themselves (2026-11-27, reference picture: the pin through the lock link, its
# streamer from the ring): the nose gear's drag brace knee (links _1/_2 of the export pose meet at x 5.95 z -0.50), the
# main gears' side brace lock links (around x -0.39, y +-1.43, z -0.47). (point, pin axis, streamer length)
RBF_GEAR = [((5.955, 0.0, -0.495), (0.0, 1.0, 0.0), 0.40), ((-0.39, 1.435, -0.47), (1.0, 0.0, 0.0), 0.30),
            ((-0.39, -1.435, -0.47), (1.0, 0.0, 0.0), 0.30)]
RIBBON_W, RIBBON_L = 0.05, 0.45
# control surface locks (2026-11-27, second pass: in the gaps between the fixed structure and the surfaces): a
# clamp across the side gap at each surface's outboard end - the flaperon's against the fixed wing (y 4.50, flaperon
# hinge at x -2.43, the fixed wing outboard of it to x -2.78), the aileron's against the wing tip (y 5.845, hinge at
# -2.39). Ray casts on the footprint (+-6 cm of the gap): (x fwd, x aft, y, top z, bottom z fwd, bottom z aft); the top is
# flat there, the lower skin rises towards the trailing edge. Left side.
SURFACE_LOCKS = {'flaperon': (-2.49, -2.75, 4.50, 0.345, 0.249, 0.265),
                 'aileron': (-2.47, -2.73, 5.845, 0.243, 0.168, 0.187)}
LOCK_HALF_SPAN, LOCK_T, LOCK_PAD = 0.06, 0.012, 0.005
# the stabilators: a padded block under the gap between the flaperon's trailing edge and the stabilator's leading edge
# near the root (reference pictures: red block, black rubber face against the skin, the streamer from a bolt in its
# middle; it ties the stabilator to the wing). Gap centre line from ray casts: x -3.583 at y 2.05 .. -3.958 at 2.45;
# the block's centre, the gap's direction (outboard-aft), the skin top / bottom over its footprint (+-12 x +-7 cm).
STAB_LOCK = ((-3.744, 2.22), (-0.684, 0.730), 0.293, 0.253)
STAB_HALF = (0.12, 0.07)
# the arresting hook: its point under the centre boom between the nozzles - the sloping underside steps up there
# (z 0.063 at x -5.465, 0.107 at -5.47): a safety pin across it, ring and streamer (reference picture)
HOOK_PIN = (-5.49, 0.095)                  # x, z of the pin
# ramp props (x, y, yaw deg)
# (1.0.1, 2026-12-17, the user's layout: everything but the extinguisher goes before the taxi, so it may stand close)
EXTINGUISHER_AT = (8.5, 5.6, 200.0)        # forward of the left intake: the fire guard at the engine start
TOOLCART_AT = (-2.2, -8.5, 15.0)
# munitions trailer (as the MHU-110 class on the photos: steel frame, tread-plate decks over the axles, four wheels,
# tow bar; adapter rails with cradles): left, aft, outside the span, tow bar forward. With the CLEAN load its rails
# carry the missiles - 2 AIM-120C above, 2 AIM-9X outboard below - loaded, the trailer is empty (2026-11-27)
TRAILER_AT = (-7.0, 7.8, 30.0)            # (1.0.1) behind the left wing, tow bar forward-outboard
TRAILER_UP = (0.32, 1.10)                  # upper rails: y, top z (AIM-120C)
TRAILER_LOW = (0.70, 0.88)                 # lower rails: y, top z (AIM-9X)
CRADLES = {'aim120': (0.60, 2.70), 'aim9x': (0.80, 2.25)}   # m aft of the nose: clear of the wings and fins
# the DCS power cart (ac_f22.py): its pose is half way along its drive-in (arg 617 at 0), parked 2.69 m further aft;
# it stood on a flat ground at z -1.70 (wheels), here sheared onto ground_z and moved out past the wing tip
CART_SHIFT_X, CART_SHIFT_Y, CART_GROUND = -2.687, 0.95, -1.70     # (y 3.45 until 1.0.1: 2.5 m closer to the nose)
CART_SOCKET = (5.056, 4.927, -0.37)        # where the DCS hose entered the cart (export pose)
PLUG = (4.95, 0.50, -0.70)                 # the receptacle under the fuselage behind the nose gear bay (skin z -0.697)
HOSE_R = 0.025
HOSE_LIFT = 0.05                           # m over the plane (in-game 2026-11-27 the real ramp rose above it out there)
# (1.0.1, 2026-12-17, the user's choice: the hoses sank 30-70 % into the ramp out at the trucks - the plane of the
# wheels is right only near them, a ramp's drainage fall of ~1 % lifts the real ground ~9 cm 9 m out. The hoses lie on
# the plane at the aircraft and rise with the distance out, as a stiff heavy hose lies in easy arcs, not pressed flat)
# (Then, in game: Sogndal's ramp fell away out there - 12 cm hung a hose in the air. The ramp is off the plane either way,
# not a slope (the aircraft follows a slope): the lift is a compromise, 3 cm near the wheels up to 6 cm far out.)
HOSE_LIFT_NEAR, HOSE_LIFT_RATE, HOSE_LIFT_MAX = 0.03, 0.006, 0.06


def hose_lift(x, y):
    """The hoses' height over the plane of the wheels (bottom) by the distance out of the wheels' footprint."""
    dx = max(0.0, -0.96 - x) if x < 0.0 else max(0.0, x - 6.3)
    d = math.hypot(dx, max(0.0, abs(y) - 2.0))
    return min(HOSE_LIFT_MAX, HOSE_LIFT_NEAR + HOSE_LIFT_RATE * d)
COIL_AT = (5.75, 5.42 + CART_SHIFT_Y)      # the unplugged hose coiled on the cart's top
# the beacon's dome (a glass material here: it would be canopy glass) and lamp; the DCS hose (replaced)
CART_SKIP = ('Plastic', '_1.007', 'CART_HOSE')


def cart_point(p):
    """A point of the DCS cart (export pose) -> parked on the start's ground."""
    x = p[0] + CART_SHIFT_X
    return (x, p[1] + CART_SHIFT_Y, p[2] + ground_z(x) - CART_GROUND)

# ---------------------------------------------------------------------------------------------- timing
LADDER_S, COVER_S, CHOCK_S, HOSE_S = 4.5, 2.0, 3.0, 1.0      # (the ladder twice as fast, 2026-11-27)
APU_HOSE_S = 3.0                           # the APU on line this long: the hose comes off
START_DECIDE = (1.0, 1.4)                  # s: shown or not, decided once here
SNAP_S = 2.0                               # s: states the start preset implies, at once
AIR_START_M = 1.0

# ---------------------------------------------------------------------------------------------- materials
# one texture set per surface (store-style maps, ac_f22.py STORE_TEXTURES): name -> (kind, base colour, metres the
# texture spans, size). Faces are mapped by planar projection in metres ('auto'); the painted faces (cover faces,
# ribbons, the extinguisher label) by their own UVs over the whole texture.
MATS = {'alu': ('brushed', (0.70, 0.71, 0.73), 2.0, 512), 'blue': ('paint', (0.08, 0.25, 0.60), 0.8, 512),
        'yellow': ('paint', (0.86, 0.66, 0.06), 0.8, 512), 'capyellow': ('plastic', (0.88, 0.70, 0.05), 0.8, 256), 'green': ('paint', (0.64, 0.72, 0.12), 0.8, 512),
        'red': ('fabric', (0.50, 0.05, 0.05), 0.8, 512), 'black': ('fabric', (0.055, 0.055, 0.06), 0.8, 512),
        'rubber': ('rubber', (0.035, 0.035, 0.035), 0.6, 512), 'hose': ('rubber', (0.06, 0.06, 0.06), 1.0, 512),
        'tool': ('powder', (0.055, 0.055, 0.06), 1.0, 512), 'dark': ('paint', (0.20, 0.20, 0.21), 0.6, 512),
        'redpaint': ('paint', (0.60, 0.07, 0.06), 0.5, 512), 'redrubber': ('rubber', (0.50, 0.06, 0.05), 0.4, 512),
        'trailer': ('paint', (0.25, 0.27, 0.21), 1.0, 1024), 'tread': ('tread', (0.27, 0.28, 0.24), 0.6, 512),
        'tread_tyre': ('tyre', (0.05, 0.05, 0.05), 0.25, 512),
        'mjgrey': ('enamel', (0.56, 0.58, 0.60), 1.0, 1024), 'odtruck': ('vehicle', (0.27, 0.30, 0.22), 1.5, 1024),
        'tankblack': ('vehicle', (0.055, 0.055, 0.06), 1.0, 1024), 'glass': ('glass', (0.035, 0.04, 0.045), 1.0, 256),
        'lamp': ('plastic', (0.85, 0.85, 0.82), 0.3, 256), 'amber': ('plastic', (0.90, 0.48, 0.05), 0.3, 256),
        'redlens': ('plastic', (0.60, 0.04, 0.03), 0.3, 256), 'tankod': ('vehicle', (0.25, 0.28, 0.21), 2.0, 1024),
        'r11tank': ('tankskin', (0.25, 0.28, 0.21), None, 2048), 'r11rear': ('tankrear', (0.25, 0.28, 0.21), None, 1024),
        'mjtext': ('atlas', (0.56, 0.58, 0.60), None, 1024), 'blacktext': ('atlas', (0.055, 0.055, 0.06), None, 256),
        'placard': ('placard', (0.78, 0.08, 0.06), None, 512),
        'webbing': ('fabric', (0.58, 0.53, 0.36), 0.5, 512), 'stencil': ('stencil', (0.25, 0.27, 0.21), None, 1024),
        'cover': ('cover', (0.50, 0.05, 0.05), None, 1024), 'exhaust': ('exhaust', (0.05, 0.05, 0.055), None, 1024),
        'ribbon': ('ribbon', (0.55, 0.05, 0.06), None, 1024), 'label': ('label', (0.86, 0.86, 0.84), None, 256)}
# text plates: material -> [(text, band bottom v, band height, ink)] (read left to right from outside)
PLATES = {}
RIBBON_STRIP = 0.125                       # the ribbon texture holds 8 strips across: u 0 .. 1/8 is one ribbon
TEXT = 'REMOVE BEFORE FLIGHT'


def material(key):
    return 'gnd_' + key


# ---------------------------------------------------------------------------------------------- small vector helpers
def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _mul(a, k):
    return tuple(x * k for x in a)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    n = math.sqrt(_dot(a, a))
    return _mul(a, 1.0 / n)


def _rot(v, axis, ang):
    """Rodrigues: v turned by ang about the unit axis."""
    c, s = math.cos(ang), math.sin(ang)
    return _add(_add(_mul(v, c), _mul(_cross(axis, v), s)), _mul(axis, _dot(axis, v) * (1 - c)))


def _mirror(p):
    return (p[0], -p[1], p[2])


# ---------------------------------------------------------------------------------------------- mesh building
class Mesh:
    def __init__(self):
        self.v, self.f, self.uv, self.sm = [], [], [], []

    def add(self, verts, faces, uvs, smooth=False, refs=None, oriented=False):
        """Add one closed piece. Each face is turned to face out of it (seen from outside its vertices run
        counter-clockwise: Blender's normal outward, as ac_f22's stores): away from refs[i] (a point inside the piece
        near that face), by default the piece's centroid - the pieces are convex, tubes give their own points. The
        game draws front faces only, and the split by material (split) leaves single faces whose outside could not be
        told any more (the intake covers' painted faces were drawn inward, in-game 2026-11-27)."""
        verts = [tuple(map(float, p)) for p in verts]
        faces, uvs = [tuple(q) for q in faces], list(uvs)
        if not oriented:
            cen = tuple(sum(p[k] for p in verts) / len(verts) for k in range(3))
            for i, q in enumerate(faces):
                pts = [verts[j] for j in q]
                nx = ny = nz = 0.0
                for a, b in zip(pts, pts[1:] + pts[:1]):            # Newell
                    nx += (a[1] - b[1]) * (a[2] + b[2])
                    ny += (a[2] - b[2]) * (a[0] + b[0])
                    nz += (a[0] - b[0]) * (a[1] + b[1])
                fc = tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
                ref = refs[i] if refs else cen
                if nx * (fc[0] - ref[0]) + ny * (fc[1] - ref[1]) + nz * (fc[2] - ref[2]) < 0:
                    faces[i] = q[::-1]
                    if uvs[i][0] == 'fix':
                        uvs[i] = ('fix', uvs[i][1], tuple(uvs[i][2])[::-1])
        n = len(self.v)
        self.v += verts
        self.f += [tuple(i + n for i in q) for q in faces]
        self.uv += uvs
        self.sm += smooth if isinstance(smooth, list) else [smooth] * len(faces)

    def merge(self, other):
        self.add(other.v, other.f, other.uv, list(other.sm), oriented=True)

    @staticmethod
    def _reoriented(m):
        return m

    def map(self, fn):
        self.v = [fn(p) for p in self.v]
        return self


def _flat(mat, n=4):
    """A face mapped by projection (objects())."""
    return ('auto', mat)


def _fixed(mat, uvs):
    return ('fix', mat, tuple(uvs))


def box(c, axes, half, sw, uv_front=None, front_mat=None):
    """Box at centre c, unit axes (3), half sizes (3); uv_front: corner UVs for the +axes[0] face (front_mat)."""
    m = Mesh()
    vs = []
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                vs.append(_add(c, _add(_mul(axes[0], i * half[0]), _add(_mul(axes[1], j * half[1]), _mul(axes[2], k * half[2])))))
    # index = 4 i + 2 j + k (i, j, k in 0/1)
    faces = [(4, 6, 7, 5), (0, 1, 3, 2), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    uvs = [_fixed(front_mat or sw, uv_front) if uv_front else _flat(sw)] + [_flat(sw)] * 5
    m.add(vs, faces, uvs)
    return m


def bar(a, b, w, sw, h=None):
    """Square (w x h) bar from a to b."""
    d = _norm(_sub(b, a))
    up = (1.0, 0.0, 0.0) if abs(d[0]) < 0.9 else (0.0, 0.0, 1.0)
    s = _norm(_cross(d, up))
    t = _cross(d, s)
    L = math.sqrt(_dot(_sub(b, a), _sub(b, a)))
    return box(_mul(_add(a, b), 0.5), (d, s, t), (L / 2, w / 2, (h or w) / 2), sw)


def tube(path, r, sw, seg=8, closed=False):
    """Round tube along a polyline (end caps unless closed). The section's frame is carried along the path (each ring
    the last one's side vector made square to the new direction), a closed loop's leftover twist spread round it: a
    frame taken afresh from a fixed up at each point flipped half round where the path turned steep (|dz| 0.9) - the
    tube's faces crossed in an X there (R-11 tow hooks, in-game 2026-12-10)."""
    m = Mesh()
    n = len(path)
    dirs = []
    for i in range(n):
        if closed:
            dirs.append(_norm(_sub(path[(i + 1) % n], path[i - 1])))
        else:
            dirs.append(_norm(_sub(path[min(i + 1, n - 1)], path[max(i - 1, 0)])))

    def square(s, d):
        s = _sub(s, _mul(d, _dot(s, d)))
        L = math.sqrt(_dot(s, s))
        if L < 1e-6:                                                   # turned back on itself: a fresh frame
            up = (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)
            return _norm(_cross(d, up))
        return _mul(s, 1.0 / L)
    up = (0.0, 0.0, 1.0) if abs(dirs[0][2]) < 0.9 else (1.0, 0.0, 0.0)
    sides = [_norm(_cross(dirs[0], up))]
    for d in dirs[1:]:
        sides.append(square(sides[-1], d))
    twist = 0.0
    if closed and n > 2:
        s_end = square(sides[-1], dirs[0])
        twist = math.atan2(_dot(_cross(s_end, sides[0]), dirs[0]), _dot(s_end, sides[0]))
    rings = []
    for i, p in enumerate(path):
        d, s = dirs[i], sides[i]
        t = _cross(d, s)
        if twist:
            a = twist * i / n
            s, t = _add(_mul(s, math.cos(a)), _mul(t, math.sin(a))), _sub(_mul(t, math.cos(a)), _mul(s, math.sin(a)))
        rings.append([_add(p, _add(_mul(s, r * math.cos(2 * math.pi * k / seg)), _mul(t, r * math.sin(2 * math.pi * k / seg))))
                      for k in range(seg)])
    vs = [p for ring in rings for p in ring]
    faces = []
    for i in range(n if closed else n - 1):
        a, b = i * seg, ((i + 1) % n) * seg
        for k in range(seg):
            faces.append((a + k, a + (k + 1) % seg, b + (k + 1) % seg, b + k))
    refs = []
    for i in range(n if closed else n - 1):
        mid = _mul(_add(path[i], path[(i + 1) % n]), 0.5)
        refs += [mid] * seg
    side_faces = len(faces)
    if not closed:
        faces.append(tuple(range(seg))[::-1])
        faces.append(tuple((n - 1) * seg + k for k in range(seg)))
        refs += [_add(path[0], _mul(_sub(path[1], path[0]), 0.5)), _add(path[-1], _mul(_sub(path[-2], path[-1]), 0.5))]
    m.add(vs, faces, [_flat(sw, len(q)) for q in faces], [True] * side_faces + [False] * (len(faces) - side_faces),
          refs=refs)
    return m


def cylinder(a, b, r, sw, seg=12):
    return tube([a, b], r, sw, seg)


def wheel(c, side, R=0.36, W=0.22, rim=0.19, seg=28):
    """Pneumatic wheel on an axle along y at centre c, its outer face toward `side` (+-1): a tyre of rounded
    section (shoulders, tread crown), the steel rim dished in, a hub with six lug nuts and its cap."""
    m = Mesh()
    sec = [(-0.50, 0.00), (-0.50, 0.40), (-0.46, 0.72), (-0.36, 0.92), (-0.20, 1.00), (0.20, 1.00), (0.36, 0.92),
           (0.46, 0.72), (0.50, 0.40), (0.50, 0.00)]                  # (y / W, (r - rim) / (R - rim))
    ring = lambda yf, rf: [(c[0] + (rim + rf * (R - rim)) * math.cos(2 * math.pi * k / seg), c[1] + yf * W,
                            c[2] + (rim + rf * (R - rim)) * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    rings = [ring(yf, rf) for yf, rf in sec]
    vs = [p for r_ in rings for p in r_]
    faces, refs = [], []
    mid_r = rim + 0.45 * (R - rim)
    for i in range(len(sec) - 1):
        for k in range(seg):
            a, b = i * seg, (i + 1) * seg
            faces.append((a + k, a + (k + 1) % seg, b + (k + 1) % seg, b + k))
            t = 2 * math.pi * (k + 0.5) / seg
            refs.append((c[0] + mid_r * math.cos(t), c[1], c[2] + mid_r * math.sin(t)))
    tread_faces = set(range(3 * seg, 6 * seg))
    uvs = [_flat('tread_tyre' if i in tread_faces else 'rubber') for i in range(len(faces))]
    m.add(vs, faces, uvs, [True] * len(faces), refs=refs)
    y_out = c[1] + side * W * 0.42
    m.merge(cylinder((c[0], c[1] - side * W * 0.45, c[2]), (c[0], y_out - side * 0.03, c[2]), rim, 'dark', seg=seg))
    m.merge(cylinder((c[0], y_out - side * 0.03, c[2]), (c[0], y_out, c[2]), rim * 0.72, 'dark', seg=seg))
    m.merge(cylinder((c[0], y_out, c[2]), (c[0], y_out + side * 0.035, c[2]), 0.075, 'dark', seg=16))
    m.merge(cylinder((c[0], y_out + side * 0.035, c[2]), (c[0], y_out + side * 0.055, c[2]), 0.045, 'alu', seg=12))
    for k in range(6):
        t = 2 * math.pi * k / 6
        p0 = (c[0] + 0.105 * math.cos(t), y_out, c[2] + 0.105 * math.sin(t))
        m.merge(cylinder(p0, (p0[0], y_out + side * 0.022, p0[2]), 0.011, 'alu', seg=6))
    return m


def ribbon(top, down, side, sw='red'):
    """REMOVE BEFORE FLIGHT ribbon: from top along `down` (unit) RIBBON_L, width along `side` (unit); a thin closed box
    (both faces painted), the text along its length."""
    n = _norm(_cross(side, down))
    c = _add(top, _mul(down, RIBBON_L / 2))
    u0, v0, u1, v1 = 0.0, 0.0, RIBBON_STRIP, 1.0
    # face +n: corners in box() order for the +axes[0] face are (+, -, -) (+, +, -) (+, +, +) (+, -, +) of (n, down, side)
    front = ((u0, v1), (u0, v0), (u1, v0), (u1, v1))
    m = box(c, (n, down, side), (0.0015, RIBBON_L / 2, RIBBON_W / 2), sw, uv_front=front, front_mat='ribbon')
    # the back face painted as well
    m.uv[1] = _fixed('ribbon', ((u1, v1), (u0, v1), (u0, v0), (u1, v0)))
    return m


def ribbon_path(points, side, outward, sw='red'):
    """A ribbon laid along points (skin, then hanging): thin segments, the text running on along it; `outward` turns
    each segment's face away from the skin."""
    m = Mesh()
    L = [0.0]
    for a, b in zip(points, points[1:]):
        L.append(L[-1] + math.sqrt(_dot(_sub(b, a), _sub(b, a))))
    total = L[-1]
    for k, (a, b) in enumerate(zip(points, points[1:])):
        d = _norm(_sub(b, a))
        n = _norm(_cross(side, d))
        if _dot(n, outward) < 0:
            n = _mul(n, -1)
        sd = _cross(d, n)
        v0, v1 = 1 - L[k] / total, 1 - L[k + 1] / total
        u0, u1 = 0.0, RIBBON_STRIP
        seg = box(_mul(_add(a, b), 0.5), (n, d, sd), (0.0015, (L[k + 1] - L[k]) / 2 + 0.001, RIBBON_W / 2), sw,
                  uv_front=((u0, v0), (u0, v1), (u1, v1), (u1, v0)), front_mat='ribbon')
        seg.uv[1] = _fixed('ribbon', ((u1, v0), (u0, v0), (u0, v1), (u1, v1)))
        m.merge(Mesh._reoriented(seg))
    return m


def gear_pin(p, axis, ribbon_len, length=0.10):
    """A lock pin through a link: dark shank, red knob, a ring off the knob, the streamer hanging from the ring."""
    m = Mesh()
    a, b = _sub(p, _mul(axis, length / 2)), _add(p, _mul(axis, length / 2))
    m.merge(cylinder(a, b, 0.0065, 'dark', seg=8))
    m.merge(cylinder(b, _add(b, _mul(axis, 0.018)), 0.013, 'redpaint', seg=10))
    rc = _add(_add(b, _mul(axis, 0.026)), (0.0, 0.0, -0.016))
    ring = [_add(rc, _add(_mul(axis, 0.013 * math.sin(t)), (0.0, 0.0, 0.013 * math.cos(t)))) for t in [i * 2 * math.pi / 12 for i in range(12)]]
    m.merge(tube(ring, 0.0022, 'alu', seg=5, closed=True))
    side = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.5 else (0.0, 1.0, 0.0)
    global RIBBON_L
    keep, RIBBON_L = RIBBON_L, ribbon_len
    m.merge(ribbon(_add(rc, (0.0, 0.0, -0.016)), (0.0, 0.0, -1.0), side))
    RIBBON_L = keep
    return m


def streamer(at, down=(0.0, 0.0, -1.0), side=(1.0, 0.0, 0.0)):
    """A pin (dark) with its ribbon."""
    m = Mesh()
    m.merge(bar(_add(at, _mul(side, -0.05)), _add(at, _mul(side, 0.05)), 0.012, 'dark'))
    m.merge(ribbon(_add(at, (0.0, 0.0, -0.01)), down, side))
    return m


def on_ground(m):
    """Local ground (z = 0) -> the start's ground plane."""
    return m.map(lambda p: (p[0], p[1], p[2] + ground_z(p[0])))


def placed(m, x, y, yaw_deg):
    a = math.radians(yaw_deg)
    c, s = math.cos(a), math.sin(a)
    return on_ground(m.map(lambda p: (x + c * p[0] - s * p[1], y + s * p[0] + c * p[1], p[2])))


# ---------------------------------------------------------------------------------------------- the items
def ladder():
    """Boarding ladder at the left cockpit sill: two round rails, yellow treads, a blue spreader foot, standoff pads on
    the chine, hooks over the sill."""
    m = Mesh()
    yt, zt = LADDER_TOP
    foot = {x: (x, LADDER_FOOT_Y, ground_z(x) + 0.03) for x in LADDER_X}
    top = {x: (x, yt, zt) for x in LADDER_X}
    for x in LADDER_X:
        m.merge(cylinder(foot[x], top[x], LADDER_RAIL_R, 'alu'))
        # blue band near the foot (as on the photos), hooks over the sill
        m.merge(cylinder(foot[x], _add(foot[x], _mul(_norm(_sub(top[x], foot[x])), 0.35)), LADDER_RAIL_R + 0.003, 'blue'))
        m.merge(tube([top[x], (x, yt - 0.08, zt + 0.06), (x, yt - 0.15, zt + 0.04), (x, yt - 0.16, zt - 0.04)], 0.012, 'dark'))
        # standoff pad against the chine (y 0.82 at z 0.35)
        f = (0.35 - foot[x][2]) / (zt - foot[x][2])
        p = _add(foot[x], _mul(_sub(top[x], foot[x]), f))
        m.merge(box(_add(p, (0.0, -0.035, 0.0)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.025, 0.02, 0.04), 'rubber'))
    # treads every LADDER_STEP along the rails, level
    L = math.hypot(LADDER_FOOT_Y - yt, zt - foot[LADDER_X[0]][2])
    k = 1
    while k * LADDER_STEP < L - 0.15:
        f = k * LADDER_STEP / L
        y = LADDER_FOOT_Y + (yt - LADDER_FOOT_Y) * f
        z = foot[LADDER_X[0]][2] + (zt - foot[LADDER_X[0]][2]) * f
        x0, x1 = LADDER_X
        m.merge(box(((x0 + x1) / 2, y, z), ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                    ((x1 - x0) / 2 - LADDER_RAIL_R, 0.055, 0.012), 'yellow'))
        k += 1
    # spreader foot: a blue bar along x with rubber pads, braces up to the rails
    xm = sum(LADDER_X) / 2
    fy = LADDER_FOOT_Y + 0.05
    ends = [(xm - 0.45, fy, ground_z(xm - 0.45) + 0.03), (xm + 0.45, fy, ground_z(xm + 0.45) + 0.03)]
    m.merge(bar(ends[0], ends[1], 0.04, 'blue'))
    for e in ends:
        m.merge(box(_add(e, (0, 0, -0.015)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.05, 0.06, 0.015), 'rubber'))
    for e, x in zip(ends, LADDER_X):
        p = _add(foot[x], _mul(_norm(_sub(top[x], foot[x])), 0.45))
        m.merge(bar(e, p, 0.025, 'blue'))
    return m


def ladder_motion():
    """(pivot, axis, keys [(p, dx, dy, dz, angle)]): turned outward about the foot line until flat, then carried."""
    yt, zt = LADDER_TOP
    zf = ground_z(sum(LADDER_X) / 2) + 0.03
    vy, vz = yt - LADDER_FOOT_Y, zt - zf
    # about +x: (y, z) -> (y c - z s, y s + z c); flat (z' = 0) with the top outward (y' > 0)
    ang = math.atan2(-vz, vy)
    if vy * math.cos(ang) - vz * math.sin(ang) < 0:
        ang += math.pi
    ang = (ang + math.pi) % (2 * math.pi) - math.pi
    pivot = (sum(LADDER_X) / 2, LADDER_FOOT_Y, zf)
    ax, ay = LADDER_AWAY
    way = [(0.0, 0, 0, 0, 0.0), (0.55, 0, 0, 0.02, ang), (1.0, ax, ay, 0.02, ang)]
    return pivot, (1.0, 0.0, 0.0), eased(way)


def _lip_x(y, z):
    a, b, c = LIP_PLANE
    return a + b * abs(y) + c * z


def _cover_corners(side):
    """The plug's face corners (IB, OB, OT, IT): the opening's corners, inset, COVER_RECESS behind the lip plane."""
    s = 1 if side == 'L' else -1
    yz = [(s * y, z) for _, y, z in INTAKE]
    cy, cz = sum(p[0] for p in yz) / 4, sum(p[1] for p in yz) / 4
    face = []
    for y, z in yz:
        d = math.hypot(cy - y, cz - z)
        y2, z2 = y + (cy - y) / d * COVER_INSET, z + (cz - z) / d * COVER_INSET
        face.append((_lip_x(y2, z2) - COVER_RECESS, y2, z2))
    c = _mul(_add(_add(face[0], face[1]), _add(face[2], face[3])), 0.25)
    return face, c


def _face_frame(face):
    """(normal out of the intake, 'up' along the face, 'side' IB -> OB) of a cover face."""
    n = _norm(_cross(_sub(face[2], face[0]), _sub(face[3], face[1])))
    if n[0] < 0:
        n = _mul(n, -1)
    up = _norm(_sub(_mul(_add(face[2], face[3]), 0.5), _mul(_add(face[0], face[1]), 0.5)))
    side = _norm(_sub(face[1], face[0]))
    return n, up, side


def handles(face, n, up, side, mat='black', across=(0.22, 0.78), along=(0.30, 0.70), stand=0.05):
    """Two webbing loops on a face (pulled by hand): across the face at `across`, from `along` low to high."""
    m = Mesh()
    lo = lambda t, a: _add(_add(face[0], _mul(_sub(face[1], face[0]), t)), _mul(_sub(_add(face[3], _mul(_sub(face[2], face[3]), t)),
                                                                                    _add(face[0], _mul(_sub(face[1], face[0]), t))), a))
    for t in across:
        a, b = lo(t, along[0]), lo(t, along[1])
        mid = _mul(_add(a, b), 0.5)
        pts = [a, _add(_add(a, _mul(n, stand * 0.7)), _mul(up, 0.03)), _add(mid, _mul(n, stand)),
               _add(_add(b, _mul(n, stand * 0.7)), _mul(up, -0.03)), b]
        for p, q in zip(pts, pts[1:]):
            d = _norm(_sub(q, p))
            L = math.sqrt(_dot(_sub(q, p), _sub(q, p)))
            m.merge(box(_mul(_add(p, q), 0.5), (d, side, _cross(d, side)), (L / 2 + 0.004, 0.019, 0.004), mat))
        # stitched end tabs on the face
        for e in (a, b):
            m.merge(box(_add(e, _mul(n, 0.003)), (side, up, n), (0.024, 0.03, 0.003), mat))
    return m


def pillow(m, face, back, out, front_mat, side_mat, fuv, bulge=0.025, grid=6):
    """A plug: the front (face corners in UV order, uv corners fuv) a padded fabric face bulging `bulge` along `out`
    in a grid, the back and the sides plain; one closed piece."""
    def bil(c, u, v):
        return _add(_add(_mul(c[0], (1 - u) * (1 - v)), _mul(c[1], u * (1 - v))), _add(_mul(c[2], u * v), _mul(c[3], (1 - u) * v)))
    vs, faces, uvs = [], [], []
    for j in range(grid + 1):
        for i in range(grid + 1):
            u, v = i / grid, j / grid
            b = bulge * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2)
            vs.append(_add(bil(face, u, v), _mul(out, b)))
    fu = lambda u, v: bil([tuple(x) + (0.0,) for x in fuv], u, v)[:2]
    for j in range(grid):
        for i in range(grid):
            a = j * (grid + 1) + i
            faces.append((a, a + 1, a + grid + 2, a + grid + 1))
            uvs.append(_fixed(front_mat, [fu(i / grid, j / grid), fu((i + 1) / grid, j / grid),
                                          fu((i + 1) / grid, (j + 1) / grid), fu(i / grid, (j + 1) / grid)]))
    nb = len(vs)
    vs += list(back)
    faces.append((nb, nb + 1, nb + 2, nb + 3))
    uvs.append(_flat(side_mat))
    ring = [j * (grid + 1) + i for i in range(grid + 1) for j in [0]] + \
           [j * (grid + 1) + grid for j in range(1, grid + 1)] + \
           [grid * (grid + 1) + i for i in range(grid - 1, -1, -1)] + \
           [j * (grid + 1) for j in range(grid - 1, 0, -1)]
    corner_k = [0, grid, 2 * grid, 3 * grid]          # ring indices of the four corners
    # the sides: each ring edge to the back edge of its side
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        side_i = k // grid
        faces.append((a, b, nb + (side_i + 1) % 4, nb + side_i) if (k + 1) % grid == 0 else (a, b, nb + side_i))
        uvs.append(_flat(side_mat))
    m.add(vs, faces, uvs)
    return m


def cover(side):
    """Intake plug: a cushion pushed into the duct, its face COVER_RECESS behind the lip (painted: REMOVE BEFORE
    FLIGHT, stitched border), two handles, a strap hanging from its lower edge."""
    face, _ = _cover_corners(side)
    n, up, sd = _face_frame(face)
    back = []
    cb = _mul(_add(_add(face[0], face[1]), _add(face[2], face[3])), 0.25)
    for p in face:
        q = _add(p, _mul(_norm(_sub(cb, p)), 0.02))
        back.append((q[0] - COVER_DEPTH, q[1], q[2]))
    # left: inboard on the viewer's left (seen from ahead); right: outboard on the left
    fuv = ((0, 0), (1, 0), (1, 1), (0, 1)) if side == 'L' else ((1, 0), (0, 0), (0, 1), (1, 1))
    m = Mesh()
    pillow(m, face, back, n, 'cover', 'red', fuv)
    m.merge(handles(face if side == 'L' else [face[1], face[0], face[3], face[2]], n, up,
                    sd if side == 'L' else _mul(sd, -1), stand=0.06))
    return m


def _cover_way(side):
    """(mesh, pivot, axis, ang, pull) of an intake plug: turned face up about axis by ang; pulled straight out along
    the duct by its handles (the face's normal: forward, outboard and down - in-game 2026-11-28 a pull along x alone,
    then the turn, read as lifting it up)."""
    face, c = _cover_corners(side)
    n, _, _ = _face_frame(face)
    axis = _cross(n, (0.0, 0.0, 1.0))
    ang = math.asin(min(1.0, math.sqrt(_dot(axis, axis))))
    if _dot(n, (0, 0, 1)) < 0:
        ang = math.pi - ang
    return cover(side), c, _norm(axis), ang, _mul(n, COVER_RECESS + COVER_DEPTH + 0.08)


def cover_motion(side):
    """(pivot, axis, keys): in its duct, then at once laid face up beside the tool cart (STOW)."""
    mesh, c, axis, ang, pull = _cover_way(side)
    return c, axis, stowed_at_once('Cover' + side, mesh, c, axis, ang)


def _lin(a, b, n):
    """numpy-free linspace (make_f22.py runs without numpy)."""
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def lathe_z(c, prof, sw, seg=20, smooth=True):
    """Body of revolution about a vertical axis at c: prof [(z above c, r)] bottom to top (convex), ends closed."""
    m = Mesh()
    rings = [[(c[0] + r * math.cos(2 * math.pi * k / seg), c[1] + r * math.sin(2 * math.pi * k / seg), c[2] + z)
              for k in range(seg)] for z, r in prof]
    vs = [p for r_ in rings for p in r_]
    faces, refs = [], []
    for i in range(len(prof) - 1):
        zc = c[2] + (prof[i][0] + prof[i + 1][0]) / 2
        for k in range(seg):
            a, b = i * seg, (i + 1) * seg
            faces.append((a + k, a + (k + 1) % seg, b + (k + 1) % seg, b + k))
            refs.append((c[0], c[1], zc))
    n_side = len(faces)
    faces += [tuple(range(seg))[::-1], tuple((len(prof) - 1) * seg + k for k in range(seg))]
    refs += [(c[0], c[1], c[2] + prof[0][0] + 0.01), (c[0], c[1], c[2] + prof[-1][0] - 0.01)]
    m.add(vs, faces, [_flat(sw)] * len(faces), [smooth] * n_side + [False, False], refs=refs)
    return m


def chocks():
    """Per wheel: two urethane chocks - a wedge toward the tyre with chamfered edges, a rope handle loop on the back -
    and the rope between them on the outboard side."""
    out = {}
    for key, (x, y, r, w) in WHEELS.items():
        m = Mesh()
        reach = math.sqrt(r * r - (r - CHOCK_H) ** 2) + CHOCK_GAP
        width = w + 0.14
        for sgn in (-1, 1):
            xn = x + sgn * reach                 # face toward the tyre
            xb = xn + sgn * CHOCK_L              # back
            ch = 0.015                           # chamfers
            prof = [(xn, 0.0), (xb, 0.0), (xb, CHOCK_H - ch), (xb - sgn * ch, CHOCK_H), (xn + sgn * 0.085, CHOCK_H),
                    (xn + sgn * 0.065, CHOCK_H - ch * 0.8)]
            n = len(prof)
            vs = []
            for yy, inset in ((y - width / 2, ch), (y - width / 2 + ch, 0.0), (y + width / 2 - ch, 0.0),
                              (y + width / 2, ch)):
                for px, pz in prof:
                    k = inset / ch if ch else 0
                    cx_ = (xn + xb) / 2
                    vs.append((px + (cx_ - px) * 0.06 * k, yy, pz * (1 - 0.06 * k) if pz > 0 else 0.0))
            faces = []
            for i in range(3):
                for j in range(n):
                    faces.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
            faces += [tuple(range(n)), tuple(3 * n + j for j in range(n))]
            m.add(vs, faces, [_flat('yellow', 4)] * len(faces))
            # rope handle loop on the back face
            loop = [(xb + sgn * (0.012 + 0.05 * math.sin(t)), y + 0.06 * math.cos(t), CHOCK_H * 0.62)
                    for t in [i * math.pi / 8 for i in range(9)]]
            m.merge(tube(loop, 0.007, 'black', seg=5))
        # rope on the outboard side (the nose wheel: its left), a little bowed, lying on the ground
        so = 1 if key in ('N', 'L') else -1
        yr = y + so * (width / 2 + 0.03)
        ends = [(x - reach - CHOCK_L * 0.5, y + so * width / 2, 0.08), (x + reach + CHOCK_L * 0.5, y + so * width / 2, 0.08)]
        path = [ends[0], (ends[0][0] + 0.05, yr, 0.012), (x, yr + so * 0.08, 0.012), (ends[1][0] - 0.05, yr, 0.012), ends[1]]
        m.merge(tube(path, 0.008, 'black', seg=6))
        out[key] = on_ground(m)
    return out


def extinguisher():
    """Wheeled 150 lb Halon extinguisher on its hand truck (local frame on the ground, facing +x): the cylinder with
    domed ends held by two straps, the valve with its lever, gauge and safety pin, the hose coiled on a hook with the
    nozzle in its clip, a tubular frame on two pneumatic wheels."""
    m = Mesh()
    R, z0, H = 0.17, 0.13, 0.85
    dome = [(z0 + R * 0.35 * (1 - math.cos(t)), R * math.sin(t)) for t in _lin(0.25, math.pi / 2, 5)]
    top = [(z0 + H - R * 0.35 * (1 - math.cos(t)), R * math.sin(t)) for t in _lin(math.pi / 2, 0.25, 5)]
    m.merge(lathe_z((0.0, 0.0, 0.0), dome + top, 'green', seg=24))
    zt = z0 + H
    m.merge(lathe_z((0.0, 0.0, zt - 0.01), [(0.0, 0.045), (0.05, 0.045), (0.06, 0.035), (0.10, 0.035)], 'alu', seg=12))
    m.merge(box((0.0, 0.0, zt + 0.12), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.05, 0.03, 0.03), 'alu'))     # valve body
    m.merge(bar((-0.02, 0.0, zt + 0.15), (0.16, 0.0, zt + 0.20), 0.02, 'dark'))                       # lever
    m.merge(cylinder((0.04, 0.03, zt + 0.12), (0.04, 0.05, zt + 0.12), 0.028, 'dark', seg=12))      # gauge
    m.merge(cylinder((0.04, 0.05, zt + 0.12), (0.04, 0.053, zt + 0.12), 0.022, 'alu', seg=12))
    ring = [(0.06 + 0.02 * math.cos(t), -0.035, zt + 0.13 + 0.02 * math.sin(t)) for t in [i * math.pi / 5 for i in range(10)]]
    m.merge(tube(ring, 0.003, 'yellow', seg=4, closed=True))                                          # safety pin ring
    for zs in (z0 + 0.22, z0 + H - 0.22):                                                             # straps
        band = [((R + 0.006) * math.cos(t), (R + 0.006) * math.sin(t), zs) for t in _lin(-2.3, 2.3, 12)]
        m.merge(tube(band, 0.006, 'dark', seg=4))
    for sy in (-1, 1):
        m.merge(wheel((-0.13, sy * 0.27, 0.20), sy, R=0.20, W=0.08, rim=0.10, seg=20))
        m.merge(tube([(0.10, sy * 0.19, 0.03), (-0.13, sy * 0.19, 0.18), (-0.20, sy * 0.19, 0.60), (-0.24, sy * 0.19, 1.12)],
                     0.016, 'dark', seg=8))
    m.merge(tube([(-0.24, 0.19, 1.12), (-0.27, 0.10, 1.16), (-0.27, -0.10, 1.16), (-0.24, -0.19, 1.12)], 0.016, 'dark', seg=8))
    m.merge(cylinder((-0.24, 0.12, 1.15), (-0.24, -0.12, 1.15), 0.022, 'black', seg=10))             # grip
    m.merge(tube([(0.10, 0.19, 0.03), (0.13, 0.0, 0.03), (0.10, -0.19, 0.03)], 0.016, 'dark', seg=8))   # toe plate
    m.merge(box((0.05, 0.0, 0.035), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.09, 0.18, 0.006), 'dark'))
    m.merge(cylinder((-0.13, -0.24, 0.20), (-0.13, 0.24, 0.20), 0.016, 'dark'))                      # axle
    # hose: from the valve over the top, coiled on a hook on the frame's side, the nozzle in a clip
    m.merge(bar((-0.20, R + 0.04, 0.70), (-0.20, R + 0.10, 0.70), 0.02, 'dark'))                      # hook
    coil = [(-0.12 + 0.11 * math.cos(a), R + 0.07 + 0.006 * math.sin(3 * a), 0.60 + 0.11 * math.sin(a))
            for a in [i * 2 * math.pi / 16 for i in range(16)]]
    m.merge(tube(coil, 0.017, 'hose', seg=7, closed=True))
    m.merge(tube([(0.05, 0.0, zt + 0.12), (0.10, 0.10, zt + 0.05), (0.02, R + 0.07, 0.78), (-0.12, R + 0.07, 0.71)],
                 0.017, 'hose', seg=7))
    m.merge(cylinder((0.05, R + 0.05, 0.30), (0.05, R + 0.05, 0.48), 0.024, 'black', seg=10))          # nozzle
    m.merge(cylinder((0.05, R + 0.05, 0.48), (0.05, R + 0.05, 0.53), 0.035, 'dark', seg=10))
    m.merge(box((0.0, R + 0.005, 0.62), ((0, 1, 0), (1, 0, 0), (0, 0, 1)), (0.004, 0.08, 0.10), 'green',
                uv_front=((1, 0), (0, 0), (0, 1), (1, 1)), front_mat='label'))         # label, read from outside
    return m


def caster(c, r=0.06):
    """Swivel caster under a cart corner: top plate, swivel, fork, wheel with hub."""
    m = Mesh()
    eye = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    zt = c[2]
    m.merge(box((c[0], c[1], zt - 0.004), eye, (0.045, 0.045, 0.004), 'dark'))
    m.merge(cylinder((c[0], c[1], zt - 0.008), (c[0], c[1], zt - 0.025), 0.03, 'alu', seg=10))
    for sy in (-1, 1):
        m.merge(box((c[0] - 0.02, c[1] + sy * 0.022, zt - 0.025 - r * 0.6), eye, (0.03, 0.003, r * 0.6), 'dark'))
    m.merge(cylinder((c[0] - 0.035, c[1] - 0.018, r), (c[0] - 0.035, c[1] + 0.018, r), r, 'rubber', seg=14))
    m.merge(cylinder((c[0] - 0.035, c[1] - 0.020, r), (c[0] - 0.035, c[1] + 0.020, r), r * 0.35, 'alu', seg=8))
    return m


def toolcart():
    """Composite tool kit cart: black cabinet with seven drawers on the long side (inset fronts, aluminium pulls),
    a lid on a piano hinge with a hasp, yellow corner guards, a tube handle at one end, four swivel casters."""
    m = Mesh()
    lx, ly, z0, z1 = 0.45, 0.30, 0.16, 0.92
    eye = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    m.merge(box((0.0, 0.0, (z0 + z1) / 2), eye, (lx, ly, (z1 - z0) / 2), 'tool'))
    m.merge(box((0.0, 0.0, z1 + 0.02), eye, (lx + 0.01, ly + 0.01, 0.02), 'tool'))                 # lid
    m.merge(cylinder((-lx + 0.02, -ly - 0.012, z1 + 0.002), (lx - 0.02, -ly - 0.012, z1 + 0.002), 0.008, 'alu', seg=6))
    m.merge(box((0.0, ly + 0.012, z1 - 0.01), eye, (0.03, 0.006, 0.035), 'alu'))                    # hasp
    heights = [0.07, 0.07, 0.08, 0.09, 0.10, 0.12, 0.14]
    z = z1 - 0.06
    for h in heights:
        zc = z - h / 2
        m.merge(box((0.0, ly + 0.004, zc), eye, (lx - 0.04, 0.006, h / 2 - 0.006), 'tool'))           # drawer front
        m.merge(bar((-lx * 0.55, ly + 0.024, zc + h * 0.15), (lx * 0.55, ly + 0.024, zc + h * 0.15), 0.012, 'alu'))
        for xs in (-lx * 0.55, lx * 0.55):
            m.merge(bar((xs, ly + 0.010, zc + h * 0.15), (xs, ly + 0.024, zc + h * 0.15), 0.010, 'alu'))
        z -= h
    for sx in (-1, 1):
        for sy in (-1, 1):
            for zz in (z1 - 0.04, z0 + 0.04):
                m.merge(box((sx * (lx - 0.01), sy * (ly - 0.01), zz), eye, (0.03, 0.03, 0.045), 'yellow'))
            m.merge(caster((sx * (lx - 0.07), sy * (ly - 0.07), z0)))
    m.merge(tube([(-lx, 0.22, z1 - 0.10), (-lx - 0.15, 0.22, z1 + 0.05), (-lx - 0.15, -0.22, z1 + 0.05), (-lx, -0.22, z1 - 0.10)],
                 0.012, 'alu'))
    m.merge(cylinder((-lx - 0.15, 0.16, z1 + 0.05), (-lx - 0.15, -0.16, z1 + 0.05), 0.018, 'black', seg=10))
    return m


# ---------------------------------------------------------------------------------------------- stage 4: new ramp items
# MJ-1C bomb lift truck ("jammer"), two missile stands with the rest of the internal load, the R-11 refueler. All on
# the fixed body with the props (shown with the ground set), the stand missiles with the trailer's (CLEAN load only:
# trailer + stands then hold the full internal load, 6 AIM-120C + 2 AIM-9X, waiting to be loaded).
MJ1_AT = (-0.5, 9.3, 0.0)                  # (1.0.1) left, outboard of the wing tip, the boom forward
# (2026-12-17 the MJ-1C was tried as a free body on four braked wheels, to stand on the real ramp: it spun and bounced
# without end - as a free box on spheres had rolled away in 0.9.3. Free bodies are out; all is drawn on the aircraft.)
TRAILER2_AT = (-7.0, -7.8, -30.0)          # (1.0.1) the second MHU-141 behind the right wing, mirrored
DECK_MSL_Y = (0.78, 0.50, 0.0, -0.50, -0.78)   # bare AIM-120 on the decks: one between the top rails' posts, two
                                               # each side (cradle pitch 0.28 m; the top missiles' fins pass over)
DECK_TOP, DECK_CRADLE = 0.77, 0.06        # the tread-plate decks' top, the low cradles' height
# the R-11 (1.0.1, the user's layout): cold (engines off: the crew's servicing, a cold refuel) across behind the tail,
# its left side - reel - toward the aircraft, its cab to the right; hot (an engine running at the call) on the right as
# before, clear of the intakes and the exhaust. One position latched at the call (ground_f22.configs F22RfHot).
R11_HOT = (-2.5, -13.6, 0.0)
R11_COLD = (-12.4, 0.25, -90.0)
R11_AT = R11_HOT


def text_plate(c, out, up, half_w, half_h, mat, v0=0.0, v1=1.0, t=0.002, u0=0.0, u1=1.0):
    """Thin plate at c facing `out`, its texture rectangle u0..u1 x v0..v1 read from outside (left to right)."""
    r = _cross(up, out)
    uv = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
    return box(c, (out, r, up), (t, half_w, half_h), PLATE_EDGE.get(mat, mat), uv_front=uv, front_mat=mat)


def diamond(c, out, half, front_mat, edge_mat):
    """Hazard placard: a square turned 45 deg facing `out`, the texture's inner diamond on it (text upright)."""
    up = (0.0, 0.0, 1.0)
    r = _cross(up, out)
    a1 = _norm(_add(r, up))
    a2 = _norm(_sub(up, r))
    uv = ((0.5, 0.0), (1.0, 0.5), (0.5, 1.0), (0.0, 0.5))      # corners: bottom, right, top, left
    return box(c, (out, a1, a2), (0.003, half, half), edge_mat, uv_front=uv, front_mat=front_mat)


def diamond_on(c, out, half, front_mat, onto, n=8):
    """Hazard placard as a decal following a curved skin: diamond() laid out on its plane at c, each vertex of an
    n x n grid moved by onto(point) onto the surface (just off it), one face sheet facing `out`. A flat plate on the
    R-11 tank's rounded side and dished head stood off it 13-40 mm at a corner (in-game 2026-12-10)."""
    up = (0.0, 0.0, 1.0)
    r = _cross(up, out)
    a1 = _norm(_add(r, up))
    a2 = _norm(_sub(up, r))
    vs, uv = [], []
    for i in range(n + 1):
        s = 2.0 * i / n - 1.0
        for j in range(n + 1):
            t = 2.0 * j / n - 1.0
            vs.append(onto(_add(c, _add(_mul(a1, s * half), _mul(a2, t * half)))))
            uv.append((0.5 + 0.25 * (s - t), 0.5 + 0.25 * (s + t)))      # corners: bottom, right, top, left as diamond()
    k = lambda i, j: i * (n + 1) + j
    faces = [(k(i, j), k(i + 1, j), k(i + 1, j + 1), k(i, j + 1)) for i in range(n) for j in range(n)]
    m = Mesh()
    m.add(vs, faces, [_fixed(front_mat, tuple(uv[q] for q in f)) for f in faces], True,
          refs=[_sub(c, out)] * len(faces))
    return m


PLATE_EDGE = {'mjtext': 'mjgrey', 'blacktext': 'tankblack', 'placard': 'redpaint', 'stencil': 'trailer'}


def ring_body(secs, mat, p=3.0, n=28, smooth=True):
    """Body along x of superellipse sections [(x, half width, half height, z centre)] (|y/W|^p + |z/H|^p = 1),
    flat end caps."""
    m = Mesh()
    rings = []
    for x, W, H, zc in secs:
        ring = []
        for k in range(n):
            a = 2 * math.pi * k / n
            ca, sa = math.cos(a), math.sin(a)
            ring.append((x, W * math.copysign(abs(ca) ** (2 / p), ca), zc + H * math.copysign(abs(sa) ** (2 / p), sa)))
        rings.append(ring)
    vs = [q for r_ in rings for q in r_]
    faces, refs = [], []
    for i in range(len(secs) - 1):
        ref = ((secs[i][0] + secs[i + 1][0]) / 2, 0.0, (secs[i][3] + secs[i + 1][3]) / 2)
        for k in range(n):
            a, b = i * n, (i + 1) * n
            faces.append((a + k, a + (k + 1) % n, b + (k + 1) % n, b + k))
            refs.append(ref)
    ns = len(faces)
    faces += [tuple(range(n)), tuple((len(secs) - 1) * n + k for k in range(n))]
    dx = 0.01 if secs[1][0] > secs[0][0] else -0.01
    refs += [(secs[0][0] + dx, 0.0, secs[0][3]), (secs[-1][0] - dx, 0.0, secs[-1][3])]
    m.add(vs, faces, [_flat(mat)] * len(faces), [smooth] * ns + [False, False], refs=refs)
    return m


def fillet(poly, radii, seg=4):
    """Convex polygon [(a, b)] with its corners rounded (a radius per corner, 0 = sharp): the points, and per edge (point
    i to i + 1) whether it lies on a rounding - smooth shaded, the straight sides flat."""
    n = len(poly)
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * n
    pts, flags = [], []
    for i, P in enumerate(poly):
        A, B = poly[i - 1], poly[(i + 1) % n]
        r = radii[i]
        if r <= 0:
            pts.append(tuple(P))
            flags.append(False)
            continue
        l1, l2 = math.hypot(A[0] - P[0], A[1] - P[1]), math.hypot(B[0] - P[0], B[1] - P[1])
        d1, d2 = ((A[0] - P[0]) / l1, (A[1] - P[1]) / l1), ((B[0] - P[0]) / l2, (B[1] - P[1]) / l2)
        half = math.acos(max(-1.0, min(1.0, d1[0] * d2[0] + d1[1] * d2[1]))) / 2
        dist = r / math.tan(half)
        if dist > 0.49 * min(l1, l2):                       # the rounding never eats a whole side
            dist = 0.49 * min(l1, l2)
            r = dist * math.tan(half)
        bx, by = d1[0] + d2[0], d1[1] + d2[1]
        bl = math.hypot(bx, by)
        C = (P[0] + bx / bl * r / math.sin(half), P[1] + by / bl * r / math.sin(half))
        a1 = math.atan2(P[1] + d1[1] * dist - C[1], P[0] + d1[0] * dist - C[0])
        a2 = math.atan2(P[1] + d2[1] * dist - C[1], P[0] + d2[0] * dist - C[0])
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        for k in range(seg + 1):
            a = a1 + da * k / seg
            pts.append((C[0] + r * math.cos(a), C[1] + r * math.sin(a)))
            flags.append(k < seg)
    return pts, flags


def rrect(a0, a1, b0, b1, r, seg=4):
    """Rounded rectangle a0..a1 x b0..b1, radii (a1 b0, a1 b1, a0 b1, a0 b0) or one: fillet()."""
    return fillet([(a1, b0), (a1, b1), (a0, b1), (a0, b0)], r, seg)


AXES = {'x': lambda s, a, b: (s, a, b), 'y': lambda s, a, b: (a, s, b), 'z': lambda s, a, b: (a, b, s)}


def loft(sections, mat, smooth=False, flags=None, axis='x', seg_smooth=None, caps=True, place=None):
    """Solid through convex sections [(s, [(a, b), ...])] (same point count) along an axis: 'x' (s, a, b) = (x, y, z),
    'y' (x, s, z), 'z' (x, y, s), or place(s, a, b) -> point. Side faces smooth where flags (per section edge, from
    fillet) or seg_smooth (per segment) or smooth say; flat end caps."""
    m = Mesh()
    place = place or AXES[axis]
    n = len(sections[0][1])
    vs = [place(s, a, b) for s, pts in sections for a, b in pts]
    cen = [place(s, sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n) for s, pts in sections]
    faces, refs, sm = [], [], []
    for i in range(len(sections) - 1):
        ref = _mul(_add(cen[i], cen[i + 1]), 0.5)
        for k in range(n):
            a, b = i * n, (i + 1) * n
            faces.append((a + k, a + (k + 1) % n, b + (k + 1) % n, b + k))
            refs.append(ref)
            sm.append(bool(smooth or (flags and flags[k]) or (seg_smooth and seg_smooth[i])))
    if caps:
        for j, nb in ((0, 1), (len(sections) - 1, len(sections) - 2)):
            faces.append(tuple(j * n + k for k in range(n)))
            refs.append(_add(cen[j], _mul(_sub(cen[nb], cen[j]), 0.02)))
            sm.append(False)
    m.add(vs, faces, [_flat(mat)] * len(faces), sm, refs=refs)
    return m


def prism(poly, radii, a0, a1, axis, mat, seg=4):
    """A rounded convex profile (fillet) extruded a0..a1 along the axis (see loft)."""
    pts, fl = fillet(poly, radii, seg)
    return loft([(a0, pts), (a1, pts)], mat, flags=fl, axis=axis)


def lathe(c, axis, prof, mat, seg=24, smooth=True, closed=False, ref=None, mats=None):
    """Body of revolution about the axis ('x', 'y', 'z') through c: prof [(a along the axis, r)], each band turned
    away from ref (a, r) swept round (default: the axis at the band's a); closed: the last point joins the first (a
    ring of any section); mats: a material per band."""
    m = Mesh()

    def P(a, r, t):
        u, w = r * math.cos(t), r * math.sin(t)
        if axis == 'x':
            return (c[0] + a, c[1] + u, c[2] + w)
        if axis == 'y':
            return (c[0] + u, c[1] + a, c[2] + w)
        return (c[0] + u, c[1] + w, c[2] + a)
    n = len(prof)
    vs = [P(a, r, 2 * math.pi * k / seg) for a, r in prof for k in range(seg)]
    faces, refs, uvs = [], [], []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(seg):
            faces.append((i * seg + k, i * seg + (k + 1) % seg, j * seg + (k + 1) % seg, j * seg + k))
            tm = 2 * math.pi * (k + 0.5) / seg
            refs.append(P((prof[i][0] + prof[j][0]) / 2, 0.0, tm) if ref is None else P(ref[0], ref[1], tm))
            uvs.append(_flat(mats[i] if mats else mat))
    m.add(vs, faces, uvs, smooth, refs=refs)
    return m


def holed_plate(org, U, V, length, top, bot, t, mat, holes=(), breaks=(), du=0.04, m_side=5):
    """Flat plate of thickness t on the plane org + u U + v V (unit, perpendicular), u 0..length, between bot(u) and
    top(u), with round through-holes [(u, v, r)]: a cell round each hole joined to the hole's ring by quads, the rest
    in strips (every du and at `breaks`), the hole walls and the outline's edges - real openings, not painted discs."""
    N = _norm(_cross(U, V))
    P = lambda u, v, s=0.0: _add(org, _add(_mul(U, u), _add(_mul(V, v), _mul(N, s * t / 2))))
    hs = sorted(holes)
    cells = []
    for i, (hu, hv, r) in enumerate(hs):
        lo, hi = hu - 1.5 * r, hu + 1.5 * r
        if i > 0:
            lo = max(lo, (hs[i - 1][0] + hs[i - 1][2] + hu - r) / 2)
        if i < len(hs) - 1:
            hi = min(hi, (hu + r + hs[i + 1][0] - hs[i + 1][2]) / 2)
        cells.append((max(lo, 0.0), min(hi, length), (hu, hv, r)))
    edges = [0.0] + [e for c in cells for e in c[:2]] + [length]
    vs, faces, refs = [], [], []

    def quad(pts, ref):
        i = len(vs)
        vs.extend(pts)
        faces.append(tuple(range(i, i + len(pts))))
        refs.append(ref)
    rim_bot, rim_top = set(), set()
    for ua, ub in zip(edges[0::2], edges[1::2]):           # plain strips
        if ub - ua < 1e-6:
            continue
        k = max(int(math.ceil((ub - ua) / du)), 1)
        us = sorted(set([ua + (ub - ua) * i / k for i in range(k + 1)] + [b for b in breaks if ua < b < ub]))
        for a, b in zip(us, us[1:]):
            mid = P((a + b) / 2, (top(a) + bot(a) + top(b) + bot(b)) / 4)
            for s in (1, -1):
                quad([P(a, bot(a), s), P(b, bot(b), s), P(b, top(b), s), P(a, top(a), s)], mid)
        rim_bot.update(us)
        rim_top.update(us)
    for lo, hi, (hu, hv, r) in cells:                        # holed cells
        m_ = m_side
        bd = [(lo + (hi - lo) * k / m_, None, 'b') for k in range(m_)] + [(hi, k / m_, 'r') for k in range(m_)] + \
             [(hi - (hi - lo) * k / m_, None, 't') for k in range(m_)] + [(lo, 1 - k / m_, 'l') for k in range(m_)]
        pts = []
        for u, f, side in bd:
            if side == 'b':
                pts.append((u, bot(u)))
            elif side == 't':
                pts.append((u, top(u)))
            else:
                pts.append((u, bot(u) + (top(u) - bot(u)) * f))
        rim_bot.update(u for u, _, sd in bd if sd == 'b')
        rim_bot.add(hi)
        rim_top.update(u for u, _, sd in bd if sd == 't')
        rim_top.add(lo)
        ang = [math.atan2(v - hv, u - hu) for u, v in pts]
        ring = [(hu + r * math.cos(a), hv + r * math.sin(a)) for a in ang]
        nb = len(pts)
        for i in range(nb):
            j = (i + 1) % nb
            mid = P((pts[i][0] + pts[j][0] + ring[i][0] + ring[j][0]) / 4, (pts[i][1] + pts[j][1] + ring[i][1] + ring[j][1]) / 4)
            for s in (1, -1):
                quad([P(*pts[i], s=s), P(*pts[j], s=s), P(*ring[j], s=s), P(*ring[i], s=s)], mid)
            am = math.atan2(ring[i][1] + ring[j][1] - 2 * hv, ring[i][0] + ring[j][0] - 2 * hu)
            quad([P(*ring[i], s=1), P(*ring[j], s=1), P(*ring[j], s=-1), P(*ring[i], s=-1)],
                 P(hu + 1.4 * r * math.cos(am), hv + 1.4 * r * math.sin(am)))
    for us, fn in ((sorted(rim_bot), bot), (sorted(rim_top), top)):      # outline edges
        for a, b in zip(us, us[1:]):
            um = (a + b) / 2
            quad([P(a, fn(a), 1), P(b, fn(b), 1), P(b, fn(b), -1), P(a, fn(a), -1)], P(um, (top(um) + bot(um)) / 2))
    for u, d in ((0.0, 1), (length, -1)):
        quad([P(u, bot(u), 1), P(u, top(u), 1), P(u, top(u), -1), P(u, bot(u), -1)],
             P(u + d * min(0.01, length / 4), (top(u) + bot(u)) / 2))
    m = Mesh()
    m.add(vs, faces, [_flat(mat)] * len(faces), False, refs=refs)
    return m


def interp(table, x):
    """Piecewise linear through [(x, y)] (held at the ends)."""
    if x <= table[0][0]:
        return table[0][1]
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return table[-1][1]


def truck_wheel(c, side, R=0.527, W=0.28, bead=0.29, rim_mat='odtruck', hub='front', holes=10, seg=32):
    """Wheel on an axle along y at c, its outer face toward side (+-1): the tyre (squared crown, tread on it, rounded
    shoulders, bulged sidewalls), the rim's lip and barrel, the dished disc set in with its hand holes, the hub: 'front'
    (dome cap, ten nuts), 'rear' (axle flange, studs), 'mj' (small hub, five nuts), 'inner' (inner dual: none)."""
    m = Mesh()
    s = side
    sec = [(-0.47, 0.0), (-0.50, 0.10), (-0.50, 0.42), (-0.485, 0.70), (-0.45, 0.88), (-0.40, 0.97), (-0.32, 1.0),
           (0.32, 1.0), (0.40, 0.97), (0.45, 0.88), (0.485, 0.70), (0.50, 0.42), (0.50, 0.10), (0.47, 0.0)]
    prof = [(f * W, bead + g * (R - bead)) for f, g in sec]
    m.merge(lathe(c, 'y', prof, 'rubber', seg, True, ref=(0.0, bead + 0.45 * (R - bead)),
                  mats=['rubber'] * 5 + ['tread_tyre'] * 3 + ['rubber'] * 5))
    o = 0.5 * W
    if hub == 'inner':
        m.merge(cylinder((c[0], c[1] - o, c[2]), (c[0], c[1] + o, c[2]), bead - 0.012, rim_mat, seg=seg))
        return m
    m.merge(lathe(c, 'y', [(s * (o - 0.02), bead - 0.015), (s * (o - 0.02), bead + 0.012), (s * (o + 0.004), bead + 0.012),
                           (s * (o + 0.004), bead - 0.015)], rim_mat, seg, True, closed=True,
                  ref=(s * (o - 0.008), bead - 0.001)))                                        # lip
    m.merge(lathe(c, 'y', [(-s * o, bead - 0.012), (s * (o - 0.02), bead - 0.012), (s * (o - 0.02), bead - 0.028),
                           (-s * o, bead - 0.028)], rim_mat, seg, True, closed=True, ref=(0.0, bead - 0.02)))   # barrel
    ad = s * (o - 0.06)
    Y = lambda a: (c[0], c[1] + a, c[2])
    rd = bead - 0.028
    m.merge(cylinder(Y(ad - s * 0.015), Y(ad), rd, rim_mat, seg=seg))                           # disc
    for k in range(holes):
        t = 2 * math.pi * (k + 0.5) / holes
        q = (c[0] + 0.66 * rd * math.cos(t), c[1] + ad, c[2] + 0.66 * rd * math.sin(t))
        m.merge(cylinder(q, (q[0], q[1] + s * 0.002, q[2]), 0.13 * rd, 'dark', seg=8))
    nuts = lambda n, rr, h, rn: [m.merge(cylinder((c[0] + rr * math.cos(2 * math.pi * k / n), c[1] + ad, c[2] + rr * math.sin(2 * math.pi * k / n)),
                                                  (c[0] + rr * math.cos(2 * math.pi * k / n), c[1] + ad + s * h, c[2] + rr * math.sin(2 * math.pi * k / n)),
                                                  rn, 'alu', seg=6)) for k in range(n)]
    if hub == 'front':
        m.merge(cylinder(Y(ad), Y(ad + s * 0.05), 0.125, 'tankblack', seg=20))
        m.merge(lathe(c, 'y', [(ad + s * 0.05, 0.10), (ad + s * 0.09, 0.088), (ad + s * 0.12, 0.055), (ad + s * 0.13, 0.015)],
                      'alu', 20))
        nuts(10, 0.165, 0.028, 0.014)
    elif hub == 'rear':
        m.merge(cylinder(Y(ad), Y(ad + s * 0.03), 0.17, 'tankblack', seg=20))
        m.merge(cylinder(Y(ad + s * 0.03), Y(ad + s * 0.075), 0.095, 'tankblack', seg=16))
        nuts(10, 0.145, 0.055, 0.013)
        nuts(8, 0.065, 0.085, 0.009)
    elif hub == 'mj':
        m.merge(cylinder(Y(ad), Y(ad + s * 0.035), 0.055, 'dark', seg=14))
        m.merge(cylinder(Y(ad + s * 0.035), Y(ad + s * 0.05), 0.028, 'alu', seg=10))
        nuts(5, 0.042, 0.025, 0.008)
    return m


def stencil(c, out, up, mat, key, cap):
    """Atlas text (ATLAS mat entry key) at c facing out, letters cap metres tall: a single face (a plate's 1 mm edges
    drew dark outlines round the painted text)."""
    u0, u1, v0, v1, capf = atlas_layout(mat)[key]
    h = cap / capf / 2
    w = h * (u1 - u0) / (v1 - v0)
    r = _cross(up, out)
    q = lambda a, b: _add(c, _add(_mul(r, a), _mul(up, b)))
    m = Mesh()
    m.add([q(-w, -h), q(w, -h), q(w, h), q(-w, h)], [(0, 1, 2, 3)], [_fixed(mat, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))],
          refs=[_sub(c, out)])
    return m


def arc_band(c, R0, R1, a0, a1, y0, y1, mat, n=12):
    """Arched band (part of a ring about an axis along y through c = (x, z)) between radii R0, R1 and angles a0..a1
    (from +x, counter-clockwise toward +z), y0..y1: a wheel arch liner, a fork bracket - convex pieces."""
    m = Mesh()
    for k in range(n):
        t0, t1 = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n
        q = [(c[0] + R0 * math.cos(t0), c[1] + R0 * math.sin(t0)), (c[0] + R1 * math.cos(t0), c[1] + R1 * math.sin(t0)),
             (c[0] + R1 * math.cos(t1), c[1] + R1 * math.sin(t1)), (c[0] + R0 * math.cos(t1), c[1] + R0 * math.sin(t1))]
        m.merge(loft([(y0, q), (y1, q)], mat, axis='y'))
    return m


def swept_strip(path, y0, y1, t, mat):
    """A bent sheet (mudguard): the polyline path [(x, z)] given thickness t toward its left (looking along it, from
    +y), y0..y1."""
    m = Mesh()
    for (ax, az), (bx, bz) in zip(path, path[1:]):
        L = math.hypot(bx - ax, bz - az)
        nx, nz = -(bz - az) / L * t, (bx - ax) / L * t
        m.merge(loft([(y0, [(ax, az), (bx, bz), (bx + nx, bz + nz), (ax + nx, az + nz)]),
                      (y1, [(ax, az), (bx, bz), (bx + nx, bz + nz), (ax + nx, az + nz)])], mat, axis='y'))
    return m


MJ_TOP = [(0.55, 0.80), (0.75, 0.755), (1.39, 0.775), (1.73, 0.82), (2.10, 0.83), (2.32, 0.83)]     # boom edges (x, z)
MJ_BOT = [(0.55, 0.35), (0.75, 0.37), (1.73, 0.53), (2.21, 0.63), (2.32, 0.67)]


def mj1():
    """MJ-1C munitions lift truck, measured off the Nellis side view ('J750', 3.4 mm a pixel from the seated loader's
    legs; MJ-1E and Yokota 'WL01' views for the rest), local frame: drive axle at x 0, the boom toward +x, 4.45 m long,
    1.2 m wide. Rear box (fuel tank, battery) with the seat on it and a grab rail, the open foot well with its tread
    floor, the housing - side panels with arches over the drive wheels, flat top deck with the steering wheel, lift
    lever, gauges and the work lamp, its front stepping down in two sloped cheeks round the boom's root; the lift arm
    of two cheek plates with real lightening holes, flanged edges, cross tubes and the hydraulic cylinder between them;
    the low chassis beams to the steered front wheels; the table: roll carriage, plate, sliding adapter plates, black
    cradles, hand cranks, hoses. Stencils from the photos."""
    m = Mesh()
    eye = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    B = lambda c, h, mat='mjgrey': m.merge(box(c, eye, h, mat))
    G = 'mjgrey'
    # rear box, its bumper, lights, rail, the plinth under it and the foot well
    m.merge(prism([(-1.51, 0.33), (-0.765, 0.33), (-0.765, 0.73), (-0.85, 1.03), (-1.51, 1.03)],
                  [0.01, 0.01, 0.03, 0.04, 0.08], -0.58, 0.58, 'y', G))
    B((-1.20, 0.0, 1.031), (0.004, 0.56, 0.002), 'dark')                                    # lid seam
    m.merge(cylinder((-1.49, -0.50, 1.035), (-1.49, 0.50, 1.035), 0.012, G, seg=8))         # lid hinge
    m.merge(tube([(-1.46, 0.46, 1.03), (-1.46, 0.46, 1.11), (-1.46, -0.46, 1.11), (-1.46, -0.46, 1.03)], 0.014, G, seg=8))
    B((-1.50, 0.0, 0.34), (0.05, 0.58, 0.10), 'dark')                                       # rear bumper
    for sy in (1, -1):
        m.merge(cylinder((-1.512, sy * 0.45, 0.86), (-1.522, sy * 0.45, 0.86), 0.035, 'redlens', seg=14))
        m.merge(cylinder((-1.512, sy * 0.45, 0.76), (-1.518, sy * 0.45, 0.76), 0.025, 'amber', seg=12))
        m.merge(prism([(-1.44, 0.42), (-0.84, 0.42), (-0.84, 0.95), (-1.44, 0.95)], 0.03, sy * 0.58, sy * 0.584, 'y', G))
        m.merge(box((-0.90, sy * 0.588, 0.68), eye, (0.012, 0.004, 0.035), 'alu'))         # latch
        m.merge(stencil((-0.98, sy * 0.5845, 0.875), (0, sy, 0), (0, 0, 1), 'mjtext', 'fuel', 0.02))
    m.merge(tube([(-1.57, 0.0, 0.30), (-1.62, 0.0, 0.30), (-1.62, 0.0, 0.36)], 0.02, 'dark', seg=8))       # pintle
    B((-0.90, 0.0, 0.235), (0.55, 0.55, 0.095))                                              # plinth
    B((-0.57, 0.0, 0.345), (0.19, 0.50, 0.015), 'tread')                                     # foot well floor
    # seat on the box
    m.merge(prism([(-1.20, 1.03), (-0.86, 1.03), (-0.86, 1.11), (-1.20, 1.11)], 0.03, -0.24, 0.24, 'y', 'black'))
    m.merge(prism([(-1.31, 1.08), (-1.21, 1.08), (-1.17, 1.46), (-1.27, 1.46)], 0.03, -0.23, 0.23, 'y', 'black'))
    for sy in (1, -1):
        m.merge(bar((-1.30, sy * 0.16, 1.03), (-1.26, sy * 0.16, 1.30), 0.025, 'dark'))
    # housing: rear wall, centre block, top deck, side panels with the wheel arches, arch liners, the cheeks
    B((-0.374, 0.0, 0.60), (0.01, 0.60, 0.45))
    for sy in (1, -1):
        m.merge(box((-0.39, sy * 0.12, 0.47), ((0.6, 0, 0.8), (0, 1, 0), (-0.8, 0, 0.6)), (0.006, 0.05, 0.07), 'dark'))  # pedals
    m.merge(prism([(-0.364, 0.15), (0.62, 0.15), (0.62, 0.50), (0.34, 0.98), (-0.364, 0.98)], [0.01, 0.01, 0.03, 0.04, 0.0],
                  -0.36, 0.36, 'y', G))
    m.merge(prism([(-0.384, 1.00), (0.34, 1.00), (0.34, 1.05), (-0.384, 1.05)], 0.012, -0.60, 0.60, 'y', G))
    m.merge(loft([(1.05, rrect(-0.30, 0.28, -0.50, 0.50, 0.04)[0]), (1.053, rrect(-0.30, 0.28, -0.50, 0.50, 0.04)[0])],
                 G, axis='z'))                                                               # top cover
    top = lambda x: 1.05 if x <= 0.34 else 1.05 - (x - 0.34) * (0.37 / 0.425)
    bot = lambda x: 0.265 + math.sqrt(max(0.32 ** 2 - x * x, 0.0)) if abs(x) <= 0.32 else 0.15
    for sy in (1, -1):
        m.merge(holed_plate((-0.384, sy * 0.59, 0.0), (1, 0, 0), (0, 0, 1), 1.149, lambda u: top(u - 0.384),
                            lambda u: bot(u - 0.384), 0.02, G, breaks=[0.384 - 0.3201, 0.384 - 0.32, 0.384 + 0.32,
                                                                       0.384 + 0.3201, 0.384 + 0.34], du=0.03))
        m.merge(arc_band((0.0, 0.265), 0.32, 0.335, 0.0, math.pi, sy * 0.36, sy * 0.585, 'dark', n=14))
        m.merge(prism([(0.34, 1.02), (0.765, 0.65), (0.765, 0.68), (0.34, 1.05)], 0.0, sy * 0.36, sy * 0.60, 'y', G))
        m.merge(prism([(0.34, 0.15), (0.765, 0.15), (0.765, 0.66), (0.34, 1.02)], 0.0, sy * 0.36, sy * 0.38, 'y', G))
        B((0.755, sy * 0.48, 0.405), (0.01, 0.12, 0.255))
        # hand pump door, black stripe, stencils
        m.merge(prism([(-0.36, 0.71), (-0.19, 0.71), (-0.19, 0.90), (-0.36, 0.90)], 0.02, sy * 0.60, sy * 0.603, 'y', G))
        m.merge(box((-0.205, sy * 0.606, 0.80), eye, (0.008, 0.004, 0.03), 'alu'))
        d = _norm((0.135, 0.0, -0.10))
        m.merge(box((0.65, sy * 0.601, 0.68), ((0, sy, 0), d, _cross((0, sy, 0), d)), (0.001, 0.095, 0.02), 'tankblack'))
        out = (0, sy, 0)
        for key, x, z, cap in (('j750', 0.19, 0.815, 0.11), ('nsn', 0.0, 0.665, 0.034), ('mj1c', 0.56, 0.515, 0.07),
                               ('pump', -0.09, 0.935, 0.022), ('tire', 0.30, 0.525, 0.012), ('lift', 0.60, 0.25, 0.024)):
            m.merge(stencil((x, sy * 0.6011, z), out, (0, 0, 1), 'mjtext', key, cap))
        m.merge(truck_wheel((0.0, sy * 0.49, 0.265), sy, R=0.265, W=0.18, bead=0.14, rim_mat=G, hub='mj', holes=0, seg=20))
    # vent slots on the centre slope, the work lamp, steering wheel, levers, gauges
    sd = _norm((0.28, 0.0, -0.48))
    sn = _cross(sd, (0, 1, 0))
    for sy in (1, -1):
        m.merge(box(_add((0.48, sy * 0.15, 0.74), _mul(sn, 0.002)), (sn, (0, 1, 0), sd), (0.002, 0.10, 0.07), 'dark'))
    m.merge(bar((0.02, 0.0, 1.05), (0.02, 0.0, 1.13), 0.03, 'dark'))
    m.merge(tube([(0.02, -0.09, 1.13), (0.02, -0.09, 1.20), (0.02, 0.09, 1.20), (0.02, 0.09, 1.13)], 0.008, 'dark', seg=6))
    m.merge(lathe((0.0, 0.0, 1.20), 'x', [(-0.05, 0.03), (-0.03, 0.065), (0.04, 0.078), (0.065, 0.078)], 'alu', 18))
    m.merge(cylinder((0.065, 0.0, 1.20), (0.07, 0.0, 1.20), 0.068, 'lamp', seg=18))
    cw, nw = (-0.31, 0.0, 1.13), _norm((-0.55, 0.0, 0.83))
    e1, e2 = (0.0, 1.0, 0.0), _cross(nw, (0.0, 1.0, 0.0))
    ring = [_add(cw, _add(_mul(e1, 0.16 * math.cos(t)), _mul(e2, 0.16 * math.sin(t)))) for t in _lin(0, 2 * math.pi, 25)[:-1]]
    m.merge(tube(ring, 0.013, 'black', seg=6, closed=True))
    for t in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6):
        m.merge(tube([cw, _add(cw, _add(_mul(e1, 0.15 * math.cos(t)), _mul(e2, 0.15 * math.sin(t))))], 0.008, 'dark', seg=5))
    m.merge(cylinder(_add(cw, _mul(nw, -0.02)), _add(cw, _mul(nw, 0.02)), 0.035, 'dark', seg=12))
    m.merge(cylinder(_add(cw, _mul(nw, -0.02)), _add(cw, _mul(nw, -0.20)), 0.022, 'dark', seg=10))
    for y, kn in ((0.20, 'black'), (0.27, 'redpaint')):
        m.merge(tube([(-0.25, y, 1.05), (-0.29, y + 0.02, 1.24)], 0.008, 'dark', seg=5))
        m.merge(lathe((-0.29, y + 0.02, 1.24), 'z', [(-0.02, 0.008), (-0.012, 0.02), (0.012, 0.02), (0.022, 0.006)], kn, 10))
    m.merge(box((-0.31, -0.22, 1.08), eye, (0.04, 0.11, 0.03), 'dark'))
    for k in range(3):
        m.merge(cylinder((-0.27, -0.29 + k * 0.07, 1.085), (-0.268, -0.29 + k * 0.07, 1.085), 0.022, 'lamp', seg=12))
    # chassis beams to the front wheels: box beams with holes, hub carriers, kingpins, arched brackets, cross tube
    for sy in (1, -1):
        m.merge(holed_plate((0.765, sy * 0.40, 0.0), (1, 0, 0), (0, 0, 1), 1.255, lambda u: 0.37 - 0.03 * u / 1.255,
                            lambda u: 0.17 + 0.05 * u / 1.255, 0.08, G, holes=[(0.10, 0.27, 0.045), (0.24, 0.27, 0.045),
                                                                              (0.80, 0.29, 0.03)]))
        m.merge(cylinder((2.02, sy * 0.44, 0.24), (2.02, sy * 0.455, 0.24), 0.12, G, seg=20))
        m.merge(cylinder((2.02, sy * 0.42, 0.13), (2.02, sy * 0.42, 0.37), 0.04, G, seg=12))
        m.merge(arc_band((2.02, 0.24), 0.27, 0.30, math.radians(25), math.radians(155), sy * 0.43, sy * 0.46, G, n=12))
        for k in range(4):
            t = 2 * math.pi * k / 4 + 0.4
            m.merge(cylinder((2.02 + 0.08 * math.cos(t), sy * 0.455, 0.24 + 0.08 * math.sin(t)),
                             (2.02 + 0.08 * math.cos(t), sy * 0.47, 0.24 + 0.08 * math.sin(t)), 0.012, 'alu', seg=6))
        m.merge(stencil((1.62, sy * 0.4405, 0.265), (0, sy, 0), (0, 0, 1), 'mjtext', 'tire', 0.014))
        m.merge(truck_wheel((2.02, sy * 0.535, 0.24), sy, R=0.24, W=0.15, bead=0.12, rim_mat=G, hub='mj', holes=0, seg=18))
    m.merge(cylinder((1.90, -0.36, 0.30), (1.90, 0.36, 0.30), 0.035, G, seg=10))
    B((0.82, 0.0, 0.215), (0.06, 0.36, 0.03))
    # lift arm: two cheek plates (converging, then parallel) with real lightening holes, flanges, cross tubes
    tz, bz = lambda x: interp(MJ_TOP, x), lambda x: interp(MJ_BOT, x)
    segs = [((0.55, 0.30), (1.62, 0.22), [(0.80, 0.565, 0.065), (1.00, 0.59, 0.08), (1.22, 0.625, 0.08), (1.43, 0.64, 0.07)]),
            ((1.62, 0.22), (2.32, 0.22), [(1.70, 0.665, 0.04), (1.95, 0.70, 0.035), (2.13, 0.725, 0.03)])]
    ply = lambda x: 0.30 + (0.22 - 0.30) * min(max((x - 0.55) / 1.07, 0.0), 1.0)
    for sy in (1, -1):
        for (xa, ya), (xb, yb), holes in segs:
            ux, uy = xb - xa, sy * (yb - ya)
            L = math.hypot(ux, uy)
            U = (ux / L, uy / L, 0.0)
            xu = lambda u, xa=xa, U=U: xa + u * U[0]
            m.merge(holed_plate((xa, sy * ya, 0.0), U, (0, 0, 1), L, lambda u, xu=xu: tz(xu(u)), lambda u, xu=xu: bz(xu(u)),
                                0.02, G, holes=[((x - xa) / U[0], z, r) for x, z, r in holes], du=0.05))
        xs = [0.55, 0.75, 1.0, 1.39, 1.62, 1.73, 2.10, 2.32]
        for xa, xb in zip(xs, xs[1:]):
            for fz, dz in ((tz, -0.006), (bz, 0.006)):
                a = (xa, sy * (ply(xa) - 0.03), fz(xa) + dz)
                b = (xb, sy * (ply(xb) - 0.03), fz(xb) + dz)
                m.merge(bar(a, b, 0.05, G, h=0.012))
        m.merge(cylinder((0.62, sy * 0.30, 0.55), (0.62, sy * 0.345, 0.55), 0.04, 'alu', seg=12))      # root pivot
        U0 = _norm((1.07, -sy * 0.08, 0.0))
        out = _mul((-U0[1], U0[0], 0.0), sy)
        m.merge(stencil(_add((0.97, sy * ply(0.97), 0.735), _mul(out, 0.0115)), out, (0, 0, 1), 'mjtext', 'cap', 0.022))
    for x, z in ((0.62, 0.55), (1.10, 0.63), (1.55, 0.69), (2.24, 0.76)):
        w = ply(x) - 0.012
        m.merge(cylinder((x, -w, z), (x, w, z), 0.035, G, seg=10))
    a, b = (0.82, 0.0, 0.26), (1.36, 0.0, 0.585)                                                  # lift cylinder
    d = _norm(_sub(b, a))
    mid = _add(a, _mul(d, 0.36))
    m.merge(cylinder(a, mid, 0.055, 'dark', seg=14))
    m.merge(cylinder(_add(mid, _mul(d, -0.03)), b, 0.026, 'alu', seg=10))
    for p in (a, b):
        m.merge(cylinder((p[0], -0.045, p[2]), (p[0], 0.045, p[2]), 0.03, 'dark', seg=10))
    for sy in (1, -1):                                                                             # hoses
        m.merge(tube([(0.62, sy * 0.20, 0.80), (1.2, sy * 0.15, 0.81), (1.7, sy * 0.13, 0.85), (2.02, sy * 0.12, 0.86)],
                     0.011, 'black', seg=6))
    m.merge(tube([(2.04 + 0.012 * k, 0.15 + 0.045 * math.cos(k * 0.6), 0.80 + 0.045 * math.sin(k * 0.6)) for k in range(32)],
                 0.009, 'black', seg=5))
    m.merge(box((2.07, -0.16, 0.86), eye, (0.045, 0.05, 0.025), 'alu'))
    for k in range(4):
        m.merge(cylinder((2.04 + k * 0.02, -0.12, 0.86), (2.04 + k * 0.02, -0.09, 0.86), 0.007, 'blue', seg=8))
    # table: carriage on its roll pivot, the plate, side rails, sliding adapter plates, cradles, stops, cranks, lamp
    B((2.175, 0.0, 0.77), (0.205, 0.18, 0.07))
    m.merge(cylinder((1.95, 0.0, 0.78), (2.42, 0.0, 0.78), 0.05, 'alu', seg=14))
    m.merge(loft([(0.84, rrect(1.95, 2.95, -0.30, 0.30, 0.03)[0]), (0.875, rrect(1.95, 2.95, -0.30, 0.30, 0.03)[0])],
                 G, axis='z'))
    B((2.45, 0.0, 0.8755), (0.40, 0.17, 0.001), 'dark')
    for sy in (1, -1):
        B((2.45, sy * 0.265, 0.888), (0.48, 0.025, 0.013))
    for xc, hx in ((2.36, 0.16), (2.74, 0.16)):
        B((xc, 0.0, 0.881), (hx, 0.22, 0.006))
        for bx in (-1, 1):
            for by in (-1, 1):
                m.merge(cylinder((xc + bx * (hx - 0.03), by * 0.19, 0.887), (xc + bx * (hx - 0.03), by * 0.19, 0.894), 0.01,
                                 'alu', seg=6))
    for xc, hx in ((2.425, 0.095), (2.76, 0.11)):
        B((xc, 0.0, 0.912), (hx, 0.17, 0.025), 'tankblack')
        for sy in (1, -1):
            m.merge(box((xc, sy * 0.08, 0.945), ((1, 0, 0), (0, math.cos(0.35), sy * math.sin(0.35)),
                                                  (0, -sy * math.sin(0.35), math.cos(0.35))), (hx - 0.01, 0.07, 0.008), 'rubber'))
    for xs_ in (1.975, 2.925):
        B((xs_, 0.0, 0.90), (0.015, 0.28, 0.025))
    for sy in (1, -1):
        cc = (2.62, sy * 0.34, 0.80)
        m.merge(cylinder((2.62, sy * 0.30, 0.80), cc, 0.012, 'alu', seg=8))
        rr = [(2.62 + 0.06 * math.cos(t), sy * 0.345, 0.80 + 0.06 * math.sin(t)) for t in _lin(0, 2 * math.pi, 17)[:-1]]
        m.merge(tube(rr, 0.006, 'alu', seg=5, closed=True))
        m.merge(cylinder((2.68, sy * 0.345, 0.80), (2.68, sy * 0.38, 0.80), 0.01, 'black', seg=8))
    m.merge(cylinder((2.88, 0.22, 0.84), (2.88, 0.22, 0.77), 0.03, 'alu', seg=12))
    m.merge(cylinder((2.88, 0.22, 0.77), (2.88, 0.22, 0.765), 0.026, 'lamp', seg=12))
    return m


def tank_body():
    """The R-11 tank: rounded-rectangle shell (superellipse p 4) mapped by its own UVs onto the stencilled map
    (r11tank), dished heads - the rear one on its own stencilled map (r11rear) - and rolled rims at the joints."""
    T = TANK
    W, H, zc = T['W'], T['H'], T['zc']
    ring, _, _ = tank_ring(T['seg'])
    seg = T['seg']
    m = Mesh()
    x0, x1 = T['x0'], T['x1']
    vs = [(x, y, z) for x in (x0, x1) for _, y, z, _ in ring[:-1]]
    faces, uvs, refs = [], [], []
    cen = ((x0 + x1) / 2, 0.0, zc)
    for k in range(seg):
        j = (k + 1) % seg
        faces.append((k, seg + k, seg + j, j))
        v0, v1 = ring[k][3], ring[k + 1][3]
        uvs.append(_fixed('r11tank', ((0.0, v0), (1.0, v0), (1.0, v1), (0.0, v1))))
        refs.append(cen)
    m.add(vs, faces, uvs, True, refs=refs)
    for xe, d, mat in ((x0, -1, 'r11rear'), (x1, 1, 'tankod')):
        pts, rings = [], []
        for s, dx in TANK_DISH:
            rings.append(len(pts))
            pts += [(xe + d * dx, s * y, zc + s * (z - zc)) for _, y, z, _ in ring[:-1]]
        ci = len(pts)
        pts.append((xe + d * TANK_DISH_C, 0.0, zc))
        fs = []
        for r0, r1 in zip(rings, rings[1:]):
            for k in range(seg):
                fs.append((r0 + k, r0 + (k + 1) % seg, r1 + (k + 1) % seg, r1 + k))
        for k in range(seg):
            fs.append((rings[-1] + k, rings[-1] + (k + 1) % seg, ci))
        if mat == 'r11rear':
            uv = lambda p: ((W - p[1]) / (2 * W), (p[2] - zc + H) / (2 * H))
            fu = [_fixed(mat, tuple(uv(pts[i]) for i in f)) for f in fs]
        else:
            fu = [_flat(mat)] * len(fs)
        m.add(pts, fs, fu, True, refs=[(xe - d * 0.5, 0.0, zc)] * len(fs))
        rim = [(xe, 1.008 * y, zc + 1.008 * (z - zc)) for _, y, z, _ in ring[:-1:2]]
        m.merge(tube(rim, 0.014, 'tankod', seg=6, closed=True))
    return m


def head_dx(y, z):
    """How far the dished head bulges at (y, z)."""
    T = TANK
    s = ((abs(y) / T['W']) ** T['p'] + (abs(z - T['zc']) / T['H']) ** T['p']) ** (1 / T['p'])
    table = sorted([(sc, dx) for sc, dx in TANK_DISH] + [(0.0, TANK_DISH_C)])
    return interp(table, s)


def tank_top_z(y):
    T = TANK
    return T['zc'] + T['H'] * max(1 - (abs(y) / T['W']) ** T['p'], 0.0) ** (1 / T['p'])


def r11(stowed=True):
    """R-11 refueler (A/S32R-11, International 7400 6x4) measured off the side view (0.0109 m a pixel from the 11R22.5
    tyre; the cab after the 7400 kit photos), local frame, front toward +x, 12.6 x 2.48 x 2.6 m: the cab - rounded
    box, raked one-piece windshield, ribbed roof with marker lamps, door and quarter windows in black gaskets, door
    seams and handles, west coast mirrors, antenna; the tilting hood with its raised panel and side vents, the grille of
    vertical bars with the badge, fenders over the front wheels with the headlamp pairs, black bumper and tow hooks,
    steps and the battery box on the left, the diesel tank on the right; frame, springs, axles and drive line under it;
    the pump compartment - louvred top bands, roll-up door shut on the right, open on the left (control panel and
    gauges, meter, pipes and valves, pump, hose reel); the 6000 gal tank (texture-mapped stencils) with dished heads,
    manholes, folded and raised handrails, the rear ladder, 1863 placards; cabinets, extinguishers, the filter vessel,
    tandem axles with duals, mudguards, mud flaps, the rear box and bumper with lamps."""
    m = Mesh()
    eye = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    B = lambda c, h, mat='odtruck': m.merge(box(c, eye, h, mat))
    OD, BK = 'odtruck', 'tankblack'
    # ---- frame, running gear
    for sy in (1, -1):
        B((-0.10, sy * 0.45, 0.92), (6.20, 0.04, 0.14), BK)
    for x in (5.90, 4.00, 1.00, -2.00, -3.11, -4.60, -6.20):
        B((x, 0.0, 0.92), (0.04, 0.41, 0.10), BK)
    B((5.29, 0.0, 0.47), (0.05, 0.85, 0.07), BK)                                           # front axle
    m.merge(cylinder((5.05, -0.85, 0.50), (5.05, 0.85, 0.50), 0.02, BK, seg=8))           # tie rod
    for sy in (1, -1):
        for k in range(4):                                                                   # leaf springs
            arc = [(5.29 + (0.64 - 0.1 * k) * math.sin(t), sy * 0.45, 0.60 + 0.025 * k + 0.16 * (1 - math.cos(t)) * (1 - 0.1 * k))
                   for t in _lin(-1.0, 1.0, 7)]
            for a, b in zip(arc, arc[1:]):
                m.merge(bar(a, b, 0.08, BK, h=0.022))
        m.merge(cylinder((5.62, sy * 0.52, 0.86), (5.48, sy * 0.56, 0.52), 0.03, BK, seg=8))
    B((5.15, 0.0, 0.80), (0.75, 0.36, 0.22), 'dark')                                         # engine sump, gearbox
    B((3.90, 0.0, 0.76), (0.45, 0.22, 0.14), 'dark')
    m.merge(cylinder((3.45, 0.0, 0.72), (-2.20, 0.0, 0.58), 0.05, 'dark', seg=10))
    m.merge(cylinder((-2.55, 0.0, 0.56), (-3.70, 0.0, 0.56), 0.05, 'dark', seg=10))
    for xa in (-2.37, -3.85):
        m.merge(cylinder((xa, -0.95, 0.527), (xa, 0.95, 0.527), 0.08, BK, seg=12))
        m.merge(lathe((xa, 0.0, 0.527), 'x', [(-0.26, 0.05), (-0.16, 0.19), (0.04, 0.24), (0.15, 0.18), (0.22, 0.07)], BK, 16))
    for sy in (1, -1):
        m.merge(bar((-2.37, sy * 0.45, 0.66), (-3.85, sy * 0.45, 0.66), 0.10, BK, h=0.10))
        B((-3.11, sy * 0.45, 0.76), (0.13, 0.05, 0.12), BK)
    # wheels: singles in front, duals on the tandem
    for sy in (1, -1):
        m.merge(truck_wheel((5.29, sy * 1.04, 0.527), sy, rim_mat=OD, hub='front', seg=24))
        for xa in (-2.37, -3.85):
            m.merge(truck_wheel((xa, sy * 1.10, 0.527), sy, rim_mat=OD, hub='rear', seg=24))
            m.merge(truck_wheel((xa, sy * 0.79, 0.527), -sy, rim_mat=OD, hub='inner', holes=0, seg=18))
    # ---- cab: rounded box (sections up the height), raked windshield, the roof rounded over
    cab = [(1.10, 3.52, 4.62, 1.02, 0.10), (1.94, 3.52, 4.62, 1.02, 0.10), (1.97, 3.52, 4.60, 1.01, 0.10),
           (2.40, 3.53, 4.33, 0.98, 0.10), (2.46, 3.55, 4.29, 0.965, 0.12), (2.50, 3.58, 4.24, 0.935, 0.10),
           (2.525, 3.63, 4.17, 0.88, 0.07)]
    secs = [(z, rrect(x0, x1, -w, w, r)[0]) for z, x0, x1, w, r in cab]
    m.merge(loft(secs, OD, flags=rrect(0, 1, 0, 1, 0.1)[1], axis='z', seg_smooth=[False, False, False, False, True, True]))
    xf = lambda z: 4.60 - (z - 1.97) * (0.27 / 0.43)                      # windshield plane
    wz = lambda z: 1.01 - (z - 1.97) * (0.03 / 0.43)                      # upper side planes
    nwx, nwz = 0.847, 0.532
    shield = lambda pts, s0, s1, mat: m.merge(loft([(s0, pts), (s1, pts)], mat,
                                                   place=lambda s, a, b: (xf(b) + nwx * s, a, b + nwz * s)))
    shield(fillet([(0.84, 2.005), (0.84, 2.385), (-0.84, 2.385), (-0.84, 2.005)], 0.06)[0], 0.0, 0.005, 'rubber')
    shield(fillet([(0.81, 2.02), (0.81, 2.37), (-0.81, 2.37), (-0.81, 2.02)], 0.05)[0], 0.0, 0.008, 'glass')
    for k in (-1, 1):                                                       # wipers
        m.merge(bar((xf(2.02) + 0.02, k * 0.15, 2.03), (xf(2.25) + 0.02, k * 0.45, 2.25), 0.012, BK))
    for sy in (1, -1):
        side = lambda pts, s0, s1, mat, sy=sy: m.merge(loft([(s0, pts), (s1, pts)], mat,
                                                            place=lambda s, a, b: (a, sy * (wz(b) + s), b)))
        side(fillet([(3.78, 2.005), (4.45, 2.005), (4.22, 2.375), (3.78, 2.375)], 0.04)[0], 0.0, 0.005, 'rubber')
        side(fillet([(3.80, 2.02), (4.42, 2.02), (4.21, 2.36), (3.80, 2.36)], 0.035)[0], 0.0, 0.008, 'glass')
        side(fillet([(4.18, 2.02), (4.205, 2.02), (4.205, 2.36), (4.18, 2.36)], 0.0)[0], 0.0, 0.010, 'rubber')
        side(fillet([(3.63, 2.005), (3.735, 2.005), (3.735, 2.375), (3.63, 2.375)], 0.03)[0], 0.0, 0.005, 'rubber')
        side(fillet([(3.645, 2.02), (3.72, 2.02), (3.72, 2.36), (3.645, 2.36)], 0.025)[0], 0.0, 0.008, 'glass')
        y = sy * 1.0205
        B((3.76, y, 1.56), (0.003, 0.002, 0.40), 'dark')                    # door seams, handle, hinges, grab handle
        B((4.165, y, 1.17), (0.405, 0.002, 0.003), 'dark')
        B((4.57, y, 1.56), (0.003, 0.002, 0.39), 'dark')
        m.merge(box((3.86, sy * 1.03, 1.86), eye, (0.06, 0.012, 0.014), 'alu'))
        for zh in (1.30, 1.80):
            m.merge(box((4.56, sy * 1.026, zh), eye, (0.03, 0.008, 0.04), OD))
        m.merge(tube([(3.66, sy * 1.02, 1.30), (3.66, sy * 1.07, 1.32), (3.66, sy * 1.07, 1.92), (3.66, sy * 1.02, 1.94)],
                     0.013, 'alu', seg=6))
        # west coast mirror on two arms, the convex spot mirror under it
        for z0 in (2.32, 1.98):
            m.merge(tube([(4.36, sy * 1.0, z0), (4.40, sy * 1.18, z0 + 0.02), (4.42, sy * 1.30, z0 + 0.02)], 0.011, BK, seg=6))
        m.merge(prism([(4.40, 1.98), (4.46, 1.98), (4.46, 2.40), (4.40, 2.40)], 0.02, sy * 1.21, sy * 1.42, 'y', BK))
        m.merge(prism([(4.395, 2.00), (4.40, 2.00), (4.40, 2.38), (4.395, 2.38)], 0.0, sy * 1.225, sy * 1.405, 'y', 'glass'))
        m.merge(lathe((4.43, sy * 1.31, 1.90), 'x', [(0.03, 0.002), (0.02, 0.06), (-0.02, 0.07), (-0.03, 0.05)], BK, 16))
        # steps (left: battery box) / diesel tank (right)
        if sy > 0:
            B((4.00, 1.03, 0.80), (0.38, 0.15, 0.26), BK)
            for zt, yo in ((0.56, 1.13), (1.065, 1.03)):
                B((4.00, yo, zt), (0.34, 0.10, 0.012), 'tread')
        else:
            m.merge(lathe((4.00, -0.88, 0.78), 'x', [(-0.45, 0.24), (-0.44, 0.29), (-0.40, 0.30), (0.40, 0.30), (0.44, 0.29),
                                                       (0.45, 0.24)], BK, 24))
            m.merge(cylinder((-0.45 + 4.0, -0.88, 0.78), (-0.452 + 4.0, -0.88, 0.78), 0.24, BK, seg=24))
            m.merge(cylinder((0.45 + 4.0, -0.88, 0.78), (0.452 + 4.0, -0.88, 0.78), 0.24, BK, seg=24))
            for xs in (3.75, 4.25):
                band = [(xs, -0.88 + 0.305 * math.cos(t), 0.78 + 0.305 * math.sin(t)) for t in _lin(0, 2 * math.pi, 25)[:-1]]
                m.merge(tube(band, 0.008, 'alu', seg=5, closed=True))
            m.merge(cylinder((4.25, -0.75, 1.06), (4.25, -0.75, 1.10), 0.045, 'alu', seg=12))
            m.merge(stencil((4.00, -1.181, 0.80), (0, -1, 0), (0, 0, 1), 'blacktext', 'diesel', 0.035))
            B((4.00, -1.13, 0.48), (0.34, 0.10, 0.012), 'tread')
    for k in range(9):                                                      # roof ribs, marker lamps, antenna
        B((3.90, -0.64 + k * 0.16, 2.531), (0.24, 0.018, 0.006))
    for k in range(5):
        B((4.17, -0.32 + k * 0.16, 2.535), (0.025, 0.03, 0.012), 'amber')
    m.merge(cylinder((3.75, -0.70, 2.52), (3.75, -0.70, 2.56), 0.02, BK, seg=8))
    m.merge(cylinder((3.75, -0.70, 2.56), (3.75, -0.70, 3.35), 0.004, BK, seg=5))
    B((4.595, 0.0, 1.88), (0.05, 0.96, 0.08))                               # cowl
    # ---- hood, raised panel, side vents; grille and badge
    hood = [(4.58, 1.88, 0.53, 0.60), (5.00, 1.87, 0.53, 0.60), (5.60, 1.82, 0.52, 0.595), (6.00, 1.77, 0.50, 0.585),
            (6.12, 1.735, 0.48, 0.575), (6.18, 1.69, 0.45, 0.56)]
    hs = [(x, fillet([(wb, 1.00), (wt, zt), (-wt, zt), (-wb, 1.00)], [0, 0.09, 0.09, 0])[0]) for x, zt, wt, wb in hood]
    m.merge(loft(hs, OD, flags=fillet([(1, 0), (1, 1), (0, 1), (0, 0)], [0, 0.09, 0.09, 0])[1],
                 seg_smooth=[False, False, False, True, True]))
    hz = lambda x: interp([(h[0], h[1]) for h in hood], x)
    m.merge(loft([(x, [(w, hz(x) - 0.006), (w - 0.025, hz(x) + 0.008), (-w + 0.025, hz(x) + 0.008), (-w, hz(x) - 0.006)])
                  for x, w in ((4.90, 0.40), (5.85, 0.27))], OD))
    for sy in (1, -1):
        B((4.82, sy * 0.562, 1.53), (0.12, 0.004, 0.075), BK)
        for k in range(4):
            B((4.82, sy * 0.567, 1.475 + k * 0.037), (0.11, 0.006, 0.007))
    B((6.185, 0.0, 1.355), (0.004, 0.42, 0.29), BK)
    for zz in (1.655, 1.05):
        B((6.195, 0.0, zz), (0.014, 0.44, 0.02))
    for sy in (1, -1):
        B((6.195, sy * 0.43, 1.355), (0.014, 0.02, 0.32))
    for k in range(11):
        B((6.20, -0.40 + k * 0.08, 1.355), (0.018, 0.011, 0.28))
    m.merge(box((6.215, 0.0, 1.615), ((1, 0, 0), (0, 0.7071, 0.7071), (0, -0.7071, 0.7071)), (0.006, 0.035, 0.035), 'alu'))
    # ---- fenders over the front wheels, headlamps, bumper
    xs = sorted(set([4.58 + 0.10 * k for k in range(16)] + [4.69, 5.89, 6.04, 6.10, 6.14]))
    ztop = [(4.58, 1.28), (4.75, 1.33), (5.0, 1.37), (5.30, 1.385), (5.65, 1.375), (5.90, 1.34), (6.04, 1.29),
            (6.12, 1.22), (6.14, 1.18)]
    zb = lambda x: 0.527 + math.sqrt(max(0.36 - (x - 5.29) ** 2, 0.0))
    for sy in (1, -1):
        yo, yi = sy * 1.22, sy * 0.50
        rad = [0.02, 0.17, 0.03, 0.005]
        secs = [(x, fillet([(yo, zb(x)), (yo, interp(ztop, x)), (yi, interp(ztop, x)), (yi, zb(x))], rad)[0]) for x in xs]
        fl = list(fillet([(1, 0), (1, 1), (0, 1), (0, 0)], rad)[1])
        fl[9] = fl[19] = True                                                  # the crown and the arch: curved along x
        m.merge(loft(secs, OD, flags=fl))
        m.merge(prism([(sy * 0.68, 0.98), (sy * 1.08, 0.98), (sy * 1.08, 1.15), (sy * 0.68, 1.15)], 0.03, 6.14, 6.145, 'x', BK))
        for yl in (0.78, 0.98):
            m.merge(cylinder((6.145, sy * yl, 1.065), (6.16, sy * yl, 1.065), 0.07, 'alu', seg=18))
            m.merge(cylinder((6.16, sy * yl, 1.065), (6.163, sy * yl, 1.065), 0.06, 'lamp', seg=18))
        B((6.09, sy * 1.217, 1.06), (0.04, 0.004, 0.03), 'amber')
        # tow hook under the bumper: a block bolted to the frame horn, the forged hook's shank forward out of it and
        # bent up at the front, the throat open upward ahead of the bumper face (a bar bent round, 2026-12-10)
        B((6.27, sy * 0.55, 0.485), (0.06, 0.04, 0.035), BK)
        hook = [(6.22, sy * 0.55, 0.46)] + [(6.40 + 0.055 * math.cos(f), sy * 0.55, 0.515 + 0.055 * math.sin(f))
                                           for f in [math.radians(-90 + 110 * k / 8) for k in range(9)]]
        hook.append((hook[-1][0] - 0.004, sy * 0.55, hook[-1][2] + 0.02))
        m.merge(tube(hook, 0.019, BK, seg=10))
    m.merge(prism([(6.20, 0.52), (6.34, 0.52), (6.34, 0.86), (6.20, 0.86)], 0.03, -1.20, 1.20, 'y', BK))
    # ---- pump compartment
    x0, x1, zb_, zt = 1.99, 3.49, 0.40, 2.62
    xc, hx = (x0 + x1) / 2, (x1 - x0) / 2
    B((xc, 0.0, zt - 0.02), (hx, 1.22, 0.02))
    for xw in (x0 + 0.02, x1 - 0.02):
        B((xw, 0.0, (zb_ + zt) / 2), (0.02, 1.22, (zt - zb_) / 2))
    B((xc, 0.0, zb_ + 0.03), (hx - 0.03, 1.20, 0.03), 'tread')
    for xp in (x0 + 0.05, x1 - 0.05):
        for sy in (1, -1):
            B((xp, sy * 1.19, (zb_ + zt) / 2), (0.035, 0.035, (zt - zb_) / 2))
    for sy in (1, -1):
        B((xc, sy * 1.205, 2.40), (hx - 0.07, 0.01, 0.16), BK)              # louvre bands
        for k in range(34):
            B((x0 + 0.10 + k * 0.0394, sy * 1.215, 2.40), (0.006, 0.012, 0.15))
        for zz in (2.235, 2.565):
            B((xc, sy * 1.215, zz), (hx - 0.06, 0.015, 0.015))
        for xg in (x0 + 0.08, x1 - 0.08):
            B((xg, sy * 1.21, 1.36), (0.015, 0.02, 0.86), 'alu')               # door guides
    B((xc, -1.195, 1.36), (hx - 0.08, 0.006, 0.86), 'dark')                    # right: the roll-up door shut
    for k in range(42):
        B((xc, -1.205, 0.54 + k * 0.04), (hx - 0.09, 0.008, 0.017))
    B((xc, -1.215, 0.51), (hx - 0.09, 0.012, 0.02), 'alu')
    m.merge(tube([(xc - 0.12, -1.225, 0.52), (xc - 0.12, -1.26, 0.53), (xc + 0.12, -1.26, 0.53), (xc + 0.12, -1.225, 0.52)],
                 0.01, 'alu', seg=6))
    # left: open bay - drum box of the rolled door, partition, control panel with gauges, meter, pipes, valves, pump, reel
    B((xc, 1.10, 2.13), (hx - 0.08, 0.10, 0.08))
    B((xc, 0.20, 1.36), (hx - 0.06, 0.01, 0.92))
    B((2.70, 0.80, 1.54), (0.30, 0.02, 0.24), 'alu')
    for gx, gz, gr in ((2.52, 1.64, 0.06), (2.72, 1.64, 0.06), (2.90, 1.66, 0.035), (2.50, 1.44, 0.035), (2.62, 1.44, 0.035),
                       (2.74, 1.44, 0.035)):
        m.merge(cylinder((gx, 0.82, gz), (gx, 0.85, gz), gr + 0.008, 'dark', seg=16))
        m.merge(cylinder((gx, 0.85, gz), (gx, 0.853, gz), gr, 'lamp', seg=16))
    for k in range(5):
        B((2.86 + k * 0.03, 0.83, 1.42), (0.006, 0.012, 0.015), 'black')
    B((3.12, 0.80, 1.56), (0.12, 0.10, 0.15), 'mjgrey')
    B((3.12, 0.903, 1.60), (0.07, 0.002, 0.03), 'glass')
    for xp in (2.15, 3.30):
        m.merge(tube([(xp, 0.72, 0.46), (xp, 0.72, 1.98), (xp + (0.10 if xp < 3 else -0.10), 0.72, 2.06)], 0.05, 'dark', seg=10))
        m.merge(cylinder((xp, 0.66, 1.05), (xp, 0.78, 1.05), 0.075, 'dark', seg=12))
        m.merge(bar((xp, 0.80, 1.05), (xp + 0.18, 0.86, 1.05), 0.02, 'yellow'))
    m.merge(tube([(2.25, 0.72, 2.06), (3.20, 0.72, 2.06)], 0.05, 'dark', seg=10))
    m.merge(cylinder((2.40, 0.40, 0.72), (2.40, 0.70, 0.72), 0.16, 'dark', seg=16))
    m.merge(cylinder((2.75, 0.62, 0.84), (2.75, 0.99, 0.84), 0.22, 'hose', seg=24))      # hose reel: wraps, open flanges
    for rr in (0.08, 0.115, 0.15, 0.185, 0.215):
        ring_ = [(2.75 + rr * math.cos(t), 0.99, 0.84 + rr * math.sin(t)) for t in _lin(0, 2 * math.pi, 21)[:-1]]
        m.merge(tube(ring_, 0.017, 'hose', seg=4, closed=True))
    for yy in (0.60, 1.01):
        m.merge(lathe((2.75, 0.0, 0.84), 'y', [(yy - 0.008, 0.29), (yy - 0.008, 0.33), (yy + 0.008, 0.33), (yy + 0.008, 0.29)],
                      'alu', 20, closed=True, ref=(yy, 0.31)))
        for k in range(4):
            t = math.pi / 4 + k * math.pi / 2
            m.merge(bar((2.75 + 0.05 * math.cos(t), yy, 0.84 + 0.05 * math.sin(t)),
                        (2.75 + 0.30 * math.cos(t), yy, 0.84 + 0.30 * math.sin(t)), 0.022, 'alu'))
    m.merge(cylinder((2.75, 0.55, 0.84), (2.75, 1.05, 0.84), 0.04, 'alu', seg=10))
    if stowed:                       # (1.0 refuel: its own part - r11_stowed - hidden while the hose runs to the aircraft)
        m.merge(r11_stowed())
    m.merge(tube([(2.15, 0.60, 1.25), (2.60, 0.60, 1.25), (2.60, 0.60, 1.10), (3.30, 0.60, 1.10)], 0.035, 'alu', seg=10))
    m.merge(lathe((3.30, 0.42, 1.30), 'z', [(-0.30, 0.10), (-0.26, 0.14), (0.26, 0.14), (0.30, 0.10)], 'dark', 16))     # filter
    for zf in (1.10, 1.55):
        m.merge(cylinder((3.18, 0.42, zf), (3.42, 0.42, zf), 0.03, 'alu', seg=10))
    B((xc, 0.90, 2.04), (0.08, 0.04, 0.02), 'lamp')
    # ---- tank and its fittings
    m.merge(tank_body())
    T = TANK
    for sy in (1, -1):
        B((-2.15, sy * 0.45, 1.09), (4.15, 0.05, 0.03), BK)                                   # subframe
        side_y = lambda z: T['W'] * max(1 - (abs(z - T['zc']) / T['H']) ** T['p'], 0) ** (1 / T['p'])
        m.merge(diamond_on((1.58, sy * side_y(2.0), 2.0), (0, sy, 0), 0.135, 'placard',
                           (lambda sy_: lambda p: (p[0], sy_ * (side_y(p[2]) + 0.002), p[2]))(sy)))
        for xr in [1.4 - 1.1 * k for k in range(7)]:                                          # folded rails, hinges
            m.merge(box((xr, sy * 0.92, tank_top_z(0.92) + 0.015), eye, (0.03, 0.025, 0.02), BK))
        m.merge(tube([(1.45, sy * 0.92, tank_top_z(0.92) + 0.035), (-5.25, sy * 0.92, tank_top_z(0.92) + 0.035)], 0.018,
                     'alu', seg=6))
        zt_ = tank_top_z(0.85)
        m.merge(tube([(-5.40, sy * 0.85, zt_), (-5.40, sy * 0.85, zt_ + 0.42), (-6.05, sy * 0.85, zt_ + 0.42),
                      (-6.05, sy * 0.85, zt_)], 0.02, 'alu', seg=6))
        m.merge(box((-1.11, sy * 1.10, 1.03), eye, (0.03, 0.04, 0.02), 'redpaint'))               # emergency shut off
        m.merge(cylinder((-1.11, sy * 1.06, 1.06), (-1.11, sy * 1.06, 1.11), 0.008, BK, seg=6))
    for xm in (0.90, -1.60, -4.10):
        m.merge(lathe((xm, 0.0, tank_top_z(0.0) - 0.01), 'z', [(0.0, 0.30), (0.05, 0.30), (0.07, 0.27), (0.10, 0.18), (0.11, 0.05)],
                      BK, 20))
        m.merge(cylinder((xm + 0.20, 0.0, tank_top_z(0.0) + 0.05), (xm + 0.20, 0.0, tank_top_z(0.0) + 0.13), 0.03, BK, seg=10))
    dy, dz = 0.85, 2.15
    m.merge(diamond_on((T['x0'] - head_dx(dy, dz), dy, dz), (-1, 0, 0), 0.12, 'placard',
                       lambda p: (T['x0'] - head_dx(p[1], p[2]) - 0.002, p[1], p[2])))
    xl = T['x0'] - TANK_DISH_C - 0.08                                                           # rear ladder
    zt_ = tank_top_z(0.46)
    for yy in (0.30, 0.62):
        m.merge(tube([(xl, yy, 0.93), (xl, yy, zt_ - 0.05), (xl + 0.10, yy, zt_ + 0.06), (T['x0'] + 0.25, yy, zt_ + 0.06),
                      (T['x0'] + 0.30, yy, zt_ - 0.01)], 0.02, 'alu', seg=6))
        for zs in (1.55, 2.15):
            m.merge(tube([(xl, yy, zs), (T['x0'] - head_dx(yy, zs) + 0.01, yy, zs)], 0.012, 'alu', seg=5))
    for k in range(6):
        m.merge(cylinder((xl, 0.30, 1.10 + k * 0.24), (xl, 0.62, 1.10 + k * 0.24), 0.016, 'alu', seg=6))
    # ---- under the tank: cabinets, extinguishers, filter vessel, hose tray, mudguards, flaps, rear box and bumper
    for sy in (1, -1):
        B((1.37, sy * 0.99, 0.83), (0.57, 0.21, 0.27))
        y = sy * 1.2005
        for c, h in (((1.37, y, 1.07), (0.52, 0.002, 0.003)), ((1.37, y, 0.59), (0.52, 0.002, 0.003)),
                     ((0.85, y, 0.83), (0.003, 0.002, 0.24)), ((1.89, y, 0.83), (0.003, 0.002, 0.24))):
            B(c, h, 'dark')
        m.merge(box((1.75, sy * 1.21, 0.95), eye, (0.012, 0.01, 0.045), 'alu'))
        m.merge(box((1.75, sy * 1.225, 0.93), eye, (0.045, 0.006, 0.01), 'alu'))
        m.merge(cylinder((0.90, sy * 1.205, 1.085), (1.84, sy * 1.205, 1.085), 0.008, 'alu', seg=6))
        ex = (0.62, sy * 1.10, 0.0)
        m.merge(lathe(ex, 'z', [(0.60, 0.04), (0.62, 0.08), (0.65, 0.085), (1.00, 0.085), (1.04, 0.07), (1.07, 0.03)],
                      'redpaint', 18))
        m.merge(box((0.62, sy * 1.10, 1.09), eye, (0.03, 0.015, 0.02), BK))
        m.merge(bar((0.60, sy * 1.10, 1.11), (0.70, sy * 1.10, 1.12), 0.012, BK))
        m.merge(tube([(0.65, sy * 1.12, 1.08), (0.70, sy * 1.17, 0.95), (0.69, sy * 1.17, 0.72)], 0.009, BK, seg=6))
        for zs in (0.72, 0.95):
            band = [(0.62 + 0.09 * math.cos(t), sy * 1.10 + 0.09 * math.sin(t), zs) for t in _lin(0, 2 * math.pi, 17)[:-1]]
            m.merge(tube(band, 0.006, 'dark', seg=4, closed=True))
        B((0.62, sy * 0.99, 0.84), (0.05, 0.03, 0.20), BK)
        guard = [(-1.72, 0.62), (-1.76, 0.86), (-1.86, 1.00), (-2.02, 1.07), (-2.20, 1.085), (-4.02, 1.085), (-4.20, 1.07),
                 (-4.36, 1.00), (-4.46, 0.86), (-4.50, 0.62)]
        m.merge(swept_strip(guard, sy * 0.70, sy * 1.27, -0.008, OD))
        for xr in (-2.4, -3.1, -3.8):
            m.merge(box((xr, sy * 1.272, 1.065), eye, (0.10, 0.002, 0.012), 'lamp'))
            m.merge(bar((xr, sy * 0.49, 1.00), (xr, sy * 0.80, 1.08), 0.03, BK))
        B((-4.62, sy * 0.98, 0.62), (0.008, 0.25, 0.32), 'rubber')
        m.merge(stencil((-4.629, sy * 0.98, 0.48), (-1, 0, 0), (0, 0, 1), 'blacktext', 'kovatch', 0.04))
        for yl, mat in ((1.0, 'redlens'), (0.82, 'amber'), (0.64, 'lamp')):
            m.merge(cylinder((-6.41, sy * yl, 0.82), (-6.42, sy * yl, 0.82), 0.045, mat, seg=14))
    vessel = ring_body([(-0.27, 0.12, 0.12, 0.0), (-0.30, 0.25, 0.25, 0.0), (-0.35, 0.30, 0.30, 0.0), (-1.25, 0.30, 0.30, 0.0),
                        (-1.30, 0.25, 0.25, 0.0), (-1.33, 0.12, 0.12, 0.0)], OD, p=2.0, n=24)
    m.merge(vessel.map(lambda p: (p[0], p[1] + 0.86, p[2] + 0.79)))
    for xs_ in (-0.55, -1.05):
        band = [(xs_, 0.86 + 0.305 * math.cos(t), 0.79 + 0.305 * math.sin(t)) for t in _lin(0, 2 * math.pi, 25)[:-1]]
        m.merge(tube(band, 0.008, 'dark', seg=4, closed=True))
    m.merge(cylinder((-0.80, 0.86, 1.09), (-0.80, 0.86, 1.13), 0.04, 'dark', seg=10))
    B((-0.85, -0.95, 0.90), (0.65, 0.22, 0.15))
    m.merge(tube([(0.40, -0.80, 0.98), (-1.60, -0.80, 0.98)], 0.04, 'dark', seg=8))
    B((-5.45, 0.0, 0.92), (0.75, 0.70, 0.18))
    m.merge(prism([(-6.40, 0.68), (-6.28, 0.68), (-6.28, 0.92), (-6.40, 0.92)], 0.02, -1.22, 1.22, 'y', BK))
    return m


def r11_stowed():
    """The R-11's refuelling hose end and nozzle hanging from the reel (local frame, as r11())."""
    m = Mesh()
    m.merge(tube([(2.75, 1.0, 0.84 + 0.215), (2.90, 1.10, 0.95), (3.05, 1.12, 0.62), (3.05, 1.12, 0.50)], 0.022, 'hose', seg=6))
    m.merge(lathe((3.05, 1.12, 0.50), 'z', [(-0.10, 0.02), (-0.08, 0.035), (0.0, 0.035), (0.02, 0.025)], 'alu', 12))   # nozzle
    return m


# ---------------------------------------------------------------------------------------------- refuelling (1.0)
# Ground refuelling from the R-11 (refuel_f22: ICP OTHR -> REFUEL). A second set - the R-11, extinguisher, tool cart,
# chocks - drawn on the aircraft (on the parking brake it stands as on the ramp, on the plane the aircraft's wheels stand
# on), shown from the call until the brake is released; at the start's own spot the ramp's set stands in.
# The hose from the reel along the ramp to the single-point receptacle; the ground wire from the right main gear to the
# truck. The receptacle: in the main gear well (a video the user found, 2026-12-11: the nozzle locked up in the well by
# the strut, the hose coming in from outboard under the wing) - the right one, the truck stands on the right; its exact
# place is not public. The well measured by Blender rays (2026-12-11): outboard of the wheel, x -0.8 .. 0, y -1.8 ..
# -2.2, ceiling z ~+0.35 (the tyre's outer face y -1.75, the inboard door hangs at y ~-1.15)
SPR = (-0.35, -1.95, 0.30)                 # the receptacle in the well's ceiling (the nozzle hangs below it)
RF_HOSE_R = 0.042                          # a 2.5 in refuelling hose, ~8.4 cm over its cover (0.032 until 1.0.1)
WIRE_CLIP = (-0.462, -1.775, -1.266)       # the ground wire's clamp: the right main wheel's axle end, outboard
WIRE_REEL = (3.55, 1.22, 0.60)             # its reel on the R-11 (local frame), at the pump compartment's front: the wire
                                           # runs on the hose's forward side, clear of the intake plugs laid at x -0.55


def _r11_world(p, at=R11_HOT):
    """A point of the R-11's local frame where it stands (at, as placed())."""
    x, y, yaw = at
    a = math.radians(yaw)
    c, s = math.cos(a), math.sin(a)
    wx = x + c * p[0] - s * p[1]
    return (wx, y + s * p[0] + c * p[1], p[2] + ground_z(wx))


def refuel_hose(cold=False):
    """From the reel down to the ramp, along it in an easy curve to under the receptacle, up to the nozzle locked on
    it: a single-point nozzle - body, collar and the two handles. cold: from the truck behind the tail (R11_COLD)."""
    g = lambda x, y: ground_z(x) + RF_HOSE_R + hose_lift(x, y)
    rx, ry, rz = _r11_world((2.75, 1.0, 0.84 + 0.215), R11_COLD if cold else R11_HOT)
    px, py, pz = SPR
    if cold:
        # (off the reel toward the aircraft - the truck's left is +x here - down to the ramp, forward along it outboard
        # of the right nozzle and wheel, under the stabilator)
        run = [(rx + 0.25, ry - 0.10, rz - 0.15), (rx + 0.55, ry - 0.15, g(rx + 0.55, ry) + 0.25),
               (rx + 1.0, ry - 0.20, g(rx + 1.0, ry)), (-8.5, -2.75, g(-8.5, -2.75)), (-5.5, -2.80, g(-5.5, -2.8)),
               (-3.0, -2.70, g(-3.0, -2.7)), (-1.4, -2.55, g(-1.4, -2.55))]
    else:
        # (on the ramp under the right wing - the stations' tanks hang 0.7 m and more above it)
        run = [(rx + 0.10, ry + 0.25, rz - 0.15), (rx + 0.15, ry + 0.55, g(rx, ry + 0.55) + 0.25),
               (rx + 0.20, ry + 1.0, g(rx, ry + 1.0)),
               (0.30, -9.0, g(0.30, -9.0)), (0.20, -6.0, g(0.20, -6.0)), (0.05, -4.0, g(0.05, -4.0)),
               (-0.15, -2.9, g(-0.15, -2.9))]
    # (then up into the well 0.2 m outboard of the tyre, in a sag as a heavy hose hangs from the nozzle)
    ctrl = [(rx, ry, rz)] + run + [
            (px + 0.05, py - 0.45, g(px, py - 0.45) + 0.04), (px + 0.03, py - 0.15, g(px, py - 0.15) + 0.35),
            (px + 0.01, py - 0.04, -0.60),
            (px, py, -0.10), (px, py, pz - 0.20)]
    m = tube(_catmull(ctrl), RF_HOSE_R, 'hose', seg=8)
    m.merge(lathe((px, py, pz), 'z', [(-0.21, 0.040), (-0.17, 0.052), (-0.07, 0.052), (-0.05, 0.062), (-0.01, 0.062),
                                      (0.0, 0.045)], 'alu', 16))
    for sy in (1, -1):                                                   # the nozzle's handles
        m.merge(bar((px - 0.03, py + sy * 0.06, pz - 0.12), (px - 0.03, py + sy * 0.15, pz - 0.12), 0.024, 'dark'))
    return m


def ground_wire(cold=False):
    """The static ground wire: a clamp on the right main gear, down to the ramp and along it to its reel on the R-11
    (cold: the truck behind the tail). On the hoses' compromise plane (hose_lift), 6 mm over it."""
    g = lambda x, y=-2.0: ground_z(x) + 0.006 + hose_lift(x, y) - HOSE_LIFT_NEAR
    cx, cy, cz = WIRE_CLIP
    wx, wy, wz = _r11_world(WIRE_REEL, R11_COLD if cold else R11_HOT)
    if cold:
        # (down from the axle end, aft and out under the hose's riser, then aft outboard of the hose to the truck)
        ctrl = [(cx, cy, cz), (cx - 0.02, cy - 0.06, cz - 0.15), (cx - 0.05, cy - 0.15, g(cx) + 0.10),
                (cx - 0.30, cy - 0.19, g(cx)), (-1.2, -3.3, g(-1.2, -3.3)), (-6.0, -3.4, g(-6.0, -3.4)),
                (wx + 0.60, wy, g(wx + 0.6, wy)), (wx + 0.08, wy, wz - 0.25), (wx, wy, wz)]
    else:
        # (down from the axle end, forward along the tyre's outboard side - past the hose's riser, which is up in the
        # air there - then out along x ~1.2 to the truck; outboard of the chocks' rope, which lies at y ~-1.85)
        ctrl = [(cx, cy, cz), (cx + 0.02, cy - 0.06, cz - 0.15), (cx + 0.05, cy - 0.15, g(cx) + 0.10),
                (cx + 0.30, cy - 0.19, g(cx)), (0.40, -2.00, g(0.4)), (0.95, -2.15, g(0.95)), (1.15, -3.2, g(1.15, -3.2)),
                (1.20, -8.0, g(1.2, -8.0)), (wx, wy + 0.60, g(wx, wy)), (wx, wy + 0.08, wz - 0.25), (wx, wy, wz)]
    m = tube(_catmull(ctrl), 0.004, 'redrubber', seg=5)
    m.merge(box((cx, cy - 0.012, cz), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.02, 0.012, 0.03), 'redpaint'))    # the clamp
    m.merge(cylinder((wx, wy - 0.03, wz), (wx, wy + 0.03, wz), 0.07, 'redpaint', seg=12))                 # its reel
    return m


def hose_coil(top_z):
    """The unplugged hose, three turns on the cart's top."""
    m = Mesh()
    cx, cy = COIL_AT
    for k in range(3):
        ring = [(cx + (0.24 - 0.04 * k) * math.cos(a), cy + (0.24 - 0.04 * k) * math.sin(a), top_z + 0.025 + 0.04 * k)
                for a in [i * 2 * math.pi / 16 for i in range(16)]]
        m.merge(tube(ring, 0.02, 'hose', seg=6, closed=True))
    return m


def surface_lock(xf, xa, y, top, bot_f, bot_a, half=LOCK_HALF_SPAN):
    """Gust lock across a surface's side gap: a red plate on the upper skin and one on the lower skin (each on a thin
    black rubber pad), joined by a blade through the gap; two clamp knobs on top, the streamer from the lower plate's
    aft edge."""
    m = Mesh()
    yy = (0.0, 1.0, 0.0)
    xm, half_c = (xf + xa) / 2, abs(xf - xa) / 2
    m.merge(box((xm, y, top + LOCK_PAD / 2), ((1, 0, 0), yy, (0, 0, 1)), (half_c, half, LOCK_PAD / 2), 'rubber'))
    m.merge(box((xm, y, top + LOCK_PAD + LOCK_T / 2), ((1, 0, 0), yy, (0, 0, 1)), (half_c, half, LOCK_T / 2), 'redpaint'))
    u = _norm((xf - xa, 0.0, bot_f - bot_a))
    w = _cross(u, yy)                   # up, square to the lower skin
    mid = (xm, y, (bot_f + bot_a) / 2)
    m.merge(box(_add(mid, _mul(w, -LOCK_PAD / 2)), (u, yy, w), (half_c, half, LOCK_PAD / 2), 'rubber'))
    m.merge(box(_add(mid, _mul(w, -LOCK_PAD - LOCK_T / 2)), (u, yy, w), (half_c, half, LOCK_T / 2), 'redpaint'))
    zb = (bot_f + bot_a) / 2
    m.merge(box((xm, y, (top + zb) / 2), ((1, 0, 0), yy, (0, 0, 1)), (half_c * 0.6, 0.004, (top - zb) / 2), 'redpaint'))
    for sx in (-0.5, 0.5):              # clamp knobs on the top plate
        p = (xm + sx * half_c, y, top + LOCK_PAD + LOCK_T)
        m.merge(cylinder(p, _add(p, (0, 0, 0.02)), 0.012, 'dark', seg=8))
    t = (xa + 0.02, y, bot_a - LOCK_PAD - LOCK_T)
    m.merge(bar(t, _add(t, (0, 0, -0.03)), 0.006, 'dark'))
    m.merge(ribbon(_add(t, (0, 0, -0.03)), (0.0, 0.0, -1.0), (1.0, 0.0, 0.0)))
    return m


def stab_lock(s):
    """Stabilator lock (side s = 1 left, -1 right): a red block with a black rubber face pressed under the gap between
    the flaperon's trailing edge and the stabilator's leading edge, a blade up through the gap to a strap over it; the
    streamer from a bolt in the block's middle."""
    (x, y), (ux, uy), top, bot = STAB_LOCK
    c = (x, s * y)
    u = (ux, s * uy, 0.0)
    n = _norm(_cross((0.0, 0.0, 1.0), u))      # across the gap, in the wing plane
    z = (0.0, 0.0, 1.0)
    hu, hn = STAB_HALF
    m = Mesh()
    m.merge(box((c[0], c[1], bot - 0.006), (u, n, z), (hu, hn, 0.006), 'rubber'))
    m.merge(box((c[0], c[1], bot - 0.012 - 0.0125), (u, n, z), (hu, hn, 0.0125), 'redpaint'))
    m.merge(box((c[0], c[1], (top + bot) / 2), (u, n, z), (hu * 0.7, 0.006, (top - bot) / 2), 'redpaint'))
    m.merge(box((c[0], c[1], top + 0.004), (u, n, z), (hu * 0.85, 0.035, 0.004), 'redpaint'))
    b = (c[0], c[1], bot - 0.037)
    m.merge(cylinder(_add(b, (0, 0, 0.004)), _add(b, (0, 0, -0.012)), 0.010, 'dark', seg=8))
    m.merge(bar(_add(b, (0, 0, -0.012)), _add(b, (0, 0, -0.035)), 0.006, 'dark'))
    m.merge(ribbon(_add(b, (0, 0, -0.035)), (0.0, 0.0, -1.0), u))
    return m


def start_covers():
    """Everything taken off before engine start besides the plugs: probe sleeves, control surface locks (flaperon,
    aileron: across their outboard side gaps), stabilator locks (wing to stabilator), the hook's safety pin - each with
    its streamer. (No covers on the nose's diamond panels: not every livery has them, 2026-11-27.)"""
    m = probe_covers()
    for s in (1, -1):
        for xf, xa, y, top, bf, ba in SURFACE_LOCKS.values():
            m.merge(surface_lock(xf, xa, s * y, top, bf, ba))
        m.merge(stab_lock(s))
    # hook: a safety pin across its point, a ring under it, the streamer hanging from the ring
    hx, hz = HOOK_PIN
    m.merge(cylinder((hx, -0.045, hz), (hx, 0.045, hz), 0.0045, 'alu', seg=8))
    m.merge(box((hx, 0.05, hz), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.006, 0.008, 0.012), 'dark'))      # its head
    ring = [(hx + 0.014 * math.sin(a), 0.0, hz - 0.016 + 0.014 * math.cos(a)) for a in [i * 2 * math.pi / 12 for i in range(12)]]
    m.merge(tube(ring, 0.002, 'alu', seg=5, closed=True))
    m.merge(ribbon((hx, 0.0, hz - 0.032), (0.0, 0.0, -1.0), (0.0, 1.0, 0.0)))
    return m


def probe_covers():
    """Red sleeves over the two nose probes' tips, a streamer hanging from each sleeve's end."""
    m = Mesh()
    for s in (1, -1):
        root, tip = [(p[0], s * p[1], p[2]) for p in PROBE]
        d = _norm(_sub(tip, root))
        a, b = _sub(tip, _mul(d, PROBE_CAP[0])), _add(tip, _mul(d, PROBE_CAP[1]))
        m.merge(cylinder(a, b, PROBE_CAP_R, 'red', seg=10))
        m.merge(ribbon(_add(b, (-0.01, 0.0, -PROBE_CAP_R)), (0.0, 0.0, -1.0), (1.0, 0.0, 0.0)))
    return m


def _exhaust_corners(side):
    """Aft face corners seen from behind: viewer's left bottom, right bottom, right top, left top (+y is on the left)."""
    s = 1 if side == 'L' else -1
    ys = sorted((s * EXHAUST_Y[0], s * EXHAUST_Y[1]))
    yl, yr = ys[1], ys[0]
    return {k: [(yl, z0), (yr, z0), (yr, z1), (yl, z1)] for k, (z0, z1) in EXHAUST_Z.items()}


def exhaust_cover(side):
    """Plug filling the open nozzle between the sidewalls and the parked flaps (black padded face: REMOVE BEFORE
    FLIGHT, stitched border), two rigid handles near the sidewalls."""
    xa, xf = EXHAUST_X
    c = _exhaust_corners(side)
    face = [(xa, y, z) for y, z in c['aft']]
    back = [(xf, y, z) for y, z in c['fwd']]
    m = Mesh()
    v0, v1 = EXHAUST_BAND
    pillow(m, face, back, (-1.0, 0.0, 0.0), 'exhaust', 'black', ((0, v0), (1, v0), (1, v1), (0, v1)), bulge=0.03)
    z0, z1 = EXHAUST_Z['aft']
    for t in (0.13, 0.87):
        y = face[0][1] + (face[1][1] - face[0][1]) * t
        lo, hi = z0 + (z1 - z0) * 0.30, z0 + (z1 - z0) * 0.70
        x = xa - 0.03
        m.merge(tube([(x + 0.02, y, lo), (x - 0.05, y, lo + 0.02), (x - 0.05, y, hi - 0.02), (x + 0.02, y, hi)], 0.011, 'alu'))
        for zz in (lo, hi):
            m.merge(box((x + 0.015, y, zz), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.012, 0.025, 0.03), 'dark'))
    return m


def _exhaust_way(side):
    """(mesh, pivot, axis, ang, pull) of an exhaust plug: the aft face (-x) turned up about +y; pulled straight out aft,
    clear of the flaps' trailing edges (x -5.45) with room for its turn."""
    s = 1 if side == 'L' else -1
    xa, xf = EXHAUST_X
    c = ((xa + xf) / 2, s * sum(EXHAUST_Y) / 2, sum(EXHAUST_Z['aft']) / 2)
    clear = (xa - EXHAUST_FLAP_TE) + 0.05 + (EXHAUST_Z['aft'][1] - EXHAUST_Z['aft'][0]) / 2
    return exhaust_cover(side), c, (0.0, 1.0, 0.0), math.pi / 2, (-abs(clear), 0.0, 0.0)


def exhaust_motion(side):
    """In its nozzle, then at once laid face up beside the tool cart (STOW; behind the tail it would lie in the jet
    blast)."""
    mesh, c, axis, ang, pull = _exhaust_way(side)
    return c, axis, stowed_at_once('Exhaust' + side, mesh, c, axis, ang)


def _catmull(points, n=6):
    out = []
    P = [points[0]] + list(points) + [points[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t +
                                    (-a + 3 * b - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(points[-1])
    return out


def power_hose():
    """From the cart's socket down to the ramp, along it in an easy curve to under the fuselage and up to the
    receptacle (a dark plug at the end)."""
    g = lambda x, y: ground_z(x) + HOSE_R + hose_lift(x, y)
    sx, sy, sz = CART_SOCKET[0], CART_SOCKET[1] + CART_SHIFT_Y, CART_SOCKET[2] + ground_z(CART_SOCKET[0]) - CART_GROUND
    px, py, pz = PLUG
    # (the cart 2.5 m closer since 1.0.1: the run from y 5.9)
    ctrl = [(sx, sy, sz), (sx - 0.05, sy - 0.12, g(sx, sy - 0.12) + 0.30), (sx - 0.15, sy - 0.40, g(sx, sy - 0.40)),
            (5.0, 4.0, g(5.0, 4.0)), (5.10, 2.5, g(5.1, 2.5)), (4.98, 1.25, g(4.98, 1.25)), (px, py + 0.30, g(px, py + 0.30) + 0.06), (px, py + 0.12, -1.10), (px, py + 0.03, -0.88), (px, py, pz - 0.08)]
    m = tube(_catmull(ctrl), HOSE_R, 'hose', seg=8)
    m.merge(cylinder((px, py, pz - 0.12), (px, py, pz + 0.10), 0.04, 'dark', seg=10))   # (on into the skin: the
    return m                                                                                # live plane may lower it)


def aim9_caps():
    """Yellow seeker caps on the AIM-9X noses (stores_f22 placement, retracted in the side bays), a streamer each."""
    import stores_f22 as S
    out = {}
    for st, side in (('Pylon1', 'L'), ('Pylon11', 'R')):
        X, Y = (_norm(a) for a in S.AIM9_FRAME[st])
        c = _sub(S.CONN[st], _mul(Y, S.AIM9_DROP))
        nose = _add(c, _mul(X, 3.02 / 2))
        m = Mesh()
        m.merge(cylinder(_sub(nose, _mul(X, 0.13)), _add(nose, _mul(X, 0.02)), 0.075, 'capyellow', seg=14))
        m.merge(ribbon(_add(nose, (-0.02, 0.0, -0.075)), (0.0, 0.0, -1.0), (1.0, 0.0, 0.0)))
        out[side] = m
    return out


def _tf(p, at=None):
    """Trailer frame (x along the tow bar, ground z 0) -> aircraft axes on the start's ground."""
    x0, y0, yaw = at or TRAILER_AT
    a = math.radians(yaw)
    c, s_ = math.cos(a), math.sin(a)
    x, y = x0 + c * p[0] - s_ * p[1], y0 + s_ * p[0] + c * p[1]
    return (x, y, p[2] + ground_z(x))


TRAILER_MSL = [('aim120', 3.657, 0.0889, s_ * TRAILER_UP[0], TRAILER_UP[1]) for s_ in (1, -1)] + \
              [('aim9x', 3.02, 0.0635, s_ * TRAILER_LOW[0], TRAILER_LOW[1]) for s_ in (1, -1)]
TRAILER_NOSE_X = 1.85                      # missile noses at the trailer's front deck edge
TRAILER_DECK_FRONT = 1.875                 # the front deck's edge channel, its forward face


def _msl_axis_z(r, rail_top):
    return rail_top + 0.03 + r


def trailer(at=None, low_rails=True):
    """The trailer itself (trailer frame), placed at `at` (default TRAILER_AT); low_rails: the AIM-9X tier too."""
    m = Mesh()
    eye = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    B = lambda c, h, mat: m.merge(box(c, eye, h, mat))
    # frame: two main beams, cross members
    for sy in (1, -1):
        B((0.0, sy * 0.55, 0.62), (1.85, 0.075, 0.09), 'trailer')
    for x in (-1.78, -1.0, -0.2, 0.6, 1.0, 1.78):
        B((x, 0.0, 0.62), (0.05, 0.55, 0.06), 'trailer')
    # tread-plate decks over the axles, channel edges, shackles
    for xc in (1.42, -1.42):
        B((xc, 0.0, 0.75), (0.43, 0.95, 0.02), 'tread')
        for sy in (1, -1):
            B((xc, sy * 0.93, 0.73), (0.43, 0.025, 0.05), 'trailer')
            for k in (-1, 1):
                pts = [(xc + 0.25 * k + 0.03 * math.cos(t), sy * 0.972, 0.66 + 0.03 * math.sin(t))
                       for t in [i * 2 * math.pi / 10 for i in range(10)]]
                m.merge(tube(pts, 0.007, 'dark', seg=5, closed=True))
        B((xc + 0.43 * (1 if xc > 0 else -1), 0.0, 0.73), (0.025, 0.95, 0.05), 'trailer')
    # wheels, hubs, axles, spring hangers
    for xw in (1.30, -1.30):
        for sy in (1, -1):
            m.merge(wheel((xw, sy * 0.805, 0.36), sy))
            B((xw, sy * 0.55, 0.47), (0.25, 0.04, 0.04), 'dark')
            B((xw, sy * 0.55, 0.42), (0.04, 0.04, 0.10), 'trailer')
        m.merge(cylinder((xw, -0.70, 0.36), (xw, 0.70, 0.36), 0.04, 'dark', seg=10))
    # tow bar: A-frame to a lunette ring, a jack stand
    for sy in (1, -1):
        m.merge(tube([(1.70, sy * 0.45, 0.55), (2.6, sy * 0.12, 0.48), (3.35, 0.0, 0.45)], 0.035, 'trailer', seg=8))
    ring = [(3.47 + 0.08 * math.cos(t), 0.08 * math.sin(t), 0.45) for t in [i * 2 * math.pi / 14 for i in range(14)]]
    m.merge(tube(ring, 0.018, 'dark', seg=6, closed=True))
    m.merge(cylinder((3.0, 0.0, 0.47), (3.0, 0.0, 0.06), 0.025, 'dark'))
    B((3.0, 0.0, 0.03), (0.07, 0.07, 0.03), 'dark')
    # adapter rails on uprights, cradles
    for (y, top), kind in ((TRAILER_UP, 'aim120'), (TRAILER_LOW, 'aim9x'))[:2 if low_rails else 1]:
        r = 0.0889 if kind == 'aim120' else 0.0635
        L = 3.657 if kind == 'aim120' else 3.02
        for sy in (1, -1):
            yy = sy * y
            B((TRAILER_NOSE_X - L / 2, yy, top - 0.03), (L / 2 - 0.1, 0.05, 0.03), 'trailer')
            for x in (TRAILER_NOSE_X - 0.35, TRAILER_NOSE_X - L + 0.35):
                h = top - 0.06 - 0.68
                if h > 0.02:
                    B((x, yy, 0.68 + h / 2), (0.04, 0.04, h / 2), 'trailer')
                    m.merge(bar((x, yy, 0.69), (x, yy * 0.6 if abs(yy) > 0.6 else yy, 0.69 + h * 0.6), 0.03, 'trailer'))
            for d in CRADLES[kind]:
                x = TRAILER_NOSE_X - d
                B((x, yy, top + 0.015), (0.035, r + 0.04, 0.015), 'trailer')
                for sw in (1, -1):
                    B((x, yy + sw * (r + 0.025), top + 0.03 + r * 0.6), (0.035, 0.012, r * 0.6), 'trailer')
                    B((x, yy + sw * (r + 0.022), top + 0.03 + r * 0.6), (0.036, 0.004, r * 0.5), 'rubber')
    # the front axle's turntable (the tow bar steers it) and the drawbar hinge; parking brake lever; safety chains
    m.merge(cylinder((1.30, 0.0, 0.50), (1.30, 0.0, 0.56), 0.42, 'dark', seg=28))
    m.merge(cylinder((1.30, 0.0, 0.56), (1.30, 0.0, 0.575), 0.36, 'trailer', seg=28))
    for sy in (1, -1):
        m.merge(cylinder((1.70, sy * 0.47, 0.49), (1.70, sy * 0.36, 0.49), 0.035, 'dark', seg=10))
        m.merge(tube([(3.30, sy * 0.03, 0.44), (3.15, sy * 0.10, 0.36), (2.95, sy * 0.16, 0.34), (2.80, sy * 0.20, 0.40)],
                     0.006, 'alu', seg=5))
    m.merge(bar((-1.40, 0.62, 0.66), (-1.25, 0.70, 0.98), 0.025, 'dark'))           # parking brake lever
    m.merge(cylinder((-1.25, 0.66, 0.98), (-1.25, 0.76, 0.98), 0.018, 'black', seg=8))
    # C-channel lips on the main beams (the photos: channel sections, open inboard)
    for sy in (1, -1):
        for dz in (0.085, -0.085):
            B((0.0, sy * 0.505, 0.62 + dz), (1.85, 0.04, 0.008), 'trailer')
    # tail lights in guards, rear bumper
    for sy in (1, -1):
        B((-1.90, sy * 0.80, 0.66), (0.02, 0.07, 0.04), 'dark')
        m.merge(box((-1.925, sy * 0.80, 0.66), eye, (0.006, 0.05, 0.025), 'redpaint'))
    B((-1.93, 0.0, 0.52), (0.04, 0.70, 0.04), 'trailer')
    # reflectors and the stencil plates on the main beams' outer faces
    for sy in (1, -1):
        for xr in (-1.86, 1.86):
            m.merge(box((xr, sy * 0.80, 0.70), eye, (0.005, 0.04, 0.025), 'redpaint'))
        for k, (x, v0) in enumerate(((1.15, 0.75), (0.15, 0.40), (-0.95, 0.05))):
            y = sy * (0.625 + 0.002)
            uv = ((1, v0), (0, v0), (0, v0 + 0.2), (1, v0 + 0.2)) if sy > 0 else ((0, v0), (1, v0), (1, v0 + 0.2), (0, v0 + 0.2))
            m.merge(box((x, y, 0.62), ((0, sy, 0), (1, 0, 0), (0, 0, 1)), (0.0015, 0.30, 0.06), 'trailer',
                        uv_front=uv, front_mat='stencil'))
    return m.map(lambda p: _tf(p, at))


def trailer_load(msl=None, at=None):
    """The missiles' own pieces on a trailer: yellow seeker caps, straps over them, streamers (trailer frame)."""
    m = Mesh()
    for kind, L, r, y, top in msl or TRAILER_MSL:
        z = _msl_axis_z(r, top)
        nose = (TRAILER_NOSE_X, y, z)
        m.merge(cylinder((TRAILER_NOSE_X - 0.13, y, z), (TRAILER_NOSE_X + 0.02, y, z), r + 0.011, 'capyellow', seg=14))
        # the streamer from the cap's front rim, hanging clear in front of the deck's edge channel (x 1.875 - in-game
        # 2026-11-28 it hung from under the cap straight through the deck)
        rim = (TRAILER_NOSE_X + 0.02, y, z - r * 0.6)
        tie = (TRAILER_DECK_FRONT + 0.035, y, z - r - 0.02)
        m.merge(bar(rim, tie, 0.004, 'dark'))
        m.merge(ribbon(tie, (0.0, 0.0, -1.0), (0.0, 1.0, 0.0)))
        for d in CRADLES[kind]:
            x = TRAILER_NOSE_X - d
            arc = [(x, y + (r + 0.008) * math.cos(t), z + (r + 0.008) * math.sin(t)) for t in [i * math.pi / 8 for i in range(9)]]
            for a, b in zip(arc, arc[1:]):
                dd = _norm(_sub(b, a))
                Ls = math.sqrt(_dot(_sub(b, a), _sub(b, a)))
                m.merge(box(_mul(_add(a, b), 0.5), (dd, (1.0, 0.0, 0.0), _cross(dd, (1.0, 0.0, 0.0))), (Ls / 2 + 0.002, 0.022, 0.0025), 'webbing'))
    return m.map(lambda p: _tf(p, at))


def trailer_missiles(msl=None, at=None, tag=''):
    """Mesh dicts of the missiles on a trailer (stores_f22 geometry and materials; their faces turned by ac_f22)."""
    import stores_f22 as S
    out = []
    for i, (kind, L, r, y, top) in enumerate(msl or TRAILER_MSL):
        v, f, u, sm, mp, _ = S.placed(kind, (TRAILER_NOSE_X, y, _msl_axis_z(r, top)))
        out.append(dict(name='Ground_TrailerMsl_%s%s_%d' % (tag, kind, i), part='Ground_TrailerMsl',
                        material='store_aim120' if kind == 'aim120' else 'store_aim9x', verts=[_tf(p, at) for p in v],
                        faces=[tuple(q) for q in f], uvs=list(u), smooth=list(sm), oriented=False))
    return out


def _deck_axis_z():
    return DECK_TOP + DECK_CRADLE + 0.0889


TRAILER2_MSL = [m_ for m_ in TRAILER_MSL if m_[0] == 'aim120']      # the top tier: two AIM-120 ready, with fins


def deck_load():
    """The second trailer (after the user's photo of an MHU-141 in a shelter, 2026-12-09): the two ready AIM-120's
    caps, straps and streamers on its top rails; on the decks low cradles - a base plate, rubber-lined V pads, side
    cheeks - under the two bare AIM-120, a strap over each (trailer frame, TRAILER2_AT)."""
    m = trailer_load(TRAILER2_MSL, TRAILER2_AT)
    eye = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    r, z = 0.0889, _deck_axis_z()
    c = Mesh()
    for y in DECK_MSL_Y:
        for xd in (1.42, -1.42):
            c.merge(box((xd, y, DECK_TOP + 0.008), eye, (0.06, 0.11, 0.008), 'trailer'))
            for sw in (1, -1):
                c.merge(prism([(y + sw * 0.045, DECK_TOP + 0.016), (y + sw * 0.11, DECK_TOP + 0.016),
                               (y + sw * 0.11, DECK_TOP + 0.075), (y + sw * 0.075, z - 0.07)], 0.0, xd - 0.05, xd + 0.05, 'x',
                              'trailer'))
                a = (y + sw * 0.03, z - r * 0.98)
                b = (y + sw * 0.085, z - r * 0.55)
                d = _norm((0.0, b[0] - a[0], b[1] - a[1]))
                c.merge(box((xd, (a[0] + b[0]) / 2 - sw * 0.004, (a[1] + b[1]) / 2 - 0.004), ((1, 0, 0), d, _cross((1, 0, 0), d)),
                            (0.045, 0.032, 0.006), 'rubber'))
            arc = [(xd + 0.08, y + (r + 0.006) * math.cos(t), z + (r + 0.006) * math.sin(t)) for t in _lin(0.0, math.pi, 9)]
            c.merge(tube([(xd + 0.08, y + 0.11, DECK_TOP + 0.07)] + arc + [(xd + 0.08, y - 0.11, DECK_TOP + 0.07)], 0.004,
                         'webbing', seg=4))
    m.merge(c.map(lambda p: _tf(p, TRAILER2_AT)))
    return m


def fin_box():
    """Wing and fin container on the ground behind the second trailer: olive drab case on two skids, lid seam,
    latches and handles (trailer frame, TRAILER2_AT)."""
    m = Mesh()
    eye = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    xc, L, W, H = -2.65, 0.55, 0.30, 0.34
    m.merge(prism([(xc - L, 0.04), (xc + L, 0.04), (xc + L, H), (xc - L, H)], 0.02, -W, W, 'y', 'trailer'))
    for sy in (1, -1):
        m.merge(box((xc, sy * (W - 0.06), 0.02), eye, (L - 0.04, 0.03, 0.02), 'dark'))
        m.merge(box((xc, sy * (W + 0.001), H - 0.07), eye, (L, 0.002, 0.004), 'dark'))           # lid seam
        for xl in (xc - 0.32, xc + 0.32):
            m.merge(box((xl, sy * (W + 0.012), H - 0.07), eye, (0.03, 0.01, 0.035), 'dark'))      # latches
    for sx in (1, -1):
        m.merge(tube([(xc + sx * (L + 0.002), 0.10, H - 0.12), (xc + sx * (L + 0.05), 0.10, H - 0.12),
                      (xc + sx * (L + 0.05), -0.10, H - 0.12), (xc + sx * (L + 0.002), -0.10, H - 0.12)], 0.01, 'dark', seg=6))
    return m.map(lambda p: _tf(p, TRAILER2_AT))


def deck_missiles():
    """Mesh dicts of the bare AIM-120 on the second trailer's decks (CLEAN load only, with the trailer's)."""
    import stores_f22 as S
    out = []
    for i, y in enumerate(DECK_MSL_Y):
        v, f, u, sm, mp, _ = S.placed('aim120bare', (TRAILER_NOSE_X - 0.01, y, _deck_axis_z()))
        out.append(dict(name='Ground_TrailerMsl_deck_%d' % i, part='Ground_TrailerMsl', material='store_aim120',
                        verts=[_tf(p, TRAILER2_AT) for p in v], faces=[tuple(q) for q in f], uvs=list(u),
                        smooth=list(sm), oriented=False))
    return out


def objects(cart_top_z=None):
    """Our mesh dicts for ac_f22.py (as stores_f22.aircraft_stores): name, part, material, verts, faces, uvs, smooth.
    All drawn on the aircraft since 1.0.1 (configs: the crew and the start's items); cart_top_z: unused since the hose
    coil went (1.0.1)."""
    items = [('Ground_Ladder', ladder())]
    for side in ('L', 'R'):
        items.append(('Ground_CoverK' + side, cover(side)))          # in the intake, on the fuselage
    ch = chocks()
    for key in ('N', 'L', 'R'):
        items.append(('Ground_Chock' + key, ch[key]))
    for side in ('L', 'R'):
        items.append(('Ground_ExhaustK' + side, exhaust_cover(side)))
    items.append(('Ground_RbfStart', start_covers()))
    caps = aim9_caps()
    for side in ('L', 'R'):
        items.append(('Ground_Aim9Cap' + side, caps[side]))
    items.append(('Ground_CartHose', power_hose()))
    t = trailer()
    t.merge(trailer(TRAILER2_AT, low_rails=False))
    t.merge(fin_box())
    items.append(('Ground_Trailer', t))
    tl = trailer_load()
    tl.merge(deck_load())
    items.append(('Ground_TrailerLoad', tl))
    rg = Mesh()
    for p, axis, rl in RBF_GEAR:
        rg.merge(gear_pin(p, axis, rl))
    items.append(('Ground_RbfGear', rg))
    items.append(('Ground_Ext', placed(extinguisher(), *EXTINGUISHER_AT)))
    items.append(('Ground_Tools', placed(toolcart(), *TOOLCART_AT)))
    items.append(('Ground_Mj1', placed(mj1(), *MJ1_AT)))
    # the R-11 in its two places, each with its hanging nozzle (no hose out), its hose to the receptacle and its wire
    for tag, at, cold in (('C', R11_COLD, True), ('H', R11_HOT, False)):
        items.append(('Ground_R11' + tag, placed(r11(stowed=False), *at)))
        items.append(('Ground_R11%sStow' % tag, placed(r11_stowed(), *at)))
        items.append(('Ground_RfHose' + tag, refuel_hose(cold)))
        items.append(('Ground_RfWire' + tag, ground_wire(cold)))
    out = []
    for name, m in items:
        out += split(name, m)
    try:
        out += trailer_missiles()
        out += trailer_missiles(TRAILER2_MSL, TRAILER2_AT, 't2')
        out += deck_missiles()
    except ImportError:                 # (numpy: in Blender only; make_f22.py needs no geometry)
        pass
    return out


def _auto_uv(pts, span):
    """Planar projection in metres along the face's main axis, shifted to start inside the texture and squeezed into
    it if the face is larger than `span`."""
    n = _cross(_sub(pts[1], pts[0]), _sub(pts[-1], pts[0]))
    if len(pts) > 3:
        n = _add(n, _cross(_sub(pts[2], pts[1]), _sub(pts[0], pts[1])))
    ax = max(range(3), key=lambda i: abs(n[i]))
    a, b = [i for i in range(3) if i != ax]
    us = [p[a] / span for p in pts]
    vs = [p[b] / span for p in pts]
    out = []
    for w in (us, vs):
        lo = math.floor(min(w))
        w = [x - lo for x in w]
        hi = max(w)
        if hi > 1.0:
            w = [x / hi for x in w]
        out.append(w)
    return list(zip(*out))


def split(name, m):
    """Mesh dicts per material (one part, several objects): name, part, material, verts, faces, uvs, smooth."""
    groups = {}
    for f, uv, sm in zip(m.f, m.uv, m.sm):
        mat = uv[1]
        if uv[0] == 'fix':
            corners = list(uv[2])
        else:
            corners = _auto_uv([m.v[i] for i in f], MATS[mat][2])
        groups.setdefault(mat, []).append((f, corners, sm))
    out = []
    for mat, fs in sorted(groups.items()):
        used = sorted({i for f, _, _ in fs for i in f})
        remap = {i: k for k, i in enumerate(used)}
        out.append(dict(name='%s_%s' % (name, mat), part=name, material=material(mat), verts=[m.v[i] for i in used],
                        faces=[tuple(remap[i] for i in f) for f, _, _ in fs], uvs=[c for _, c, _ in fs],
                        smooth=[sm for _, _, sm in fs]))
    return out


# ---------------------------------------------------------------------------------------------- textures
# Painted in numpy (stores_f22's value noise), rows bottom-up: colour, height (bump), gloss, metal.
def _fbm(n, cells, amps, rng):
    import numpy as np
    import stores_f22 as S
    out = np.zeros((n, n), np.float32)
    for c, a in zip(cells, amps):
        cc = c if isinstance(c, tuple) else (c, c)
        out += a * S._noise(n, n, cc, rng).astype(np.float32)
    return out


def _lines(n, count, length, rng, width=1, axis_bias=None):
    """Mask of random short straight scratches."""
    import numpy as np
    m = np.zeros((n, n), np.float32)
    for _ in range(count):
        x0, y0 = rng.uniform(0, n, 2)
        a = rng.uniform(0, math.pi) if axis_bias is None else axis_bias + rng.normal(0, 0.15)
        L = rng.uniform(*length)
        t = np.linspace(0, L, int(L * 2) + 2)
        xs = np.clip((x0 + t * math.cos(a)).astype(int), 0, n - 1)
        ys = np.clip((y0 + t * math.sin(a)).astype(int), 0, n - 1)
        for w in range(width):
            m[np.clip(ys + w, 0, n - 1), xs] = 1.0
    return m


def _blur(a, r=1):
    import numpy as np
    out = a.copy()
    for ax in (0, 1):
        acc = np.zeros_like(out)
        for d in range(-r, r + 1):
            acc += np.roll(out, d, axis=ax)
        out = acc / (2 * r + 1)
    return out


def _maps(col, height, gloss, metal):
    import numpy as np
    return {'colour': np.clip(col, 0, 1).astype(np.float32), 'height': np.clip(height, 0, 1).astype(np.float32),
            'gloss': np.clip(gloss, 0, 1).astype(np.float32), 'metal': np.clip(metal, 0, 1).astype(np.float32)}


def _fabric(base, n, rng):
    """Coated fabric: wrinkles, a fine weave, grime stains, faded spots."""
    import numpy as np
    wr = _fbm(n, [(n // 3, n // 7), n // 12, n // 30], [1.0, 0.5, 0.25], rng)
    fine = _fbm(n, [3], [1.0], rng)
    i = np.arange(n)
    weave = (np.sin(i * 2 * math.pi / 3.0)[:, None] * np.sin(i * 2 * math.pi / 3.0)[None, :]).astype(np.float32)
    stain = np.clip((_fbm(n, [n // 5, n // 14], [1.0, 0.5], rng) - 0.35) * 2.5, 0, 1)
    fade = np.clip((_fbm(n, [n // 4], [1.0], rng) - 0.5) * 2.0, 0, 1)
    shade = 1 + 0.10 * wr + 0.05 * fine + 0.03 * weave - 0.22 * stain + 0.12 * fade
    col = np.array(base, np.float32)[None, None, :] * shade[..., None] + 0.015 * fade[..., None]
    return _maps(col, 0.5 + 0.18 * wr + 0.04 * weave - 0.03 * stain, 0.12 + 0.05 * wr - 0.05 * stain, np.zeros((n, n)))


def _paint(base, n, rng, under=(0.40, 0.41, 0.43)):
    """Painted metal in service: mottled, chipped down to metal / primer, scratched, grime and dust."""
    import numpy as np
    mott = _fbm(n, [n // 6, n // 18, 5], [1.0, 0.5, 0.3], rng)
    # chips: small (mm .. 2 cm at a 1 m span), not patches - big ones read as camouflage on the olive trailer
    chip = np.clip((_fbm(n, [max(n // 160, 2), max(n // 60, 3)], [1.0, 0.6], rng) - 1.0) * 9.0, 0, 1)       # ~1.5 % of the surface
    scr = _blur(_lines(n, max(n // 6, 20), (6, n / 10), rng), 1)
    grime = np.clip((_fbm(n, [n // 4, n // 10], [1.0, 0.5], rng) - 0.1) * 1.2, 0, 1)
    dust = np.clip(_fbm(n, [n // 3], [1.0], rng), 0, 1)
    paint = np.array(base, np.float32)[None, None, :] * (1 + 0.07 * mott)[..., None]
    metal_c = np.array(under, np.float32)[None, None, :] * (1 + 0.15 * _fbm(n, [2], [1.0], rng))[..., None]
    col = paint * (1 - chip[..., None]) + metal_c * chip[..., None]
    col = col * (1 - 0.30 * grime[..., None]) * (1 - 0.25 * scr[..., None]) + 0.05 * dust[..., None]
    return _maps(col, 0.5 - 0.15 * chip - 0.08 * scr + 0.02 * mott, 0.40 - 0.18 * grime + 0.15 * chip, 0.8 * chip)


def _brushed(base, n, rng):
    """Bare aluminium: a fine, nearly even grain, faint short brushing, rare soft dull spots. The faces are mapped
    by planar projection along each face's own axis and squeezed into the texture where longer than its span, so long
    hard streaks and dark blotches broke up from face to face - the R-11 pump bay's reel, frames and panel read torn
    and stripy (in-game 2026-12-10)."""
    import numpy as np
    streak = _fbm(n, [(2, n // 10), (3, n // 24)], [1.0, 0.5], rng)
    grain = _fbm(n, [2, 5], [1.0, 0.5], rng)
    spots = np.clip((_fbm(n, [n // 8, 8], [1.0, 0.5], rng) - 0.8) * 2, 0, 1)
    scr = _blur(_lines(n, n // 16, (4, n / 12), rng), 1)
    col = np.array(base, np.float32)[None, None, :] * (1 + 0.025 * streak + 0.02 * grain - 0.08 * spots
                                                        - 0.05 * scr)[..., None]
    return _maps(col, 0.5 + 0.015 * streak - 0.03 * scr, 0.55 + 0.04 * streak - 0.08 * spots,
                 np.full((n, n), 1.0) - 0.1 * spots)


def _rubber(base, n, rng):
    import numpy as np
    fine = _fbm(n, [2, 6], [1.0, 0.5], rng)
    dust = np.clip(_fbm(n, [n // 4, n // 12], [1.0, 0.5], rng), 0, 1)
    col = np.array(base, np.float32)[None, None, :] * (1 + 0.20 * fine)[..., None] + 0.06 * dust[..., None]
    return _maps(col, 0.5 + 0.10 * fine, 0.10 + 0.04 * fine - 0.05 * dust, np.zeros((n, n)))


def _plastic(base, n, rng):
    """Moulded plastic (the seeker caps): even colour, a faint mottle, no wear - the yellow paint's chipped edges read as
    artefacts on a cap (2026-11-28)."""
    import numpy as np
    mot = _fbm(n, [3, 8], [1.0, 0.4], rng)
    col = np.array(base, np.float32)[None, None, :] * (1 + 0.025 * mot)[..., None]
    return _maps(col, 0.5 + 0.02 * mot, 0.45 + 0.0 * mot, 0.0 * mot)


def _powder(base, n, rng):
    """Powder-coated steel: orange peel, scuffs (lighter), worn edges of use."""
    import numpy as np
    peel = _fbm(n, [4, 10], [1.0, 0.5], rng)
    scuff = 0.5 * _blur(_lines(n, n // 16, (6, n / 8), rng, width=1), 1)
    wear = np.clip((_fbm(n, [n // 8, n // 20], [1.0, 0.5], rng) - 0.55) * 3, 0, 1)
    col = np.array(base, np.float32)[None, None, :] * (1 + 0.05 * peel)[..., None] + (0.10 * scuff + 0.06 * wear)[..., None]
    return _maps(col, 0.5 + 0.06 * peel - 0.05 * scuff, 0.35 - 0.12 * wear, 0.3 * wear)


def _tread(base, n, rng):
    """Tread plate: raised diamond lugs in alternate directions, worn bright on top, grime in between."""
    import numpy as np
    cell = max(n // 16, 8)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    cy, cx = (yy % cell) - cell / 2, (xx % cell) - cell / 2
    alt = ((yy // cell + xx // cell) % 2) * 2 - 1
    u = (cx + alt * cy) / (cell * 0.42)
    v = (cx - alt * cy) / (cell * 0.11)
    lug = np.clip(1.0 - (u * u + v * v), 0, 1)
    lug = np.clip(lug * 3, 0, 1)
    grime = np.clip(_fbm(n, [n // 6, n // 16], [1.0, 0.5], rng), 0, 1)
    shade = (1 + 0.06 * _fbm(n, [5], [1.0], rng)) * (1 - 0.25 * grime * (1 - lug)) + 0.18 * lug
    col = np.array(base, np.float32)[None, None, :] * shade[..., None]
    return _maps(col, 0.45 + 0.35 * lug, 0.30 + 0.25 * lug, 0.6 * lug)


def _tyre(base, n, rng):
    """Tyre tread: rows of blocks between grooves, rubber dull, a little dust in the grooves."""
    import numpy as np
    cell = max(n // 12, 8)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    off = ((yy // cell) % 2) * cell / 2
    gx = np.minimum((xx + off) % cell, cell - (xx + off) % cell) / cell
    gy = np.minimum(yy % cell, cell - yy % cell) / cell
    groove = np.clip((0.10 - np.minimum(gx, gy)) * 20, 0, 1)
    dust = np.clip(_fbm(n, [n // 8], [1.0], rng), 0, 1)
    col = np.array(base, np.float32)[None, None, :] * (1 - 0.5 * groove)[..., None] + 0.05 * dust[..., None] * groove[..., None]
    return _maps(col, 0.5 - 0.35 * groove, 0.15 + 0.05 * (1 - groove), np.zeros((n, n)))


def _text(col, height, s, row, colp, unit, colour, vertical=False, soft=True):
    """5x7 stencil text (stores_f22._FONT): horizontal from (row, colp) left to right, or turned to read upward."""
    import numpy as np
    import stores_f22 as S
    R, C = col.shape[:2]                    # (rectangular too: a band of a map)
    mask = np.zeros(col.shape[:2], np.float32)
    for i, ch in enumerate(s):
        for r, bits in enumerate(S._FONT.get(ch, S._FONT[' ']).split()):
            for k, b in enumerate(bits):
                if b != '1':
                    continue
                if not vertical:
                    rr, cc = row + (6 - r) * unit, colp + (i * 6 + k) * unit
                else:
                    rr, cc = row + (i * 6 + k) * unit, colp + r * unit
                mask[max(rr, 0):min(rr + unit, R), max(cc, 0):min(cc + unit, C)] = 1.0
    if soft:
        mask = _blur(mask, 1)
    col[:] = col * (1 - mask[..., None]) + np.array(colour, np.float32)[None, None, :] * mask[..., None]
    height[:] = height + 0.04 * mask
    return mask


def _stitched(col, height, inset, colour, dash=10, gap=6, w=3):
    """A stitched seam all round, inset px from the edge (a rectangular map or band too)."""
    R, C = col.shape[:2]
    for k in range(inset, C - inset, dash + gap):           # along the top and bottom
        for a in (slice(inset, inset + w), slice(R - inset - w, R - inset)):
            b = slice(k, min(k + dash, C - inset))
            col[a, b] = colour
            height[a, b] -= 0.06
    for k in range(inset, R - inset, dash + gap):           # along the sides
        a = slice(k, min(k + dash, R - inset))
        for b in (slice(inset, inset + w), slice(C - inset - w, C - inset)):
            col[a, b] = colour
            height[a, b] -= 0.06


def _face(base, n, rng, lines, ink, band=(0.0, 1.0)):
    """A cover's painted face: the fabric, a stitched border, text near the top and the bottom - all within the rows
    `band` (fractions of the map) when the face is wider than tall (its UVs then span that band only)."""
    m = _fabric(base, n, rng)
    rows = slice(int(band[0] * n), int(band[1] * n))
    col, h = m['colour'][rows], m['height'][rows]          # views: drawn into the map
    nb = col.shape[0]
    _stitched(col, h, n // 40, tuple(min(1.0, c * 1.6 + 0.25) for c in base))
    _stitched(col, h, n // 40 + n // 60, tuple(c * 0.6 for c in base), dash=n, gap=0, w=2)
    for txt, at in lines:
        unit = max(int((n * 0.80) / (len(txt) * 6)), 1)
        unit = min(unit, n // 50)
        w = len(txt) * 6 * unit
        _text(col, h, txt, int(at * nb) - 3 * unit, (n - w) // 2, unit, ink)
    return m


# stroke font for the stage 4 stencils (cap height 6 units, strokes as polylines): smooth letters at any size and
# aspect - the 5x7 block font read as pixels on the vehicles
GLYPHS = {
    'A': [[(0, 0), (2, 6), (4, 0)], [(0.7, 2), (3.3, 2)]],
    'B': [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 4), (3, 3), (0, 3)], [(3, 3), (4, 2), (4, 1), (3, 0), (0, 0)]],
    'C': [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1)]],
    'D': [[(0, 0), (0, 6), (2.5, 6), (4, 4.5), (4, 1.5), (2.5, 0), (0, 0)]],
    'E': [[(4, 6), (0, 6), (0, 0), (4, 0)], [(0, 3), (3, 3)]],
    'F': [[(4, 6), (0, 6), (0, 0)], [(0, 3), (3, 3)]],
    'G': [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 3), (2, 3)]],
    'H': [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    'I': [[(1, 0), (1, 6)], [(0, 6), (2, 6)], [(0, 0), (2, 0)]],
    'J': [[(4, 6), (4, 1), (3, 0), (1, 0), (0, 1)]],
    'K': [[(0, 0), (0, 6)], [(4, 6), (0, 2)], [(1.4, 3.4), (4, 0)]],
    'L': [[(0, 6), (0, 0), (4, 0)]],
    'M': [[(0, 0), (0, 6), (2, 3), (4, 6), (4, 0)]],
    'N': [[(0, 0), (0, 6), (4, 0), (4, 6)]],
    'O': [[(1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0)]],
    'P': [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 4), (3, 3), (0, 3)]],
    'Q': [[(1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0)], [(2.5, 1.5), (4, 0)]],
    'R': [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 4), (3, 3), (0, 3)], [(2, 3), (4, 0)]],
    'S': [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 4), (1, 3), (3, 3), (4, 2), (4, 1), (3, 0), (1, 0), (0, 1)]],
    'T': [[(0, 6), (4, 6)], [(2, 6), (2, 0)]],
    'U': [[(0, 6), (0, 1), (1, 0), (3, 0), (4, 1), (4, 6)]],
    'V': [[(0, 6), (2, 0), (4, 6)]],
    'W': [[(0, 6), (1, 0), (2, 4), (3, 0), (4, 6)]],
    'X': [[(0, 0), (4, 6)], [(0, 6), (4, 0)]],
    'Y': [[(0, 6), (2, 3), (4, 6)], [(2, 3), (2, 0)]],
    'Z': [[(0, 6), (4, 6), (0, 0), (4, 0)]],
    '0': [[(1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0)]],
    '1': [[(0.5, 5), (1.5, 6), (1.5, 0)], [(0.5, 0), (2.5, 0)]],
    '2': [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 4), (0, 0), (4, 0)]],
    '3': [[(0, 5), (1, 6), (3, 6), (4, 5), (4, 4), (3, 3), (1.5, 3)], [(3, 3), (4, 2), (4, 1), (3, 0), (1, 0), (0, 1)]],
    '4': [[(3, 0), (3, 6), (0, 2), (4, 2)]],
    '5': [[(4, 6), (0, 6), (0, 3.5), (3, 3.5), (4, 2.5), (4, 1), (3, 0), (1, 0), (0, 1)]],
    '6': [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 2.5), (3, 3.5), (0, 3.5)]],
    '7': [[(0, 6), (4, 6), (1.5, 0)]],
    '8': [[(1, 3), (0, 4), (0, 5), (1, 6), (3, 6), (4, 5), (4, 4), (3, 3), (1, 3), (0, 2), (0, 1), (1, 0), (3, 0), (4, 1),
           (4, 2), (3, 3)]],
    '9': [[(0, 1), (1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 3.5), (1, 2.5), (4, 2.5)]],
    '-': [[(0.6, 3), (3.4, 3)]],
    '/': [[(0, 0), (4, 6)]],
    '.': [[(0.5, 0), (0.5, 0.01)]],
}


def _glyph_strokes(text):
    """Segments of text in glyph units (cap height 6) from x 0, and its width."""
    segs, x = [], 0.0
    for ch in text.upper():
        g = GLYPHS.get(ch)
        if g is None:
            x += 3.2
            continue
        w = max(p[0] for line in g for p in line)
        for line in g:
            for a, b in zip(line, line[1:]):
                segs.append(((a[0] + x, a[1]), (b[0] + x, b[1])))
        x += w + 1.6
    return segs, max(x - 1.6, 0.0)


def _draw_text(col, hm, text, o, ex, ey, colour, weight=0.55, align=0.5):
    """Stroke text into a map: glyph point (gx, gy) -> pixel (column, row) = o + gx ex + gy ey (rows bottom-up), so
    any size, aspect and mirroring (texts read from outside on a mapped body); strokes `weight` glyph units half wide;
    align 0 starts at o, 0.5 centres on it."""
    import numpy as np
    segs, width = _glyph_strokes(text)
    sh = -align * width
    R, C = col.shape[:2]
    M = np.array([[ex[0], ey[0]], [ex[1], ey[1]]], float)
    Mi = np.linalg.inv(M)
    upp = 1.0 / min(math.hypot(*ex), math.hypot(*ey))
    pad = (weight + upp) * max(math.hypot(*ex), math.hypot(*ey)) + 1
    mask = np.zeros((R, C), np.float32)
    for a, b in segs:
        a, b = (a[0] + sh, a[1]), (b[0] + sh, b[1])
        pa, pb = M @ a + o, M @ b + o
        c0, c1 = int(max(min(pa[0], pb[0]) - pad, 0)), int(min(max(pa[0], pb[0]) + pad + 1, C))
        r0, r1 = int(max(min(pa[1], pb[1]) - pad, 0)), int(min(max(pa[1], pb[1]) + pad + 1, R))
        if c0 >= c1 or r0 >= r1:
            continue
        cc, rr = np.meshgrid(np.arange(c0, c1) + 0.5 - o[0], np.arange(r0, r1) + 0.5 - o[1])
        gx, gy = Mi[0, 0] * cc + Mi[0, 1] * rr, Mi[1, 0] * cc + Mi[1, 1] * rr
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = np.clip(((gx - a[0]) * dx + (gy - a[1]) * dy) / L2, 0, 1) if L2 > 0 else 0.0
        d = np.hypot(gx - (a[0] + t * dx), gy - (a[1] + t * dy))
        mask[r0:r1, c0:c1] = np.maximum(mask[r0:r1, c0:c1], np.clip((weight - d) / upp + 0.5, 0, 1))
    col[:] = col * (1 - mask[..., None]) + np.array(colour, np.float32)[None, None, :] * mask[..., None]
    hm[:] = hm + 0.025 * mask
    return mask


# paint presets: the light grey enamel shows grime blotches that a small stencil plate never does (plates read as
# lighter patches, 2026-12-09): kept even
PAINT = {'vehicle': dict(gloss=0.40), 'enamel': dict(gloss=0.36, scratches=1.2, grime_k=0.06, dust_k=0.015, chips=1.45)}
# text atlases: material -> (paint preset of the surface under it, entries (key, text, ink)), one row each; stencil()
# maps a plate to the text's band of its row
INK = (0.04, 0.04, 0.045)
ATLAS = {'mjtext': ('enamel', [('j750', 'J750', INK), ('nsn', 'NSN 1730-01-491-1557', INK), ('mj1c', 'MJ-1C', INK),
                           ('cap', '3000 LB CAPACITY', INK), ('pump', 'HAND PUMP', INK),
                           ('tire', 'TIRE PRESSURE 95 PSI', INK), ('fuel', 'FUEL TANK JP-8', INK),
                           ('lift', 'LIFT POINT', (0.72, 0.06, 0.05))]),
         'blacktext': ('vehicle', [('diesel', 'DIESEL', (0.85, 0.85, 0.82)), ('kovatch', 'KOVATCH', (0.85, 0.85, 0.82))])}


def atlas_layout(mat):
    """{key: (u0, u1, v0, v1, cap height / row height)}: rows top-down, text from a one-unit margin."""
    entries = ATLAS[mat][1]
    rh = 1.0 / len(entries)
    out = {}
    for i, (key, txt, _) in enumerate(entries):
        _, w = _glyph_strokes(txt)
        cap = 0.70 * rh
        width = (w + 1.4) / 6 * cap
        if width > 0.98:
            cap *= 0.98 / width
            width = 0.98
        vc = 1.0 - (i + 0.5) * rh
        out[key] = (0.0, width, vc - 0.65 * cap, vc + 0.65 * cap, 1 / 1.3)
    return out


def _vehicle(base, n, rng, gloss, scratches=1.0, grime_k=0.16, dust_k=0.035, chips=1.15):
    """Factory paint in service (R-11, MJ-1C): an even coat with a faint mottle and orange peel, grime and dust in soft
    patches, a few fine scratches and rare small chips - no heavy wear (the trailer's paint read as concrete on a
    vehicle body, 2026-12-09)."""
    import numpy as np
    mott = _fbm(n, [n // 5, n // 16], [1.0, 0.5], rng)
    peel = _fbm(n, [3], [1.0], rng)
    grime = np.clip((_fbm(n, [n // 3, n // 9], [1.0, 0.5], rng) - 0.15) * 1.1, 0, 1)
    dust = np.clip(_fbm(n, [n // 2, n // 7], [1.0, 0.4], rng) * 0.8, 0, 1)
    scr = _blur(_lines(n, max(int(n // 40 * scratches), 4), (4, n / 16), rng), 1)
    chip = np.clip((_fbm(n, [max(n // 200, 2), max(n // 90, 3)], [1.0, 0.6], rng) - chips) * 8.0, 0, 1)
    col = np.array(base, np.float32)[None, None, :] * (1 + 0.045 * mott)[..., None]
    col = col * (1 - grime_k * grime[..., None]) * (1 - 0.10 * scr[..., None]) + dust_k * dust[..., None]
    col = col * (1 - chip[..., None]) + np.array((0.42, 0.42, 0.42), np.float32)[None, None, :] * chip[..., None]
    return _maps(col, 0.5 + 0.012 * peel - 0.05 * scr - 0.10 * chip,
                 gloss - 0.12 * grime - 0.06 * dust + 0.02 * peel, 0.6 * chip)


def _glass(base, n, rng):
    import numpy as np
    dirt = np.clip((_fbm(n, [n // 4, n // 12], [1.0, 0.5], rng) - 0.2) * 1.2, 0, 1)
    col = np.array(base, np.float32)[None, None, :] * (1 + 0.15 * dirt)[..., None] + 0.03 * dirt[..., None]
    return _maps(col, np.full((n, n), 0.5), 0.92 - 0.25 * dirt, np.zeros((n, n)))


def _atlas(k, base, n, rng):
    preset, entries = ATLAS[k]
    m = _vehicle(base, n, rng, **PAINT[preset])
    lay = atlas_layout(k)
    for key, txt, ink in entries:
        u0, u1, v0, v1, capf = lay[key]
        cap = capf * (v1 - v0) * n
        unit = cap / 6
        _draw_text(m['colour'], m['height'], txt, (u0 * n + 0.7 * unit, (v0 + v1) / 2 * n - cap / 2), (unit, 0.0),
                   (0.0, unit), ink, align=0.0)
    return m


def _placard(base, n, rng):
    """UN 1863 placard (the diamond of the map): red, a white line inside the edge, the white flame at the top, the
    number in black on a white panel, class 3 at the bottom."""
    import numpy as np
    col = np.array(base, np.float32)[None, None, :] * (1 + 0.03 * _fbm(n, [n // 6], [1.0], rng))[..., None]
    col = np.repeat(col, n, axis=0) if col.shape[0] == 1 else col
    h = np.full((n, n), 0.5, np.float32)
    v, u = (np.mgrid[0:n, 0:n].astype(np.float32) + 0.5) / n
    d = np.abs(u - 0.5) + np.abs(v - 0.5)
    white = np.array((0.93, 0.93, 0.90), np.float32)
    mk = ((d > 0.445) & (d < 0.468)) | ((np.abs(u - 0.5) < 0.30) & (np.abs(v - 0.47) < 0.085))
    for cx, cy, r, ht in ((0.455, 0.655, 0.040, 0.16), (0.50, 0.665, 0.048, 0.20), (0.545, 0.655, 0.040, 0.15)):
        dy = v - cy
        mk |= ((dy < 0) & ((u - cx) ** 2 + dy ** 2 < r * r)) | ((dy >= 0) & (np.abs(u - cx) < r * np.clip(1 - dy / ht, 0, 1) ** 0.7))
    mk |= (np.abs(v - 0.62) < 0.008) & (np.abs(u - 0.5) < 0.11)
    col[mk] = white
    m = _maps(col, h, np.full((n, n), 0.35), np.zeros((n, n)))
    unit = 0.12 * n / 6
    _draw_text(m['colour'], m['height'], '1863', (0.5 * n, 0.47 * n - 3 * unit), (unit, 0), (0, unit), INK, weight=0.7)
    unit = 0.075 * n / 6
    _draw_text(m['colour'], m['height'], '3', (0.5 * n, 0.14 * n - 3 * unit), (unit, 0), (0, unit), white, weight=0.6)
    return m


# R-11 tank: the cylindrical shell mapped by its own UVs (u along it, v round the section from the bottom via +y),
# the stencils painted into its map - patches lying on the curved side shaded lighter (2026-12-09)
TANK = dict(x0=-6.27, x1=1.96, W=1.18, H=0.72, zc=1.83, p=4.0, seg=64)
TANK_DISH = [(1.0, 0.0), (0.985, 0.022), (0.95, 0.045), (0.88, 0.068), (0.76, 0.088), (0.55, 0.103), (0.28, 0.11)]
TANK_DISH_C = 0.112
# side stencils after the photos (left side; the right side the same): x centre, z centre, text, letter height
R11_STENCILS = [(-0.09, 2.18, 'NO SMOKING WITHIN 50 FT', 0.11), (-0.55, 2.03, 'CARGO FIRE AVOID WATER', 0.05),
                (-0.53, 1.86, 'FLAMMABLE', 0.13), (-1.11, 1.36, 'EMERGENCY', 0.06), (-1.11, 1.26, 'SHUT OFF', 0.06),
                (-3.60, 2.18, 'JET FUEL JP-8', 0.185), (-4.07, 1.84, 'F-34', 0.18)]
R11_REAR = [(-0.35, 2.30, 'NO SMOKING', 0.09), (-0.35, 2.17, 'WITHIN 50 FT', 0.09), (-0.35, 1.98, 'FLAMMABLE', 0.10),
            (-0.35, 1.80, 'JET FUEL JP-8', 0.09), (-0.35, 1.64, 'F-34', 0.09)]
R11_INK = (0.80, 0.12, 0.08)
R11_WELDS = [-4.90, -3.53, -2.16, -0.79, 0.58]


def tank_ring(seg):
    """Points (a, y, z, v) round the tank section from the bottom centre via +y (seg + 1, the last = the first at
    v 1), its perimeter and v(a)."""
    T = TANK
    W, H, zc, p = T['W'], T['H'], T['zc'], T['p']
    pt = lambda a: (W * math.copysign(abs(math.cos(a)) ** (2 / p), math.cos(a)),
                    zc + H * math.copysign(abs(math.sin(a)) ** (2 / p), math.sin(a)))
    N = 1440
    acc, prev = [0.0], pt(-math.pi / 2)
    for i in range(1, N + 1):
        q = pt(-math.pi / 2 + 2 * math.pi * i / N)
        acc.append(acc[-1] + math.hypot(q[0] - prev[0], q[1] - prev[1]))
        prev = q
    P = acc[-1]
    vf = lambda a: acc[min(max(int(round((a + math.pi / 2) / (2 * math.pi) * N)), 0), N)] / P
    ring = [(a,) + pt(a) + (vf(a),) for a in (-math.pi / 2 + 2 * math.pi * k / seg for k in range(seg + 1))]
    return ring, P, vf


def tank_side_a(z, sy):
    """Section angle where the tank side (+y: sy 1) is at height z."""
    T = TANK
    s = max(-1.0, min(1.0, (z - T['zc']) / T['H']))
    a = math.asin(math.copysign(abs(s) ** (T['p'] / 2), s))
    return a if sy > 0 else math.pi - a


def _tankskin(base, n, rng):
    import numpy as np
    T = TANK
    L = T['x1'] - T['x0']
    _, P, vf = tank_ring(T['seg'])
    m = _vehicle(base, n, rng, 0.42)
    col, h = m['colour'], m['height']
    v = (np.arange(n, dtype=np.float32) + 0.5) / n
    low = np.clip(1 - np.minimum(v, 1 - v) / 0.14, 0, 1)[:, None]                     # road grime under the tank
    streak = np.clip(_fbm(n, [(n // 3, 5), (n // 7, 3)], [1.0, 0.5], rng) - 0.3, 0, 1)   # rain streaks down the sides
    col *= (1 - 0.18 * low - 0.10 * streak)[..., None]
    m['gloss'] -= 0.12 * low + 0.05 * streak
    for x in R11_WELDS:                                                                  # baffle welds round it
        c = int((x - T['x0']) / L * n)
        col[:, c - 1:c + 2] *= 0.88
        h[:, c - 1:c + 2] += 0.06
    for sy in (1, -1):
        for x, z, txt, cap in R11_STENCILS:
            unit = cap / 6
            uc, vc = (x - T['x0']) / L * n, vf(tank_side_a(z, sy)) * n
            ex = (-sy * unit * n / L, 0.0)
            ey = (0.0, sy * unit * n / P)
            _draw_text(col, h, txt, (uc - 3 * ey[0], vc - 3 * ey[1]), ex, ey, R11_INK)
    return m


def _tankrear(base, n, rng):
    T = TANK
    m = _vehicle(base, n, rng, 0.42)
    for y, z, txt, cap in R11_REAR:
        unit = cap / 6
        uc, vc = (T['W'] - y) / (2 * T['W']) * n, (z - T['zc'] + T['H']) / (2 * T['H']) * n
        ey = (0.0, unit * n / (2 * T['H']))
        _draw_text(m['colour'], m['height'], txt, (uc, vc - 3 * ey[1]), (unit * n / (2 * T['W']), 0.0), ey, R11_INK)
    return m


def textures():
    """{material name: maps} for every ground material."""
    import numpy as np
    out = {}
    for k, (kind, base, span, n) in sorted(MATS.items()):
        rng = np.random.default_rng(sum(map(ord, k)) * 7919)
        if kind == 'fabric':
            m = _fabric(base, n, rng)
        elif kind == 'paint':
            m = _paint(base, n, rng)
        elif kind == 'brushed':
            m = _brushed(base, n, rng)
        elif kind == 'rubber':
            m = _rubber(base, n, rng)
        elif kind == 'plastic':
            m = _plastic(base, n, rng)
        elif kind == 'powder':
            m = _powder(base, n, rng)
        elif kind == 'tread':
            m = _tread(base, n, rng)
        elif kind == 'tyre':
            m = _tyre(base, n, rng)
        elif kind in PAINT:
            m = _vehicle(base, n, rng, **PAINT[kind])
        elif kind == 'glass':
            m = _glass(base, n, rng)
        elif kind == 'atlas':
            m = _atlas(k, base, n, rng)
        elif kind == 'placard':
            m = _placard(base, n, rng)
        elif kind == 'tankskin':
            m = _tankskin(base, n, rng)
        elif kind == 'tankrear':
            m = _tankrear(base, n, rng)
        elif kind == 'plate':
            m = _paint(base, n, rng)
            col, h = m['colour'], m['height']
            for txt, v0, hf, ink in PLATES[k]:
                unit = max(min(int(n * hf / 7), int(n * 0.94 / (len(txt) * 6))), 1)
                _text(col, h, txt, int((v0 + hf / 2) * n) - 3 * unit - unit // 2, (n - len(txt) * 6 * unit) // 2, unit,
                      ink)
        elif kind == 'stencil':
            m = _paint(base, n, rng)
            col, h = m['colour'], m['height']
            for txt, v0 in (('MHU-141/M', 0.75), ('MAX 7600 LB', 0.40), ('TP 50 PSI', 0.05)):
                unit = min(n * 0.2 * 0.62 / 6, n * 0.92 / (_glyph_strokes(txt)[1] + 1.2))
                _draw_text(col, h, txt, (n / 2, (v0 + 0.1) * n - 3 * unit), (unit, 0.0), (0.0, unit),
                           (0.86, 0.85, 0.80))              # white stencil on the olive drab
        elif kind == 'cover':
            m = _face(base, n, rng, [(TEXT, 0.88), (TEXT, 0.12)], (0.86, 0.85, 0.80))
        elif kind == 'exhaust':
            m = _face(base, n, rng, [(TEXT, 0.82), ('ENGINE EXHAUST', 0.18)], (0.80, 0.80, 0.78), band=EXHAUST_BAND)
        elif kind == 'ribbon':
            m = _fabric(base, n, rng)
            col, h = m['colour'], m['height']
            w = int(n * RIBBON_STRIP)
            unit = max(min((w - 10) // 7, (n // 2 - 24) // (len(TEXT) * 6)), 1)
            L = len(TEXT) * 6 * unit
            for strip in range(int(1 / RIBBON_STRIP)):
                c0 = strip * w
                col[:, c0:c0 + 2] *= 0.7                  # hemmed edges
                col[:, c0 + w - 2:c0 + w] *= 0.7
                for k2 in range(2):
                    start = k2 * n // 2 + (n // 2 - L) // 2
                    _text(col, h, TEXT, start, c0 + (w - 7 * unit) // 2, unit, (0.90, 0.89, 0.86), vertical=True)
        elif kind == 'label':
            col = np.full((n, n, 3), base, np.float32) * (1 + 0.03 * _fbm(n, [8], [1.0], rng))[..., None]
            h = np.full((n, n), 0.5, np.float32)
            col[int(n * 0.80):int(n * 0.95)] = (0.70, 0.08, 0.06)
            for txt, at in (('FIRE', 0.62), ('EXTINGUISHER', 0.47), ('HALON 1211', 0.28), ('150 LB', 0.14)):
                unit = min(n * 0.85 / (_glyph_strokes(txt)[1] + 1.2), n / 26)
                _draw_text(col, h, txt, (n / 2, at * n - 3 * unit), (unit, 0.0), (0.0, unit), (0.05, 0.05, 0.05))
            m = _maps(col, h, np.full((n, n), 0.3), np.zeros((n, n)))
        out[material(k)] = m
    return out


# ---------------------------------------------------------------------------------------------- configs (make_f22.py)
def eased(way, step=0.05):
    """Keys sampled from waypoints [(p, dx, dy, dz, ang)], each leg eased in and out (hands start and stop)."""
    out = []
    n = int(round(1 / step))
    for k in range(n + 1):
        p = k / n
        for a, b in zip(way, way[1:]):
            if a[0] <= p <= b[0]:
                t = (p - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 1.0
                t = t * t * (3 - 2 * t)
                out.append((p,) + tuple(x + (y - x) * t for x, y in zip(a[1:], b[1:])))
                break
    return out


def lay_at(mesh, pivot, axis, ang, xy):
    """(dx, dy, dz) laying mesh (turned by ang about axis through pivot) with its footprint centred on xy, on the ramp."""
    pts = [_add(pivot, _rot(_sub(v, pivot), axis, ang)) if ang else v for v in mesh.v]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    z0 = min(p[2] for p in pts)
    return (xy[0] - (x0 + x1) / 2, xy[1] - (y0 + y1) / 2, ground_z(xy[0]) + 0.005 - z0)


def pulled_then_stowed(key, mesh, pivot, axis, ang, pull):
    """Keys [(p, dx, dy, dz, ang)]: pulled by pull (eased) by 0.40, held STOW_HOLD, then at STOW_AT laid at STOW[key]
    turned by ang - two keys 0.002 apart (a few ms), not a 0.05 sample step: sampled, the jump read as a flight across
    the ramp."""
    end = (0.40,) + tuple(pull) + (0.0,)
    keys = [k for k in eased([(0.0, 0.0, 0.0, 0.0, 0.0), end]) if k[0] < end[0]] + [end]
    if end[0] + STOW_HOLD < STOW_AT - 0.005:
        keys.append((end[0] + STOW_HOLD,) + tuple(end[1:]))
    d = lay_at(mesh, pivot, axis, ang, STOW[key])
    return keys + [(STOW_AT,) + tuple(end[1:]), (STOW_AT + 0.002,) + tuple(d) + (ang,), (1.0,) + tuple(d) + (ang,)]


def stowed_at_once(key, mesh, pivot, axis, ang):
    """Keys [(p, dx, dy, dz, ang)] of a plug (1.0, 2026-12-10, the user's choice): in its duct until COVER_STOW, then
    at once laid face up beside the tool cart (STOW[key]) - two keys 0.002 apart, a jump."""
    d = lay_at(mesh, pivot, axis, ang, STOW[key])
    return [(0.0, 0.0, 0.0, 0.0, 0.0), (COVER_STOW, 0.0, 0.0, 0.0, 0.0), (COVER_STOW + 0.002,) + tuple(d) + (ang,),
            (1.0,) + tuple(d) + (ang,)]


def _keys_maps(g, name, src, keys, pivot, axis, inner=None):
    """Graphics chain for keys [(p, dx, dy, dz, ang)]: turned about pivot first, then moved (inner: a transform applied
    before all of it). -> transform name."""
    chain = []
    for i, ax in enumerate(('X', 'Y', 'Z')):
        vals = [k[1 + i] for k in keys]
        if max(vals) - min(vals) > 1e-4:
            m = g('graphics_linear_interpolation', '%s_T%sMap' % (name, ax), Input=src,
                  Map=' %s ' % ' '.join('(%.3f %.4f)' % (k[0], k[1 + i]) for k in keys))
            chain.append(('graphics_translation', '%s_T%s' % (name, ax), dict(Input=m.name + '.Output',
                                                                            Axis=[float(i == j) for j in range(3)])))
    if any(abs(k[4]) > 1e-6 for k in keys):
        m = g('graphics_linear_interpolation', name + '_RMap', Input=src,
              Map=' %s ' % ' '.join('(%.3f %.5f)' % (k[0], k[4]) for k in keys))
        chain.append(('graphics_rotation', name + '_R', dict(Input=m.name + '.Output', Axis=list(axis), Pivot=list(pivot))))
    # outermost first (applied last): the translations after the turn
    for k, (t, n, fields) in enumerate(chain):
        if k + 1 < len(chain):
            fields = dict(fields, InputTransform=chain[k + 1][1] + '.Output')
        elif inner:
            fields = dict(fields, InputTransform=inner + '.Output')
        g(t, n, **fields)
    return chain[0][1] if chain else inner


def configs(obj, dyn, g, D, G):
    """Dynamics (start decision, the crew, triggers, real external power, the R-11's place) and graphics, into the
    base tmd.

    1.0.1 (2026-12-17, the user's scheme), three stages after a cold start:
      1 the crew servicing it - all of it around the aircraft, the cart powering it (no battery needed); ICP OTHR ->
        GRND: LOAD, REFUEL, CREW (call them, at any stop: on the ground, stopped, parking brake, engines off), DONE;
      2 waiting for the pilot (after DONE) - dark, the extinguisher, plugs and covers, chocks and pins, the ladder;
      3 the pilot's (battery on) - the walk-around's plugs, covers, seeker caps and streamers off; the ladder as the
        canopy closes, the chocks and the extinguisher as the brake is released.
    Doing what a crew would not stay for ends the servicing at once (all of it gone): the battery switched on, the APU
    or an engine started, the brake released. All drawn on the aircraft (on the plane its wheels stand on)."""
    vec = lambda v: ('tmvector3d', ' %.4f %.4f %.4f ' % tuple(v))
    eye = ('tmmatrix3d', ' 1.0 0.0 0.0  0.0 1.0 0.0  0.0 0.0 1.0 ')
    o = lambda type_, name, **f: obj(dyn, type_, name, **f)
    out = lambda name, src: o('output', 'GfxOut' + name, Input=src)
    # (the fixed body draws nothing since 1.0.1: its radar altimeter tells an air start)
    o('fixed_body', 'F22GroundFixed', Mass=1000.0, InertiaLength=vec([1.0, 1.0, 1.0]), R0=vec(FIXED_R0), B0=eye)
    o('radar_altimeter', 'F22GndAlt', Body='F22GroundFixed', R0=vec(FIXED_R0), Calibration=('float64', '0.0'))
    # the start: decided once (START_DECIDE) - on the ground, both engines off, the fixed body on the ground
    o('integral_clamped', 'F22GndClock', Input='1.0', Range=' 0.0 10.0 ', Value=0.0)
    o('logic_greater', 'F22GndAfterStart', Input0='F22GndClock.Output', Input1='%.2f' % START_DECIDE[0])
    o('logic_greater', 'F22GndBeforeDecide', Input0='%.2f' % START_DECIDE[1], Input1='F22GndClock.Output')
    o('logic_greater', 'F22GndEarly', Input0='%.2f' % SNAP_S, Input1='F22GndClock.Output')
    o('logic_greater', 'F22GndLow', Input0='%.1f' % AIR_START_M, Input1='F22GndAlt.Output')
    o('logic_and', 'F22GndColdStart', Inputs=' F22GndAfterStart.Output F22GndBeforeDecide.Output Engine1NotRunning.Output '
      'Engine2NotRunning.Output OnGroundSensor.Output F22GndLow.Output ')
    o('mixlinear', 'F22GndShowRate', Input0='F22GndColdStart.Output', Input1='0.0', Weight0=20.0, Weight1=0.0)
    o('integral_clamped', 'F22GndShowLatch', Input='F22GndShowRate.Output', Range=' 0.0 1.0 ', Value=0.0)
    o('logic_greater', 'F22GndShown', Input0='F22GndShowLatch.Output', Input1='0.5')
    # once airborne (make_f22 F22PhFlown, latched) the start's items are hidden for the rest of the flight
    o('logic_invert', 'F22GndNotShown', Input='F22GndShown.Output')
    o('logic_or', 'F22GndHidden', Inputs=' F22GndNotShown.Output F22PhFlown.Output ')
    # the brake released after the start (latched): the start's items gone
    o('logic_and', 'F22GndBrakeOff', Inputs=' F22GndShown.Output ParkingBrakeOff.Output ')
    o('mixlinear', 'F22GndMovedRate', Input0='F22GndBrakeOff.Output', Input1='0.0', Weight0=20.0, Weight1=0.0)
    o('integral_clamped', 'F22GndMovedLatch', Input='F22GndMovedRate.Output', Range=' 0.0 1.0 ', Value=0.0)
    o('logic_greater', 'F22GndMoved', Input0='F22GndMovedLatch.Output', Input1='0.5')
    o('logic_or', 'F22GndStartGone', Inputs=' F22GndHidden.Output F22GndMoved.Output ')
    o('logic_invert', 'F22GndStartOn', Input='F22GndStartGone.Output')
    # the pilot's (stage 3): the battery on (or the APU turning - a preset may start with it); the ladder
    # LADDER_AFTER_S into the canopy's closing (the canopy runs CANOPY_RATE of its travel a second from open, 1.0)
    o('logic_greater', 'F22GndCanopyClosing', Input0='%.3f' % (1.0 - LADDER_AFTER_S * CANOPY_RATE),
      Input1='CanopySequence.Output')
    o('logic_greater', 'F22GndApuTurning', Input0='APUN1.Output', Input1='0.05')
    o('logic_or', 'F22GndPilotIn', Inputs=' BatterySwitchSetOn.Output F22GndApuTurning.Output ')
    trig = {'Ladder': ('F22GndCanopyClosing', LADDER_S), 'Cover': ('F22GndPilotIn', COVER_S)}
    for item, (t, dur) in trig.items():
        o('logic_or', 'F22Gnd%sGo' % item, Inputs=' %s.Output F22GndMoved.Output ' % t)
        o('logic_and', 'F22Gnd%sGoShown' % item, Inputs=' F22Gnd%sGo.Output F22GndShown.Output ' % item)
        o('logic_and', 'F22Gnd%sSnap' % item, Inputs=' F22Gnd%sGoShown.Output F22GndEarly.Output ' % item)
        o('mixlinear', 'F22Gnd%sRate' % item, Input0='F22Gnd%sGoShown.Output' % item, Input1='F22Gnd%sSnap.Output' % item,
          Weight0=1.0 / dur, Weight1=50.0)
        o('integral_clamped', 'F22Gnd%sProg' % item, Input='F22Gnd%sRate.Output' % item, Range=' 0.0 1.0 ', Value=0.0)
        o('logic_greater', 'F22Gnd%sOff' % item, Input0='F22Gnd%sProg.Output' % item, Input1='0.001')
        o('logic_invert', 'F22Gnd%sOn' % item, Input='F22Gnd%sOff.Output' % item)
        out('F22Gnd%sProg' % item, 'F22Gnd%sProg.Output' % item)

    # ---- the crew (stage 1; or called at any stop): there while F22GndCrew and the aircraft may be serviced (on the
    # ground, stopped, parking brake: refuel_f22 F22RefuelCanStart)
    o('logic_and', 'F22GndEnginesOff', Inputs=' Engine1NotRunning.Output Engine2NotRunning.Output ')
    o('logic_invert', 'F22GndEngineRuns', Input='F22GndEnginesOff.Output')
    o('variable', 'F22GndCrew', Value='0.0')
    o('event_value', 'F22GndCrewArrive', Input='1.0', Events=' F22GndCrew.Set ')
    o('event_value', 'F22GndCrewLeave', Input='0.0', Events=' F22GndCrew.Set F22PilotAwayOff.Trigger ')
    # at the cold start, from its decision - in the start's first SNAP_S only (in game 2026-12-17: the brake set again on
    # the runway before take-off raised it once more, and the whole crew came out there)
    o('logic_and', 'F22GndCrewAtStart', Inputs=' F22GndShown.Output F22RefuelCanStart.Output F22GndEarly.Output ')
    o('event_edge_rising', 'F22GndCrewStartEv', Input='F22GndCrewAtStart.Output',
      Events=' F22GndCrewArrive.Trigger F22PilotAwayOn.Trigger ', Value=1.0, Threshold=0.5)
    # the pilot (the figure seen from outside, make_f22.py) not in the aircraft yet while the start's crew works - in
    # it from the crew's leaving (DONE, or the battery / APU / an engine / the brake off). A crew called later at a
    # stop leaves him in (the user, 2026-12-18)
    o('variable', 'F22PilotAway', Value='0.0')
    o('event_value', 'F22PilotAwayOn', Input='1.0', Events=' F22PilotAway.Set ')
    o('event_value', 'F22PilotAwayOff', Input='0.0', Events=' F22PilotAway.Set ')
    # called (ICP GRND -> CREW): on the ground, stopped, brake set, both engines off - else nothing
    o('logic_and', 'F22GndCrewCanCall', Inputs=' F22RefuelCanStart.Output F22GndEnginesOff.Output ')
    o('event_demultiplexer', 'F22GndCrewCall', InputSelect='F22GndCrewCanCall.Output',
      Events=' DEV0.Trigger F22GndCrewArrive.Trigger ')
    # DONE (ICP GRND): the crew, the R-11 and a refuel going on - all of it ends
    o('event_value', 'F22GndDone', Input='1.0',
      Events=' F22GndCrewLeave.Trigger F22RefuelStop.Trigger F22RefuelCrewGone.Trigger ')
    # what ends it at once: the battery switched on, the APU turning, an engine running (rising), the aircraft no longer
    # parked (falling)
    for name, src in (('Batt', 'BatterySwitchSetOn'), ('Apu', 'F22GndApuTurning'), ('Eng', 'F22GndEngineRuns')):
        o('event_edge_rising', 'F22GndCrewEnd' + name, Input=src + '.Output', Events=' F22GndCrewLeave.Trigger ',
          Value=1.0, Threshold=0.5)
    o('event_edge_falling', 'F22GndCrewEndPark', Input='F22RefuelCanStart.Output', Events=' F22GndCrewLeave.Trigger ',
      Value=0.0, Threshold=0.5)
    o('logic_and', 'F22GndCrewOn', Inputs=' F22GndCrew.Output F22RefuelCanStart.Output ')
    o('logic_invert', 'F22GndCrewOff', Input='F22GndCrewOn.Output')

    # ---- the R-11's place: latched at each refuel call (refuel_f22 F22RefuelOnSet) - hot with an engine running, else
    # cold; the crew's own truck is the cold one. An engine started during a cold refuel ends it (the truck behind the
    # tail, in the exhaust).
    o('variable', 'F22RfHot', Value='0.0')
    o('event_value', 'F22RfHotSet', Input='F22GndEngineRuns.Output', Events=' F22RfHot.Set ')
    o('event_value', 'F22RfColdStop', Input='0.0', Events=' F22RefuelStop.Trigger F22RefuelCrewGone.Trigger ')
    o('event_demultiplexer', 'F22RfColdEnd', InputSelect='F22RfHot.Output', Events=' F22RfColdStop.Trigger DEV0.Trigger ')
    o('event_edge_rising', 'F22RfColdEndEv', Input='F22GndEngineRuns.Output', Events=' F22RfColdEnd.Trigger ',
      Value=1.0, Threshold=0.5)
    o('logic_invert', 'F22RfCold', Input='F22RfHot.Output')
    o('logic_and', 'F22RfColdCall', Inputs=' F22RefuelCrew.Output F22RfCold.Output ')
    o('logic_or', 'F22RfTruckC', Inputs=' F22GndCrewOn.Output F22RfColdCall.Output ')
    o('logic_and', 'F22RfTruckH', Inputs=' F22RefuelCrew.Output F22RfHot.Output F22GndCrewOff.Output ')
    o('logic_or', 'F22RfAnyCrew', Inputs=' F22GndCrewOn.Output F22RefuelCrew.Output ')
    o('logic_greater', 'F22GndCombatAboard', Input0='F22CombatLoad.Output', Input1='0.5')

    # hide signals (1 = hidden): name -> what shows it (logic_and of these), or for the start's items what hides them
    shows = {'Crew': ' F22GndCrewOn.Output ',
             'TrailerMsl': ' F22GndCrewOn.Output F22GndNotCombat.Output ',    # on the trailer with the CLEAN load
             'Serv': ' F22RfAnyCrew.Output ',                                 # the tool cart
             'Ext': ' F22GndExtOn.Output ', 'Chock': ' F22GndExtOn.Output ',
             'R11C': ' F22RfTruckC.Output ', 'R11CStow': ' F22RfTruckC.Output F22RfHoseOff.Output ',
             'RfHoseC': ' F22RfTruckC.Output F22RefuelOn.Output ',
             'R11H': ' F22RfTruckH.Output ', 'R11HStow': ' F22RfTruckH.Output F22RfHoseOff.Output ',
             'RfHoseH': ' F22RfTruckH.Output F22RefuelOn.Output '}
    o('logic_invert', 'F22GndNotCombat', Input='F22GndCombatAboard.Output')
    o('logic_invert', 'F22RfHoseOff', Input='F22RefuelOn.Output')
    # the extinguisher and the chocks: the start's (until the brake), or with any crew
    o('logic_or', 'F22GndExtOn', Inputs=' F22GndStartOn.Output F22RfAnyCrew.Output ')
    for k, ins in shows.items():
        o('logic_and', 'F22GndShow' + k, Inputs=ins)
        o('logic_invert', 'F22GndHide' + k, Input='F22GndShow%s.Output' % k)
    hides = {'Start': ' F22GndStartGone.Output ',                               # the ladder (moves with its own progress)
             'CoverOn': ' F22GndHidden.Output F22GndCoverOff.Output '}          # plugs, covers, streamers, pins
    for k, ins in hides.items():
        o('logic_or', 'F22GndHide' + k, Inputs=ins)
    all_hides = list(shows) + list(hides)
    for k in all_hides:
        out('F22GndHide' + k, 'F22GndHide%s.Output' % k)
    # real external power (stage 1): the cart there and plugged - the crew's - with or without the battery; the bus tie
    # then closes without it too (the donor's needs the battery switch), so both AC buses and the displays come on.
    # (the donor's chain ran it from the APU only)
    o('logic_and', 'F22GpuPower', Inputs=' F22GndCrewOn.Output ')
    ep = D['ExternalPowerConnected']
    assert ep.type == 'logic_and' and ep.get('Inputs').split() == ['APUAvailable.Output'], ep.get('Inputs')
    ep.type = 'logic_or'
    ep.set('Inputs', ' APUAvailable.Output F22GpuPower.Output ', 'string8')
    o('logic_or', 'F22BattOrGpu', Inputs=' BatterySwitchOn.Output F22GpuPower.Output ')
    tie = D['ACBusTieDesired']
    assert tie.get('Inputs').split() == ['BusTieSwitch.Output', 'BatterySwitchOn.Output', 'ACBusTieDesired0.Output'], \
        tie.get('Inputs')
    tie.set('Inputs', ' BusTieSwitch.Output F22BattOrGpu.Output ACBusTieDesired0.Output ', 'string8')

    # the live plane (1.0.1): the wheels' contact points from the struts and tyres now, against the reference the
    # geometry stands on (ground_z) - the main wheels' line raised by PlaneDz, the slope turned by PlaneTilt (rad about
    # +y through the main contact line: a positive turn lowers what is forward)
    o('mixlinear', 'F22GndPlaneN', Input0='JointNoseGearLower.Output', Input1='F22TyreSquashN.Output', Weight0=1.0,
      Weight1=1.0)
    for side in ('L', 'R'):
        o('mixlinear', 'F22GndPlane' + side, Input0='Joint%sGearLower.Output' % {'L': 'Left', 'R': 'Right'}[side],
          Input1='F22TyreSquash%s.Output' % side, Weight0=WHEEL_ARM, Weight1=1.0)
    o('mixlinear', 'F22GndPlaneM', Input0='F22GndPlaneL.Output', Input1='F22GndPlaneR.Output', Weight0=0.5, Weight1=0.5)
    o('mixlinear', 'F22GndPlaneDz', Input0='F22GndPlaneM.Output', Input1='1.0', Weight0=1.0, Weight1=-REF_STRUT['M'])
    o('mixlinear', 'F22GndPlaneDn', Input0='F22GndPlaneN.Output', Input1='1.0', Weight0=1.0,
      Weight1=-(REF_STRUT['N'] + NOSE_TRIM))
    o('mixlinear', 'F22GndPlaneTilt', Input0='F22GndPlaneDn.Output', Input1='F22GndPlaneDz.Output',
      Weight0=-1.0 / PLANE_BASE, Weight1=1.0 / PLANE_BASE)
    # the ladder (in game 2026-12-17: turned with the plane, its hooks came off the sill by up to 13 cm on a light
    # aircraft): it hangs on its hooks - swung about them (rad about +x) to put its foot on the live plane - until it
    # comes down; once it lies on the ramp it takes the plane's turn and lift
    yt, zt = LADDER_TOP
    xl = sum(LADDER_X) / 2
    o('mixlinear', 'F22GndLadFoot', Input0='F22GndPlaneDz.Output', Input1='F22GndPlaneTilt.Output', Weight0=1.0,
      Weight1=-(xl - PLANE_X0))
    o('mixlinear', 'F22GndLadUp', Input0='F22GndLadderProg.Output', Input1='1.0', Weight0=-1.0, Weight1=1.0)
    o('product', 'F22GndLadSwing0', Inputs=' F22GndLadFoot.Output F22GndLadUp.Output ')
    o('mixlinear', 'F22GndLadSwing', Input0='F22GndLadSwing0.Output', Input1='0.0',
      Weight0=1.0 / (LADDER_FOOT_Y - yt), Weight1=0.0)
    o('product', 'F22GndLadDz', Inputs=' F22GndPlaneDz.Output F22GndLadderProg.Output ')
    o('product', 'F22GndLadTilt', Inputs=' F22GndPlaneTilt.Output F22GndLadderProg.Output ')
    for nm in ('F22GndPlaneDz', 'F22GndPlaneTilt', 'F22GndLadSwing', 'F22GndLadDz', 'F22GndLadTilt'):
        out(nm, nm + '.Output')

    # the AIM-9X seeker caps: with the plugs, and only while the missile is aboard (weapons_f22: HeldHidden)
    import weapons_f22
    aim9 = [m for m in weapons_f22.missiles() if m['kind'] == '9x']
    for m in aim9:
        o('logic_or', 'F22GndHideAim9' + m['side'], Inputs=' F22GndHideCoverOn.Output %sHeldHidden.Output ' % m['name'])
        out('F22GndHideAim9' + m['side'], 'F22GndHideAim9%s.Output' % m['side'])
    all_hides += ['Aim9' + m['side'] for m in aim9]

    # graphics
    for name in ['F22GndHide' + k for k in all_hides] + ['F22Gnd%sProg' % k for k in trig] + \
            ['F22GndPlaneDz', 'F22GndPlaneTilt', 'F22GndLadSwing', 'F22GndLadDz', 'F22GndLadTilt']:
        g('graphics_input', 'Gfx' + name, InputID=('uint32', 'GfxOut%s.Output' % name))
    fus = {'PositionID': ('uint32', 'Fuselage.R'), 'OrientationID': ('uint32', 'Fuselage.Q')}

    def draw(part, hide, xform=None):
        f = dict(GeometryList=' %s ' % part, InputHide='GfxF22GndHide%s.Output' % hide, **fus)
        if xform:
            f['InputTransform'] = xform + '.Output'
        g('rigidbodygraphics', part, **f)

    # (Where the pieces stand: in the aircraft's own frame, on the plane its wheels stand on - no correction. A radar
    # altimeter at each piece moved it by the ground under it until 2026-12-11: right on a ramp that is the terrain
    # itself (Oslo), but the ray sees the terrain only - at Courchevel, the runway a model above the terrain, the chocks,
    # extinguisher and tool cart sank under the runway; the aircraft's wheels are on the real surface, whatever it is.)
    def on_plane(tag, inner=None, tilt='F22GndPlaneTilt', dz='F22GndPlaneDz'):
        """The live plane's turn and lift, applied last (after an item's own motion) -> transform name."""
        f = dict(Input='Gfx%s.Output' % tilt, Axis=[0.0, 1.0, 0.0], Pivot=[PLANE_X0, 0.0, PLANE_Z0])
        if inner:
            f['InputTransform'] = inner + '.Output'
        g('graphics_rotation', 'Ground_%sPlaneR' % tag, **f)
        g('graphics_translation', 'Ground_%sPlaneZ' % tag, Input='Gfx%s.Output' % dz, Axis=[0.0, 0.0, 1.0],
          InputTransform='Ground_%sPlaneR.Output' % tag)
        return 'Ground_%sPlaneZ' % tag

    ramp = on_plane('Ramp')                    # one shared by everything standing on the ramp without a motion
    pivot, axis, keys = ladder_motion()
    yt, zt = LADDER_TOP
    g('graphics_rotation', 'Ground_LadderSwing', Input='GfxF22GndLadSwing.Output', Axis=[1.0, 0.0, 0.0],
      Pivot=[sum(LADDER_X) / 2, yt, zt])
    move = _keys_maps(g, 'Ground_LadderMove', 'GfxF22GndLadderProg.Output', keys, pivot, axis, 'Ground_LadderSwing')
    draw('Ground_Ladder', 'Start', on_plane('Ladder', move, 'F22GndLadTilt', 'F22GndLadDz'))
    for side in ('L', 'R'):
        draw('Ground_CoverK' + side, 'CoverOn')
        draw('Ground_ExhaustK' + side, 'CoverOn')
    for m in aim9:
        held = next(n for n in G if n.type == 'rigidbodygraphics' and n.name == m['held'])
        xf = held.get('InputTransform')         # the trapeze chain the missile rides
        draw('Ground_Aim9Cap' + m['side'], 'Aim9' + m['side'], xf[:-len('.Output')] if xf else None)
    for key in ('N', 'L', 'R'):
        draw('Ground_Chock' + key, 'Chock', ramp)
    draw('Ground_RbfStart', 'CoverOn')
    draw('Ground_RbfGear', 'CoverOn')
    draw('Ground_Ext', 'Ext', ramp)
    draw('Ground_Tools', 'Serv', ramp)
    draw('Ground_Mj1', 'Crew', ramp)
    draw('Ground_Cart', 'Crew', ramp)
    draw('Ground_CartHose', 'Crew', ramp)       # (its plug runs on into the fuselage: the turn may lower it)
    draw('Ground_Trailer', 'Crew', ramp)
    draw('Ground_TrailerLoad', 'TrailerMsl', ramp)
    draw('Ground_TrailerMsl', 'TrailerMsl', ramp)
    for tag in ('C', 'H'):
        draw('Ground_R11' + tag, 'R11' + tag, ramp)
        draw('Ground_R11%sStow' % tag, 'R11%sStow' % tag, ramp)
        draw('Ground_RfHose' + tag, 'RfHose' + tag, ramp)
        draw('Ground_RfWire' + tag, 'R11' + tag, ramp)
    return sorted(n.name for n in G if n.type == 'rigidbodygraphics' and n.name.startswith('Ground_'))
