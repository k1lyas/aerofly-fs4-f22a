"""Loads chosen in the cockpit (0.9.2; 2026-11-26: one livery entry per paint, the load picked on the ground, the
aircraft spawning clean). Built on three things tested in game the same day:

1. the add-on folder `stores` is of Type default: the game loads it with every livery;
2. mass in flight: a fuel_tank at each station holds the store's mass. A fuel_engine with a negative fuel flow is a
   source (ApfelFlieger, forum #76): source -> fuel_rail -> fuel_valve -> tank fills it; a fuel_engine straight on the
   tank empties it. Both flows are set by the tank's own mass (OutputFuelMass): a fast fixed flow overran the tank's
   capacity (6968 kg), and the first step after loading is a long one (4832 kg) - so GAIN x the difference to the
   wanted mass, either way, up to FLOW, the fill only after START_S. The engines do not draw on these tanks;
3. light bodies: each missile and each ferry tank shell is a body of PUPPET kg with every force on it (thrust, the
   hold, aerodynamics) and its mount's stiffness and strength scaled by the same ratio - the same accelerations, so the
   same flight (two missiles side by side, light and full, flew alike). The rest of the store's mass is the station
   tank's: emptied at once at the release.

The bodies always hang (hidden while not loaded); a released one does not come back - rearming after a launch or a
jettison is choosing the livery again (the game reloads the aircraft where it is), as before.
"""

PUPPET = {'120': 5.0, '120r': 5.0, '9x': 5.0, 'shell': 10.0}     # kg
DENSITY = 812.0          # kg/m3 of the game's fuel (0.25 m3 took 203 kg)
FULL_MAX = 0.70          # a station tank's fill at most (of its capacity) - see station_tank
FLOW = 10000.0           # kg/s at most: a 2 t ferry tank goes in ~0.2 s
GAIN = 20.0              # 1/s: the flow per kg still to go (x dt = 0.33 a frame at 60 frames/s - no overshoot)
START_S = 0.5            # s after the load before a tank fills
# (1.0: the presets and the load itself are stations_f22's - four wing stations; this module keeps the mass
# mechanics: light bodies and station tanks)


def light_total():
    """kg of the bodies that always hang now (light missiles and shells, their racks, the tanks' hull bodies): taken off
    the fuselage, so the clean aircraft weighs what it did before 0.9.2."""
    import weapons_f22 as W, stations_f22
    missiles = sum(PUPPET[m['kind']] + W.RACK_MASS for m in W.missiles())
    return missiles + stations_f22.light_total()        # (1.0: the four wing stations' shells, pylons, racks, hulls)


def ratio(kind, mass):
    """A light body's share of its store's mass."""
    return PUPPET[kind] / mass


def station_tank(obj, holder, key, body, at, target, capacity=3.0, most=None, flow=None):
    """One station's mass: a flat tank on `body` at `at` (as the test's: one horizontal section - the stock-like upright
    sections with the outlet at the bottom took 3 kg and stopped) kept at `target` (kg, a dynamics value)."""
    import tmd
    o = lambda type_, name, **f: obj(holder, type_, name, **f)
    v3 = lambda v: ('tmvector3d', ' %.3f %.3f %.3f ' % tuple(v))
    p = 'F22Mass' + key
    # (never filled near its capacity - `most`, the largest target in kg, takes at most FULL_MAX of it: in game
    # 2026-12-09 a wing station's 2421 kg in 3 m3 (99.4 %) tore both wings off within a quarter of a second as MAX was
    # loaded, the joint's moment from ~14 to over 400 kN m, while 2030 kg (83 %, FERRY) hung steady at the moment the
    # sums give - the fill (10 t/s) overrunning a full tank)
    if most is not None:
        assert most / DENSITY <= FULL_MAX * capacity, (key, most, capacity)
    tank = o('fuel_tank', p + 'Tank', Body=body, Mass=0.0, Capacity=capacity, Outlet0=v3(at),
             MassMap=('tmvector2d', ' ( 0.0 0.0 ) ( 100000.0 0.0 ) '))
    stations = tmd.Node('fuel_tank_stations', 'Stations', leaf=False)
    st = tmd.Node('fuel_tank_station', '', leaf=False)
    for k, v in (('R0', v3(at)), ('X0', v3((1.0, 0.0, 0.0))), ('Y0', v3((0.0, 1.0, 0.0))),
                 ('Dimensions', ('tmvector2d', ' 3.0 0.18 '))):
        st.children.append(tmd.Node(v[0], k, v[1]))
    stations.children.append(st)
    tank.children.append(stations)
    fm = p + 'Tank.OutputFuelMass'
    flow = flow or FLOW
    rate = lambda name, src: o('linear_interpolation', name, Input=src, Map=' (0.0 0.0) (%.1f %.1f) ' % (flow / GAIN, flow))
    return [tank,
            o('mixlinear', p + 'Short', Input0=target, Input1=fm, Weight0=1.0, Weight1=-1.0),
            rate(p + 'FillRate', p + 'Short.Output'),
            o('product', p + 'FillFlow', Inputs=' %s.Output F22MassStarted.Output -1.0 ' % (p + 'FillRate')),
            o('fuel_engine', p + 'Source', InputPressure=p + 'Rail.OutputPressure', AddFlow=p + 'Rail.AddFlow',
              InputFuelFlow=p + 'FillFlow.Output'),
            o('fuel_rail', p + 'Rail', DesignFlow=flow, Pressure=344738.0),
            o('fuel_valve', p + 'Fill', InputPressure0=p + 'Rail.OutputPressure', InputPressure1=p + 'Tank.OutputPressure0',
              AddFlow0=p + 'Rail.AddFlow', AddFlow1=p + 'Tank.AddFlow', MaximumFlow=flow, Input='1.0'),
            o('mixlinear', p + 'Over', Input0=fm, Input1=target, Weight0=1.0, Weight1=-1.0),
            rate(p + 'DrainRate', p + 'Over.Output'),
            o('fuel_engine', p + 'Drain', InputPressure=p + 'Tank.OutputPressure0', AddFlow=p + 'Tank.AddFlow',
              InputFuelFlow=p + 'DrainRate.Output')]


def clock(obj, holder):
    """The add-on's start delay (START_S): F22MassStarted."""
    o = lambda type_, name, **f: obj(holder, type_, name, **f)
    return [o('integral_clamped', 'F22MassClock', Input='1.0', Range=' 0.0 10.0 ', Value=0.0),
            o('logic_greater', 'F22MassStarted', Input0='F22MassClock.Output', Input1='%.2f' % START_S)]
