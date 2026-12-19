"""The g-load sound scene's mix (1.0 stage 5, 2026-12-10): shared by make_gload_sounds.py (the files and the preview) and
make_f22.py (the configs). Plain Python - make_f22 runs without numpy.

Every file is loudness-matched to LOUD dBA rms; MIX is each layer's level at full intensity in dB against the cockpit
(engines and flow noise), set by the masking check of make_gload_sounds.preview. The game's level for it comes from
our flow noise, whose level is known: flow_noise.wav (FLOW_DBA) at 0.042 at 350 KCAS sits ~8 dB under the cockpit in
the preview (the user set it 2-3 x quieter than the engines, 2026-11-21) - so the cockpit is FLOW_DBA + 20 lg 0.042 + 8.
Levels are configs: retune here, no conversion needed."""
import math

LOUD = -24.0                     # dBA rms of every g-load file
FLOW_DBA, FLOW_VOL, FLOW_UNDER = -15.42, 0.042, 8.0
# (a steady layer (breath, suit) at least ~-3 dB against the rest of the scene in its own octave, a sparse one (ticks,
# rattle: peaks ~10 dB over their rms) ~-8 dB; the first levels, -11..-17, left every layer 7-15 dB under the flow
# noise and each other - buried)
# (in-game 2026-12-10: the quick breath under long g hardly heard -> +6 dB)
MIX = {'mask_breath': -8.0, 'mask_breath_fast': 2.0, 'gsuit_in': -6.0, 'gsuit_out': -6.0,
       'buffet_light': -11.0, 'buffet_deep': -13.0,       # (-9 / -9: too rough, 2026-12-10)
       # vision under g (gload_f22, 2026-12-18): the heart, the pressure in the ears, the ringing after a G-LOC. Against
       # the cockpit as it is at that moment: deep in the grey its noise is down to 0.2 (F22GHear, -14 dB)
       # (heartbeat and ear_pressure are made by their peak, make_gload_sounds.BY_PEAK: their files sit 16 / 24 dB under
       # LOUD in dBA - A-weighting hardly hears their low end - so these two are higher here)
       'heartbeat': 7.0, 'ear_pressure': 14.0, 'ear_ring': -20.0}
# (in game 2026-12-18 the heart and the pressure were lost under the engines: they now ride with the cockpit's level as
# the breath does - x BREATH_GAIN by the engines' power, the heart also x the cockpit's fading (F22GHear) - so they
# stay over the engines at full power and the heart quiets with them in a G-LOC, the user's idea) - not below
# HEART_FADE_MIN of its level (with the cockpit's -16.5 dB it was gone in a G-LOC: breath and rumble only, the user)
# (ear_pressure 2: hardly heard; 8 with the hollow part: still hardly heard in game; 14 - the user 2026-12-18)
HEART_FADE = ((0.0, 0.45), (0.45, 0.45), (1.0, 1.0))      # F22GHear -> the heart's share (-7 dB in a G-LOC)     # (ear_pressure 2: hardly heard, the user 2026-12-18)
# their share by the vision value (gload_f22 F22GVisionShown: 0 clear .. 1 black, 1 through a G-LOC)
BY_VISION = {'heartbeat': ((0.05, 0.0), (0.15, 0.45), (0.4, 0.8), (0.7, 1.0)),     # (from the first grey: heavy load;
             'ear_pressure': ((0.25, 0.0), (0.6, 0.6), (0.9, 1.0), (1.0, 3.0))}      # 0.3 heard only in a G-LOC)
# (ear_pressure at 1.0 - the black and the G-LOC - x 3: hardly heard in a G-LOC, the user 2026-12-19 - a test)
HEART_BPM = ((0.0, 120.0), (1.0, 165.0))     # the heart's rate by the vision value (the loop is made at HEART_BPM_FILE)
HEART_BPM_FILE = 140.0
# share of the level by g (the calm breath hands over to the quick one over 4.7-5.2 g: one rhythm at a time)
BY_G = {'mask_breath': ((2.0, 0.0), (3.0, 1.0), (4.7, 1.0), (5.2, 0.0)),
        'mask_breath_fast': ((4.7, 0.0), (5.2, 0.85), (9.0, 1.0))}
# the buffet (F22Buffet 0..1): the light rattle (the cockpit's 'windows') from its onset - the main sound - and the
# dense deep rattle over it only in deep buffet (in-game 2026-12-10: the ticks' first seconds liked as light buffet,
# the screws' rattle only in its dense last seconds)
# (by shake_f22's F22ShakeBuffet: from 18 deg; the deep rattle only near the edge, 0.65 on - 0.4 put it in every hard
# turn, 2026-12-10)
BY_BUFFET = {'buffet_light': ((0.2, 0.0), (0.4, 0.5), (0.7, 1.0), (1.0, 1.0)),     # (a fast 9 g turn: 0.3 -> a quarter)
             'buffet_deep': ((0.65, 0.0), (0.9, 0.6), (1.0, 0.8))}
GSUIT_RATE = ((0.3, 0.0), (1.0, 0.6), (3.0, 1.0))      # the valve's flow (g a second) filling / venting -> share
# the breath's gain with the engines (x by engine 1's smoothed N2, x by its afterburner): 1 at idle / mid power, where it
# was heard well (in-game 2026-12-10), +4 dB at full dry, +10 dB on full afterburner (the breath band's ~11 dB rise)
BREATH_GAIN_N2 = ((0.75, 1.0), (1.0, 1.6))
BREATH_GAIN_AB = ((0.0, 1.0), (1.0, 2.0))
GSUIT_FROM_G = 2.0               # ATAGS: the suit fills from 2 g (DTIC trials' schedule)
# the anti-g valve (make_f22): pressure follows g over GSUIT_FROM_G with a dead band, filling / venting at K a second -
# air only when the pressure is off by more than the band (modelled 2026-12-10: a quick 0.7 s pull ~1.2 s of air, a
# slight pull to 2.6 g and +-0.25 g wobbles silent, a 6 -> 4 -> 6 g reversal a short soft vent and refill)
SUIT_DEADBAND, SUIT_FILL_K = 0.5, 5.0
LEVEL_LAG_S = 0.1
G_SMOOTH_S = 0.25               # the g the sounds read: smoothed (the buffet shake's 5-14 Hz)


def volume(name):
    """The configs' volume for a layer at full intensity."""
    cockpit = FLOW_DBA + 20 * math.log10(FLOW_VOL) + FLOW_UNDER
    return 10 ** ((cockpit + MIX[name] - LOUD) / 20)
