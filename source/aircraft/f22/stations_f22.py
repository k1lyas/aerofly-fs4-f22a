"""Four wing stations (1.0, stage 4, 2026-12-09) - replace the two ferry-tank stations of 0.9.x.

Each station LO LI RI RO (left to right as the SMS page shows them) takes a fit (stores_f22.wing_station_stores):
NONE (clean wing, no pylon), TANK (600 gal tank on its pylon), 2x120 (missile pylon, two LAU-128 with AIM-120C), T+120
(the tank pylon with a LAU-128 bolted to each side wall: tank and two AIM-120C - the missiles cannot fire while the
tank hangs, the user's choice 2026-12-08). The bays (6 AIM-120C + 2 AIM-9X) are a fit of their own.

- Load: the presets (ICP LOAD page, anywhere: CLEAN COMBAT FERRY FULL MAX - MAX the user's 2026-12-09) or station by
  station on the SMS LOAD page (on the ground, parking brake set) - then the preset reads CUSTOM. Tanks hung where none
  hung come full (as 0.9.2).
- Release: the AIM-120C of the stations go before the bays' (the user's choice 2026-12-09), outer to inner, left and
  right in turn (weapons_f22). Off their LAU-128 rails: forward, the motor lit at once.
- Jettison (2026-12-10, after the F-16 / F/A-18): EMER JETT (the cockpit button or the Hook key), held, drops every
  tank at 3 s and every pylon with all it carries at 5 s, no MASTER ARM (1.0.1, the user's 2026-12-17: until then a
  first press 'lifted a cap' - the model has none, the DCS part is the round button pushed in - tanks at 2 s).
  The SMS JETT page (selective jettison): per station TANK or PYL (the pylon with all it carries - its missiles fall unlit) and
  BAYS marked, dropped by REL (or its key) with MASTER ARM to ARM. In the air only. Ripple RIPPLE_S apart (inner stations first, left before right). A console torn off takes its
  stations along.
- Mass and drag: light bodies (loads_f22: tank shell and pylon 10 kg, missile 5 kg), the rest of everything a station
  carries - pylon, rails, tank and its fuel, the missiles' rest - in one station tank on its console (loads_f22.
  station_tank). Drag per hanging piece (airbrake, on / off): CDA.
- Fuel: the tanks' fuel is drawn first and shared by the tanks that hang; the F/A-18 donor shows them as its four
  external tanks (inner = LI / RI, outer = LO / RO).
"""
import math
import stores_f22 as S

ST = ('LO', 'LI', 'RI', 'RO')
SIDE = {'LO': 'Left', 'LI': 'Left', 'RI': 'Right', 'RO': 'Right'}           # the console it hangs on
SLOT = {'LO': 'Outer', 'LI': 'Inner', 'RI': 'Inner', 'RO': 'Outer'}         # the donor's external tank it shows as
FITS = ('NONE', 'TANK', '2x120', 'T+120')
# presets: name, bays loaded, fits (LO LI RI RO). CUSTOM: set station by station on the SMS LOAD page
PRESETS = (('CLEAN', 0, (0, 0, 0, 0)), ('COMBAT', 1, (0, 0, 0, 0)), ('FERRY', 0, (0, 1, 1, 0)),
           ('FULL', 1, (0, 1, 1, 0)), ('MAX', 1, (3, 3, 3, 3)))
CUSTOM = len(PRESETS)
# masses (kg; estimates - the F-22's pylon and tank weights are not public; the 0.9 tank and pylon were 236 kg together)
TANK_EMPTY, PYLON, MPYLON, ADAPTER = 146.0, 90.0, 100.0, 5.0
TANK_FUEL = 1814.0                                  # 600 US gal of JP-8
PUPPET_SHELL, PUPPET_PYLON = 10.0, 10.0             # the light bodies (loads_f22)
# drag areas (CdA, m2; estimates): the tank's profile (0.57 m2 x Cdx 0.05), a pylon, each LAU-128, each missile
CDA = {'tank': 0.03, 'pylon': 0.04, 'mpylon': 0.05, 'rail': 0.01, 'msl': 0.015}
RIPPLE = ('LI', 'RI', 'LO', 'RO')                   # the jettison order
RIPPLE_S = 0.10
# EMER JETT (the user's design 2026-12-10, 1.0.1 2026-12-17): held, the tanks go at EMER_TANKS_S, the pylons with all
# they carry at EMER_PYLONS_S (until 1.0.1 a first press only 'lifted a cap', a second one held fired; tanks at 2 s).
# The model has no cap: the DCS part (argument 711) is the round button left of the EMER JETT plate (32 mm, at
# JETT_PNT), pushed in 7 mm while held
EMER_TANKS_S, EMER_PYLONS_S, EMER_CAP_S = 3.0, 5.0, 10.0
# a station tank's fill, kg/s (loads_f22.FLOW is 10 t/s - a station's 2.4 t in a quarter second; in game 2026-12-09 two
# station tanks filling on one console at that rate tore the wings off as MAX was loaded): ~2.5 s for a full station
FILL_FLOW = 1000.0
# the most of the stations' mass on a console's station tank, kg (the rest on the fuselage's, addon): in game a console
# held 2030 / 2421 kg steady and ran away at ~3 t (2026-12-09)
CONSOLE_KG = 2000.0
TANK_LEN = 6.70
# the crew's rearm (1.0.1, the user 2026-12-19, as DCS: set the load, then confirm - the crew hangs it station by
# station, the voice at the start and the end): s per station that changes, in REARM_ORDER (comm_f22: the voices)
REARM_ORDER = ('Bays', 'LI', 'RI', 'LO', 'RO')
REARM_S = {'Bays': 15.0, 'LI': 10.0, 'RI': 10.0, 'LO': 10.0, 'RO': 10.0}
# Jettison falls (the user's recording 2026-12-19: outer tanks drifted back and hung at the horizon, pylons and the bays'
# missiles fell straight down). A ballast for what a piece really carries at the drop (a fuel_tank on the light body)
# was tried the same day and dropped: the game fills every fuel_tank at the spawn - ~200 kg on a 10 kg body's mount -
# and the spawn ended in a crash at once.
# the pylon's own aerodynamics (it had a drag only - no turning, it fell as fast as the aircraft flew): a box of the
# tank pylon's size (stores_f22.pylon: 2.30 .. -1.37 m, 0.14 m wide) - cross-flow drag all along, the cross-flow lift
# on its front 40 % (unstable as the tank: it turns broadside and tumbles), its tip drag
PYLON_X = (2.30, -1.37)
PYLON_W = 0.14
PYLON_CDX, PYLON_CDYZ = 0.5, 1.2
# its aerodynamics scaled to a loaded missile pylon (pylon, two LAU-128, two AIM-120C): a bare pylon's (90 kg) would
# stop dead broadside as the outer tanks did; what it carries cannot be followed (see above)
PYLON_AERO_KG = MPYLON + 2 * S.LAU_MASS + 2 * S.MASS['aim120']
# the tank shell's aerodynamics scaled to a part-full tank (the user's choice 2026-12-19, of: this / two bodies per
# station, empty and full): as an empty one (146 kg) the outer tanks turned broadside, stopped dead and hung back at
# the horizon even full. An empty tank now falls a little heavy, a full one slows a little much. While it hangs this
# changes only the share of the shell's aerodynamics its mount carries (~7 -> ~1 % of the tank's; its drag is the
# wing's airbrake, its weight the console's station tank)
TANK_AERO_KG = 1000.0


def geometry(st):
    """Where the station's pieces sit (aircraft axes): tank nose / centre of gravity, the pylons' centres, the missiles
    of both fits (variant 'S' on the tank pylon's sides, 'U' under the missile pylon): dict."""
    y, dx, under = S._station(st)
    front, axis_s, ys_s, tank_top = S.side_layout(st)
    mfront, beam_top, axis_u, ys_u = S.missile_pylon_layout(st)
    zc = tank_top - 0.425
    nose = (S.TANK_NOSE_X + dx, y, zc)
    out = dict(y=y, tank_nose=nose, tank_cg=(nose[0] - 3.2, y, zc + 0.05), tank_zc=zc, tank_top=tank_top,
               lug=(nose[0] - 3.2 + 0.6, y, zc + 0.6),
               pylon=(0.35 + dx, y, (under(0.35 + dx) + tank_top) / 2),
               mpylon=(0.50 + dx, y, beam_top - 0.08), missiles=[])
    for k, (yr, side) in enumerate(zip(ys_s, (1, -1))):
        n = (front + S.LAU_NOSE_AHEAD, yr, axis_s)
        out['missiles'].append(dict(variant='S', k=k, nose=n, centre=(n[0] - 3.657 / 2, yr, axis_s), roll=side * math.pi / 2))
    for k, yr in enumerate(ys_u):
        n = (mfront + S.LAU_NOSE_AHEAD, yr, axis_u)
        out['missiles'].append(dict(variant='U', k=k, nose=n, centre=(n[0] - 3.657 / 2, yr, axis_u), roll=0.0))
    return out


