"""The crew chief's and the pilot's voices (1.0.1, the user's idea 2026-12-19, phrases agreed the same day): Kokoro-82M
(Apache 2.0, as make_voices_kokoro.py) through two chains, not clean synthesis (the user: 'effects, not plain
synthesis'):

  crew   the crew chief on the interphone - the headset cord plugged into the aircraft: a narrow carbon-mic band, a
         little crunch, the 400 Hz of the aircraft's AC hum and a faint line hiss under it, his level breathing a little
  pilot  the pilot's own radio calls (UHF): a narrower band, harder saturation, the key click as he presses the button,
         static under the words and the squelch tail as he lets go

    uv run --python 3.12 --with kokoro --with soundfile --with pip --with 'torch<2.8' make_comm_voices.py samples
    uv run --python 3.12 --with kokoro --with soundfile --with pip --with 'torch<2.8' make_comm_voices.py final <crew voice> <pilot voice>

(torch pinned: the newest has no torch.jit.script, which Kokoro's text front end still calls - 2026-12-19)

samples: every candidate voice saying a line in its chain -> work/voice_samples_comm/ (to choose by ear); final: every
phrase -> sounds/cockpit/crew_*.wav, pilot_*.wav (22.05 kHz mono, ./build.sh convert makes the .tsb). Where they play
(which event, how loud): comm_f22.py.
"""
import os
import sys

import numpy as np

import make_voices_kokoro as K

SR = K.SR
HERE = K.HERE
RNG = np.random.default_rng(1919)

CREW = [('crew_arrive', "Ground power's on. Crew chief standing by."),
        ('crew_welcome', 'Welcome back. Chocks in, ground power connected.'),
        ('crew_load', 'Copy, reconfiguring.'),
        ('crew_load_done', 'Loading complete, stores safe.'),
        ('crew_fuel_25', 'Copy, refuel to twenty five percent.'),
        ('crew_fuel_50', 'Copy, refuel to fifty percent.'),
        ('crew_fuel_75', 'Copy, refuel to seventy five percent.'),
        ('crew_fuel_100', 'Copy, refuel to full.'),
        ('crew_fuel_done', 'Refuel complete, truck disconnected.'),
        ('crew_fuel_stop', 'Refuel stopped.'),
        ('crew_ready', 'Servicing complete. Standing by for your start.'),
        ('crew_batt', 'Interphone check, loud and clear.'),
        ('crew_apu', 'Fire guard posted, A P U clear.'),
        ('crew_power_off', 'Ground power disconnected.'),
        ('crew_ladder', 'Ladder removed.'),
        ('crew_clear_left', 'Clear on the left.'),
        ('crew_good_left', 'Left engine looks good.'),
        ('crew_clear_right', 'Clear on the right.'),
        ('crew_good_right', 'Right engine looks good.'),
        ('crew_flcs', 'Flight controls look good.'),
        ('crew_chocks', "Chocks removed, pins pulled. You're cleared to taxi, have a good one."),
        ('crew_startled', "Whoa! Crew's clear, crew's clear!")]
PILOT = [('pilot_fox3', 'Fox three.'), ('pilot_fox2', 'Fox two.'), ('pilot_winchester', 'Winchester.'),
         ('pilot_jettison', 'Jettison, jettison.')]
# chosen by the user 2026-12-19 from the samples: crew 4 (am_onyx), pilot 1 (am_adam) - `final am_onyx am_adam`
CREW_CANDIDATES = ['am_michael', 'am_eric', 'am_liam', 'am_onyx']
PILOT_CANDIDATES = ['am_adam', 'am_fenrir', 'am_puck', 'am_echo']
CREW_SAMPLE = "Fire guard posted, A P U clear. Clear on the left. Chocks removed, you're cleared to taxi."
PILOT_SAMPLE = 'Fox three. Fox two. Winchester.'


def noise(n, low, high):
    return K.bandpass(RNG.standard_normal(n), low, high)


def rms(x):
    return np.sqrt((x ** 2).mean())


def crew_chain(x):
    """The interphone: carbon mic band, a little crunch, the aircraft's 400 Hz hum and line hiss, a breathing level."""
    y = K.bandpass(x, 300.0, 3400.0, order=3)
    y = y * 0.22 / rms(y)
    y = np.tanh(2.8 * y) / np.tanh(2.8)                     # the headset mic's crunch
    t = np.arange(len(y)) / SR
    y = y * (1 + 0.06 * np.sin(2 * np.pi * 0.7 * t + RNG.uniform(0, 6)))     # a voice outside, moving a little
    pad = int(0.08 * SR)
    y = np.concatenate([np.zeros(pad), y, np.zeros(pad)])
    t = np.arange(len(y)) / SR
    hum = 0.012 * (np.sin(2 * np.pi * 400 * t) + 0.35 * np.sin(2 * np.pi * 800 * t + 1.0))
    hiss = noise(len(y), 500, 6000)
    y = y + hum + 0.008 * hiss / rms(hiss)
    y = y * 0.17 / rms(y[pad:-pad])
    y = y * min(1.0, 0.89 / np.abs(y).max())
    n = int(0.01 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return y


def pilot_chain(x):
    """The UHF radio: narrow band, hard saturation, the key click, static under the words, the squelch tail."""
    y = K.bandpass(x, 450.0, 2800.0, order=4)
    y = y * 0.3 / rms(y)
    y = np.tanh(4.0 * y) / np.tanh(4.0)
    y = np.round(y * 48) / 48                               # a little digital grit of the radio
    lead, tail = int(0.07 * SR), int(0.16 * SR)
    y = np.concatenate([np.zeros(lead), y, np.zeros(tail)])
    static = noise(len(y), 700, 4000)
    static = static / rms(static)
    bed = 0.05 * static
    bed[-tail:] = 0.22 * static[-tail:] * np.linspace(1, 0, tail) ** 1.5      # the squelch tail
    bed[:lead] *= np.linspace(0, 1, lead)
    y = y + bed
    k = int(0.004 * SR)                                     # the key click
    y[int(0.02 * SR):int(0.02 * SR) + k] += 0.6 * np.exp(-np.arange(k) / (0.0008 * SR)) * np.sign(RNG.standard_normal(k))
    y = y * 0.18 / rms(y)
    y = y * min(1.0, 0.89 / np.abs(y).max())
    n = int(0.005 * SR)
    y[-n:] *= np.linspace(1, 0, n)
    return y


def make(text, voice, chain, speed=1.0):
    return chain(K.harden(K.trim(K.synth(text, voice, speed))))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'samples'
    if mode == 'samples':
        out = os.path.join(HERE, 'work', 'voice_samples_comm')
        for k, v in enumerate(CREW_CANDIDATES, 1):
            K.write(os.path.join(out, 'crew_%d_%s.wav' % (k, v)), make(CREW_SAMPLE, v, crew_chain))
        for k, v in enumerate(PILOT_CANDIDATES, 1):
            K.write(os.path.join(out, 'pilot_%d_%s.wav' % (k, v)), make(PILOT_SAMPLE, v, pilot_chain))
    elif mode == 'final':
        crew_v, pilot_v = sys.argv[2], sys.argv[3]
        for name, text in CREW:
            K.write(os.path.join(HERE, 'sounds', 'cockpit', name + '.wav'), make(text, crew_v, crew_chain))
        for name, text in PILOT:
            K.write(os.path.join(HERE, 'sounds', 'cockpit', name + '.wav'), make(text, pilot_v, pilot_chain))
    else:
        raise SystemExit(__doc__)
