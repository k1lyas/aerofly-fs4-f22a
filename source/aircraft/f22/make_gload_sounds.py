"""g-load and buffet sounds of the F-22 pilot from real recordings the user chose (1.0 stage 5, 2026-12-10), written to
sounds/cockpit (44.1 kHz mono 16 bit; the converter makes the .tsb). Loops; the configs set their levels (MIX, dB):

  mask_breath       calm breathing in the oxygen mask                         from ~2.5 g
  mask_breath_fast  quicker, harder breathing (pressure breathing for g)      from ~5 g (a short crossfade)
  gsuit_in          air rushing into the anti-g suit                          while g rises above 2 g
  gsuit_out         the suit venting                                           while g falls
  buffet_light      the cockpit's panels rattling: the buffet's main sound    from the buffet's onset (shake_f22)
  buffet_deep       dense shaking with loose things rattling, over it         in deep buffet

The scene as one mix (measured, 2026-12-10). The game's cockpit (a screen recording: engines; flow_noise; the buffet
rumble) sits under 250 Hz and is nearly empty over 1 kHz - a dark mix. Every layer gets its own place in it:
  breath    250 Hz - 2 kHz, dry: the pilot hears it in his headset (the mask's microphone), no room; the two breath
            recordings matched in tone halfway, so the change at ~5 g is the same pilot breathing harder;
  suit      the air under and around him, muffled by the suit: a body at 0.8-2 kHz, the top rolled off (the plain
            recording's 4-16 kHz hiss stood out of the dark mix as a sound outside the helmet);
  light     the panels' rattle, lower (x 0.8) with body at 300 Hz - 2 kHz, the top rolled off;
  deep      loose small things, above the light rattle (from 1 kHz up), so the two do not blur in deep buffet.
All but the breath share one short cockpit reflection (the canopy at arm's length), all are loudness-matched
(A-weighted rms LOUD dBFS, peaks under -1 dB), so MIX levels are plain dB. Short loops lengthened (the suit's 1 and
2.9 s repeated audibly) with time-reversed copies, crossfaded.

Sources (Freesound, all CC0; work/gload_sources, not in the repository, authors in release/CREDITS.md):
  543010  AWESOMETRAINMASTER1  'Mask Breathing (for Killer or other).ogg' - calm breathing in a mask
  256519  Kodack               'Mask Breathing Sound' - muffled breathing in a heavy mask, louder
  416080  davidlay1            'Air release' - a long light rush of air
  131934  mcpable              'Slips air release v1' - air let out
  824870  Filmscore            'Stovetop Heat Creaking 1'  - metal ticking under heat stress, close
  824872  Filmscore            'Stovetop Heat Creaking 3'
  328766  aerror               'rattling screws.wav' - a box of screws shaken
  675720  craigsmith           'S24-30 Human heartbeat; fast.wav' - a human heartbeat, fast       (vision under g,
  638914  lennartgreen         'Low Rumble - loopable ambiance' - a low rumble                     2026-12-18, the
  365956  dbdarby              'Ear Ringing (After explosion)' - ear ringing                       user's choices)

    uv run --with numpy --with scipy python3 make_gload_sounds.py        (F22_SOUND_OUT=<dir> for a trial folder;
    F22_SOUND_PREVIEW=<dir>: also the scene (1 -> 9 -> 1 g, buffet at 9 g) over the game's cockpit, and each layer
    solo, to listen to; F22_GAME_BED=<wav>: the cockpit recording under it)
"""
import os
import numpy as np
from scipy.signal import welch
import make_damage_sounds as M
from gload_mix_f22 import LOUD, MIX, BY_G, BY_BUFFET, HEART_BPM_FILE, GSUIT_RATE, GSUIT_FROM_G, SUIT_DEADBAND, SUIT_FILL_K, LEVEL_LAG_S     # the mix: shared with the configs (make_f22)

M.SRC = os.path.join(M.HERE, 'work', 'gload_sources')
SR, RNG = M.SR, np.random.default_rng(522)
cut, band, eq, ride, fade, rms, place = M.cut, M.band, M.eq, M.ride, M.fade, M.rms, M.place