def external_missiles():
    """The stations' AIM-120C in release order: outer to inner, the two consoles in turn, the outboard missile first
    (left wing: k 0 is outboard, right wing: k 1). Each slot twice - its 'S' and 'U' places, only one loaded."""
    out = []
    for a, b in (('LO', 'RO'), ('LI', 'RI')):
        for st, k in ((a, 0), (b, 1), (a, 1), (b, 0)):
            for m in geometry(st)['missiles']:
                if m['k'] == k:
                    out.append(dict(m, station=st))
    return out


def base(obj, dyn, anchor, label):
    """f22.tmd: the load (F22LoadPreset, F22CombatLoad, F22Fit<st>), set by a preset (F22LoadSet<k>, ICP) or per
    station on the SMS LOAD page (F22LoadStation<st>, F22LoadBays: ground and parking brake only), and the stations'
    states (F22Fit<st>Is<n>, F22FerryTanks = a tank fitted anywhere)."""
    o = lambda type_, name, **f: obj(dyn, type_, name, anchor, **f) and name + '.Output'
    o('variable', 'F22LoadPreset', Value='0.0')
    o('variable', 'F22CombatLoad', Value='0.0')
    o('logic_and', 'F22LoadAllowed', Inputs=' OnGroundSensor.Output ParkingBrakeSet.Output ')
    o('variable', 'F22LoadNop', Value='0.0')
    o('event_value', 'F22LoadNopEv', Input='0.0', Events=' F22LoadNop.Set ')       # (a key that does nothing now)
    pmap = lambda col: ' %s ' % ' '.join('(%.1f %.1f)' % (k, col(p)) for k, p in enumerate(PRESETS))
    for i, st in enumerate(ST):
        o('variable', 'F22Fit' + st, Value='0.0')
        for f in (1, 2, 3):
            o('logic_equal', 'F22Fit%sIs%d' % (st, f), Input0='F22Fit%s.Output' % st, Input1='%.1f' % f)
        o('logic_or', 'F22Fit%sTankish' % st, Inputs=' F22Fit%sIs1.Output F22Fit%sIs3.Output ' % (st, st))
        o('logic_greater', 'F22Fit%sLoaded' % st, Input0='F22Fit%s.Output' % st, Input1='0.5')
        o('linear_interpolation', 'F22PresetFit' + st, Input='F22LoadPreset.Output', Map=pmap(lambda p, i=i: p[2][i]))
    o('linear_interpolation', 'F22PresetBays', Input='F22LoadPreset.Output', Map=pmap(lambda p: p[1]))
    o('sum', 'F22TankFitCount', Inputs=' %s ' % ' '.join('F22Fit%sTankish.Output' % st for st in ST))
    o('logic_greater', 'F22FerryTanks', Input0='F22TankFitCount.Output', Input1='0.5')
    o('logic_greater', 'F22LoadTanksOff', Input0='0.5', Input1='F22FerryTanks.Output')
    # a preset: set it, then copy its fits into the stations one after another (an event chain reads its input again
    # for every target: one event_value per variable, each triggering the next)
    chain = ['F22LoadApply' + st for st in ST] + ['F22LoadApplyBays']
    for t, nxt in zip(chain, chain[1:] + [None]):
        src = 'F22PresetBays.Output' if t.endswith('Bays') else 'F22PresetFit%s.Output' % t[-2:]
        dst = 'F22CombatLoad.Set' if t.endswith('Bays') else 'F22Fit%s.Set' % t[-2:]
        o('event_value', t, Input=src, Events=' %s %s' % (dst, nxt + '.Trigger ' if nxt else ''))
    for k in range(len(PRESETS)):
        # tanks hung where none hung come full (F22TanksBurntRaw reset), tanks that stay keep what they hold
        o('event_value', 'F22LoadSet%dKeep' % k, Input='%.1f' % k,
          Events=' F22LoadPreset.Set F22LoadApply%s.Trigger ScratchPad.Clear ' % ST[0])
        o('event_value', 'F22LoadSet%dFill' % k, Input='%.1f' % k,
          Events=' F22LoadPreset.Set F22LoadApply%s.Trigger ScratchPad.Clear F22TanksBurntRaw.Reset ' % ST[0])
        o('event_demultiplexer', 'F22LoadSet%d' % k, InputSelect='F22LoadTanksOff.Output',
          Events=' F22LoadSet%dKeep.Trigger F22LoadSet%dFill.Trigger ' % (k, k))
    # the SMS LOAD page (ground, parking brake): a station's key steps its fit, the bays' key toggles the bays; the
    # load is then CUSTOM and every tank full (on the ground they are filled)
    o('event_value', 'F22LoadCustom', Input='%.1f' % CUSTOM, Events=' F22LoadPreset.Set F22TanksBurntRaw.Reset ')
    # SYM (the LOAD page's left key, on at the start - the mock-up): a station's step sets its mirror to the same fit
    o('variable', 'F22LoadSym', Value='1.0')
    o('logic_invert', 'F22LoadSymNot', Input='F22LoadSym.Output')
    o('event_value', 'F22LoadSymToggle', Input='F22LoadSymNot.Output', Events=' F22LoadSym.Set ')
    mirror = dict(zip(ST, ST[::-1]))
    for st in ST:
        o('linear_interpolation', 'F22FitNext' + st, Input='F22Fit%s.Output' % st, Map=' (0.0 1.0) (1.0 2.0) (2.0 3.0) (3.0 0.0) ')
        # (an event re-reads its input for every target: the fit first, then events only)
        o('event_value', 'F22FitCopy' + st, Input='F22Fit%s.Output' % st, Events=' F22Fit%s.Set ' % mirror[st])
        o('event_demultiplexer', 'F22FitMirror' + st, InputSelect='F22LoadSym.Output',
          Events=' F22LoadNopEv.Trigger F22FitCopy%s.Trigger ' % st)
        o('event_value', 'F22FitStep' + st, Input='F22FitNext%s.Output' % st,
          Events=' F22Fit%s.Set F22FitMirror%s.Trigger F22LoadCustom.Trigger ' % (st, st))
        o('event_demultiplexer', 'F22LoadStation' + st, InputSelect='F22LoadAllowed.Output',
          Events=' F22LoadNopEv.Trigger F22DraftEdit%s.Trigger ' % st)        # (1.0.1: the plan, see plan())
    o('logic_invert', 'F22CombatLoadNot', Input='F22CombatLoad.Output')
    o('event_value', 'F22BaysStep', Input='F22CombatLoadNot.Output', Events=' F22CombatLoad.Set F22LoadCustom.Trigger ')
    o('event_demultiplexer', 'F22LoadBays', InputSelect='F22LoadAllowed.Output', Events=' F22LoadNopEv.Trigger F22DraftEditBays.Trigger ')
    plan(o, mirror)
    o('multiplexer_text', 'F22LoadText', InputSelect='F22LoadPreset.Output',
      Inputs=' %s ' % ' '.join(label(p[0]) for p in PRESETS + (('CUSTOM',),)))
    # (1.0.1: the SMS LOAD keys show the plan - the load itself until the first change)
    for st in ST:
        o('multiplexer_text', 'F22FitText' + st, InputSelect='F22DraftShown%s.Output' % st,
          Inputs=' %s ' % ' '.join(label(f) for f in FITS))
    o('multiplexer_text', 'F22BaysText', InputSelect='F22DraftShownBays.Output', Inputs=' %s %s ' % (label('EMPTY'), label('6+2')))


