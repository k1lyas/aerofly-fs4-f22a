# F-22A: cockpit guide

*(untested)* marks things that follow the logic of the F/A-18 the aircraft is built on, but were not tried in the
F-22 yet.

## Displays

| Display | Shows |
|---|---|
| Upper left (UFD) | engines L/R: state (a burning engine shows L FIRE / R FIRE in red), RPM (%), EGT (°C), FF (fuel flow, lb/h), NOZ (nozzle, %), OIL (psi); below it ICAWS, the caution list |
| Upper right (UFD) | standby attitude indicator (speed left, altitude right), fuel (lb, coloured: green, amber under JOKER, red under BINGO) with time and range to BINGO, local time; the lower middle key (the next page's name over it) cycles SFI → TIME → NAV |
| ICP (top centre) | control panel: scratchpad on the left, 5 option lines at the arrow keys on the right |
| PMFD (centre) | map: route, airports, beacons (HSI) |
| Left / right / lower MFD | ENG / FUEL / FCS by default; the MENU key (bottom, middle) lists the pages. After a cold start the lower MFD shows the GROUND page while the ground crew is there (see Cold start) |

**MFD pages** (MENU), in groups: along the top navigation and flying - HSI, FAIL (see Failures), ADI, HUD (repeater),
APPR (approach); on the right the aircraft's systems - ENG, FUEL, FCS (flight controls), SYS (modes); on the left
the mission - SMS (stores: stations, bays, missiles, tanks), STAT (status), FPAS (range), CHK (checklists); MENU at
the bottom.
There are no dummy keys on the pages: what has a label works. SA (compass only) is reached from the HSI page.

**AUTO** (bottom, right of MENU; boxed when on), on the left, right and lower MFD, each its own: as the flight
enters a phase, the screen opens the page for it - and when you switch the screen on (battery and its MODE knob), it
opens the page of the phase it is in. A page you pick by hand stays until the next phase. After a cold start AUTO is
off - switch it on yourself on the screens you want it on; on a start with the engines running or in the air it is on.

| Phase | Left MFD | Right MFD | Lower MFD |
|---|---|---|---|
| Cold start (on the ground, engines off) | ENG | CHK START | STAT |
| Before take-off (on the ground, an engine running) | ENG | CHK T/O | FCS |
| Take-off (airborne, gear still down) | ENG | FUEL | FCS |
| Flight (gear up) | ENG | FPAS | STAT |
| Combat (MASTER ARM to ARM) | SMS (always) | - | FCS (STAT again at SAFE) |
| Approach (gear down in the air after it was up) | ENG | APPR | CHK LAND |
| After landing (on the ground after flying) | ENG | CHK LAND | STAT |
| Parked after the flight (brake set, stopped) | ENG | CHK SHUT | STAT |

The upper UFDs and the centre map never change by themselves.

- **FUEL:** the upper two arrows on the right set BINGO, the lower two JOKER (shown beside them), 100 lb a press.
  JOKER is the fuel to end the fight and turn for home (5000 lb at start, BINGO 3000).
- **FPAS:** will the fuel do, at the present fuel flow and ground speed: fuel (in the fuel colour), flow, fuel above
  BINGO, time and range to BINGO, time and range to empty, miles per 1000 lb; below it the next waypoint with distance,
  time and fuel there; at the bottom the wind (direction and speed, *untested*). JOKER and BINGO themselves are on
  FUEL and the right UFD.
- **ENG:** either side of the title a round N2 gauge per engine (the figure inside, the arc full at 100 %); below, each engine's state (OFF, MOTOR, START, RUN, FADEC = stopped by its FADEC switch, WMILL = windmilling,
  SEIZED; FIRE in red while it burns), N1 %, EGT °C, fuel flow lb/h, thrust kN, nozzle %, oil psi, vibration;
  below, the APU and the inlet temperature, and the aircraft as a whole: GW (gross weight, lb: empty + fuel + missiles
  and tanks), THR (both engines' thrust, kN) and T/W (thrust to weight). The fire keys: L FIRE at the top of the left
  column, R FIRE at the top of the right one, DSCH two keys below each when it can be used (see Failures, FIRE).
- **STAT:** the systems in one grid - BATT, APU, GEN L/R, HYD, A/T, AP, GCAS, VEC, DIR, BAY, GEAR, HOOK, P BRK,
  CANOPY, NAV, FORM, LDG, TAXI, BIT. White = off, green = on, amber = fault (a generator or hydraulics down, running
  on the battery, the canopy open in the air; DIR is amber whenever it is on).
- **APPR:** IAS, angle of attack, pitch, flight path angle, vertical speed, radar altitude; on the right the angle of
  attack cue against the 8.5° the autothrottle holds with the gear down - FAST (below 7.5°), ON SPD, SLOW (above
  9.5°); below, gear (UP / TRANS / DOWN), speed brake, A/T, hook.
- **FCS:** the state only, no keys - each surface left and right: deflection in degrees and status (OK, DEGD = one
  hydraulic system, HYD = no pressure, JAM, LOST); hydraulic pressure; the limits: g limit, angle of attack, pitch
  rate; g and its peak.
- **SYS:** every mode, each beside its key. Left: **DIR** (the FCS mode, see "Direct mode"), **VEC** (thrust
  vectoring on / off, with the nozzle angle and the vector's authority), **GCS** (Auto-GCAS and its floor), **ALT GR**
  (alternate gear extension); right: **A/T**, the arrows and **STEP** for its target. Generators, APU and battery are
  on STAT (the APU also on ENG).
- **HSI:** TCN, ILS, WPDSG, SCALE; link to SA. **ADI:** link to HSI. **SA** (from HSI only): scale and compass, no
  other aircraft and no map; link to HSI.
- **CHK:** four lists picked by the left keys - START (cold start), T/O, LAND, SHUT (with AUTO the list follows the
  phase too). Each line: the item on the left, its setting on the right; **>** marks the first line not done yet,
  under the list how many are done (7 / 13). A line whose switch the
  aircraft can read turns from white to green once it is done (ground crew gone, BATT on, APU running, canopy closed,
  CNI / ACP, display modes and HUD, generators, FLCS BIT, lights, gear down, ICAWS clear...); notes are grey, what is
  automatic (TRIM AUTO) is green at once.

**ICAWS** (only what is active is lit): FUEL LOW, BINGO, JOKER, OVERSPD, GEAR SPD, L GEN, R GEN, PARK BRK, CANOPY,
SPD BRK, FLAPS, AP OFF, ANTISKID, BAY OPEN, BRK ACC, FCS, PULL UP, OVER G, AOA, GCAS, A/T, REFUEL (ground
refuelling) and the failure cautions (L / R VIB, EXT FUEL, HUNG, FCS DEGD and others: see Failures).
OVERSPD comes faster than 780 KCAS (the structure's limit is 800, rudder flutter starts over it); GEAR SPD with a gear
down faster than 280 KCAS (it is damaged from 300). A new caution blinks
until you acknowledge it with the left one of the three keys under the left UFD (MASTER CAUTION reset, RESET on the screen); then it is
steady until its cause is gone. SPD BRK, FLAPS, PARK BRK, BAY OPEN, PULL UP, AOA, GCAS, A/T, JOKER, REFUEL are advisories and do
not blink. On a cold start L GEN / R GEN blink at once: that is normal, acknowledge them.

**NAV** (right UFD, third page): the local time top left; the next waypoint of the Aerofly route (name, distance in NM, time in minutes), the
selected course (CRS) and heading (HSEL); RCV - whether the ILS and TACAN receivers are on (ICP: NAV → ILS / TCN →
UNDO). The boxed TCN / ILS on the HSI are another thing: they only pick what the HSI shows.

## Cold start

The aircraft stands as on the ramp: canopy open, every weapon bay open, the nozzles parked wide open (they stay
open on the ground until the engine reaches idle, and close as it does; in the air they never park). Close the bays
on the SMS page once the engines run (the doors need hydraulic pressure).

**The ground crew** (a Cold and Dark start at a parking position: on the ground, both engines off) works in three
steps:
1. **Servicing.** The crew is at the aircraft and powers it from their cart - no battery needed. The lower MFD lights
   by itself with the **GROUND** page, the ICP opens **GRND**, the crew chief reports on the interphone. On the
   GROUND page: the load presets on the left keys (**>** at the one set or planned), refuelling to 25 / 50 / 75 / 100 %
   and **STOP** on the top keys, the state on the right (load, fuel, refuelling, a new load planned), **GO** and
   **CLR** on the right keys for a rearm (see Stores), **READY** bottom right.
2. **READY** (or GRND → DONE on the ICP): the crew leaves, the cart is unplugged, the aircraft goes dark and waits
   for you. The pilot figure boards now.
3. **Your start**, below. The crew chief answers on the interphone as you go - ladder, APU, ground power, each
   engine, the flight controls, the chocks.

Switching the battery, the APU or an engine on, or releasing the brake, while the crew is still servicing ends it at
once (they leave; start an engine on them and you hear about it). **Call them back** at any stop - on the ground,
stopped, parking brake, both engines off: ICP **OTHR → GRND → CALL CREW** (while they are there the line reads CREW
ON). They come with the GROUND page again: rearm, refuel, READY.

The crew chief's voice follows the **VOX** knob (RADIO VOL panel) alone, so you hear it before the radios have power.

**Ground equipment** (a Cold and Dark start at a parking position: on the ground, both engines off): the boarding
ladder at the left sill, chocks at every wheel, red plugs in the intakes and black ones in the nozzles, covers on the
nose probes, locks across the flaperons', ailerons' and stabilators' gaps, the hook's safety pin, gear pins and the
AIM-9X seeker caps (when loaded) with REMOVE BEFORE FLIGHT streamers, a ground power cart with its cable, a fire
extinguisher, a tool cart, an R-11 refueller, an MJ-1C lift truck ("jammer"), two munitions trailers and two missile
stands. With the bays empty the trailers and stands hold a full internal load (6 AIM-120C and 2 AIM-9X) waiting to be
loaded; with missiles in the bays they are empty. The crew takes it away as you go:
- READY: the power cable is unplugged and coiled on the cart (until then the cart is real ground power);
- battery on (or the APU starting): the intake and exhaust plugs are pulled out and laid beside the tool cart; probe
  covers, locks, the hook pin and the AIM-9X seeker caps come off;
- canopy closing: 1.5 s later the ladder is laid down and dragged to the power cart;
- parking brake released: the chocks are pulled out and laid beside the tool cart, the gear pins go, and so does
  anything still on the aircraft.
Everything stays on the ramp when you taxi away, and is gone once you take off. For a full set at the end of a flight
start a new flight there (Cold and Dark at a parking position); to refuel anywhere on the ground see Fuel. With the
engines running at the start there is none; with the APU already running, the plugs, covers and cable are already off.

0. Load and fuel on the GROUND page if you want, then **READY** (above).
1. BATT on (two positions, ON / OFF; with engines and APU off, OFF takes all power from the aircraft).
2. APU on: its two doors on the spine behind the cockpit open, then it spools up (about 12 s): the displays get
   power, ICAWS shows L GEN / R GEN.
3. Displays on: on a cold start every display is off - the right knob at each MFD and UFD (its mode) stands at OFF.
   Turn it to DAY (two clicks) or NIGHT (one). The UFDs also run on the battery alone. HUD: the SYM thumbwheel, upper
   right of the ICP.
4. GEN L, GEN R on (they only connect the generators; a generator comes on line by itself at about 55 % RPM).
5. Left throttle from cut-off to idle: the engine starts by itself (air from the APU) and runs up to idle. L GEN
   goes out.
6. The same with the right throttle. APU off.

On a cold start the throttles stand in cut-off. A throttle axis or key stops at idle: to put a throttle back into
cut-off (and out again for a restart), assign the game's **Engine master** controls - one per engine - in its
control settings. An engine starts only on that move out of cut-off: shut down with its FADEC switch (L / R), with
the throttle left at idle, it stays off when the APU comes on. **MOTOR** turns the engines on the starter while held
(dry motoring with the FADEC off), it does not start them.
7. FLCS BIT (left console, the switch under the red guard - the guard lifts by itself): START - for 40 s the control
   surfaces run through their travel, stick and pedals do nothing, FLCS BIT on ICAWS; when BIT PASS shows, back to
   STOP. It needs power and hydraulic pressure and does not run in the air.

Throttles with the mouse: left button moves one lever, right button both (ranges: "Throttle and engine ratings").
On a cold start the cockpit lights (CONSOLE, INST PNL, FLOOD) are at zero: at night turn them up once there is power.
The MFDs come up with AUTO off (see Displays).

## Flaps and trim

The flaps are automatic, the flap keys do nothing: gear down gives the take-off / landing position (FLAPS on ICAWS),
gear up and the flight control system moves flaps and leading-edge flaps with angle of attack and speed. Pitch trim
is handled by the flight control system as well; leave it alone: in flight the stick at neutral holds 1 g. On the
wheels the stick moves the stabilators over their whole travel, so the nose can be lifted on the take-off run and
held up on the landing roll. Lift-off: about 135 kt with the stick fully back, more when heavy (ferry tanks).

## ICP: how it works

A key at the top selects a function → its options appear on the right → the arrow at an option selects it (a colon
`:` = selected / on). Numbers: type the digits (they show in the scratchpad) → **MRK = enter (ENT)**. **CLR** deletes
a character. **UNDO = ON/OFF** of the selected function (the F-22 panel has no ENT and ON/OFF keys, and the Hornet's
logic needs them). A page goes back to the empty one by itself after 30 s.

| Key | Options |
|---|---|
| A/P | autopilot: ATTH, HSEL, BALT, RALT, CPL |
| NAV | ILS, TCN (TACAN), ADF, CRS (course), HDG (selected heading) |
| IFF | **XPDR** - transponder on / off (colon = on; as UNDO); the code: digits → MRK |
| ALT | BALT, RALT (as under A/P); ALOW: threshold of the ALTITUDE call, digits in feet → MRK |
| HUD | NORM / REJ1 / REJ2 - declutter levels of the HUD; BARO / RALT - which altitude the HUD shows *(untested)* |
| OTHR | **GRND** - the ground crew: **LOAD** (the load, see Stores), **REFUEL** (ground refuelling, see Fuel), **CALL CREW** / CREW ON, **DONE** (= READY, see Cold start); **A/T** (the autothrottle, see Autothrottle); ADF2 (second ADF) |
| COM1 / COM2 | frequency: digits → MRK (the `:FREQ` hint) *(radios change almost nothing in Aerofly)* |

STPT and DVR do nothing: Aerofly sequences the route by itself.

## Autopilot

1. Level the aircraft at the altitude you want.
2. A/P → arrow at **BALT** holds the present altitude; **ATTH** holds bank and pitch.
3. **HSEL** holds the selected heading (HSEL lower left on the HSI, the bug on the HUD heading tape): the lower left ICP
   thumbwheel (1° a click) or NAV → HDG → digits → MRK. It does not follow the course line (CSEL) or the route.
   **CPL** shows as the fifth line only while TACAN or ILS is received (right UFD NAV: RCV ON): it flies the TACAN
   radial (CRS) or the ILS localizer. It does not follow the Aerofly route. *(untested)*
4. **RALT** holds the height above ground.
5. Off: the arrow at the mode again (the colon goes) or the autopilot disconnect key. *(untested)*

## ILS approach

Fly the needles by hand. With the ILS received, the autopilot's CPL follows the localizer, perhaps the glide slope too
*(untested)*; it does not land the aircraft.

1. Find the ILS frequency and the runway course (airport chart, e.g. airnav.com, or the Aerofly map).
2. **Frequency:** NAV → arrow at **ILS** → type the 5 digits without the point (110.90 → `11090`) → **MRK**.
   1-3 digits instead of a frequency are a channel number.
3. **Receiver on:** on the same page **UNDO** (ON/OFF): the scratchpad shows `ON`.
4. **Runway course:** NAV → arrow at **CRS** → type the course (e.g. `248`) → **MRK**. This is the course arrow of the HSI.
5. Fly to the extended centreline (handy: NAV → HDG → intercept heading → MRK, then A/P → HSEL).
6. Inside ILS coverage the needles appear on the HUD and the HSI: the vertical one is the deviation from the
   centreline, the horizontal one from the glide slope. Keep both centred; switch the autopilot off before the glide
   slope comes in. Vertical needle to the left - the centreline is to your left: turn left 10-20°, at the centre take
   up the runway course. Horizontal needle above the centre - you are below the glide slope: hold altitude until it
   centres, then descend at about 3° (vertical speed ≈ 5 × ground speed in knots, ft/min: 150 kt → about 750 ft/min).
7. Put the airport and runway into the Aerofly route (navigation menu): route and runway then show on the PMFD map.

**VOR / TACAN:** NAV → arrow at **TCN** → VOR frequency as 5 digits (114.70 → `11470`) or a TACAN channel as 1-3
digits → **MRK** → **UNDO** (ON). The HSI shows bearing and distance to the beacon.

## Fuel

The fuel burn is real (Aerofly has none, it is built into the aircraft): the external tanks on the wing stations go
first (all together), then the fuselage tanks (TK1/TK4), then the internal wing tanks, the feed tanks last. What one side
lacks is taken from the other, and both engines run while either feed tank has fuel; at zero they stop together.
Remaining fuel: FUEL page and right UFD; FUEL LOW / BINGO on ICAWS. Changing the fuel in the menu during a flight
restarts the count. The aircraft's mass does not change as internal fuel burns (the simulator sets it); it does go
down with the external tanks' fuel.

**Ground refuelling** (from an R-11 truck): the GROUND page's top keys or ICP **OTHR → GRND → REFUEL → 25% / 50% /
75% / 100%** of the full capacity with the load carried (internal tanks + the external tanks hanging), **STOP** to
stop. With the crew there the crew chief confirms it and calls it done. Anywhere on the ground: the aircraft stopped,
the parking brake set. An R-11 appears on the right with its hose to the receptacle in the right main gear well,
with a fire extinguisher, a tool cart, chocks at every wheel and a ground wire (at the spot of a cold start, the R-11
already standing there). After 20 s the fuel flows, about 25 kg/s (55 lb/s), into the internal and external tanks
together - up to full, past what the menu set. It works with the engines running, as the real F-22's hot pit
refuelling: the throttle above idle or MASTER ARM at ARM pauses it, releasing the brake ends it. ICAWS shows REFUEL,
the ICP a colon at the percentage chosen, the bottom of the FUEL page its state: CONNECTING, NN% FLOWING, PAUSED:
THROTTLE / MASTER ARM, COMPLETE, STOPPED. When it is done the hose comes off; the rest goes when you release the brake.
Limits: the mass does not follow the fuel taken on (as with the burn); the equipment stands on the plane the wheels
stand on - on a flat ramp as on the ground, on a curved runway (Courchevel) the R-11, 13.6 m away, can float a little
off it; it does not see buildings or grass beside the aircraft. Where the F-22's receptacle is was not published: it
is placed after servicing videos.

Typical fuel flow: cruise M 0.85 at 40 000 ft - about 6900 PPH (71 nm per 1000 lb); supercruise M 1.5 at 34 500 ft -
about 20 700 PPH (42 nm); full afterburner M 2.2 at 34 000 ft - about 160 000 PPH (all internal fuel in 7 minutes).

## Throttle and engine ratings

The POWER ring of the game's interface shows the throttle position, not thrust and not RPM. Below idle is cut-off,
reached with the game's Engine master controls only (see Cold start).

| POWER | Lever | Rating |
|---|---|---|
| 0-61 % | moves forward | N2 from 65 to about 98 % |
| **61-66 %** | **stays at the detent** | **military power, N2 100 %** |
| 66-97 % | moves forward | afterburner from minimum up, N2 100-101 % |
| 97-100 % | at the stop | full afterburner |

RPM hardly rises in afterburner, as on the real engine: read the afterburner from fuel flow FF, nozzle NOZ and the
flame. Speeds: military power at 34 000 ft gives about M 1.5 (no afterburner, slow to get there), afterburner M 2.25
at 35 000 ft; low down the afterburner holds about 800 kt calibrated. The airspeed shown is a real calibrated
airspeed, supersonic too.

## Thrust vectoring and direct mode

The nozzles follow the stick by themselves, ±20° in pitch. On the ground with thrust the vectoring comes in between
95 and 125 kt and fades out towards 10° of pitch; at idle the nozzles follow the stick at any speed (a check). You
can see the nozzles from outside: stick back, the flap ends go up.

**Direct mode** (a wish of ours; the real F-22 has nothing like it): the DIR key on the SYS page. The stick bypasses
the F/A-18's laws and their protections: at low speed it commands pitch rate, at high speed it also moves the
stabilators directly. It comes in and goes out smoothly over 2 s; FCS is lit on ICAWS. At high speed full back stick
breaks the aircraft: the wings come off at 13.5 g (see "Structure").

## Autothrottle and Auto-GCAS

**Autothrottle.** Gear up it holds the speed at engagement: Mach from M 0.7 up, calibrated airspeed below. Gear down
it holds 8.5° angle of attack. Dry thrust only; the levers in the cockpit follow. It disengages when you move the
throttle by more than 3 % (thrust goes to the lever position at once), in afterburner and at touchdown.

ICP page **OTHR → A/T**:
- **A/T** - on / off (colon = on), as the A/T key on SYS.
- **MACH 0.85** and **KCAS 450** - the targets; the colon marks the one held. While the autothrottle is off the lines
  show the speed of the moment. Pressing a line holds it from the speed of the moment; digits typed first set the
  target (139 = M 1.39, 450 = 450 kt). Both engage the autothrottle.
- **SYNC** - both targets to the speed of the moment.
- **MRK** after digits sets the target held.
- While this page is open and the autothrottle is on, the ▲▼ rocker at the bottom right of the ICP steps the target
  by ±1 kt / ±M 0.01.

Coarse steps: the INC / DEC rocker at the upper left of the ICP or the arrows on SYS (the step: STEP, 1 / 5 / 10 /
50 kt, M 0.01 - 0.20).

**Auto-GCAS** (our choice; nothing is published about such a system on the F-22). On by default, the GCS key. It
works out the height margin from flight path, bank and speed and steps in at the last moment, as a pilot would: rolls
the wings level and pulls hard (about 8 g); the stick in the cockpit moves. While you already pull more than 2 g it
leaves you alone. GCAS is lit on ICAWS. Gear up only. Cancel: stick beyond half travel, or GCS. Diving fast from a
ridge into a valley it can still step in before you needed it.

**Voices:** PULL UP with the HUD arrow, ALTITUDE once when descending below the
ALOW threshold gear up (200 ft by default), BINGO, OVER G. Over the ILS markers a tone sounds where the game's data
has markers for the airport. When Auto-GCAS triggers a short tone sounds *(untested)*. Your own radio calls: FOX
THREE at each AIM-120C launch, FOX TWO at each AIM-9X, WINCHESTER when the last missile has gone, JETTISON at a
jettison. The crew chief on the ground: see Cold start. The VOX knob on the RADIO VOL panel (right console) sets
their volume; at OFF it mutes voices and tones. The warnings and your calls need the AUX / ACP switch on and power.

**Cockpit noise:** buffet at high angle of attack and g; the speed brake rumbles and shakes the cockpit a little,
more at speed.

**Feeling the g:** from about 18° angle of attack (where the F-22's tail buffet begins in flight test) the airframe
buffets - a fine buzz at first, lower and harder towards the edge, with a jolt every second or two - and the cockpit
rattles; your view shakes with it (the pilot's head rides on a stiff mount and sinks a little under g). You hear your
breathing in the mask from 2.5 g, quicker from 5 g, louder with engine power so it stays heard in afterburner; the
anti-g suit fills on a pull above 2 g and vents as you unload (a steady pull and small wobbles are silent).

**Vision under g:** the view greys from about 8.5 g and goes black by about 10.5 g for a rested pilot - sooner when
you are tired from long or repeated pulls, and after pushing negative first; while grey it breathes slowly with the
strain. Held black, you pass out (**G-LOC**): about 12 s, the stick and pedals let go - Auto-GCAS still saves you
from the ground - then the sight comes back in about 1.5 s. You hear it too: the cockpit fades deep in the grey
while your breathing stays, a heartbeat from the first grey, pressure in the ears, a ringing as you come to. The
**G EFF** key on the FAIL page (right column, bottom) switches all of it off.

## Map

The terrain map is on the centre MFD (PMFD) only, HSI page, MODE key. The side MFDs have none: the engine keeps one
map. The ▲▼ rocker at the bottom right of the ICP is the map scale on the SA / HSI pages (the F-16 has its FLIR
rocker there, which this aircraft does not need); on the OTHR → A/T page with the autothrottle on it steps its target.

## Night lighting

INTERIOR LIGHTS panel on the left console: **MFD** - brightness of all MFDs, **INST PNL** - lettering of the front
panel, the ICP keys and the keys round the MFDs, **CONSOLE** - lettering of the side consoles, **FLOOD** - general
cockpit light. Needs power (battery). The game's cockpit light commands turn the same knobs.

The **DAY / NIGHT** toggle sets the lettering's colour: white by day, NVIS green at night. It does nothing else (the
HUD keeps its brightness; the screens have their own mode knobs, see Brightness). By day in the sun the lit lettering
hardly shows, as in a real cockpit.

## Brightness

Each screen (4 MFDs, 2 UFDs) has two knobs. The left one is its brightness. The right one is its mode, three
positions: OFF (screen off), NIGHT (0.3 of the day brightness) and DAY. Over them the masters: for all MFDs the MFD
knob of the INTERIOR LIGHTS panel, for both UFDs and the ICP the BRT thumbwheel by the ICP.

## ICP thumbwheels and rockers

The real F-22's ICP is not public; its thumbwheels and rockers work as the F-16's, which has the same ones. Turn a
thumbwheel with the mouse wheel or by dragging, 20 clicks over its range:

- **BRT** (upper left) - brightness of the UFDs and the ICP.
- **SYM** (upper right) - HUD brightness; at the very bottom the HUD is off, the first click turns it on at 0.3.
- **HDG** (lower left) - the selected heading (HSEL), **CRS** (lower right) - the selected course (CSEL), 1° a
  click; turning one opens the ICP's HDG / CRS page with the value (as the F-16's HDG and CRS knobs on the HSI).
- **▲▼ rocker, upper left** (INC / DEC) - steps the autothrottle target up / down, as the SYS page's arrows (the step
  size: STEP on the same page).
- **▲▼ rocker, lower right** - map scale (see Map); on the A/T page with the autothrottle on, its target ±1.

## Landing and taxi light

LDG/TAXI LIGHT switch (left console, at the gear handle): forward LDG, middle OFF, aft TAXI. Drag with the mouse.
The lights work only with the nose gear down.

## Stores: stations, bays, missiles, tanks

**The livery** is chosen in the aircraft menu: USAF, our USAF Weathered (a worn F-22, panel by panel) and six
community liveries (USAF squadrons and fictional schemes; authors in CREDITS.md), and any you make yourself
(LIVERIES.md). The aircraft starts clean.

**Where stores go:** the three weapon bays (6 AIM-120C in the main bay, an AIM-9X in each side bay; 157 / 85 kg each)
and four wing stations, **LO LI RI RO** from left to right. Each station takes one of: **NONE** (clean wing),
**TANK** (a 600 US gal tank on its pylon), **2x120** (a missile pylon with two AIM-120C on LAU-128 rails), **T+120**
(the tank pylon with a rail on each side wall: a tank and two AIM-120C). In service the F-22 flies clean or with two
tanks; the other fits show what the stations could carry.

**The presets:** **CLEAN** - nothing; **COMBAT** - the bays full; **FERRY** - tanks on LI and RI; **FULL** - both;
**MAX** - the bays full and T+120 on all four stations (4 tanks, 16 missiles).

**In the air** a preset from the ICP (**OTHR → GRND → LOAD**) is set at once (colon = the current one) - the way to
start with a load on the runway or in the air.

**On the ground the crew rearms**, as in DCS: first set the new load, then confirm it.
- Set it: the presets on the GROUND page's left keys or the ICP, or station by station on **SMS → LOAD** (parking
  brake set, the engines may run): the top key over a station steps its fit (NONE → TANK → 2x120 → T+120), the middle
  top key **BAYS** loads or empties the bays, **SYM** (left, boxed = on) sets the mirror station too. The stations that
  will change are boxed; the GROUND page shows the new load under NEW.
- Confirm it: **GO** (SMS LOAD and GROUND page, right column, second key), with the crew there. They hang it station by
  station - the bays 15 s, each wing station that changes 10 s - the crew chief calls the start and the end, the page
  reads CREW LOADING. **CLR** (fourth key) drops a new load not yet confirmed. Without the crew the page says so: call
  them (ICP OTHR → GRND → CALL CREW).

Missiles fired and stores jettisoned do not come back with a rearm: choose the livery again (the aircraft reloads
where it is, clean), then load. Tanks hung where there were none come full; tanks already hanging keep what is in
them. Every store weighs what the real one does (pylons, rails and tank shells: our estimates), moves the centre
of gravity and has its own drag; GW on the ENG page counts them.

**SMS page** (stores) on any MFD: MENU → upper left key **SMS**. On top the aircraft from the front: the four
stations under the top keys and the fuselage with its bays - each pylon, tank and missile while it is aboard, the bay
doors open or shut. Below: how many AIM-120C, AIM-9X and tanks are left, **STATUS** and the load's name. The bottom
keys pick the mode, **STRS / JETT / LOAD** (boxed = the one shown). Under the picture an amber note says what is wrong
and what to do; green when the next press does it.
- **STRS** (stores): left keys **LFT / CTR / RGT** open and close each bay (boxed = commanded open), **ALL** all of
  them (if all are closed: open, otherwise close); right keys **120 / 9X** select the missile (in a box), **REL**
  releases the next one. While any bay is not closed, ICAWS shows **BAY OPEN**; open bays add drag. The side bays
  swing the AIM-9X out on its launcher with the doors. Needs power (the doors also hydraulic pressure).
- **JETT** (selective jettison): the top key over a station (named LO LI RI RO) steps what goes - **TANK** (the tank alone), **PYL**
  (the pylon with everything on it), nothing; **BAYS** marks the bays' missiles (they are ejected unlit). Then MASTER ARM to
  **ARM** and **REL**: the marked stores go, inner stations first, 0.1 s apart. In the air only.
- **LOAD**: see above.

**Missile release (for the pictures - no targets, no guidance):** MASTER ARM (front panel, right of EMER JETT) to
**ARM** (the left MFD turns to SMS; SAFE puts ENG back), in the air, select **120** or **9X**, then **REL** or the key
assigned to **Strobe** in the game's control settings (the F-22 has no strobe lights). The AIM-120C on the wing
stations go first, outer to inner, left and right in turn, forward off their rails with the motor lit; then the bays:
the bay opens by itself, an AIM-120C is thrown down by its ejector and lights its motor a moment later, an AIM-9X
leaves its rail forward with the motor lit. The two AIM-120C on the sides of a tank pylon cannot fire while the tank
hangs (the page says so; jettison the tank to use them). The missile flies on along its axis on its own thrust (about
6 s for the AIM-120C, 5 s for the AIM-9X, estimates), holding its line as if guided; about 10 s after the launch, or
when it comes near the ground or water, it vanishes (launched in a manoeuvre it steadies at once instead of
tumbling); a bay closes again 1.5 s after the launch. You hear the motor light and roar away (muffled in the
cockpit). One launch at a time. **STATUS:** SAFE (MASTER ARM off), GND (on the ground), LAUNCH, EMPTY (none of the
selected kind left), READY. The motor glows; there is no smoke trail - the game has nothing to draw one with.

**External tanks:** their fuel goes first; the FUEL page shows what is left in them under the wing tanks, **EXT L / EXT
R** (lb).

**Jettison**, as on the F-16 and F/A-18:
- **EMER JETT** (left edge of the front panel: the round button left of the EMER JETT plate in its
  yellow-and-black frame - hardly seen from the seat, the Hook key below is easier): press and hold - at 3 s every tank goes, at 5 s every pylon with all it carries (its missiles fall unlit). No MASTER
  ARM needed. The key assigned to **Hook** in the game's control
  settings (the gliders' tow release) is the same button: hold the key to drop - so you can watch them go from
  outside.
- **SMS JETT** page: what is marked, with MASTER ARM at ARM and REL (above).
In the air and with power only; on the ground nothing goes. A tank is pushed off by the pylon's ejector and falls
behind; a pylon tumbles away; bay missiles dropped unlit turn into the airflow and fall away under the aircraft. The
fuel leaves the count, and each takes its mass and drag with it. A wing torn off takes its stations along.

**Air refuelling (for looks):** left edge of the front panel under EMER JETT: the AAR switch opens the receptacle
door behind the cockpit, the knob is its light. Aerofly has no air refuelling. Ground refuelling: see Fuel.

## Outside view

From outside you see the pilot in the cockpit - the game's own figure, as in the F-15E: hands on the stick and
throttles, feet on the pedals, moving with them; after a cold start he boards when the ground crew leaves - and
pictures of the pages on the screens (live screens are not drawn from outside). Without power the pictures go dark
with the screens.

## Failures (FAIL page)

The instructor page: **MENU → FAIL** (top row, second key) on any MFD. Two columns of failures, OK / FAIL. Left keys:
▲▼ move the cursor, **SEL** breaks the selected item now (or repairs it). Top keys over each column: **TOP** / **MID**
put the cursor on its first / seventh line. Right keys:
- **RAND** - a window, each press the next: OFF / 3 / 5 / 10 / 15 / 30 min. One failure at random at a random moment
  in that window - you know neither which nor when. Its clock runs in quiet flight only (in the air, gear up for a
  minute): it stands still on take-off, approach and landing (the page reads **WAIT**, while it runs **ARMED**). Only
  a failure that can show with your load is picked (no EXT FUEL without tanks); common ones more often than rare ones.
  A gear, tyre or brake failure shows when you lower the gear or land. After the failure RAND is OFF again.
- **COND** - failures caused by how you fly (**on from the start**; this key turns it off).
- **RST** - repair everything. **PAGE** - the second page (the cursor runs over both).
- **G EFF** (bottom) - vision under g and G-LOC on / off (boxed = on, at start).

| Failure | What you see | What to do |
|---|---|---|
| L/R GEN | ICAWS L GEN | GEN off and on again: it comes back |
| GEN ARC | L GEN, then HYD | **do not touch GEN**: a restart sets the left side on fire. Land |
| L/R HYD | HYD, pressure falls within a minute | both systems move the surfaces - hardly felt in flight. **R HYD** (utility): the gear does not retract, extension by free fall (lever down), brakes on the accumulator only (about 8 s of full braking), no nose wheel steering: long runway, hook. **L HYD**: the bay doors stay as they are |
| L/R BLEED | ICAWS BLEED; at full power the EGT of that side is about 35° higher | throttle below 70 % (EGT comes back), descend; at full power a fire after a minute |
| L/R OIL | OIL 0; then VIB rises on the ENG page (from about 1.4 to 3+ in 50 s), EGT after it | shut the engine down (FADEC) - about 60 s at full power, 90 s at idle. Seized: L/R SEIZED, RPM 0, a restart is useless |
| L/R AB | no afterburner | fly at MIL |
| NOZZLE | ICAWS NOZZLE | the nozzles are frozen: no vectoring |
| FUEL LK | nothing, the fuel just goes faster | compare FUEL / FPAS, nearest airport |
| EXT FUEL | ICAWS EXT FUEL; on FUEL the wing tanks stop going down, the internal fuel goes faster, FPAS shows less | the tanks' fuel is trapped, their weight and drag stay: jettison them (SMS JETT) or make the base on internal fuel |
| MFD | one screen (left, right, lower MFD or PMFD) goes dark | use the pages on the other screens |
| ANTISKD | ICAWS ANTISKID | brake gently, hook |
| L/R FLAME | L/R ENG, RPM falls | FADEC off (or throttle to cut-off), APU on, FADEC NORM, throttle to cut-off and back to idle (the game's Engine master controls, see Cold start) |
| L/R FIRE | red FIRE and the voice; the engine runs, after 50 s of fire VIB rises | ENG page: **L FIRE** (left column, top) / **R FIRE** (right column, top). FIRE shuts this engine's fuel off (the engine stops, the key is boxed) and brings up **DSCH** two keys below: it fires the bottle, the fire is out. FIRE again gives the fuel back (to undo, or to restart as after a flameout). One bottle for both sides: once it is used DSCH is gone. A line under the table says the next step. Burning: after 40 s no hydraulics on that side, 80 s the engine seizes, 150 s the fire reaches the other hydraulic system. Two fires at once: you can put out one - eject |
| PITOT | the airspeed lies: rises in a climb, falls in a descent (to 0), AIR DATA after 8 s. Every speed display, the A/T and the FCS gains are wrong | fly by angle of attack and thrust, ground speed is on the map; do not engage A/T |
| DUAL ENG | both engines stopped | air start on the APU. Until then the windmilling engines keep the hydraulic pressure but turn the pumps slowly: the surfaces move slowly, the aircraft answers late and can drop a wing; a running APU adds some flow. Out of fuel there is no restart |
| L/R STAB | ICAWS FCS DEGD, JAM on the FCS page: one stabilator stuck where it stood | the flight controls fly on with the other stabilator, the ailerons and the nozzles: fly gently, land |
| BIRD | a bang in one engine, it hunts and shakes (L / R VIB, VIB on ENG) | below about 80 % N2 it holds; at full power it seizes in about a minute. Land, spare that engine |
| HUNG | when you jettison, one station (at random, one that carries something) stays: ICAWS HUNG, on SMS "LO STORE HUNG" | the asymmetric weight stays: keep its mirror station on, no hard manoeuvres, land with it |
| BAY DOOR | one bay's door (at random), once it opens, does not close: BAY OPEN | the open bay has drag (the main bay about 13 %): less speed and range, land |

**FAIL page 2**, landing gear and stores: **L / R / N GR UP** - the up-lock does not release (a retracted leg stays in
its bay; **ALT GR** on the SYS page is the alternate extension: the locks let go, the gear comes down and stays down
until RST); **L / R / N DNLK** - the down-lock does not hold: amber lamp, the leg folds under weight; **NWS** - nose
wheel steering lost, the wheel centres; **L / R BRAKE** - that side's brake and parking brake are gone; **L / R WHL
SZ** - a wheel is seized: it drags, and a long skid at speed bursts the tyre; **L / R / N TIRE** - the tyre bursts at
once; **HUNG**, **BAY DOOR** (above). At the bottom TD SIDE: sideways speed of the last touchdown, kt.

**COND** (failures from how you fly): gear down above 300 kt for 3 s - damaged, does not retract (GEAR); less than
-0.5 g for 30 s - both engines stop; more than 60° angle of attack below 60 kt in afterburner for 3 s - one engine
stalls; heavy braking heats the brakes (BRK HOT) and they fade, cooling takes about 10 minutes; above 800 kt -
rudder flutter (a hum, yaw shake) and a stabilator jams: slow down or a fin comes off; touchdown at more than 600
ft/min (10 ft/s) - HARD LDG, more than 900 ft/min (15 ft/s) - the leg that took it folds (GEAR), more than 1200 ft/min
(20 ft/s) - it breaks off and its wheel rolls away; full braking without antiskid or on overheated brakes bursts a
tyre (a bang, the aircraft pulls to that side); rolling faster than 225 kt bursts the nose tyre.

**How a failure feels** (without the FAIL page): a damaged engine (oil, fire at its case) "hunts" - thrust wanders
by a few percent, you hear it in the engine tone and feel a slight yaw, stronger towards the seizure, with a low
uneven rumble. A seized engine stops within about 1.5 s with a grinding noise instead of running down. Above about
250 kt the extended gear hums and shakes before it is damaged. When a generator drops, the MFD of its side blinks
for 0.3 s (bus transfer). During its first 40 s a fire shows by FIRE and the voice alone; there is no smoke.

## Structure

The wing panels come off at 13.5 g (a 9 g limit with a factor of 1.5 - our estimate, the real strength of the F-22
is not published). With the normal control laws you cannot pull more than 9 g; in DIR (up to 16 g) at high speed you
can overdo it: a wing leaves, the aircraft jerks and is hardly controllable. A light touch of a wingtip on the runway
is a scratch, a hard one tears the wing off. 13.5 g at 500 kt is a little over 80 % of stick travel. After a
break-up start a **new flight from the menu**: time rewind and RST on the FAIL page do not bring a wing back. The
fins stand any flight with the normal laws; flutter breaks them (COND, above 800 kt) or a tumble in DIR. What is
lost shows on the **FCS** page (surface table): OK, DEGD (one hydraulic system), HYD (no pressure), LOST.

## Controls that do nothing yet

Every switch, knob, key, thumbwheel and rocker in the cockpit moves and can be clicked, but not all of them have a
function yet: AUX GEN, FUEL TANKS, the ECS CABIN panel, the RADIO VOL knobs other than VOX, the AUX COMM panel, the
OXYGEN panel, the ICP's STPT and DVR keys, three of the left UFD's keys and the right UFD's top key. They are prepared for new functions: the list with the name of each control's state is in
**COCKPIT_CONTROLS.md** - a function can be added with the Python scripts alone, no model work and no converter.
The gear handle's red wheel lights up from inside while the gear is in transit.
