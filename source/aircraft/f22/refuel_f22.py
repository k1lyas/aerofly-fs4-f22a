"""Ground refuelling from the R-11 (1.0, the user 2026-12-11): ICP OTHR -> GRND -> REFUEL (OTHR -> REFUEL until 1.0.1) -> 25 / 50 / 75 / 100 % of the full
capacity with the load carried (internal 8200 kg + 600 gal per hanging tank), STOP.

Step 1 (this file now): the fuel alone - to see in game that the tanks, totals and cautions come back right before the
R-11, chocks, hose and ground wire are built (the user's order, 2026-12-11).

How the fuel is counted (make_f22 'fuel burn', breakage_f22.fuel_wing_loss, stations_f22.fuel): the game keeps the
loaded fuel all flight; we take what was burnt out of the tank values everything reads - the fuselage transfer tanks
first (FuelUsed - the tanks' share = F22InternalUsed), then the wing tanks (F22WingDrawn<side>), the feed tanks last
(F22FeedDrawn); the wing tanks' fuel first of all (F22TanksBurntRaw). Refuelling runs the same counters backwards, in
the reverse order: the feed tanks, the wings, the transfer tanks; the wing tanks together with the internal ones (as
one single-point receptacle fills them), shared by what each still lacks. Above what was loaded in the menu the
internal tanks take the rest as the game itself would lay it out: an effective loaded total (game's + F22RefuelAdded)
through each tank's own MassMap (the six maps add up to the total exactly). The mass stays the loaded one, as it does
while burning - the game's limit, for the whole aircraft.

When: on the ground, stopped (under 0.5 m/s), parking brake set. The hose is connected CONNECT_S after the start; the
fuel flows at RATE while the crew chief's deadman holds: throttles at idle, MASTER ARM SAFE - else it pauses. Released
brake, airborne, STOP, the target reached or a new fuel load from the menu end it. Hot (engines running) as the F-22
is hot-pit refuelled, or cold."""

RATE = 25.0                  # kg/s: ~530 gal/min, under the R-11's 600 (estimate for the F-22's single point)
CONNECT_S = 20.0             # s from the call to fuel flowing (the truck in place, nozzle on, grounded)
TARGETS = (0.25, 0.50, 0.75, 1.00)
INTERNAL_KG = 8200.05        # the internal tanks full (the donor's MassMaps end there)
TANK_KG = 1814.0             # a 600 gal wing tank (stations_f22.TANK_FUEL)
TARGET_TOL = 10.0            # kg short of the target that counts as reached
FULL_TOL = 5.0               # kg the tanks may lack and count as full (their shut-off valves close)
TANKS = ['%s%sFuelTank' % (s, g) for s in ('Left', 'Right') for g in ('Transfer', 'Wing', 'Feed')]


def icp_options(obj, dyn, anchor):
    """The ICP REFUEL page's lines: (label output, events) - the colon on the target while refuelling."""
    out = []
    for k, t in enumerate(TARGETS):
        text = '%d%%' % round(100 * t)
        obj(dyn, 'logic_equal', 'F22RefuelIsTarget%d' % k, anchor, Input0='F22RefuelTarget.Output', Input1='%.2f' % t)
        obj(dyn, 'product', 'F22RefuelLineOn%d' % k, anchor, Inputs=' F22RefuelIsTarget%d.Output F22RefuelOn.Output ' % k)
        obj(dyn, 'binary_to_text', 'F22RefuelLine%d' % k, anchor, Input='F22RefuelLineOn%d.Output' % k,
            Text0=' ' + text, Text1=':' + text)
        out.append(('F22RefuelLine%d.Output' % k, 'F22RefuelAsk%d.Trigger' % k))
    out.append(('STOP', 'F22RefuelStop.Trigger'))
    return out