def plan(o, mirror):
    """The load plan and the crew's rearm (1.0.1, the user 2026-12-19, as DCS). The SMS LOAD keys and, with the crew
    there, the presets (GROUND page, ICP: comm_f22 F22LoadAsk) change a plan, not the load: F22Draft<st>, F22DraftBays,
    F22DraftPreset, active (F22DraftActive) from the first change - until then it follows the load. REARM (F22Rearm:
    the crew there) hangs it station by station in REARM_ORDER, REARM_S for each that changes (F22LoadBusy), then sets
    the preset's name; CANCEL (F22DraftCancel) drops it. Shown: F22DraftShown<st> / Bays / Preset (the plan while active,
    else the load), F22DraftChanged<st> (the plan differs)."""
    o('variable', 'F22DraftActive', Value='0.0')
    o('variable', 'F22LoadBusy', Value='0.0')
    keys = list(ST) + ['Bays']
    fit = {st: 'F22Fit' + st for st in ST}
    fit['Bays'] = 'F22CombatLoad'
    for k in keys:
        o('variable', 'F22Draft' + k, Value='0.0')
    o('variable', 'F22DraftPreset', Value='0.0')
    # begin: the load copied into the plan (a chain: an event re-reads its input for each target), then active
    chain = ['F22DraftCopy' + k for k in keys] + ['F22DraftCopyPreset', 'F22DraftActiveOn']
    srcs = ['%s.Output' % fit[k] for k in keys] + ['F22LoadPreset.Output', '1.0']
    dsts = ['F22Draft%s.Set' % k for k in keys] + ['F22DraftPreset.Set', 'F22DraftActive.Set']
    for t, s, d, nxt in zip(chain, srcs, dsts, chain[1:] + [None]):
        o('event_value', t, Input=s, Events=' %s %s' % (d, nxt + '.Trigger ' if nxt else ''))
    o('event_demultiplexer', 'F22DraftEnsure', InputSelect='F22DraftActive.Output',
      Events=' %s.Trigger F22LoadNopEv.Trigger ' % chain[0])
    o('event_value', 'F22DraftCustom', Input='%.1f' % CUSTOM, Events=' F22DraftPreset.Set ')
    # a station's step (its mirror too with SYM), the bays' toggle
    for st in ST:
        o('linear_interpolation', 'F22DraftNext' + st, Input='F22Draft%s.Output' % st,
          Map=' (0.0 1.0) (1.0 2.0) (2.0 3.0) (3.0 0.0) ')
        o('event_value', 'F22DraftCopyMirror' + st, Input='F22Draft%s.Output' % st, Events=' F22Draft%s.Set ' % mirror[st])
        o('event_demultiplexer', 'F22DraftMirror' + st, InputSelect='F22LoadSym.Output',
          Events=' F22LoadNopEv.Trigger F22DraftCopyMirror%s.Trigger ' % st)
        o('event_value', 'F22DraftStep' + st, Input='F22DraftNext%s.Output' % st,
          Events=' F22Draft%s.Set F22DraftMirror%s.Trigger F22DraftCustom.Trigger ' % (st, st))
        o('event_sequence', 'F22DraftEdit' + st, Events=' F22DraftEnsure.Trigger F22DraftStep%s.Trigger ' % st)
    o('logic_invert', 'F22DraftBaysNot', Input='F22DraftBays.Output')
    o('event_value', 'F22DraftBaysStep', Input='F22DraftBaysNot.Output', Events=' F22DraftBays.Set F22DraftCustom.Trigger ')
    o('event_sequence', 'F22DraftEditBays', Events=' F22DraftEnsure.Trigger F22DraftBaysStep.Trigger ')
    # a preset into the plan
    pmap = lambda col: ' %s ' % ' '.join('(%.1f %.1f)' % (k, col(p)) for k, p in enumerate(PRESETS))
    for i, st in enumerate(ST):
        o('linear_interpolation', 'F22DraftPresetFit' + st, Input='F22DraftPreset.Output', Map=pmap(lambda p, i=i: p[2][i]))
    o('linear_interpolation', 'F22DraftPresetBays', Input='F22DraftPreset.Output', Map=pmap(lambda p: p[1]))
    pchain = ['F22DraftFromPreset' + k for k in keys]
    for t, k, nxt in zip(pchain, keys, pchain[1:] + [None]):
        src = 'F22DraftPresetBays.Output' if k == 'Bays' else 'F22DraftPresetFit%s.Output' % k
        o('event_value', t, Input=src, Events=' F22Draft%s.Set %s' % (k, nxt + '.Trigger ' if nxt else ''))
    for p in range(len(PRESETS)):
        o('event_value', 'F22DraftSetPreset%d' % p, Input='%.1f' % p, Events=' F22DraftPreset.Set %s.Trigger ' % pchain[0])
        o('event_sequence', 'F22DraftEditPreset%d' % p, Events=' F22DraftEnsure.Trigger F22DraftSetPreset%d.Trigger ' % p)
    # shown and changed
    for k in keys:
        o('multiplexer', 'F22DraftShown' + k, InputSelect='F22DraftActive.Output',
          Inputs=' %s.Output F22Draft%s.Output ' % (fit[k], k))
        o('logic_equal', 'F22DraftSame' + k, Input0='F22Draft%s.Output' % k, Input1='%s.Output' % fit[k])
        o('logic_invert', 'F22DraftDiff' + k, Input='F22DraftSame%s.Output' % k)
        o('product', 'F22DraftChanged' + k, Inputs=' F22DraftDiff%s.Output F22DraftActive.Output ' % k)
    o('multiplexer', 'F22DraftShownPreset', InputSelect='F22DraftActive.Output',
      Inputs=' F22LoadPreset.Output F22DraftPreset.Output ')
    for p in range(len(PRESETS)):
        o('logic_equal', 'F22DraftIsPreset%d' % p, Input0='F22DraftShownPreset.Output', Input1='%.1f' % p)
    # CANCEL: the plan dropped (not while the crew is at it)
    o('logic_invert', 'F22LoadNotBusy', Input='F22LoadBusy.Output')
    o('event_value', 'F22DraftDrop', Input='0.0', Events=' F22DraftActive.Set ')
    o('event_demultiplexer', 'F22DraftCancel', InputSelect='F22LoadNotBusy.Output',
      Events=' F22LoadNopEv.Trigger F22DraftDrop.Trigger ')
    # REARM: with a plan, the crew there and not already at it - station by station, then the preset's name, the tanks
    # filled if none hung before (as a preset does), the plan done
    o('product', 'F22RearmCan', Inputs=' F22DraftActive.Output F22GndCrewOn.Output F22LoadNotBusy.Output ')
    o('variable', 'F22RearmTanksWereOff', Value='0.0')
    steps = ['F22RearmStep' + k for k in REARM_ORDER] + ['F22RearmFinish']
    o('event_value', 'F22RearmGo', Input='1.0',
      Events=' F22LoadBusy.Set F22RearmNoteTanks.Trigger F22SayLoad.Trigger %s.Trigger ' % steps[0])
    o('event_value', 'F22RearmNoteTanks', Input='F22LoadTanksOff.Output', Events=' F22RearmTanksWereOff.Set ')
    o('event_demultiplexer', 'F22Rearm', InputSelect='F22RearmCan.Output', Events=' F22LoadNopEv.Trigger F22RearmGo.Trigger ')
    for k, step, nxt in zip(REARM_ORDER, steps, steps[1:]):
        o('event_value', 'F22RearmApply' + k, Input='F22Draft%s.Output' % k, Events=' %s.Set %s.Trigger ' % (fit[k], nxt))
        o('event_timeout', 'F22RearmWait' + k, Duration=REARM_S[k], Events=' F22RearmApply%s.Trigger ' % k)
        o('event_demultiplexer', step, InputSelect='F22DraftDiff%s.Output' % k,
          Events=' %s.Trigger F22RearmWait%s.Trigger ' % (nxt, k))
    o('event_demultiplexer', 'F22RearmFill', InputSelect='F22RearmTanksWereOff.Output',
      Events=' F22LoadNopEv.Trigger F22TanksBurntRaw.Reset ')
    o('event_value', 'F22RearmPreset', Input='F22DraftPreset.Output', Events=' F22LoadPreset.Set ')
    o('event_value', 'F22RearmDone', Input='0.0', Events=' F22LoadBusy.Set F22DraftActive.Set ')
    o('event_sequence', 'F22RearmFinish', Events=' F22RearmPreset.Trigger F22RearmFill.Trigger F22RearmDone.Trigger '
      'F22SayLoadDone.Trigger ')