# EQ curves {Hz: dB}
HEADSET = {60: -18.0, 120: -6.0, 250: 0.0, 1000: 0.0, 2500: -1.0, 4000: -5.0, 7000: -12.0, 12000: -24.0}
SUIT = {60: -18.0, 150: -9.0, 400: -2.0, 900: 3.0, 1600: 3.0, 3000: -4.0, 6000: -14.0, 10000: -22.0, 16000: -30.0}
STRUCTURE = {50: -12.0, 120: -4.0, 300: 1.0, 900: 1.0, 2000: 0.0, 4000: -4.0, 7000: -9.0, 12000: -16.0}
LOOSE = {200: -24.0, 500: -9.0, 1000: 0.0, 3000: 1.0, 6000: -3.0, 10000: -9.0, 16000: -18.0}


# ---------------------------------------------------------------- tools
def a_weight_db(x):
    """A-weighted rms, dBFS (how loud a layer sounds, not how much low end it has)."""
    X = np.fft.rfft(x)
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1.0)
    f2 = f * f
    ra = 12194 ** 2 * f2 * f2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))
    y = np.fft.irfft(X * ra * 10 ** (2.0 / 20), len(x))
    return 20 * np.log10(rms(y) + 1e-12)


def loudness(x, target=LOUD):
    """To `target` dBA rms, its rare peaks rounded under -1 dBFS."""
    x = x * 10 ** ((target - a_weight_db(x)) / 20)
    lim = 10 ** (-1.0 / 20)
    return np.where(np.abs(x) > 0.7 * lim, np.sign(x) * (0.7 * lim + 0.3 * lim * np.tanh((np.abs(x) - 0.7 * lim) / (0.3 * lim))), x)


def octaves(x):
    fr, p = welch(x, SR, nperseg=8192)
    return {c: 10 * np.log10(p[(fr >= c / 2 ** 0.5) & (fr < c * 2 ** 0.5)].sum() + 1e-15)
            for c in (125, 250, 500, 1000, 2000, 4000)}


def match(x, ref, share=0.5):
    """EQ x a `share` of the way to ref's octave balance (relative to their own 500 Hz-1 kHz)."""
    ox, orf = octaves(x), octaves(ref)
    kx, kr = (ox[500] + ox[1000]) / 2, (orf[500] + orf[1000]) / 2
    return eq(x, {c: share * ((orf[c] - kr) - (ox[c] - kx)) for c in ox})