def dynamics(ns):
    obj, dyn, D, setv, dyn_node = ns['obj'], ns['dyn'], ns['D'], ns['setv'], ns['dyn_node']
    anchor = D['LeftTransferTank']

    def o(type_, name, **f):
        obj(dyn, type_, name, anchor, **f)
        return name + '.Output'

    # ---- the call: ICP lines -> target, on (only where it can be done; else nothing)
    o('logic_greater', 'F22RefuelStill', Input0='0.5', Input1='InertialReferenceSystem.OutputGroundSpeed')
    o('logic_and', 'F22RefuelCanStart', Inputs=' OnGroundSensor.Output ParkingBrakeSet.Output F22RefuelStill.Output ')
    o('variable', 'F22RefuelOn', Value='0.0')
    o('variable', 'F22RefuelTarget', Value='1.0')
    # (F22RfHotSet, ground_f22: the R-11's place latched at the call - 1.0.1)
    o('event_value', 'F22RefuelOnSet', Input='1.0', Events=' F22RfHotSet.Trigger F22RefuelOn.Set F22RefuelCrew.Set ')
    o('event_value', 'F22RefuelStop', Input='0.0', Events=' F22RefuelOn.Set ')
    for k, t in enumerate(TARGETS):
        o('event_value', 'F22RefuelGo%d' % k, Input='%.2f' % t, Events=' F22RefuelTarget.Set F22RefuelOnSet.Trigger ')
        o('event_demultiplexer', 'F22RefuelAsk%d' % k, InputSelect='F22RefuelCanStart.Output',
          Events=' DEV0.Trigger F22RefuelGo%d.Trigger ' % k)
    # the end: brake off / airborne (it goes with the truck), the target reached
    o('logic_invert', 'F22RefuelCannot', Input='F22RefuelCanStart.Output')
    o('logic_and', 'F22RefuelBroken', Inputs=' F22RefuelOn.Output F22RefuelCannot.Output ')
    o('event_edge_rising', 'F22RefuelBreak', Input='F22RefuelBroken.Output', Events=' F22RefuelStop.Trigger ', Value=1.0,
      Threshold=0.5)
    # the crew and the R-11 (ground_f22: the refuelling set): there from the call until the brake is released (or the
    # aircraft leaves the ground); the hose to the receptacle while F22RefuelOn
    o('variable', 'F22RefuelCrew', Value='0.0')
    o('event_value', 'F22RefuelCrewGone', Input='0.0', Events=' F22RefuelCrew.Set ')
    o('event_edge_falling', 'F22RefuelLeave', Input='F22RefuelCanStart.Output', Events=' F22RefuelCrewGone.Trigger ',
      Value=0.0, Threshold=0.5)

    # ---- connected, the deadman
    o('logic_confirm_delay', 'F22RefuelConnected', Input='F22RefuelOn.Output', TimeUp=CONNECT_S, TimeDown=0.0001,
      Threshold=0.5)
    for k in (1, 2):
        o('logic_greater', 'F22RefuelIdle%d' % k, Input0='0.05', Input1='Engine%dLeverEffective.Output' % k)
    o('logic_invert', 'F22RefuelArmSafe', Input='MasterArmSafeSwitch.Output')
    o('logic_and', 'F22RefuelDeadman', Inputs=' F22RefuelIdle1.Output F22RefuelIdle2.Output F22RefuelArmSafe.Output ')

    # ---- how much: the target of the full capacity with the tanks hanging, what each part lacks
    o('mixlinear', 'F22RefuelCap', Input0='F22TanksOnCount.Output', Input1='1.0', Weight0=TANK_KG, Weight1=INTERNAL_KG)
    o('product', 'F22RefuelTargetKg', Inputs=' F22RefuelCap.Output F22RefuelTarget.Output ')
    o('mixlinear', 'F22RefuelShort', Input0='F22RefuelTargetKg.Output', Input1='TotalFuel.Output', Weight0=1.0,
      Weight1=-1.0)
    o('logic_greater', 'F22RefuelBelow', Input0='F22RefuelShort.Output', Input1='%.1f' % TARGET_TOL)
    o('mixlinear', 'F22RefuelIntLack0', Input0='InternalFuel.Output', Input1='1.0', Weight0=-1.0, Weight1=INTERNAL_KG)
    o('maximum', 'F22RefuelIntLack', Inputs=' F22RefuelIntLack0.Output 0.0 ')
    o('mixlinear', 'F22RefuelExtLack0', Input0='F22TanksOnCount.Output', Input1='F22FerryLeft.Output', Weight0=TANK_KG,
      Weight1=-1.0)
    o('maximum', 'F22RefuelExtLack', Inputs=' F22RefuelExtLack0.Output 0.0 ')
    o('sum', 'F22RefuelLack', Inputs=' F22RefuelIntLack.Output F22RefuelExtLack.Output 0.001 ')
    # wanted while short of the target and the tanks still take fuel. Done ends it (latched off by STOP): the engines
    # burning through a hot refuel kept the total a few kg under a 100 % target, the flow came on and off at 18070 /
    # 18080 lb and it never ended (in game 2026-12-11) - full tanks close their valves, as the real ones
    o('logic_greater', 'F22RefuelNotFull', Input0='F22RefuelLack.Output', Input1='%.1f' % FULL_TOL)
    o('logic_and', 'F22RefuelWant', Inputs=' F22RefuelBelow.Output F22RefuelNotFull.Output ')
    o('logic_invert', 'F22RefuelReached', Input='F22RefuelWant.Output')
    o('logic_and', 'F22RefuelDone', Inputs=' F22RefuelOn.Output F22RefuelConnected.Output F22RefuelReached.Output ')
    o('event_edge_rising', 'F22RefuelDoneEv', Input='F22RefuelDone.Output', Events=' F22RefuelStop.Trigger ', Value=1.0,
      Threshold=0.5)
    o('inverse', 'F22RefuelLackInv', Input='F22RefuelLack.Output')
    # flowing: on, connected, deadman held, still short of the target
    o('product', 'F22RefuelFlow', Inputs=' F22RefuelOn.Output F22RefuelConnected.Output F22RefuelDeadman.Output '
      'F22RefuelWant.Output %.1f ' % RATE)
    o('product', 'F22RefuelInt', Inputs=' F22RefuelFlow.Output F22RefuelIntLack.Output F22RefuelLackInv.Output ')
    o('product', 'F22RefuelExt', Inputs=' F22RefuelFlow.Output F22RefuelExtLack.Output F22RefuelLackInv.Output ')

    # ---- internal: the counters backwards - feed, wings, transfer (FuelUsed), then above the load (Added)
    o('logic_greater', 'F22RefuelFeedOwed', Input0='F22FeedDrawn.Output', Input1='0.5')
    o('logic_invert', 'F22RefuelFeedFull', Input='F22RefuelFeedOwed.Output')
    o('product', 'F22RefuelToFeed', Inputs=' F22RefuelInt.Output F22RefuelFeedOwed.Output ')
    for side in ('Left', 'Right'):
        o('logic_greater', 'F22RefuelWingOwed' + side, Input0='F22WingDrawn%s.Output' % side, Input1='0.5')
    o('product', 'F22RefuelWingBoth', Inputs=' F22RefuelWingOwedLeft.Output F22RefuelWingOwedRight.Output ')
    for side in ('Left', 'Right'):
        o('mixlinear', 'F22RefuelWingPart' + side, Input0='F22RefuelWingOwed%s.Output' % side,
          Input1='F22RefuelWingBoth.Output', Weight0=1.0, Weight1=-0.5)
        o('product', 'F22RefuelToWing' + side, Inputs=' F22RefuelInt.Output F22RefuelFeedFull.Output '
          'F22RefuelWingPart%s.Output ' % side)
    o('logic_greater', 'F22RefuelIntOwed', Input0='F22InternalUsed.Output', Input1='0.5')
    o('logic_invert', 'F22RefuelIntPaid', Input='F22RefuelIntOwed.Output')
    o('product', 'F22RefuelToUsed', Inputs=' F22RefuelInt.Output F22RefuelIntOwed.Output ')
    o('product', 'F22RefuelToAdded', Inputs=' F22RefuelInt.Output F22RefuelIntPaid.Output ')
    o('integral_clamped', 'F22RefuelAdded', Input='F22RefuelToAdded.Output', Range=' 0.0 %.1f ' % INTERNAL_KG, Value=0.0)

    # the counters' inputs: burn minus refuel (FuelUsed loses the internal refuel while owed and the tanks' refuel,
    # which the tanks' own counter loses too - F22InternalUsed = FuelUsed - the tanks' share stays right)
    n = dyn_node('FuelUsed')
    assert n.get('Input').strip() == 'FuelFlowTotal.Output', n.get('Input')
    o('mixlinear', 'F22RefuelUsedBack', Input0='F22RefuelToUsed.Output', Input1='F22RefuelExt.Output', Weight0=1.0,
      Weight1=1.0)
    o('mixlinear', 'F22FuelUsedRate', Input0='FuelFlowTotal.Output', Input1='F22RefuelUsedBack.Output', Weight0=1.0,
      Weight1=-1.0)
    setv(n, 'Input', 'F22FuelUsedRate.Output')
    # the tanks' counter stops at what the tanks held (it ran on past it with empty tanks hanging: a refuel would then
    # first have to count that back for nothing)
    n = dyn_node('F22TanksBurntRaw')
    assert n.get('Input').strip() == 'F22TanksFlow.Output', n.get('Input')
    o('product', 'F22TanksFlowHeld', Inputs=' F22TanksFlow.Output F22FerryHasFuel.Output ')
    o('mixlinear', 'F22TanksBurntRate', Input0='F22TanksFlowHeld.Output', Input1='F22RefuelExt.Output', Weight0=1.0,
      Weight1=-1.0)
    setv(n, 'Input', 'F22TanksBurntRate.Output')
    n = dyn_node('F22FeedDrawn')
    assert n.get('Input').strip() == 'F22FeedDraw.Output', n.get('Input')
    o('mixlinear', 'F22FeedDrawRate', Input0='F22FeedDraw.Output', Input1='F22RefuelToFeed.Output', Weight0=1.0,
      Weight1=-1.0)
    setv(n, 'Input', 'F22FeedDrawRate.Output')
    for side in ('Left', 'Right'):
        n = dyn_node('F22WingDrawn' + side)
        assert n.get('Input').strip() == 'F22WingDraw%s.Output' % side, n.get('Input')
        o('mixlinear', 'F22WingDrawRate' + side, Input0='F22WingDraw%s.Output' % side,
          Input1='F22RefuelToWing%s.Output' % side, Weight0=1.0, Weight1=-1.0)
        setv(n, 'Input', 'F22WingDrawRate%s.Output' % side)

    # ---- above the menu's load: each tank's share of the effective total by its own MassMap. Every reader of a tank's
    # loaded mass reads the effective one; the menu-change check keeps the game's own (a refuel is no new load)
    o('sum', 'F22FuelGameTotal', Inputs=' %s ' % ' '.join(t + '.Output' for t in TANKS))
    o('sum', 'F22FuelEffTotal', Inputs=' F22FuelGameTotal.Output F22RefuelAdded.Output ')
    for t in TANKS:
        mm = dyn_node(t).get('MassMap')
        o('linear_interpolation', 'F22Eff' + t, Input='F22FuelEffTotal.Output', Map=mm)
    loaded = dyn_node('FuelLoaded')
    setv(loaded, 'Inputs', ' F22FuelGameTotal.Output ')
    swapped = []
    for node in dyn.children:
        if node.name.startswith('F22Eff') or node.name == 'F22FuelGameTotal':
            continue
        for f in ('Input', 'Input0', 'Input1', 'Inputs'):
            v = node.get(f)
            if not v:
                continue
            # (whole names only: the CG sums read CGx<tank>.Output)
            toks = v.split(' ')
            toks = ['F22Eff' + x if x in {t + '.Output' for t in TANKS} else x for x in toks]
            new = ' '.join(toks)
            if new != v:
                setv(node, f, new)
                swapped.append(node.name)
    # (the stage loop: FuelShort / FuelLeft / FuelLoaded<group>; the wings' and feed tanks' remaining - breakage_f22)
    must = {'FuelShortLeftTransfer', 'FuelLeftLeftTransfer', 'FuelLoadedTransfer', 'FuelLoadedWing', 'FuelLoadedFeed',
            'F22WingLeft0Left', 'F22WingLeft0Right', 'F22FeedLeft0Left', 'F22FeedLeft0Right'}
    assert must <= set(swapped), sorted(must - set(swapped))
    # a new load from the menu clears the refuel count and stops it
    rst = dyn_node('FuelLoadChangedReset')
    setv(rst, 'Events', ' %s F22RefuelAdded.Reset F22RefuelStop.Trigger ' % rst.get('Events').strip())
    print('refuel: ICP OTHR -> REFUEL %s %%, %.0f kg/s after %.0f s; %d readers of the tanks moved to the effective load'
          % (' / '.join('%d' % round(100 * t) for t in TARGETS), RATE, CONNECT_S, len(swapped)))
