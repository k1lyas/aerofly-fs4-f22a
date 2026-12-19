"""Buffet shake (1.0 stage 5, 2026-12-10): the airframe really shakes and the pilot's head shakes more.

1. Airframe: an oscillating buffet load on the fuselage at the cockpit - the game's rigid airframe stands in for its
   bending modes, so the cockpit moves as a real one does at the seat (a few tenths of g). Quasi-random: several
   frequencies with no common period, slow swells, and now and then a burst of hard jolts (a vortex bursting, a gust
   on a loaded wing). Light buffet (onset) is a fine high buzz, heavy buffet lower and harder - the simulator seat
   patent's rule (3-20 Hz, frequency down and amplitude up with angle of attack); NASA's F/A-18 and F-15 fin data
   put the aerodynamic peaks at 15-33 Hz, lower with angle of attack.
2. Pilot: the eye camera rides on a light 'head' body on a spring to the fuselage with the seated body's vertical
   resonance (ISO 2631 whole-body vibration: 4-8 Hz, the head moving 1.5-2.5 x the seat there), well damped - the
   airframe's shake reaches it and is amplified as in a real body. The neck holds most of the g load (a force from the
   accelerometer), so pulling g does not sag the view: the old soft camera spring swayed like jelly (2026-12-07).

Intensity: F22ShakeBuffet - the F-22's own (2026-12-10: the shared F22Buffet, the rumble sound's, shook the jet 'like
an old banger' in every 9 g turn). Flight test found the F-22's tail buffet above ~18 deg angle of attack (Flight
International, the F/A-22 fin buffet fix) and the jet is built to fly high alpha with the pilot hardly noticing ('the
enhanced maneuverability features of the F-22 are transparent to the pilot', USAF): so from 18 deg (full at ~46 deg),
g alone (a fast 9 g turn, low alpha) half as much, fading out at low speed as F22Buffet. Config-only: no conversion."""
import math

SHAKE_G = 0.20                # vertical load at the cockpit at full buffet (g) - estimate (0.30: too rough, 2026-12-10)
SHAKE_LAT = 0.35              # lateral share
SHAKE_MASS = 25000.0          # kg the force is sized on (a combat-loaded F-22)
KICK = 1.4                    # a burst's heavy band, x (2.5: jolts too big and too far apart; 1.6, 2026-12-10)
SHAKE_AOA = ((0.314, 0.0), (0.52, 0.5), (0.80, 1.0))     # rad -> share: 18 deg onset, 30 deg half, 46 deg full
SHAKE_LOAD = 0.5              # g's part (F22BuffetLoad: 6 g .. 11 g) against the angle of attack's
LIGHT = ((11.3, 0.55), (14.1, 0.45))               # Hz, weight: the onset buzz
HEAVY = ((4.7, 0.45), (6.3, 0.35), (8.1, 0.20))    # deep buffet
LATERAL = ((5.9, 0.5), (9.3, 0.5))
SWELL = (0.61, 1.13)          # slow amplitude swells, Hz (0.61..1.09 of the level: a steady shake, no long lulls)
GATE = (0.29, 0.47, 0.60)     # bursts: two slow waves near their peak together (> 0.60 of the product): ~every 2 s
                              # (0.23 / 0.37 / 0.80: every ~13 s, too far apart, in-game 2026-12-10)

# the speed brake's turbulence (make_f22 F22AirBrakeBuffet, 0..1, 2026-12-19): a light buzz at full strength, the
# shake's level BRAKE_SHAKE (the light band; its rattle comes with it: gload_mix BY_BUFFET, light from 0.2)
BRAKE_SHAKE = 0.35
# its strength against the brake's (brake out x q share): as is up to ~300 kt, half above 400 kt (too strong there, the
# user 2026-12-19) - 400 kt is a share of 0.63, 500 kt 1.0
BRAKE_SHAKE_BY = ((0.0, 0.0), (0.33, 0.33), (0.63, 0.32), (1.0, 0.5))

HEAD = 'F22Head'
HEAD_MASS = 5.0               # kg (head and helmet)
# fore-aft / lateral / vertical. The seated body's 4-8 Hz first (4 / 3 / 5, zeta 0.4): the view swayed on a light roll
# (the eye sits above the roll axis) and sank too deep under g (in-game 2026-12-10)
HEAD_HZ = {'x': 8.0, 'y': 8.0, 'z': 8.0}
HEAD_ZETA = 0.60
HEAD_ROT_HZ = 12.0            # the view's direction follows the cockpit (light-body mounts stay under ~100 rad/s)
HEAD_INERTIA = (0.3, 0.3, 0.3)
NECK_HOLD = 0.85              # share of the head's g load the neck takes: 9 g sinks the view ~0.5 cm on our mount
                              # (0.50 / ~1.6 cm: too low at 8.9 g by the HUD, in-game 2026-12-10; the stock camera's
                              # own sag under g comes on top, as before)