def icp_labels(obj, dyn, anchor):
    """The ICP LOAD page's lines: each preset's name, the colon on the one set."""
    out = []
    for k, p in enumerate(PRESETS):
        obj(dyn, 'logic_equal', 'F22LoadIsPreset%d' % k, anchor, Input0='F22LoadPreset.Output', Input1='%.1f' % k)
        obj(dyn, 'binary_to_text', 'F22LoadLine%d' % k, anchor, Input='F22LoadIsPreset%d.Output' % k,
            Text0=' ' + p[0], Text1=':' + p[0])
        out.append('F22LoadLine%d.Output' % k)
    return out


def _latch(o, name, signal):
    """A latch: 1 for good from the first frame `signal` is 1."""
    o('product', name + 'Rate', Inputs=' %s 50.0 ' % signal)
    o('integral_clamped', name + 'Held', Input=name + 'Rate.Output', Range=' 0.0 1.0 ', Value=0.0)
    return o('logic_greater', name, Input0=name + 'Held.Output', Input1='0.5')


def release(ns, joint, o, btn):
    """The base aircraft's jettison (breakage_f22.tank_release calls it with its object maker): S-J / EMER JETT / the
    Hook key (F22JettPress) and the JETT page (F22JettSel<st>, F22JettGo) -> per station F22TankKick<st> /
    F22PylonKick<st> (the add-on's racks fire on them) and the states F22TankOn<st>, F22PylonOn<st> and their parts."""
    o('variable', 'F22JettReq', Value='0.0')            # EMER JETT, stage 1: every tank
    o('variable', 'F22JettPylReq', Value='0.0')         # stage 2: every pylon with all it carries
    air = o('logic_greater', 'F22JettAirborne', Input0='0.5', Input1='OnGroundSensor.Output')
    armed = o('product', 'F22JettArmed', Inputs=' %s DCBusEssentialOn.Output ' % air)
    keep = o('maximum', 'F22JettKeep', Inputs=' F22JettReq.Output %s ' % armed)        # never back to 0
    o('event_value', 'F22JettPress', Input=keep, Events=' F22JettReq.Set ')
    keep2 = o('maximum', 'F22JettPylKeep', Inputs=' F22JettPylReq.Output %s ' % armed)
    o('event_value', 'F22JettPylPress', Input=keep2, Events=' F22JettPylReq.Set ')
    # EMER JETT (2026-12-10; 1.0.1): held, it fires the stages. Held = between the button's press and release events (an input_button has no output the dynamics can
    # read: cockpit_controls' rockers). No MASTER ARM (an emergency), in the air only (F22JettArmed)
    o('variable', 'F22EmerCap', Value='0.0')
    o('variable', 'F22EmerHeld', Value='0.0')
    o('variable', 'F22EmerHoldOk', Value='0.0')         # pressed with the cap already up
    o('event_value', 'F22EmerCapUp', Input='1.0', Events=' F22EmerCap.Set ')
    o('event_value', 'F22EmerCapDown', Input='0.0', Events=' F22EmerCap.Set ')
    o('event_value', 'F22EmerHeldOn', Input='1.0', Events=' F22EmerHeld.Set ')
    o('event_value', 'F22EmerHeldOff', Input='0.0', Events=' F22EmerHeld.Set ')
    o('event_value', 'F22EmerPress', Input='1.0',
      Events=' F22EmerHoldOk.Set F22EmerHeldOn.Trigger F22EmerCapUp.Trigger ')
    o('event_value', 'F22EmerRelease', Input='0.0', Events=' F22EmerHoldOk.Set F22EmerHeldOff.Trigger ')
    o('product', 'F22EmerHolding', Inputs=' F22EmerHeld.Output F22EmerHoldOk.Output ')
    for stage, t, ev in (('Tanks', EMER_TANKS_S, 'F22JettPress'), ('Pylons', EMER_PYLONS_S, 'F22JettPylPress')):
        o('logic_confirm_delay', 'F22EmerFor' + stage, Input='F22EmerHolding.Output', TimeUp=t, TimeDown=0.0001,
          Threshold=0.5)
        o('event_edge_rising', 'F22EmerFire' + stage, Input='F22EmerFor%s.Output' % stage, Events=' %s.Trigger ' % ev,
          Value=1.0, Threshold=0.5)
    o('logic_invert', 'F22EmerNotHeld', Input='F22EmerHeld.Output')
    o('product', 'F22EmerCapIdle', Inputs=' F22EmerCap.Output F22EmerNotHeld.Output ')
    o('logic_confirm_delay', 'F22EmerCapIdleFor', Input='F22EmerCapIdle.Output', TimeUp=EMER_CAP_S, TimeDown=0.0001,
      Threshold=0.5)
    o('event_edge_rising', 'F22EmerCapAuto', Input='F22EmerCapIdleFor.Output', Events=' F22EmerCapDown.Trigger ',
      Value=1.0, Threshold=0.5)
    # the round button (711) in while held (F22EmerCap: unused since 1.0.1, the 'cap' that was the button)
    o('servoclassic', 'F22EmerCapPos', Input='F22EmerHeld.Output', Speed=20.0, P1=1.0, Position=0.0)
    btn.set('Events', ' %s F22EmerPress.Trigger ' % btn.get('Events').strip(), 'string8')
    btn.set('EventsRelease', ' %s F22EmerRelease.Trigger ' % (btn.get('EventsRelease') or '').strip(), 'string8')
    # the same from a key (2026-11-25, MDIvey #54): the gliders' tow release Controls.HookRelease - the key is the
    # button: held, it fires (1.0.1)
    o('input_discrete_momentary', 'F22JettKey', Message='Controls.HookRelease', Range=('tmvector2d', ' 0.0 1.0 '),
      EventsUp=' ButtonSoundCenterPanel.Trigger F22EmerPress.Trigger ',
      EventsDown=' ButtonSoundCenterPanel.Trigger F22EmerRelease.Trigger ')
    # selective jettison (S-J, the JETT page): as the F-16 / F/A-18 - MASTER ARM to ARM, in the air; the marked go on
    # the weapon release (REL / its key: weapons_f22 F22Pickle -> F22JettTry); not armed, the press does nothing and
    # the marks stay
    sel_armed = o('product', 'F22JettSelArmed', Inputs=' %s MasterArmSafeSwitch.Output ' % armed)
    o('event_demultiplexer', 'F22JettTry', InputSelect=sel_armed, Events=' F22LoadNopEv.Trigger F22JettGo.Trigger ')
    # the JETT page: each station's mark 0 none / 1 TANK / 2 PYL (its top key steps it - TANK skipped where no tank
    # hangs, nothing where no pylon); JETT drops the marked ones (in the air, armed) and clears the marks
    for st in ST:
        o('variable', 'F22JettSel' + st, Value='0.0')
        o('linear_interpolation', 'F22JettSelRaw' + st, Input='F22JettSel%s.Output' % st, Map=' (0.0 1.0) (1.0 2.0) (2.0 0.0) ')
        # (0 -> 1 only with a tank on; else 0 -> 2): raw + (raw==1 and no tank)
        o('logic_equal', 'F22JettSelIs1' + st, Input0='F22JettSelRaw%s.Output' % st, Input1='1.0')
        o('logic_invert', 'F22JettNoTank' + st, Input='F22TankOn%s.Output' % st)
        o('product', 'F22JettSelSkip' + st, Inputs=' F22JettSelIs1%s.Output F22JettNoTank%s.Output ' % (st, st))
        o('sum', 'F22JettSelNext0' + st, Inputs=' F22JettSelRaw%s.Output F22JettSelSkip%s.Output ' % (st, st))
        o('product', 'F22JettSelNext' + st, Inputs=' F22JettSelNext0%s.Output F22PylonOn%s.Output ' % (st, st))
        o('event_value', 'F22JettMark' + st, Input='F22JettSelNext%s.Output' % st, Events=' F22JettSel%s.Set ' % st)
        o('logic_greater', 'F22JettSelTank' + st, Input0='F22JettSel%s.Output' % st, Input1='0.5')
        o('logic_greater', 'F22JettSelPyl' + st, Input0='F22JettSel%s.Output' % st, Input1='1.5')
        # (TANK drops the tank alone, PYL the pylon with all it carries - the tank too, not kicked off it)
        o('logic_equal', 'F22JettSelTankOnly' + st, Input0='F22JettSel%s.Output' % st, Input1='1.0')
        for what, sel in (('Tank', 'F22JettSelTankOnly'), ('Pyl', 'F22JettSelPyl')):
            o('variable', 'F22JettGo%s%s' % (what, st), Value='0.0')
            o('product', 'F22JettArm%s%s' % (what, st), Inputs=' %s%s.Output %s ' % (sel, st, sel_armed))
            o('maximum', 'F22JettKeep%s%s' % (what, st), Inputs=' F22JettGo%s%s.Output F22JettArm%s%s.Output ' % (what, st, what, st))
    # the bays (1.0, the user's wish 2026-12-09 - an emergency landing light and clean): BAYS on the JETT page's middle top
    # key marks them (while a missile is in them), JETT ejects every bay missile unlit (weapons_f22: F22JettGoBays)
    o('variable', 'F22JettSelBays', Value='0.0')
    o('sum', 'F22JettBaysHeld', Inputs=' F22WpnCountBay120.Output F22WpnCount9xHeld.Output ')
    o('logic_greater', 'F22JettBaysAny', Input0='F22JettBaysHeld.Output', Input1='0.5')
    o('logic_invert', 'F22JettSelBaysNot', Input='F22JettSelBays.Output')
    o('product', 'F22JettSelBaysNext', Inputs=' F22JettSelBaysNot.Output F22JettBaysAny.Output ')
    o('event_value', 'F22JettMarkBays', Input='F22JettSelBaysNext.Output', Events=' F22JettSelBays.Set ')
    o('variable', 'F22JettGoBays', Value='0.0')
    o('product', 'F22JettArmBays', Inputs=' F22JettSelBays.Output %s ' % sel_armed)
    o('maximum', 'F22JettKeepBays', Inputs=' F22JettGoBays.Output F22JettArmBays.Output ')
    chain = ['F22JettFire%s%s' % (w, st) for st in ST for w in ('Tank', 'Pyl')] + ['F22JettFireBays'] + \
        ['F22JettClear' + st for st in ST] + ['F22JettClearBays']
    for t, nxt in zip(chain, chain[1:] + [None]):
        tail = (nxt + '.Trigger ') if nxt else ''
        if t == 'F22JettFireBays':
            o('event_value', t, Input='F22JettKeepBays.Output', Events=' F22JettGoBays.Set %s' % tail)
        elif t == 'F22JettClearBays':
            o('event_value', t, Input='0.0', Events=' F22JettSelBays.Set %s' % tail)
        elif t.startswith('F22JettFire'):
            w, st = t[len('F22JettFire'):-2], t[-2:]
            o('event_value', t, Input='F22JettKeep%s%s.Output' % (w, st), Events=' F22JettGo%s%s.Set %s' % (w, st, tail))
        else:
            o('event_value', t, Input='0.0', Events=' F22JettSel%s.Set %s' % (t[-2:], tail))
    o('event_value', 'F22JettGo', Input='0.0', Events=' %s.Trigger ' % chain[0])
    import breakage_f22 as B
    for side in ('Left', 'Right'):
        # its console flying away (breakage_f22: apart in speed by over TANK_WING_DV for TANK_WING_SEP_S - a torn
        # console leaves at hundreds of m/s2, the intact one flexes a few m/s in the roll after the other's loss)
        far = o('logic_greater', 'F22TankWingFar' + side, Input0='F22DvWing%s.Output' % side, Input1='%.1f' % B.TANK_WING_DV)
        o('logic_confirm_delay', 'F22TankWingOff' + side, Input=far, TimeUp=B.TANK_WING_SEP_S, TimeDown=0.0001,
          Threshold=0.5)
    for i, st in enumerate(RIPPLE):
        side = SIDE[st]
        lost = 'F22TankWingOff%s.Output' % side
        # EMER JETT: the tanks, then the pylons, rippled; S-J (the JETT page): what is marked, rippled the same
        req = o('logic_confirm_delay', 'F22JettAllAt' + st, Input='F22JettReq.Output', TimeUp=0.0001 + i * RIPPLE_S,
                TimeDown=0.0001, Threshold=0.5)
        o('logic_or', 'F22JettPylWant' + st, Inputs=' F22JettGoPyl%s.Output F22JettPylReq.Output ' % st)
        pyl = o('logic_confirm_delay', 'F22JettPylAt' + st, Input='F22JettPylWant%s.Output' % st,
                TimeUp=0.0001 + i * RIPPLE_S, TimeDown=0.0001, Threshold=0.5)
        tsel = o('logic_confirm_delay', 'F22JettTankAt' + st, Input='F22JettGoTank%s.Output' % st,
                 TimeUp=0.0001 + i * RIPPLE_S, TimeDown=0.0001, Threshold=0.5)
        # (the tank kicked off by S-J, a TANK mark, or with its pylon - PYL - at the same moment)
        tank_kick = o('logic_or', 'F22TankKickNow' + st, Inputs=' %s %s %s ' % (req, tsel, pyl))
        # (1.0, failures_f22 HUNG: the station's racks do not fire - F22HungNot<st>)
        o('product', 'F22TankKickLive' + st, Inputs=' %s F22Fit%sTankish.Output F22HungNot%s.Output ' % (tank_kick, st, st))
        _latch(o, 'F22TankKick' + st, 'F22TankKickLive%s.Output' % st)
        o('product', 'F22PylonKickLive' + st, Inputs=' %s F22Fit%sLoaded.Output F22HungNot%s.Output ' % (pyl, st, st))
        _latch(o, 'F22PylonKick' + st, 'F22PylonKickLive%s.Output' % st)
        # gone: kicked or with its console
        o('logic_or', 'F22TankGoneNow' + st, Inputs=' F22TankKick%s.Output F22PylonKick%s.Output %s ' % (st, st, lost))
        _latch(o, 'F22TankGone' + st, 'F22TankGoneNow%s.Output' % st)
        o('logic_or', 'F22PylonGoneNow' + st, Inputs=' F22PylonKick%s.Output %s ' % (st, lost))
        _latch(o, 'F22PylonGone' + st, 'F22PylonGoneNow%s.Output' % st)
    for st in ST:
        o('logic_invert', 'F22PylonStays' + st, Input='F22PylonGone%s.Output' % st)
        o('logic_invert', 'F22TankStays' + st, Input='F22TankGone%s.Output' % st)
        o('product', 'F22PylonOn' + st, Inputs=' F22Fit%sLoaded.Output F22PylonStays%s.Output ' % (st, st))
        o('product', 'F22TankOn' + st, Inputs=' F22Fit%sTankish.Output F22PylonOn%s.Output F22TankStays%s.Output ' % (st, st, st))
        o('product', 'F22TPylonOn' + st, Inputs=' F22Fit%sTankish.Output F22PylonOn%s.Output ' % (st, st))
        o('product', 'F22MPylonOn' + st, Inputs=' F22Fit%sIs2.Output F22PylonOn%s.Output ' % (st, st))
        o('product', 'F22RailsOn' + st, Inputs=' F22Fit%sIs3.Output F22PylonOn%s.Output ' % (st, st))
    o('sum', 'F22TanksOnCount', Inputs=' %s ' % ' '.join('F22TankOn%s.Output' % st for st in ST))
    o('logic_greater', 'F22TanksAttached', Input0='F22TanksOnCount.Output', Input1='0.5')
    print('wing stations: EMER JETT / Hook (cap, held %.0f s tanks, %.0f s pylons), S-J page the marked (MASTER ARM, '
          'REL); ripple %s %.2f s apart' % (EMER_TANKS_S, EMER_PYLONS_S, ' '.join(RIPPLE), RIPPLE_S))