def cockpit(x, mix=0.14):
    """The canopy and panels at arm's length: a few early reflections (3-14 ms) and a 0.12 s tail, dark."""
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    ir = RNG.standard_normal(n) * np.exp(-6.9 * t / 0.12)
    ir = band(ir, lo=200, hi=4000)
    ir[:int(0.003 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum())
    for ms, a in ((3.1, 0.6), (5.4, 0.45), (8.9, 0.35), (13.7, 0.25)):
        ir[int(ms * SR / 1000)] += a
    from scipy.signal import fftconvolve
    wet = fftconvolve(np.r_[x[-n:], x], ir)[n:n + len(x)]      # circular: a loop's tail rings on into its head
    return x + mix * wet * rms(x) / max(rms(wet), 1e-12)


def lengthen(x, seconds, xf=0.3):
    """A loop of `seconds` from a short steady texture: it, reversed, again..., crossfaded, then made seamless."""
    parts, k = [], 0
    while sum(len(p) for p in parts) < (seconds + 2 * xf + 1.0) * SR:
        parts.append(x if k % 2 == 0 else x[::-1].copy())
        k += 1
    return M.seamless(M.chain(parts, xf), seconds, xf)


def cycles_loop(cycles, gap, rate=1.0, lead=0.1):
    """Breath cycles (fs_id, t0, t1) with `gap` s between them: a loop from quiet to quiet."""
    parts, at = [], lead
    for fs, a, b in cycles:
        x = fade(cut(fs, a, b, rate), 0.03, 0.10)
        parts.append((x, at, 1.0))
        at += len(x) / SR + gap
    return place(int(at * SR), *parts)


# ---------------------------------------------------------------- the layers
def _calm():
    return M.seamless(cut(543010, 0.30, 19.10), 18.4, 0.3)


def mask_breath():
    """AWESOMETRAINMASTER1's calm breathing as recorded (a breath every ~4.5 s), in the headset."""
    return eq(_calm(), HEADSET)


def mask_breath_fast():
    """Kodack's breaths a little quicker (x 1.08) and nearer each other (~2.4 s a cycle), matched halfway to the calm
    breath's tone, in the headset."""
    cyc = [(256519, 0.00, 2.25), (256519, 3.20, 5.65), (256519, 6.75, 9.10), (256519, 10.05, 12.30),
           (256519, 13.25, 15.50)]
    x = cycles_loop(cyc, 0.30, rate=1 / 1.08)
    return eq(match(x, _calm(), 0.5), HEADSET)


def gsuit_in():
    """davidlay1's rush of air, its steady middle, muffled by the suit, 6 s, its level held even: the release fades
    and the reversed copies made a 12 dB saw over the loop - every fill came in at another level (in-game 2026-12-10,
    a burst now and then)."""
    x = ride(cut(416080, 0.15, 3.40), 0.1, 0.6)
    return cockpit(eq(ride(lengthen(x, 6.0), 0.3, 0.95), SUIT))


def gsuit_out():
    """mcpable's release, its body, muffled a little less (the vent), 3 s."""
    x = ride(cut(131934, 0.40, 1.70), 0.08, 0.7)
    return cockpit(eq(lengthen(x, 3.0, 0.2), {**SUIT, 3000: 0.0, 6000: -6.0}))


def buffet_light():
    """The light buffet - the main buffet sound: the cockpit's panels and 'windows' rattling. Filmscore's stovetop ticks
    at x 0.8 with body: the user liked the first 3 s of the first take as the buffet's onset (in-game 2026-12-10), so
    five stretches of the take with the same density and level (by their 0.5 s levels and peak counts) joined, ~20 s."""
    spans = [(4.5, 6.9), (13.6, 15.6), (23.0, 27.0), (37.4, 42.4), (54.4, 57.4)]
    parts = [cut(824872, a, b, 0.8) for a, b in spans]
    x = M.chain(parts, 0.15)
    x = M.seamless(x, len(x) / SR - 0.3, 0.25)
    return cockpit(M.tame(eq(x, STRUCTURE), 16.0))      # (18: single ticks up to 7 dB over the rest - a crack)


def buffet_deep():
    """The deep buffet over it: the dense shaking with rattle - aerror's shaken screws, the steady stretch from 8.4 s
    (the user liked the old loop's last seconds only; 7.0-8.4 s are single loud hits between silences, -16 / -63 dB,
    heard as a shot whenever deep buffet set in, in-game 2026-12-10), 7 s, above the light rattle's band."""
    x = ride(cut(328766, 8.4, 12.30), 0.15, 0.6)
    return cockpit(M.tame(eq(ride(lengthen(x, 7.0, 0.25), 0.3, 0.8), LOOSE), 16.0))


def _raw(fs_id, t0=None, t1=None):
    """A recording as it is (no denoise: the rumble and the ringing are steady sounds - M.source's spectral
    subtraction takes them for the noise floor)."""
    import subprocess
    names = [f for f in os.listdir(M.SRC) if f.startswith('%d__' % fs_id)]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(M.SRC, names[0]), '-ac', '1', '-ar', str(SR),
                          '-f', 's16le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, '<i2').astype(float) / 32768
    return x[int((t0 or 0) * SR):int(t1 * SR) if t1 else None]


def heartbeat():
    """craigsmith's fast human heartbeat (a 1930s-60s optical recording), its first seconds past the jump at the start
    (the user's choice, 2026-12-18): each lub-dub cut out and set every 60 / HEART_BPM_FILE s, 8 beats - the configs
    play it faster or slower for the rate (pitch, +-20 %). Felt inside the head: the thud only, no room."""
    x = cut(675720, 0.45, 5.0)
    k = int(0.02 * SR)
    env = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, 'same'))
    # the lubs: envelope peaks 6 dB over the dubs, at least 0.4 s apart
    on, last, thr = [], -1.0, env.max() * 10 ** (-9 / 20)
    for i in range(len(env)):
        if env[i] > thr and (i - last) / SR > 0.4 and env[i] >= env[max(0, i - k):i + k].max():
            on.append(i)
            last = i
    beats = [fade(x[max(0, i - int(0.05 * SR)):i + int(0.36 * SR)], 0.01, 0.08) for i in on]
    beats = [b / rms(b) for b in beats if len(b) > 0.3 * SR]
    step = 60.0 / HEART_BPM_FILE
    n = int(8 * step * SR)
    y = place(n + int(0.5 * SR), *[(beats[i % len(beats)], i * step, 1.0) for i in range(8)])
    y[:int(0.5 * SR)] += y[n:n + int(0.5 * SR)]          # the last beat's tail into the loop's head
    y = y[:n]
    print('heartbeat: %d lubs found, %d used' % (len(on), len(beats)))
    # (a little more 120-250 Hz: the knock of the beat, heard over the ears' pressure and on small speakers)
    y = eq(y, {25: -12.0, 45: 0.0, 70: 2.0, 120: 3.0, 200: 2.0, 350: -5.0, 600: -16.0, 1000: -26.0, 3000: -40.0})
    # the knock (in game 2026-12-18: the engines fill 60-500 Hz, the thud alone was lost under them and heard only in a
    # G-LOC): the beat's own overtones from a soft saturation, 300 Hz-1.5 kHz, where the cockpit is 10-25 dB quieter
    knock = band(np.tanh(4.0 * y / np.abs(y).max()), lo=300, hi=1500, order=4)
    return y + 0.8 * knock * np.abs(y).max() / max(np.abs(knock).max(), 1e-9)


