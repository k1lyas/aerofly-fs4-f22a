"""Air data: the real calibrated airspeed (1.0, stage 1, 2026-12-07).

Calibrated airspeed. The game's pitot gives the total pressure as if there were no shock in front of the probe
(isentropic, p0 / p = (1 + 0.2 M^2)^3.5, also above M1), and the airspeeds computed from it read high when supersonic
(measured in game 2026-12-07: M2.34 at 34700 ft shows 1022 KCAS, a real air data computer 827; M1.51 at
5200 ft 935 against 920). A real probe sits behind a normal shock: its total pressure follows the Rayleigh pitot
formula, and CAS is the speed that gives that impact pressure at sea level. F22Cas does that from the game's Mach
(its own, right) and static pressure: qc = p (f(M) - 1), CAS = the sea level speed of that qc - the same numbers as the
game's below M1. It feeds the HUD and the game's speed readout, the overspeed and flutter limits, the autothrottle and
the other airspeed thresholds. The flight control gain schedules stay on the game's airspeed they were tuned against
(FCS_KEEP).

Speed limits (tried and dropped, 2026-12-07): an engine governor on the command after the lever - a table of command
by speed first ("reaches 815-817 and cuts the thrust itself", like a switch), then an integrating governor ("the
afterburner pulses on and off with the speed floating"). The game's jet_engine has no input but its command, and its
thrust steps at the dry / afterburner boundary (0.8): a command loop cannot settle between. The top speeds are the
drag's again (make_f22 WAVE_ALT, refitted the same day to ~800 real KCAS from the DATA page videos).
"""
import math, re

KT = 0.514444
# flight control schedules tuned against the game's airspeed: left on it
FCS_KEEP = {'F22DirectNozzleGain', 'F22DirectTailGain', 'F22PitchQGainSpeed', 'F22RudderQGain', 'VectorFromTailKept',
            'VectorGroundSpeedFade', 'VectorSpeedFade'}
GAME_CAS = ('AirDataComputer.OutputCalibratedAirspeed', 'AirspeedIndicator.IndicatedAirspeed')
# outputs whose name starts with a GAME_CAS name: swapped first, to our own
GAME_CAS_DERIVED = {'AirDataComputer.OutputCalibratedAirspeedTrend': 'F22CasTrend.Output'}
G = 1.4


def pitot_ratio(m):
    """Total pressure at the probe over static: isentropic below M1, behind a normal shock above (Rayleigh)."""
    if m <= 1.0:
        return (1 + 0.2 * m * m) ** 3.5
    m2 = m * m
    return (((G + 1) ** 2 * m2) / (4 * G * m2 - 2 * (G - 1))) ** (G / (G - 1)) * (1 - G + 2 * G * m2) / (G + 1)


def qc_of_cas(v):
    """Impact pressure (Pa) of a calibrated airspeed (m/s) - the sea level standard atmosphere."""
    a0, p0 = 340.294, 101325.0
    return p0 * (pitot_ratio(v / a0) - 1.0)


def _map(pts, fx='%.3f', fy='%.4f'):
    return ' ' + ' '.join(('(' + fx + ' ' + fy + ')') % p for p in pts) + ' '


def apply(ns):
    obj, dyn, D, anchor = ns['obj'], ns['dyn'], ns['D'], ns['anchor']
    o = lambda type_, name, **f: obj(dyn, type_, name, anchor, **f)
    # --- calibrated airspeed
    machs = [i * 0.05 for i in range(0, 69)]                                    # 0 .. 3.4
    o('linear_interpolation', 'F22AdcQcRatio', Input='AirDataComputer.OutputMachNumber',
      Map=_map([(m, pitot_ratio(m) - 1.0) for m in machs], '%.2f', '%.5f'))
    o('product', 'F22AdcQc', Inputs=' PitotTube.StaticPressure F22AdcQcRatio.Output ')
    speeds = [float(v) for v in range(0, 60, 2)] + [float(v) for v in range(60, 700, 10)]   # m/s
    o('linear_interpolation', 'F22Cas', Input='F22AdcQc.Output',
      Map=_map([(qc_of_cas(v), v) for v in speeds], '%.1f', '%.2f'))
    # the airspeed trend (HUD / flight info): the game's own since 4.10.1.1 is AirDataComputer.OutputCalibratedAirspeed
    # Trend - the plain swap below would turn it into a missing F22Cas.OutputTrend (STOP); before the update the
    # F/A-18 differentiated its indicated airspeed, the same as this
    o('differentiator', 'F22CasTrend', Input='F22Cas.Output')
    n = 0
    for node in dyn.children:
        if node.name in FCS_KEEP or node.name.startswith('F22Adc') or node.name.startswith('F22Cas'):
            continue
        for c in node.children:
            if c.leaf and isinstance(c.value, str) and any(s in c.value for s in GAME_CAS):
                v = c.value
                for s, t in GAME_CAS_DERIVED.items():
                    v = v.replace(s, t)
                for s in GAME_CAS:
                    v = v.replace(s, 'F22Cas.Output')
                if re.search(r'F22Cas\.Output\w', v):
                    raise SystemExit('air data: %s.%s = %r names a property F22Cas does not have (new game '
                                     'airspeed output? add it to GAME_CAS_DERIVED)' % (node.name, c.name, v))
                c.value = v
                n += 1
    print('air data: real CAS in %d inputs (flight control schedules kept on the game\'s)' % n)