def fuel(o, joint):
    """The tanks' fuel (breakage_f22.fuel_wing_loss calls it): drawn first, shared by the tanks that hang; a tank gone
    (jettisoned, with its pylon or its console) takes its share out of the count. -> F22FerryFuel<st> (kg), the
    donor's external tanks, F22FerryNotGiving (the wing tanks' stage waits while the tanks give)."""
    cap_full = o('product', 'F22FerryFull', Inputs=' F22TankFitCount.Output %.1f ' % TANK_FUEL)
    for st in ST:
        o('state_frozen', 'F22FerryHeld' + st, Input='F22FerryFuel%s.Output' % st, InputEnable='F22TankOn%s.Output' % st,
          Value=0.0)
        o('product', 'F22FerryLost' + st, Inputs=' F22FerryHeld%s.Output F22TankGone%s.Output ' % (st, st))
    o('sum', 'F22FerryLost', Inputs=' %s ' % ' '.join('F22FerryLost%s.Output' % st for st in ST))
    burnt = joint('F22TanksBurnt')
    o('mixlinear', 'F22FerryCap', Input0=cap_full, Input1='F22FerryLost.Output', Weight0=1.0, Weight1=-1.0)
    burnt.set('Inputs', ' F22TanksBurntRaw.Output F22FerryCap.Output ', 'string8')
    o('mixlinear', 'F22FerryLeft0', Input0='F22TanksLeft.Output', Input1='F22FerryLost.Output', Weight0=1.0, Weight1=-1.0)
    o('maximum', 'F22FerryLeft', Inputs=' F22FerryLeft0.Output 0.0 ')
    o('maximum', 'F22TanksOnAtLeast1', Inputs=' F22TanksOnCount.Output 1.0 ')
    o('inverse', 'F22TanksOnInv', Input='F22TanksOnAtLeast1.Output')
    o('product', 'F22FerryEach', Inputs=' F22FerryLeft.Output F22TanksOnInv.Output ')
    for st in ST:
        o('product', 'F22FerryFuel' + st, Inputs=' F22FerryEach.Output F22TankOn%s.Output ' % st)
        joint('%s%sExternalTankFuel' % (SIDE[st], SLOT[st])).set('Input', 'F22FerryFuel%s.Output' % st, 'string8')
        joint('%s%sExternalTankAttached' % (SIDE[st], SLOT[st])).set('Input', 'F22TankOn%s.Output' % st, 'string8')
    o('logic_greater', 'F22FerryHasFuel', Input0='F22FerryCap.Output', Input1='F22TanksBurntRaw.Output')
    # (1.0, failures_f22 EXT FUEL: the tanks stop feeding - the wing tanks' stage then goes on as with none)
    o('product', 'F22FerryGiving', Inputs=' F22FerryHasFuel.Output F22TanksAttached.Output F22FailNotExtFuel.Output ')
    o('logic_greater', 'F22FerryNotGiving', Input0='0.5', Input1='F22FerryGiving.Output')


