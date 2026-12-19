"""The crew chief on the interphone and the pilot's radio calls (1.0.1, the user's idea and phrases, 2026-12-19; the
voices: make_comm_voices.py). Each phrase is a short pulse (F22Say<name>Flag, SAY_PULSE_S) that its cockpit voice
(make_f22 voice(): at the pilot's head, the VOX level) plays on its rising edge; a phrase plays only once converted
(failures_f22._have_sound).

Crew chief (on the interphone, ground only):
  arrive / welcome   the crew there (after a cold start / called after landing)
  load, load_done    REARM with a plan (stations_f22.plan: the SMS LOAD keys, the presets with the crew there): the crew
                     hangs it station by station; a preset without the crew (in the air) is set at once, as before
  fuel_<n>, fuel_done, fuel_stop   a refuel to 25 .. 100 %, its end (target reached / stopped)
  ready, power_off   the crew leaving (READY or what ends the servicing); startled if an engine or the APU starts
                     on them
  batt, apu, ladder, clear_<side>, good_<side>, flcs, chocks   the pilot's start while the start's ground items stand
                     (ground_f22 F22GndStartOn)
Pilot (radio): fox3 / fox2 at each AIM-120 / AIM-9X launch, winchester when the last missile has gone, jettison at the
EMER JETT tanks stage and at a selective jettison."""

SAY_PULSE_S = 0.4
CREW_VOLUME, PILOT_VOLUME = 2.5, 2.5

CREW = ['arrive', 'welcome', 'load', 'load_done', 'fuel_25', 'fuel_50', 'fuel_75', 'fuel_100', 'fuel_done', 'fuel_stop',
        'ready', 'batt', 'apu', 'power_off', 'ladder', 'clear_left', 'good_left', 'clear_right', 'good_right', 'flcs',
        'chocks', 'startled']
PILOT = ['fox3', 'fox2', 'winchester', 'jettison']
# (the user 2026-12-19: on quick launches one after another a call was missing - a phrase's sound does not start again
# while it still plays, and a pulse still up gives no new edge) the launch calls have a second player, used in turn
TWICE = ('fox3', 'fox2')


def _key(name):
    return 'F22Say' + ''.join(p.title() for p in name.split('_'))