def ear_pressure():
    """lennartgreen's low rumble (the user: the best of them, but more a white noise than pressure): its top taken off
    (pressure, not hiss: under ~140 Hz, a trace of 150-250 Hz left for small speakers), a slow swell (0.2 Hz, +-2 dB),
    20 s seamless."""
    x = _raw(638914, 0.0, 21.0)
    low = band(band(x, lo=25, hi=140), hi=140)
    # (the user 2026-12-18: hardly heard - under 140 Hz most speakers and headphones give little): the rumble driven
    # into a soft saturation, its overtones (80-400 Hz) carry the low note where the speaker cannot, + more 150-250 Hz
    drive = np.tanh(3.0 * low / np.abs(low).max())
    # (0.5 / 0.35: 120-250 Hz still 20 dB under; from 80 Hz the overtones sat on the heart's thud and buried it, the user
    # 2026-12-18 - from 130 Hz, over it)
    x0 = x
    x = low + 3.0 * band(drive, lo=130, hi=400, order=4) * np.abs(low).max() + 1.5 * band(x, lo=150, hi=250)
    # (in game 2026-12-18: not heard at all, no blocked ears - the engines own everything under 500 Hz): ears blocked
    # sound hollow - the noise round the head through a closed ear canal, a broad hump at ~400-900 Hz (as a hand
    # cupped over the ear). The rumble's own noise shaped so, over the low part
    hollow = eq(band(x0, lo=200, hi=1400, order=4), {200: -6.0, 400: 0.0, 650: 3.0, 900: 0.0, 1400: -9.0})
    x = x / np.abs(x).max() + 1.5 * hollow / max(np.abs(hollow).max(), 1e-9)
    t = np.arange(len(x)) / SR
    x = x * 10 ** (2.0 * np.sin(2 * np.pi * 0.2 * t) / 20)
    return M.seamless(ride(x, 0.5, 0.5), 20.0, 0.5)


def ear_ring():
    """dbdarby's ringing, the smooth part only (the user: two sharp jumps at its end hurt): it rises from 1 s to the
    jumps at ~5.7 s, so 1.0-5.5 s played backwards - loud first, dying away - its 11.6 kHz overtone taken off, 4.5 s."""
    x = _raw(365956, 1.0, 5.5)[::-1].copy()
    x = band(x, hi=6000, order=4)
    t = np.arange(len(x)) / SR
    x = x * np.exp(-t / 1.6)
    return fade(x, 0.15, 0.8)


SOUNDS = {'mask_breath': mask_breath, 'mask_breath_fast': mask_breath_fast, 'gsuit_in': gsuit_in,
          'gsuit_out': gsuit_out, 'buffet_light': buffet_light, 'buffet_deep': buffet_deep,
          'heartbeat': heartbeat, 'ear_pressure': ear_pressure, 'ear_ring': ear_ring}