def station_mass(st):
    """kg a station carries beside its light bodies, per piece (for its station tank's target)."""
    import loads_f22
    return dict(tpylon=PYLON - PUPPET_PYLON, mpylon=MPYLON + 2 * S.LAU_MASS - PUPPET_PYLON,
                rails=2 * (S.LAU_MASS + ADAPTER), shell=TANK_EMPTY - PUPPET_SHELL,
                msl=S.MASS['aim120'] - loads_f22.PUPPET['120'])


def light_total():
    """kg of the stations' light bodies that always hang (shells, pylons, their racks and the tanks' hull bodies)."""
    import breakage_f22 as B
    return len(ST) * (PUPPET_SHELL + PUPPET_PYLON + 2 * B.RACK_MASS + B.TANK_HULL_MASS)


def _held_graphics(o, part, side, hide):
    """A piece drawn on its console while it holds (bends with the console as the wing's own parts)."""
    import breakage_f22 as B
    full = SIDE[side] if side in SIDE else side
    sgn = 1.0 if full == 'Left' else -1.0
    return o('bendingbodygraphics', part, PositionID=('uint32', full + 'Wing.R'), OrientationID=('uint32', full + 'Wing.Q'),
             PositionID1=('uint32', 'Fuselage.R'), OrientationID1=('uint32', 'Fuselage.Q'), GeometryList=' %s ' % part,
             Range0=sgn * B.WING_TIP_Y, Range1=sgn * B.SPLIT_Y, InputHide=hide)


def _apart(o, key, body, rack):
    """Seen apart from its rack (a body off its joint): IRS speeds of both differ by over TANK_APART_MPS for
    TANK_APART_S -> F22<key>Apart (objects returned)."""
    import breakage_f22 as B
    out = [o('inertial_reference_system', 'F22Irs' + key, Body=body),
           o('inertial_reference_system', 'F22IrsRack' + key, Body=rack)]
    diffs = []
    for q in ('GroundSpeed', 'VerticalVelocity'):
        d, n, a = ('F22Dv%s%s' % (key, q), 'F22DvNeg%s%s' % (key, q), 'F22DvAbs%s%s' % (key, q))
        out += [o('mixlinear', d, Input0='F22Irs%s.Output%s' % (key, q), Input1='F22IrsRack%s.Output%s' % (key, q),
                  Weight0=1.0, Weight1=-1.0),
                o('linear', n, Input=d + '.Output', Scaling=-1.0),
                o('maximum', a, Inputs=' %s.Output %s.Output ' % (d, n))]
        diffs.append(a + '.Output')
    out += [o('sum', 'F22Dv' + key, Inputs=' %s ' % ' '.join(diffs)),
            o('logic_greater', 'F22Far' + key, Input0='F22Dv%s.Output' % key, Input1='%.1f' % B.TANK_APART_MPS),
            o('logic_confirm_delay', 'F22%sApart' % key, Input='F22Far%s.Output' % key, TimeUp=B.TANK_APART_S,
              TimeDown=1.0, Threshold=0.5)]
    return out


