"""Start sound (2026-12-18/19), played once (engine_sound_f22):
  light_off_apu     the APU's start: a sharp blast of exhaust as it begins to turn (videos of F-22 starts: a strong gas
                    blast with smoke from under the fuselage, then the whine - the UH-60's APU loop follows it)

Source (picked by the user; release/CREDITS.md):
  863981  j_soundeffects  'Tire Bead Seater Air Blast' (CC BY 4.0: credited, 'trimmed and faded') - the APU's start
          (2026-12-19: a gas burner's burst tried first sounded wrong; the engines' light-off from it was dropped too -
          it sounded odd on them, user 2026-12-19)

Light processing (user's rule): the blast from its onset as recorded, faded out over its last 0.25 s. Levels are set in the configs over an
in-game recording.

    uv run --with numpy --with scipy python3 make_start_sounds.py     (originals in work/start_sources)
    -> sounds/cockpit/light_off_apu.wav
"""
import os
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'work', 'start_sources')
OUT = os.environ.get('F22_SOUND_OUT') or os.path.join(HERE, 'sounds', 'cockpit')
SR = 44100
BLAST = 863981


def source(fs_id):
    names = [f for f in os.listdir(SRC) if f.startswith('%d__' % fs_id)]
    if not names:
        sys.exit('no Freesound original %d in %s' % (fs_id, SRC))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SRC, names[0]), '-ac', '1', '-ar', str(SR), '-f', 'f32le',
                          '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, '<f4').astype(float)


def fade(a, fi, fo):
    a = a.copy()
    n1, n2 = int(fi * SR), int(fo * SR)
    a[:n1] *= np.linspace(0, 1, n1)
    a[-n2:] *= np.linspace(1, 0, n2) ** 2
    return a


def write(name, a, peak_db):
    a = a - a.mean()
    a = a * 10 ** (peak_db / 20) / np.abs(a).max()
    os.makedirs(OUT, exist_ok=True)
    wavfile.write(os.path.join(OUT, name + '.wav'), SR, (a * 32767).astype('<i2'))
    print('%-17s %.2f s' % (name, len(a) / SR))


def main():
    blast = source(BLAST)
    w = int(0.01 * SR)
    env = 20 * np.log10(np.sqrt(np.convolve(blast ** 2, np.ones(w) / w, 'same')) + 1e-9)
    start = max(int(np.argmax(env > env.max() - 25)) - int(0.003 * SR), 0)      # from its onset
    write('light_off_apu', fade(blast[start:], 0.002, 0.25), -1.0)


if __name__ == '__main__':
    main()