def preview(folder, made):
    """The scene: 1 g -> 4 g -> 9 g (held, buffet) -> 1 g over 26 s over the game's cockpit, and each layer solo."""
    from scipy.io import wavfile
    T = 26.0
    t = np.arange(int(T * SR)) / SR
    g = np.interp(t, [0, 2, 4, 7, 9, 17, 19, 22, 26], [1, 1, 4, 4, 9, 9, 4, 1, 1])
    buffet = np.interp(t, [0, 9, 11, 13, 16, 18, 26], [0, 0, 0.4, 1.0, 1.0, 0, 0])      # light, then deep
    bed_path = os.environ.get('F22_GAME_BED')
    if bed_path:
        _, bed = wavfile.read(bed_path)
        bed = bed.astype(float) / 32768
        bed = bed.mean(1) if bed.ndim > 1 else bed
    else:
        bed = RNG.standard_normal(len(t)) * 0.0
    bed = np.resize(bed, len(t))
    # flow noise (our cockpit loop) and the buffet rumble (pitch 2.5), at their config share of the bed
    snd = os.path.join(M.HERE, 'sounds', 'cockpit')
    _, flow = wavfile.read(os.path.join(snd, 'flow_noise.wav'))
    _, rum = wavfile.read(os.path.join(snd, 'buffet.wav'))
    from scipy.signal import resample_poly
    rum = resample_poly(rum.astype(float), 2, 5)
    bed_db = a_weight_db(bed) if rms(bed) > 0 else LOUD + 12
    lay = lambda x, db: np.resize(x, len(t)) * 10 ** ((bed_db + db - a_weight_db(x)) / 20)
    bed_mix = bed + lay(flow.astype(float), -8.0) + lay(rum, -6.0) * buffet
    layers = {}
    for name, lv in BY_G.items():
        layers[name] = lay(made[name], MIX[name]) * np.interp(g, *zip(*lv))
    # the suit as the configs drive it (make_f22): g smoothed, the valve (pressure to g, dead band), the level lagged
    def lpf(x, tau):
        a = 1 - np.exp(-1 / (tau * SR))
        from scipy.signal import lfilter
        return lfilter([a], [1, a - 1], x, zi=[x[0] * (1 - a)])[0]
    gs = lpf(g, 0.25)
    target, P, flow = np.maximum(gs - GSUIT_FROM_G, 0), 0.0, np.zeros_like(gs)
    for i, tg in enumerate(target):
        e = tg - P
        flow[i] = SUIT_FILL_K * (max(e - SUIT_DEADBAND, 0) - max(-e - SUIT_DEADBAND, 0))
        P = max(P + flow[i] / SR, 0)
    for name, r in (('gsuit_in', np.maximum(flow, 0)), ('gsuit_out', np.maximum(-flow, 0))):
        layers[name] = lay(made[name], MIX[name]) * lpf(np.interp(r, *zip(*GSUIT_RATE)), LEVEL_LAG_S)
    for name, lv in BY_BUFFET.items():
        layers[name] = lay(made[name], MIX[name]) * np.interp(buffet, *zip(*lv))
    scene = bed_mix + sum(layers.values())
    peak = np.abs(scene).max()
    os.makedirs(folder, exist_ok=True)
    w = lambda name, x: wavfile.write(os.path.join(folder, name + '.wav'), SR, (x / peak * 0.89 * 32767).astype('<i2'))
    w('scene_with_cockpit', scene)
    w('scene_layers_only', scene - bed_mix)
    # the masking check: each layer against everything else, by octave, where it lives
    print('layer vs the rest of the scene at 9 g + buffet (dB, octaves where the layer is within 10 dB of its top):')
    sel = (t > 11) & (t < 16)
    rest_all = scene[sel]
    for name, x in layers.items():
        xs = x[sel] if name not in ('gsuit_in', 'gsuit_out') else x[(t > 6.5) & (t < 9.5)]
        rs = (scene - x)[sel] if name not in ('gsuit_in', 'gsuit_out') else (scene - x)[(t > 6.5) & (t < 9.5)]
        if rms(xs) < 1e-9:
            continue
        ox, orr = octaves(xs), octaves(rs)
        top = max(ox.values())
        print('  %-17s best %+.0f dB |  %s' % (name, max(ox[c] - orr[c] for c in ox if ox[c] > top - 10),
              '  '.join('%d Hz %+.0f' % (c, ox[c] - orr[c]) for c in ox if ox[c] > top - 10)))
    print('preview: %s (scene_with_cockpit, scene_layers_only)' % folder)