def addon(obj, holder, missiles):
    """The stores add-on's part of the wing stations: per station the tank shell and the pylon as light bodies on
    ejector racks on their console (breakage_f22.eject_stroke / _kicked, as the 0.9 tanks), the tank's lifting hull
    body, the station tank with everything else it carries, the drag of each hanging piece, the graphics swap of
    tank, pylons and rails (held on the console / free on their bodies). `missiles`: weapons_f22.missiles() (their
    Held signals for the station tank). Returns (dynamics, graphics)."""
    import breakage_f22 as B
    import loads_f22
    vec = lambda v: ('tmvector3d', ' %.4f %.4f %.4f ' % tuple(v))
    farr = lambda xs: ('float64', '[ %s ]' % ' '.join('%.4f' % x for x in xs))
    eye = ('tmmatrix3d', ' 1.0 0.0 0.0  0.0 1.0 0.0  0.0 0.0 1.0 ')
    o = lambda type_, name, **f: obj(holder, type_, name, **f)
    dyn, gfx = [], []
    rt = loads_f22.ratio('shell', TANK_AERO_KG)       # (the shell's aerodynamics: it falls as a part-full tank)
    rp = PUPPET_PYLON / PYLON
    rpa = PUPPET_PYLON / PYLON_AERO_KG                 # (its aerodynamics: a loaded missile pylon's, see PYLON_AERO_KG)
    # The mounts exactly as the 0.9 tank's (its stiffness scaled to its 10 kg light body from 226 kg, its inertia): the
    # first build scaled them by each piece's own mass, and the pylon's light body, small in inertia, then rang at
    # ~400 rad/s on its mount (0.9 tank: ~100) - the wings tore off at the spawn (in-game 2026-12-09: a spring that fast
    # runs away in the physics step, the console jolts apart from the fuselage at once). Both on the tested values
    rj = PUPPET_SHELL / B.TANK_SHELL
    MOUNT_INERTIA = [6.7, 1.04, 1.04]
    sc = lambda v, r: {a: x * r for a, x in v.items()} if isinstance(v, dict) else v * r
    prof = [(0.0, 0.0), (0.04, 0.17), (0.10, 0.40), (0.20, 0.68), (0.30, 0.88), (0.40, 1.0), (0.66, 1.0), (0.80, 0.82),
            (0.94, 0.53), (1.0, 0.47)]
    nose_prof = [p for p in prof if p[0] <= 0.40]
    mass = station_mass('LI')
    side_most = {}
    for i, st in enumerate(ST):
        g = geometry(st)
        side = SIDE[st]
        y, zc, cg, lug = g['y'], g['tank_zc'], g['tank_cg'], g['lug']
        speed = B.EJECT_SPEED * (1.0 - 0.03 * i)                    # cartridges spread
        # ---- the pylon (tank pylon or missile pylon, its rails go with it, its missiles as drawn copies - weapons_f22)
        pbody = 'F22SPylon%sBody' % st
        pc = g['pylon']
        nodes, pos = B.eject_stroke(o, 'F22SPylonStroke' + st, 'F22PylonKick%s.Output' % st, speed, 'F22SPylon%sApart.Output' % st)
        dyn += nodes
        prack, nodes = B._kicked(o, 'F22SPylon' + st, side + 'Wing', pbody, pc, pos, sc(B.TANK_KF, rj), sc(B.TANK_DF, rj),
                                 sc(B.TANK_KT, rj), sc(B.TANK_DT, rj), sc(B.TANK_FORCE_MAX, rj), sc(B.TANK_TORQUE_MAX, rj),
                                 B.RACK_MASS)
        dyn += nodes
        ph = max(2.0 * (pc[2] - g['tank_top']), 0.2)          # its height: the wing's underside to the tank's top
        px = [pc[0] - 0.35 + PYLON_X[0] - f * (PYLON_X[0] - PYLON_X[1]) for f in (0.0, 0.05, 0.4, 0.95, 1.0)]
        pw = [0.6, 1.0, 1.0, 1.0, 0.6]
        pnose = 3                                              # its front 40 %: the first three stations
        dyn += [o('rigidbody', pbody, Mass=PUPPET_PYLON, InertiaLength=vec(MOUNT_INERTIA), R0=vec(pc), B0=eye),
                o('aerofuselage', 'F22SPylon%sAero' % st, Body=pbody, StationX=farr(px), StationY=farr([y] * 5),
                  StationZ=farr([pc[2]] * 5), StationWidth=farr([PYLON_W * w for w in pw]),
                  StationHeight=farr([ph * w for w in pw]), StationShape=('uint32', '[ 0 0 0 0 0 ]'),
                  Cdx=PYLON_CDX * rpa, Cdy=PYLON_CDYZ * rpa, Cdz=PYLON_CDYZ * rpa, Cly=0.0, Clz=0.0, Cm=0.0),
                o('aerofuselage', 'F22SPylon%sNoseAero' % st, Body=pbody, StationX=farr(px[:pnose]),
                  StationY=farr([y] * pnose), StationZ=farr([pc[2]] * pnose),
                  StationWidth=farr([PYLON_W * w for w in pw[:pnose]]), StationHeight=farr([ph * w for w in pw[:pnose]]),
                  StationShape=('uint32', '[ 0 0 0 ]'), Cdx=0.0, Cdy=0.0, Cdz=0.0, Cly=B.TANK_NOSE_CL * rpa,
                  Clz=B.TANK_NOSE_CL * rpa, Cm=0.0)]
        dyn += _apart(o, 'SPylon' + st, pbody, prack)
        dyn += [o('logic_or', 'F22SPylonOff' + st, Inputs=' F22PylonGone%s.Output F22SPylon%sApart.Output F22SepWing%s.Output '
                  % (st, st, side)),
                o('logic_invert', 'F22SPylonHolds' + st, Input='F22SPylonOff%s.Output' % st)]
        for piece, fit in (('TPylon', 'Tankish'), ('MPylon', 'Is2'), ('Rails', 'Is3')):
            dyn += [o('logic_invert', 'F22S%sNotFit%s' % (piece, st), Input='F22Fit%s%s.Output' % (st, fit)),
                    o('logic_or', 'F22S%sHideHung%s' % (piece, st), Inputs=' F22SPylonOff%s.Output F22S%sNotFit%s.Output '
                      % (st, piece, st)),
                    o('logic_or', 'F22S%sHideFree%s' % (piece, st), Inputs=' F22SPylonHolds%s.Output F22S%sNotFit%s.Output '
                      'F22SPylon%sStopped.Output ' % (st, piece, st, st))]
        # ---- the tank shell
        body, hull = 'F22STank%sBody' % st, 'F22STank%sHull' % st
        nodes, pos = B.eject_stroke(o, 'F22STankStroke' + st, 'F22TankKick%s.Output' % st, speed, 'F22STank%sApart.Output' % st)
        dyn += nodes
        # (on the console, as the 0.9 tank: its cartridge's jolt tore a light pylon body off its mount, in game
        # 2026-12-09 - JETT PYL kicks it off with the pylon at the same moment)
        rack, nodes = B._kicked(o, 'F22STank' + st, side + 'Wing', body, lug, pos, sc(B.TANK_KF, rj), sc(B.TANK_DF, rj),
                                sc(B.TANK_KT, rj), sc(B.TANK_DT, rj), sc(B.TANK_FORCE_MAX, rj), sc(B.TANK_TORQUE_MAX, rj),
                                B.RACK_MASS)
        dyn += nodes
        tx = g['tank_nose'][0]
        dyn += [o('rigidbody', body, Mass=PUPPET_SHELL, InertiaLength=vec(MOUNT_INERTIA), R0=vec(cg), B0=eye),
                # its fall as the 0.9 tank's (make_f22): drag along and across the whole length, the cross-flow lift
                # on the nose - unstable, it turns broadside and tumbles
                o('aerofuselage', 'F22STank%sAero' % st, Body=body,
                  StationX=farr([tx - f * TANK_LEN for f, _ in prof]), StationY=farr([y] * len(prof)),
                  StationZ=farr([zc] * len(prof)), StationWidth=farr([0.85 * r for _, r in prof]),
                  StationHeight=farr([0.85 * r for _, r in prof]),
                  StationShape=('uint32', '[ %s ]' % ' '.join(['0'] * len(prof))),
                  Cdx=0.05 * rt, Cdy=1.0 * rt, Cdz=1.0 * rt, Cly=0.0, Clz=0.0, Cm=0.0),
                o('aerofuselage', 'F22STank%sNoseAero' % st, Body=body,
                  StationX=farr([tx - f * TANK_LEN for f, _ in nose_prof]), StationY=farr([y] * len(nose_prof)),
                  StationZ=farr([zc] * len(nose_prof)), StationWidth=farr([0.85 * r for _, r in nose_prof]),
                  StationHeight=farr([0.85 * r for _, r in nose_prof]),
                  StationShape=('uint32', '[ %s ]' % ' '.join(['0'] * len(nose_prof))),
                  Cdx=0.0, Cdy=0.0, Cdz=0.0, Cly=B.TANK_NOSE_CL * rt, Clz=B.TANK_NOSE_CL * rt, Cm=0.0)]
        dyn += _apart(o, 'STank' + st, body, rack)
        dyn += [o('logic_or', 'F22STankOff' + st, Inputs=' F22TankGone%s.Output F22STank%sApart.Output F22SepWing%s.Output '
                  % (st, st, side)),
                o('logic_invert', 'F22STankHolds' + st, Input='F22STankOff%s.Output' % st),
                o('logic_invert', 'F22STankNotFit' + st, Input='F22Fit%sTankish.Output' % st),
                o('logic_or', 'F22STankHideHung' + st, Inputs=' F22STankOff%s.Output F22STankNotFit%s.Output ' % (st, st)),
                o('logic_or', 'F22STankHideFree' + st, Inputs=' F22STankHolds%s.Output F22STankNotFit%s.Output '
                  'F22STank%sStopped.Output ' % (st, st, st)),
                # the hull (collision) on a body of its own, raised into the wing once the tank is gone
                o('servoclassic', 'F22STankHullUp' + st, Input='F22TankGone%s.Output' % st,
                  Speed=B.TANK_HULL_RATE / B.TANK_HULL_LIFT, P1=1.0),
                o('mixlinear', 'F22STankHullPos' + st, Input0='F22STankHullUp%s.Output' % st, Input1='0.0',
                  Weight0=B.TANK_HULL_LIFT, Weight1=0.0),
                o('rigidbody', hull, Mass=B.TANK_HULL_MASS, InertiaLength=vec([0.3, 0.3, 0.3]), R0=vec(lug), B0=eye),
                o('multibody_joint', 'Joint' + hull, Body0='Fuselage', Body1=hull, R0=vec(lug), X0=vec([0.0, 0.0, 1.0]),
                  Kp=0.0, Kd=0.0, InputPosition='F22STankHullPos%s.Output' % st, InputLock='1.0', Type=('uint32', '1')),
                o('collisionhull', 'CollisionF22STank' + st, Body=hull, Geometry='ColStoreTank' + st, K=1.0e7, D=1.0e4)]
        # ---- off: falling, then stopped in the air and hidden (weapons_f22.hold_in_air, the missiles' own): a jettisoned
        # tank or pylon touching water ended the flight (in game 2026-12-09); the pylon's missiles are drawn copies on it
        import weapons_f22 as W_
        for key, off, bdy, at_, mass_, length in (('F22STank' + st, 'F22STankOff' + st, body, cg, PUPPET_SHELL, TANK_LEN),
                                                  ('F22SPylon' + st, 'F22SPylonOff' + st, pbody, pc, PUPPET_PYLON, 2.4)):
            dyn.append(o('integral_clamped', key + 'Age', Input=off + '.Output', Range=' 0.0 60.0 ', Value=0.0))
            dyn += W_.hold_in_air(o, key, bdy, at_, mass_, MOUNT_INERTIA, length, off + '.Output', key + 'Age.Output')
        # ---- what the station carries beside the light bodies (loads_f22.station_tank), and the drag of each piece
        want = [o('product', 'F22SMass%sTPylon' % st, Inputs=' F22TPylonOn%s.Output %.1f ' % (st, mass['tpylon'])),
                o('product', 'F22SMass%sMPylon' % st, Inputs=' F22MPylonOn%s.Output %.1f ' % (st, mass['mpylon'])),
                o('product', 'F22SMass%sRails' % st, Inputs=' F22RailsOn%s.Output %.1f ' % (st, mass['rails'])),
                o('product', 'F22SMass%sShell' % st, Inputs=' F22TankOn%s.Output %.1f ' % (st, mass['shell']))]
        held = [m['name'] for m in missiles if m.get('station') == st]
        want += [o('product', 'F22SMass%sMsl%d' % (st, k), Inputs=' %sHeld.Output %.1f ' % (n, mass['msl']))
                 for k, n in enumerate(held)]
        dyn += want
        dyn.append(o('sum', 'F22SMass%sWant' % st, Inputs=' %s F22FerryFuel%s.Output ' % (
            ' '.join(w.name + '.Output' for w in want), st)))
        # (the side's two stations together go into its station tanks below: the console's, the fuselage's)
        most = max(mass['tpylon'] + mass['rails'] + mass['shell'] + 2 * mass['msl'] + TANK_FUEL,
                   mass['tpylon'] + mass['shell'] + TANK_FUEL, mass['mpylon'] + 2 * mass['msl'])
        side_most[side] = side_most.get(side, 0.0) + most
        drags = [('Tank', 'F22TankOn%s.Output' % st, CDA['tank'], cg), ('TPylon', 'F22TPylonOn%s.Output' % st, CDA['pylon'], pc),
                 ('MPylon', 'F22MPylonOn%s.Output' % st, CDA['mpylon'], g['mpylon']),
                 ('Rails', 'F22RailsOn%s.Output' % st, 2 * CDA['rail'], pc)]
        drags += [('Msl%d' % k, n + 'Held.Output', CDA['msl'], pc) for k, n in enumerate(held)]
        for tag, on, area, at in drags:
            dyn.append(o('airbrake', 'F22SDrag%s%s' % (st, tag), Body=side + 'Wing', R0=vec(at), X0=vec([1.0, 0.0, 0.0]),
                         Area=area, Cd=1.0, Control=on))
        # ---- graphics: held on the console / free on its body
        outs = [('TankHung', 'F22STankHideHung'), ('TankFree', 'F22STankHideFree')]
        outs += [('%sHung' % p, 'F22S%sHideHung' % p) for p in ('TPylon', 'MPylon', 'Rails')]
        outs += [('%sFree' % p, 'F22S%sHideFree' % p) for p in ('TPylon', 'MPylon', 'Rails')]
        for tag, sig in outs:
            dyn.append(o('output', 'GfxOutS%s%s' % (tag, st), Input='%s%s.Output' % (sig, st)))
            gfx.append(o('graphics_input', 'GfxS%s%s' % (tag, st), InputID=('uint32', 'GfxOutS%s%s.Output' % (tag, st))))
        gfx += [_held_graphics(o, 'Stores_STankK' + st, side, 'GfxSTankHung%s.Output' % st),
                o('rigidbodygraphics', 'Stores_STank' + st, PositionID=('uint32', body + '.R'),
                  OrientationID=('uint32', body + '.Q'), GeometryList=' Stores_STank%s ' % st,
                  InputHide='GfxSTankFree%s.Output' % st),
                o('rigidbodygraphics', 'HullF22STank' + st, PositionID=('uint32', hull + '.R'),
                  OrientationID=('uint32', hull + '.Q'), GeometryList=' ColStoreTank%s ' % st, InputHide='1.0')]
        # the tank pylon's sway braces (2026-12-09: left on the pylon with the tank gone they hung in the air - the user):
        # on the console while its tank hangs, gone 0.1 s after the tank alone leaves; with the pylon (PYL - the tank goes
        # along) on the pylon's falling body
        dyn += [o('product', 'F22SBracesDropRate' + st, Inputs=' F22SBracesAlone%s.Output 50.0 ' % st),
                o('integral_clamped', 'F22SBracesDropHeld' + st, Input='F22SBracesDropRate%s.Output' % st,
                  Range=' 0.0 1.0 ', Value=0.0),
                o('logic_greater', 'F22SBracesDrop' + st, Input0='F22SBracesDropHeld%s.Output' % st, Input1='0.5'),o('logic_and', 'F22SBracesTankGone' + st, Inputs=' F22TankGone%s.Output F22SPylonHolds%s.Output ' % (st, st)),
                o('logic_confirm_delay', 'F22SBracesAlone' + st, Input='F22SBracesTankGone%s.Output' % st, TimeUp=0.1,
                  TimeDown=0.0001, Threshold=0.5),
                o('logic_or', 'F22SBracesHideHung' + st, Inputs=' F22STPylonHideHung%s.Output F22SBracesDrop%s.Output '
                  % (st, st)),
                o('logic_or', 'F22SBracesHideFree' + st, Inputs=' F22STPylonHideFree%s.Output F22SBracesDrop%s.Output '
                  % (st, st))]
        for tag in ('Hung', 'Free'):
            dyn.append(o('output', 'GfxOutSBraces%s%s' % (tag, st), Input='F22SBracesHide%s%s.Output' % (tag, st)))
            gfx.append(o('graphics_input', 'GfxSBraces%s%s' % (tag, st), InputID=('uint32', 'GfxOutSBraces%s%s.Output' % (tag, st))))
        gfx += [_held_graphics(o, 'Stores_STBracesK' + st, side, 'GfxSBracesHung%s.Output' % st),
                o('rigidbodygraphics', 'Stores_STBraces' + st, PositionID=('uint32', pbody + '.R'),
                  OrientationID=('uint32', pbody + '.Q'), GeometryList=' Stores_STBraces%s ' % st,
                  InputHide='GfxSBracesFree%s.Output' % st)]
        for p in ('TPylon', 'MPylon', 'Rails'):
            gfx += [_held_graphics(o, 'Stores_S%sK%s' % (p, st), side, 'GfxS%sHung%s.Output' % (p, st)),
                    o('rigidbodygraphics', 'Stores_S%s%s' % (p, st), PositionID=('uint32', pbody + '.R'),
                      OrientationID=('uint32', pbody + '.Q'), GeometryList=' Stores_S%s%s ' % (p, st),
                      InputHide='GfxS%sFree%s.Output' % (p, st))]
    # ---- the stations' mass, per side: up to CONSOLE_KG in a station tank on the console, the rest in one on the fuselage
    # (in game 2026-12-09, DATA page recordings: a station tank's mass sits at one place of its body wherever its outlet
    # is - 2 t on the inner or the outer station bent the console's joint alike - and over ~3 t of it on a console, 1.5
    # t itself, the joint ran away in pitch within a second and tore the wings off; 2030 and 2421 kg hung steady. The
    # user's choice: the console carries what it safely can, the fuselage the rest - not all on the fuselage)
    for side in ('Left', 'Right'):
        sts = [st for st in ST if SIDE[st] == side]
        total = o('sum', 'F22SMass%sWant' % side, Inputs=' %s ' % ' '.join('F22SMass%sWant.Output' % st for st in sts))
        dyn += [total,
                o('minimum', 'F22SMass%sConsole' % side, Inputs=' F22SMass%sWant.Output %.1f ' % (side, CONSOLE_KG)),
                o('mixlinear', 'F22SMass%sRest' % side, Input0='F22SMass%sWant.Output' % side,
                  Input1='F22SMass%sConsole.Output' % side, Weight0=1.0, Weight1=-1.0)]
        at = [sum(geometry(st)['pylon'][k] for st in sts) / len(sts) for k in range(3)]
        for key, body, src, most in (('W', side + 'Wing', 'F22SMass%sConsole.Output' % side, CONSOLE_KG),
                                     ('F', 'Fuselage', 'F22SMass%sRest.Output' % side, side_most[side] - CONSOLE_KG)):
            cap = math.ceil(most / loads_f22.DENSITY / loads_f22.FULL_MAX * 10) / 10.0
            dyn += loads_f22.station_tank(obj, holder, 'S%s%s' % (key, side), body, at, src, capacity=cap, most=most,
                                          flow=FILL_FLOW)
    print('wing stations add-on: %d stations, tank shell + pylon light bodies each, station tanks (console up to %.0f '
          'kg, the rest on the fuselage), drag per piece' % (len(ST), CONSOLE_KG))
    return dyn, gfx