def dynamics(ns):
    """The pulses, the rearm delay, and the events that fire them (after ground_f22.configs and the stores' logic)."""
    obj, dyn, D, setv = ns['obj'], ns['dyn'], ns['D'], ns['setv']
    import stations_f22, weapons_f22, refuel_f22
    anchor = D['F22BayMenuLabel']

    def o(type_, name, **f):
        obj(dyn, type_, name, anchor, **f)
        return name + '.Output'

    for name in CREW + PILOT + [n + '_b' for n in TWICE]:
        k = _key(name)
        o('variable', k + 'Flag', Value='0.0')
        o('event_value', k + 'Off', Input='0.0', Events=' %sFlag.Set ' % k)
        o('event_timeout', k + 'End', Duration=SAY_PULSE_S, Events=' %sOff.Trigger ' % k)
        o('event_value', k, Input='1.0', Events=' %sFlag.Set %sEnd.Trigger ' % (k, k))

    def later(name, delay):
        """Its event delay s later."""
        k = _key(name)
        o('event_timeout', k + 'Later', Duration=delay, Events=' %s.Trigger ' % k)
        return k + 'Later.Trigger'

    def on_rise(tag, conds, events):
        cond = o('logic_and', 'F22Comm%sWhen' % tag, Inputs=' %s ' % ' '.join(c + '.Output' for c in conds)) \
            if len(conds) > 1 else conds[0] + '.Output'
        o('event_edge_rising', 'F22Comm%sEdge' % tag, Input=cond, Events=' %s ' % events, Value=1.0, Threshold=0.5)

    def on_fall(tag, cond, events):
        o('event_edge_falling', 'F22Comm%sEdge' % tag, Input=cond + '.Output', Events=' %s ' % events, Value=0.0,
          Threshold=0.5)

    # ---- the crew there: a cold start's or called after a flight
    o('event_demultiplexer', 'F22CommCrewHere', InputSelect='F22PhFlown.Output',
      Events=' %s.Trigger %s.Trigger ' % (_key('arrive'), _key('welcome')))
    on_rise('CrewHere', ['F22GndCrewShown'], 'F22CommCrewHere.Trigger')
    # ---- a preset asked for (GROUND page, ICP LOAD): on the ground it goes into the plan (stations_f22.plan: REARM with
    # the crew there hangs it, the voices 'load' / 'load_done' there); in the air it is set at once, as before
    for k in range(len(stations_f22.PRESETS)):
        o('event_demultiplexer', 'F22LoadAsk%d' % k, InputSelect='OnGroundSensor.Output',
          Events=' F22LoadSet%d.Trigger F22DraftEditPreset%d.Trigger ' % (k, k))
    # ---- refuel: its target as it starts, its end: reached (not below the target) / stopped
    for k, t in enumerate(refuel_f22.TARGETS):
        on_rise('Fuel%d' % k, ['F22RefuelLineOn%d' % k], '%s.Trigger' % _key('fuel_%d' % round(100 * t)))
    o('event_demultiplexer', 'F22CommFuelEnd', InputSelect='F22RefuelBelow.Output',
      Events=' %s.Trigger %s.Trigger ' % (_key('fuel_done'), _key('fuel_stop')))
    on_fall('FuelEnd', 'F22RefuelOn', 'F22CommFuelEnd.Trigger')
    # ---- the crew leaving: READY (or the battery, the brake) - done, the cart unplugged; an engine or the APU started
    # on them - startled
    o('logic_or', 'F22CommStartedOnCrew', Inputs=' F22GndEngineRuns.Output F22GndApuTurning.Output ')
    o('event_demultiplexer', 'F22CommCrewGone', InputSelect='F22CommStartedOnCrew.Output',
      Events=' %s.Trigger %s %s.Trigger ' % (_key('ready'), later('power_off', 3.5), _key('startled')))
    on_fall('CrewGone', 'F22GndCrewShown', 'F22CommCrewGone.Trigger')
    # ---- the pilot's start while the start's items stand (the crew gone)
    o('logic_and', 'F22CommStartCrew', Inputs=' F22GndStartOn.Output F22GndCrewOff.Output ')
    on_rise('Batt', ['BatterySwitchSetOn', 'F22CommStartCrew'], later('batt', 1.5))
    on_rise('Apu', ['F22GndApuTurning', 'F22CommStartCrew'], later('apu', 0.8))
    on_rise('Ladder', ['F22GndCanopyClosing', 'F22CommStartCrew'], later('ladder', 2.5))
    for k, side in ((1, 'left'), (2, 'right')):
        on_rise('Clear%d' % k, ['ThrustLever%dRun' % k, 'F22CommStartCrew'], '%s.Trigger' % _key('clear_' + side))
        on_rise('Good%d' % k, ['Engine%dRunning' % k, 'F22CommStartCrew'], later('good_' + side, 1.5))
    on_rise('Flcs', ['F22BitPass', 'F22CommStartCrew'], later('flcs', 1.0))
    on_rise('Chocks', ['F22GndMoved', 'F22GndShown', 'F22PhNotFlown'], later('chocks', 1.0))
    # ---- the pilot: FOX at each launch, WINCHESTER 2 s after a launch that left nothing, JETTISON
    for name in TWICE:              # in turn: A, B, A ... (a toggle stepped at each call)
        k = _key(name)
        o('variable', k + 'Turn', Value='0.0')
        o('logic_invert', k + 'TurnNot', Input=k + 'Turn.Output')
        o('event_value', k + 'Flip', Input=k + 'TurnNot.Output', Events=' %sTurn.Set ' % k)
        o('event_demultiplexer', k + 'Pick', InputSelect=k + 'Turn.Output',
          Events=' %s.Trigger %s.Trigger ' % (k, _key(name + '_b')))
        o('event_sequence', k + 'Call', Events=' %sPick.Trigger %sFlip.Trigger ' % (k, k))
    held = []
    for m in weapons_f22.missiles():
        n = m['name']
        on_rise('Fox' + n, [n + 'Launched'], '%sCall.Trigger F22CommWinchesterCheck.Trigger'
                % _key('fox2' if m['kind'] == '9x' else 'fox3'))
        held.append(n + 'Held.Output')
    o('sum', 'F22CommMslHeld', Inputs=' %s ' % ' '.join(held))
    o('logic_greater', 'F22CommMslNone', Input0='0.5', Input1='F22CommMslHeld.Output')
    o('event_demultiplexer', 'F22CommWinchesterIf', InputSelect='F22CommMslNone.Output',
      Events=' DEV0.Trigger %s.Trigger ' % _key('winchester'))
    o('event_timeout', 'F22CommWinchesterCheck', Duration=2.0, Events=' F22CommWinchesterIf.Trigger ')
    for ev in ('F22JettPress', 'F22JettGo'):
        node = ns['dyn_node'](ev)
        setv(node, 'Events', ' %s %s.Trigger ' % (node.get('Events').strip(), _key('jettison')))
    return CREW + PILOT


def sounds(ns):
    """The voices (make_f22 voice(): only those converted)."""
    voice, published, obj, snd = ns['voice'], ns['published'], ns['obj'], ns['snd']
    # (the user 2026-12-19: nothing heard on a cold start) the crew chief by the VOX knob alone - the cockpit voices also
    # go through the ACP switch and the intercom's AC power, off until the pilot's start; the radio calls as they do
    obj(snd, 'soundinput', 'F22CrewVoiceLevel', InputID=('uint32', published('F22VoiceGain')))
    for group, vol, level in ((CREW, CREW_VOLUME, 'F22CrewVoiceLevel'), (PILOT, PILOT_VOLUME, 'F22VoiceLevel'),
                              ([n + '_b' for n in TWICE], PILOT_VOLUME, 'F22VoiceLevel')):
        for name in group:
            k = _key(name)
            wav = ('crew_' if group is CREW else 'pilot_') + name.replace('_b', '') + '.wav'
            voice(k + 'In', published(k + 'Flag'), wav, vol, level=level)