# the body's bounce in the seat: a mount stiff enough for rolls and g passes the cockpit's shake almost 1:1 (0.4 mm
# rms at full buffet, too little to see); the head is driven too, opposite to the cockpit, so it moves (1 + DRIVE) x -
# the seated body's amplification at 4-8 Hz that the stiff mount leaves out. Offline model (shake_model): full buffet
# 1.5 mm rms, jolts ~5 mm about every 2 s (the first build: 1.3 mm, 6.6 mm every 13 s)
HEAD_DRIVE = 2.4


def apply(ns):
    obj, dyn, D, EYE = ns['obj'], ns['dyn'], ns['D'], ns['EYE']
    at = D['GearInput']
    vec = lambda v: ('tmvector3d', ' %.4f %.4f %.4f ' % tuple(v))
    eye = ('tmmatrix3d', ' 1.0 0.0 0.0  0.0 1.0 0.0  0.0 0.0 1.0 ')

    def o(type_, name, **f):
        obj(dyn, type_, name, at, **f)
        return name + '.Output'

    sine = ' %s ' % ' '.join('(%.4f %.5f)' % (k / 16.0, math.sin(2 * math.pi * k / 16.0)) for k in range(17))

    def wave(name, hz, phase=0.0):
        """sin(2 pi hz t + phase) from the sim time (failures_f22 F22SimTime)."""
        p = o('product', name + 'Ph', Inputs=' F22SimTime.Output %.4f ' % hz)
        if phase:
            p = o('mixlinear', name + 'PhO', Input0=p, Input1='1.0', Weight0=1.0, Weight1=phase / (2 * math.pi))
        c = o('clamp_cyclic', name + 'Cy', Input=p, Range=('string8', ' 0.0 1.0 '))
        return o('linear_interpolation', name, Input=c, Map=sine)

    def blend(name, parts):
        """sum of (signal, weight)"""
        acc, w0 = parts[0]
        acc = o('mixlinear', name + '0', Input0=acc, Input1='0.0', Weight0=w0, Weight1=0.0)
        for i, (s, w) in enumerate(parts[1:], 1):
            acc = o('mixlinear', '%s%d' % (name, i), Input0=acc, Input1=s, Weight0=1.0, Weight1=w)
        return acc

    aoa = o('linear_interpolation', 'F22ShakeAoa', Input='PitotTube.AngleOfAttack',
            Map=' %s ' % ' '.join('(%.3f %.2f)' % p for p in SHAKE_AOA))
    load = o('linear', 'F22ShakeLoad', Input='F22BuffetLoad.Output', Scaling=SHAKE_LOAD)
    any_ = o('maximum', 'F22ShakeAny', Inputs=' %s %s ' % (aoa, load))
    flight = o('product', 'F22ShakeFlight', Inputs=' %s F22BuffetSpeed.Output ' % any_)
    brake = o('linear_interpolation', 'F22ShakeAirBrakeBy', Input='F22AirBrakeBuffet.Output',
              Map=' %s ' % ' '.join('(%.2f %.2f)' % p for p in BRAKE_SHAKE_BY))
    brake = o('linear', 'F22ShakeAirBrake', Input=brake, Scaling=BRAKE_SHAKE)
    B = o('maximum', 'F22ShakeBuffet', Inputs=' %s %s ' % (flight, brake))
    light = blend('F22ShakeLight', [(wave('F22ShakeL%d' % i, hz, 0.7 * i), w) for i, (hz, w) in enumerate(LIGHT)])
    heavy = blend('F22ShakeHeavy', [(wave('F22ShakeH%d' % i, hz, 1.3 * i), w) for i, (hz, w) in enumerate(HEAVY)])
    lat = blend('F22ShakeLat', [(wave('F22ShakeY%d' % i, hz, 2.1 * i), w) for i, (hz, w) in enumerate(LATERAL)])
    s1, s2 = wave('F22ShakeSw0', SWELL[0]), wave('F22ShakeSw1', SWELL[1], 1.0)
    swell = o('mixlinear', 'F22ShakeSwell', Input0=s1, Input1=s2, Weight0=0.12, Weight1=0.12, Offset=0.85)
    g1, g2 = wave('F22ShakeG0', GATE[0]), wave('F22ShakeG1', GATE[1], 2.0)
    gp = o('product', 'F22ShakeGateP', Inputs=' %s %s ' % (g1, g2))
    gate = o('linear_interpolation', 'F22ShakeGate', Input=gp, Map=' (%.2f 0.0) (1.0 1.0) ' % GATE[2])
    kick = o('mixlinear', 'F22ShakeKick', Input0=gate, Input1='1.0', Weight0=KICK - 1.0, Weight1=1.0)   # 1..KICK
    # the band moves down as the buffet deepens: light x 0.5 B (1 - 0.7 B), heavy x B^2
    b2 = o('product', 'F22ShakeB2', Inputs=' %s %s ' % (B, B))
    wl = o('mixlinear', 'F22ShakeWL', Input0=B, Input1=b2, Weight0=0.50, Weight1=-0.50 * 0.7)
    lz = o('product', 'F22ShakeLZ', Inputs=' %s %s ' % (light, wl))
    hz_ = o('product', 'F22ShakeHZ', Inputs=' %s %s %s %s ' % (heavy, b2, swell, kick))
    z = o('mixlinear', 'F22ShakeZRaw', Input0=lz, Input1=hz_, Weight0=1.0, Weight1=1.0)
    y = o('product', 'F22ShakeYRaw', Inputs=' %s %s %s %.3f ' % (lat, b2, swell, SHAKE_LAT))
    # force: z, y in units of SHAKE_G x SHAKE_MASS (bursts reach KICK x 1.2); the force objects take 0..1 one way
    f_max = SHAKE_G * 9.81 * SHAKE_MASS * KICK * 1.2
    for comp, sig, axis in (('Z', z, (0.0, 0.0, 1.0)), ('Y', y, (0.0, 1.0, 0.0))):
        u = o('linear', 'F22Shake%sU' % comp, Input=sig, Scaling=1.0 / (KICK * 1.2))
        pos = o('maximum', 'F22Shake%sPos' % comp, Inputs=' %s 0.0 ' % u)
        neg_raw = o('linear', 'F22Shake%sNegRaw' % comp, Input=u, Scaling=-1.0)
        neg = o('maximum', 'F22Shake%sNeg' % comp, Inputs=' %s 0.0 ' % neg_raw)
        for tag, ctl, sgn in (('Pos', pos, 1.0), ('Neg', neg, -1.0)):
            obj(dyn, 'force', 'F22ShakeForce%s%s' % (comp, tag), at, Body='Fuselage', R0=vec(EYE),
                X0=vec([sgn * a for a in axis]), MaxForce=f_max, Control=ctl)
            obj(dyn, 'force', 'F22HeadBounce%s%s' % (comp, tag), at, Body=HEAD, R0=vec(EYE),
                X0=vec([-sgn * a for a in axis]), MaxForce=f_max / SHAKE_MASS * HEAD_MASS * HEAD_DRIVE, Control=ctl)
    # ---- the head: a light body on the seated body's spring, the eye camera on it
    w = {a: 2 * math.pi * hz for a, hz in HEAD_HZ.items()}
    kf = {a: HEAD_MASS * w[a] ** 2 for a in w}
    df = {a: 2 * HEAD_ZETA * HEAD_MASS * w[a] for a in w}
    inertia = HEAD_MASS * HEAD_INERTIA[0] ** 2 / 12.0
    kt = inertia * (2 * math.pi * HEAD_ROT_HZ) ** 2
    dt = 2 * 0.7 * inertia * 2 * math.pi * HEAD_ROT_HZ
    obj(dyn, 'rigidbody', HEAD, at, Mass=HEAD_MASS, InertiaLength=vec(HEAD_INERTIA), R0=vec(EYE), B0=eye)
    obj(dyn, 'jointlinear', 'Joint' + HEAD, at, Body0='Fuselage', Body1=HEAD, R0=vec(EYE),
        Kfx=kf['x'], Kfy=kf['y'], Kfz=kf['z'], Dfx=df['x'], Dfy=df['y'], Dfz=df['z'],
        Ktx=kt, Kty=kt, Ktz=kt, Dtx=dt, Dty=dt, Dtz=dt, ForceMax=1.0e5, TorqueMax=1.0e4)
    # the neck: up along the head by NECK_HOLD x its g load (the accelerometer's reading, m/s^2, positive pulling)
    hold_max = HEAD_MASS * 9.81 * 12.0
    hold = o('linear', 'F22HeadHoldU', Input='Accelerometer.Acceleration', Scaling=NECK_HOLD * HEAD_MASS / hold_max)
    hold = o('clamp', 'F22HeadHold', Input=hold, Range=' 0.0 1.0 ')
    obj(dyn, 'force', 'F22HeadNeck', at, Body=HEAD, R0=vec(EYE), X0=vec((0.0, 0.0, 1.0)), MaxForce=hold_max,
        Control=hold)
    cam = D['CameraPilot']
    assert cam.get('Body').strip() == 'Fuselage', cam.get('Body')
    cam.set('Body', HEAD, 'string8')
    print('shake: buffet %.2f g at the cockpit (bursts x %.1f), head %s Hz, zeta %.2f, bounce x %.1f, the eye camera on %s'
          % (SHAKE_G, KICK, '/'.join('%.0f' % HEAD_HZ[a] for a in 'xyz'), HEAD_ZETA, 1 + HEAD_DRIVE, HEAD))