def vision_preview(folder, made):
    """Vision under g (gload_f22) as the configs drive it, 34 s: grey from 2 s, black at ~12 s, a G-LOC 14-26 s, awake
    and clear by ~30 s; the cockpit (F22_GAME_BED or flow noise) ducked as F22GHear, the breath kept up while out."""
    from scipy.io import wavfile
    from gload_mix_f22 import BY_VISION, HEART_BPM
    import gload_f22 as GL
    T = 34.0
    t = np.arange(int(T * SR)) / SR
    s = np.interp(t, [0, 2, 12, 14, 26, 28, 30, 34], [0, 0, 0.92, 1.0, 1.0, 0.3, 0.0, 0.0])
    snd = os.path.join(M.HERE, 'sounds', 'cockpit')
    bed_path = os.environ.get('F22_GAME_BED')
    if bed_path:
        _, bed = wavfile.read(bed_path)
        bed = bed.astype(float) / 32768
        bed = bed.mean(1) if bed.ndim > 1 else bed
    else:
        _, bed = wavfile.read(os.path.join(snd, 'flow_noise.wav'))
        bed = bed.astype(float) / 32768
    bed = np.resize(bed, len(t))
    bed_db = a_weight_db(bed)
    lay = lambda x, db: np.resize(x, len(t)) * 10 ** ((bed_db + db - LOUD) / 20)     # (as the configs: volume())
    hear = 1 - np.interp(s, *zip(*GL.HEAR_LOSS))
    breath = lay(made['mask_breath_fast'], MIX['mask_breath_fast']) * (s > 0.05) * (1 + GL.BREATH_BOOST * s)
    # the heart at its rate: the loop read faster / slower (as the game's pitch)
    rate = np.interp(s, *zip(*HEART_BPM)) / HEART_BPM_FILE
    pos = np.cumsum(rate) % len(made['heartbeat'])
    heart = np.interp(pos, np.arange(len(made['heartbeat'])), made['heartbeat'])
    from gload_mix_f22 import HEART_FADE
    heart = lay(heart, MIX['heartbeat']) * np.interp(s, *zip(*BY_VISION['heartbeat'])) * np.interp(hear, *zip(*HEART_FADE))
    press = lay(made['ear_pressure'], MIX['ear_pressure']) * np.interp(s, *zip(*BY_VISION['ear_pressure']))
    ring = np.zeros(len(t))
    r = made['ear_ring'] * 10 ** ((bed_db + MIX['ear_ring'] - LOUD) / 20)
    a = int(26.0 * SR)
    ring[a:a + len(r)] = r[:len(t) - a]
    scene = bed * hear + breath + heart + press + ring
    peak = np.abs(scene).max()
    os.makedirs(folder, exist_ok=True)
    for name, x in (('vision_scene', scene), ('vision_layers_only', scene - bed * hear)):
        wavfile.write(os.path.join(folder, name + '.wav'), SR, (x / peak * 0.89 * 32767).astype('<i2'))
    print('vision preview: %s (vision_scene, vision_layers_only)' % folder)


# low sounds by their peak, not loudness-matched: A-weighting hears little of a thud or a rumble, and matching them to
# LOUD dBA drove them into the limiter (ear_pressure -2 dBFS rms). Their MIX is set on that (the preview plays every
# layer at the configs' own volume: file x 10 ** ((cockpit + MIX - LOUD) / 20))
BY_PEAK = {'heartbeat': -3.0, 'ear_pressure': -6.0}
# the ear pressure 3 x louder in the file itself (the user 2026-12-19: still very quiet in a G-LOC, also at 3 x in the
# configs - their volume there is over 1 already, likely all the game gives): its peaks softly limited (tanh) to
# PRESS_PEAK dBFS, its rms PRESS_GAIN_DB over the -6 dBFS-peak file's
PRESS_PEAK, PRESS_GAIN_DB = -1.0, 9.5


def _louder(x, gain_db, peak_db):
    """x (peak-normalised) gain_db louder in rms by a soft limiter at peak_db."""
    x = x / np.abs(x).max()
    want = np.sqrt((x ** 2).mean()) * 10 ** ((BY_PEAK['ear_pressure'] + gain_db) / 20)
    top = 10 ** (peak_db / 20)
    for k in np.arange(0.5, 12.0, 0.05):
        y = np.tanh(k * x) / np.tanh(k) * top
        if np.sqrt((y ** 2).mean()) >= want:
            return y
    raise SystemExit('ear pressure: %.1f dB louder not reached' % gain_db)


def main():
    made = {}
    for name, fn in SOUNDS.items():
        x = fn()
        made[name] = x * 10 ** (BY_PEAK[name] / 20) / np.abs(x).max() if name in BY_PEAK else loudness(x)
        if name == 'ear_pressure':
            made[name] = _louder(x, PRESS_GAIN_DB, PRESS_PEAK)
        M.write(name, made[name], peak_db=20 * np.log10(np.abs(made[name]).max() / 1.0))
    if os.environ.get('F22_SOUND_PREVIEW'):
        preview(os.environ['F22_SOUND_PREVIEW'], made)
        vision_preview(os.environ['F22_SOUND_PREVIEW'], made)


if __name__ == '__main__':
    main()
