# Changelog

## v1.0.1

On the ground
- A ground crew after a cold start, in three steps. First the crew services the aircraft on the power cart's power
  (no battery needed), and the lower MFD lights by itself with the new **GROUND** page: what is going on, the load,
  the fuel and what to do - load presets on the left keys, refuelling 25 / 50 / 75 / 100 % and STOP on the top keys,
  **GO** / **CLR** for a rearm, **READY** to send the crew away. Then the aircraft waits for you, dark; with the
  battery on, the covers, plugs and pins come off, the ladder goes as the canopy closes, the chocks at the brake
  release. Switching the battery, the APU or an engine on, or releasing the brake, ends the servicing at once
- ICP OTHR → GRND: LOAD, REFUEL, CREW (CREW ON while they are there; CALL CREW calls them back at any stop: on the
  ground, stopped, parking brake, engines off), DONE. The ICP opens this page as the crew arrives
- Rearming as in DCS: on the ground the SMS LOAD keys and the presets set a new load (the stations that change are
  boxed), **GO** has the crew hang it station by station - 15 s for the bays, 10 s for each wing station that
  changes - and **CLR** drops it. A preset picked in the air is still set at once
- The crew chief talks to you on the interphone: as the crew arrives, on a rearm and a refuel, at READY, through
  your start (APU, ground power, ladder, each engine, the FLCS check) and as the chocks come out. The pilot calls FOX
  THREE / FOX TWO at each launch, WINCHESTER after the last missile and JETTISON
- The APU: its two doors on the spine open before it turns (inlet and exhaust, on their own hinges and arms), it
  spools up in about 12 s with the UH-60's APU sound from your game and a blast at the start; muffled in the cockpit with the canopy shut
- An engine starts when its throttle is moved out of cut-off. A throttle axis stops at idle: cut-off and back are
  the game's **Engine master** controls (one per engine, in its control settings). An engine shut down with its
  FADEC switch no longer restarts by itself when the APU comes on; MOTOR turns it while held
- The nose can be held up on the take-off run and the landing roll: on the wheels the stick moves the stabilators
  over their whole travel; the centre of gravity moved aft as on the real aircraft; our own flap and aileron droop
  with the gear down (the F/A-18's approach mode and 50 % auto trim gone)

Under g
- Vision under g: grey from about 8.5 g, black by about 10.5 g for a rested pilot - lower when tired or after pushing
  and pulling; a slow breath in it while grey. Held black, **G-LOC**: about 12 s out, the stick and pedals let go
  (Auto-GCAS still flies), then the sight comes back in about 1.5 s
- Its sounds: the cockpit fades deep in the grey while the breathing stays, a heartbeat from the first grey, pressure
  in the ears, a ringing as you come to. **G EFF** on the FAIL page switches all of it off

Stores
- Jettisoned pylons tumble and fall behind, bay missiles dropped unlit turn nose into the airflow, tanks fall as
  part-full tanks - the outer ones no longer stop broadside and hang at the horizon
- EMER JETT has no separate first press: held, the tanks go at 3 s, the pylons at 5 s; the round button stays pushed
  in while held
- The SMS JETT keys name their stations (LO LI RI RO)

Cockpit and outside
- The game's own pilot figure (as in the F-15E and MB-339), hands on the stick and throttles, feet on the pedals; he
  boards when the crew leaves
- A clearer canopy, closer to the stock jets'
- The speed brake rumbles and shakes the cockpit a little, more at speed
- The airflow hiss in the cockpit is gone
- New livery **USAF Weathered**: the panel tones of a real worn F-22, with a slight metallic sheen
- The aircraft's description in all the game's 21 languages

Game updates
- Aerofly FS 4 4.10.1.1 changed the F/A-18's main gear; the F-22 keeps the gear it was tested with. Its new airspeed
  trend no longer stops the aircraft from loading

## v1.0.0 — final version

The last planned version: from here on, fixes only.

Stores
- Four wing stations, LO LI RI RO, each clean or with a 600 gal tank, a missile pylon with two AIM-120C, or a tank
  with two AIM-120C on its pylon's sides. New preset MAX: the bays full and four tanks with eight AIM-120C. FERRY and
  FULL hang their tanks on the inner stations
- The SMS page rebuilt: the aircraft seen from the front with every station, pylon, tank, missile and bay door; modes
  STRS / JETT / LOAD; on the LOAD page each station is set on the ground (SYM sets its mirror too); a two-line note
  says what is wrong and what to do
- The wing AIM-120C fire first, forward off their LAU-128 rails; those beside a hanging tank wait until it is gone
- New store models: AIM-120C, AIM-9X, 600 gal tank, LAU-128, tank and missile pylons with their sway braces; the
  stencils read right on both sides
- Every store has its mass and its own drag; open bay doors now have drag
- Jettison as on the F-16 and F/A-18: EMER JETT is guarded - the first press lifts the cap, held it drops every tank
  at 2 s and every pylon at 5 s; the Hook key is the same button. Selective jettison on the SMS JETT page: mark TANK /
  PYL / BAYS, MASTER ARM to ARM, REL. The S-J key is gone

On the ground
- Ground refuelling from an R-11 truck: ICP OTHR → REFUEL → 25 / 50 / 75 / 100 % of the full capacity, anywhere on
  the ground with the parking brake set, engines running or not (the F-22's hot pit). The truck with its hose to the
  right main gear well, a fire extinguisher, a tool cart, chocks and a ground wire come along; about 25 kg/s into the
  internal and hanging tanks, past the menu's fuel up to full. Throttle above idle or MASTER ARM pauses it, releasing
  the brake ends it; REFUEL on ICAWS and a status line on the FUEL page
- On the ramp after a cold start: an R-11 refueller, an MJ-1C lift truck, a second munitions trailer and two missile
  stands - with the bays empty they hold a full internal load waiting to be loaded
- Plugs and chocks are laid beside the tool cart (nothing left round the aircraft or in the jet blast); the AIM-9X
  seeker caps come off at the APU start; all ground equipment is gone once you are airborne

Displays and controls
- AUTO on the left, right and lower MFD, each its own key: the screens open the page for each phase of the flight
  (table in GUIDE.md). Off after a cold start, on for a start with the engines running or in the air
- Checklists in two columns (item, setting), > at the next line to do, a count of lines done
- FPAS: time and range to empty beside those to BINGO
- FCS shows the state only; SYS holds every mode beside its key (DIR, VEC, GCS, ALT GR, A/T)
- ENG fire keys as a ladder: FIRE cuts the fuel, DSCH appears below, FIRE again undoes it; a line under the table says
  the next step. The N2 figure stays centred at 100 % and above
- FAIL is always in the MFD menu; the ICP codes 9900 / 9999 are gone. SA is reached from the HSI page

Failures
- RAND picks a window, OFF / 3 / 5 / 10 / 15 / 30 min, counted in quiet flight only (airborne, gear up for a minute):
  no failures on take-off or landing, and only one that can show with the load carried
- TOP / MID keys jump the cursor over each column
- New: EXT FUEL (the wing tanks stop feeding), BIRD (a bird in an engine), HUNG (a store stays on at jettison), BAY
  DOOR (a bay stays open); L MFD and PMFD became one MFD failure (a screen at random); OBOGS removed. ICAWS L / R VIB,
  EXT FUEL, HUNG

Flight
- A real calibrated airspeed for the HUD, OVERSPD, the flutter limit and the autothrottle - the game's read high
  supersonic, which broke the aircraft up at M 2.25 and 30 000-35 000 ft
- Top speed refitted: about 800 kt calibrated low down, M 2.25 at 35 000 ft
- Stabilator travel 24° up / 10.5° down (in DIR it swung far past it at low speed)
- Fuel: what one side lacks is taken from the other; both engines run while either feed tank has fuel and stop
  together (the right one used to stop first)

Cockpit
- The DAY / NIGHT toggle lights the lettering white by day, NVIS green at night; the HUD no longer dims at NIGHT
- The keys round the MFDs, their knobs' rings and the console knobs' pointers are lit
- The gear handle's wheel: red plastic lit from inside
- The ACES II seat as sharp as the rest of the cockpit; the HUD frame no longer shows slits from outside

Sound and feel
- Buffet: from about 18° angle of attack the airframe shakes and the cockpit rattles, the pilot's view with it
- G sounds from real recordings (CC0, authors in CREDITS.md): breathing in the mask from 2.5 g, quicker from 5 g; the
  anti-g suit filling on a pull and venting as you unload

Liveries
- A kit to make your own: a 4096 template with every area named, a script that builds the livery with the IPACS
  Aircraft Converter (Windows) and puts it into the game; how to send one in: LIVERIES.md. The installer keeps your own
  liveries on an update

## v0.9.3

On the ramp
- After a cold start on the ground (both engines off) the aircraft stands as it would on the ramp: a boarding ladder,
  wheel chocks, red intake plugs, black exhaust plugs deep in the nozzles, covers on the nose probes, locks on the
  flaperons, ailerons and stabilators, the hook's safety pin, gear pins and AIM-9X seeker caps with REMOVE BEFORE
  FLIGHT streamers, a ground power cart with its cable, a fire extinguisher, a tool cart and a munitions trailer (two
  AIM-120C and two AIM-9X on it with the CLEAN load, empty when the aircraft carries them)
- It goes as you prepare the aircraft: the ladder is laid down 1.5 s after the canopy starts closing; plugs, covers
  and locks come off when the APU starts; the cable once the APU is up; chocks and pins when the parking brake is
  released, which also clears anything still on the aircraft. Everything stays on the ramp when you taxi away
- The power cart is real ground power: with BATT on it feeds the aircraft until the cable comes off

Missiles
- Fixed: after missile launches the game paused again and again as after a crash. A missile now flies about 10 s, or
  until it comes near the ground or water, and then vanishes; one launched in a manoeuvre no longer tumbles

Displays
- HUD drawn once instead of twice: the frame rate no longer stutters while the HUD is in view. The combiner has a
  tinted glass instead, so the symbols read well by day
- The centre MFD has the same black as the side screens (the square around the SMS picture is gone)

## v0.9.2

Stores
- SMS page (was BAY): select AIM-120 or AIM-9X and release them one by one with REL or the key assigned to Strobe -
  for the pictures, no targets: the bay opens by itself, the AIM-120C is ejected down and lights its motor, the AIM-9X
  leaves its rail; each missile flies on its own thrust and its motor glows. MASTER ARM now works (ARM / SAFE) and brings the SMS page up on the left MFD (SAFE: back to ENG)
- The load is chosen in the cockpit, not in the menu: CLEAN, COMBAT (6 AIM-120C + 2 AIM-9X), FERRY (two 600 gal
  tanks) or FULL - at once and anywhere from the ICP (OTHR → LOAD), or round on the SMS page's LOAD key on the ground
  with the parking brake set. The aircraft starts clean; fired or jettisoned stores come back with the livery chosen
  again
- Missiles and tanks weigh what the real ones do and move the centre of gravity; the gross weight on the ENG page
  counts them and drops as missiles go and ferry fuel burns
- Launch sound from a real recording: outside it goes away with the missile, in the cockpit it is muffled and grows
  with the engines' noise, so it is heard at full afterburner too
- Tanks can be jettisoned from the SMS page (S-J) and from the key assigned to Hook (the gliders' tow release), so
  you can watch them go from outside
- Six community liveries from DCS World painters (Texac, AsilTurq, Danksley, _BillyTheKid_; names in CREDITS.md): USAF
  ED 005, OT mirror coating test, AK 193; fictional TuAF KAAN, Crimson Squadron, ISAF Mobius One - one menu entry
  each, any load
- The BEFORE TAKEOFF checklist checks the weapon bays are shut; its MASTER ARM line reads the switch itself
- The silhouette on the SMS page shows each missile while it is aboard

Afterburner
- New flame from the 2D nozzles: violet at the exit, through magenta and pink to orange-red, a flat column with four
  shock diamonds - best seen at night; in daylight it is faint, as the real one
- The inside of the nozzles at afterburner: dark red at the exit to yellow-white at the flame holder, brighter, with a
  slow flicker running aft along the duct; the flame starts a little behind the exit so its glow no longer veils it

Displays and controls
- ICP: OTHR holds LOAD, A/T and ADF2. The A/T page shows MACH and KCAS with their targets (the speed of the moment
  while it is off), the one held marked; a line press holds it, digits set it, SYNC catches the speed, and the lower
  right rocker steps it by 1 kt / M 0.01 on that page
- ICP clean-up: the radio lines that did nothing are gone (COM: a :FREQ hint), IFF is one XPDR on / off line, TACAN
  lost its A/A line (it was T/R again), STPT no longer opens an empty page; option lines take 10 characters
- The failure codes (9900 FAIL, 9999 COND) work on the OTHR page too, digits and MRK
- MFD menu in groups: navigation along the top, the aircraft's systems on the right, the mission on the left
- Every screen on the same black background (the side screens had the F/A-18's green)

Flight
- Top speed low down as the real F-22: about M1.21 / 800 kt at sea level on full afterburner (it reached ~1030 kt at
  4000 ft); above 30000 ft unchanged

Cold start
- Parked as on the ramp: every weapon bay open, the nozzles wide open until the engine reaches idle (on the ground
  only)

## v0.9.1

Displays and controls
- New MFD pages: STAT (every system in one grid, white off / green on / amber fault) and APPR (speed, angle of attack
  with a FAST / ON SPD / SLOW cue, pitch, flight path, vertical speed, radar altitude, configuration)
- AUTO on the right MFD's menu: that screen follows the flight - checklist when parked, APPR with the gear down, FUEL
  after take-off
- Checklists come alive: a line turns green once the aircraft sees it done; notes are grey
- ENG: round N2 gauges beside the title, gross weight, total thrust and thrust-to-weight; FIRE shows in the burning
  engine's column (ENG page and left UFD)
- BAY: the aircraft seen from above with its bay doors, missiles and ferry tanks
- Right UFD: a third page, NAV - next waypoint, distance, time to it, selected course and heading, receivers, clock
- Fuel figures turn amber under JOKER and red under BINGO; JOKER is set beside BINGO on the FUEL page
- New warnings before damage: OVERSPD (over 780 KCAS) and GEAR SPD (gear down over 280 KCAS)
- The lower ICP thumbwheels set the selected heading (HDG) and course (CRS), 1° a click
- Fixed: the FPAS page's time and fuel to the next waypoint (the game's arrival time of day was read as a duration)

Flight model
- Altitude hold no longer oscillates at low level above about 645 KIAS: fuselage lift is no longer counted twice under
  the inner wing, the stabilator root has its real 42° sweep, and the F/A-18 pitch laws lose gain with airspeed
- Auto-GCAS steps in at the last moment, as a pilot would: not while you already pull over 2 g, 25 m margin, fly-up
  at about 8 g
- Hydraulics as variable-displacement pumps: the pressure holds, the surface rate follows engine rpm; on windmilling
  engines (both out, out of fuel) the controls are slow
- No more tail shake at 500-650 kt (fin attachment, and the rudders' command eases off at high speed)
- Direct mode: sharper thrust vectoring, the nozzles still within ±20°

Sound
- Engine sound: the stock F-15E's recordings on both engines (copied from your game by the installer)
- Damage sounds from real recordings (CC0): gear collapse, belly scrape, engine seizure, tyre burst, compressor stall

Exterior
- Wingtip navigation lights: the model's own lenses glow and bend with the wing; the red wingtip strobes are gone
  (no source shows them on the F-22)
- Fixed a stray surface beside both UFDs

Installer and documents
- macOS: how to run the installer from Terminal (macOS 15 and newer block install.command the first time)
- GUIDE: lift-off about 135 kt; Auto-GCAS and engine-out hydraulics described
- README: an unofficial way to fly the F-22 on Android in place of a downloaded aircraft (not supported)

## v0.9.0 — public beta

First packaged release, for testing the installer on other computers (Windows above all).

- Installer that builds the aircraft from the user's own F/A-18C; no IPACS files in the package
- Aircraft state: cockpit, displays and ICP pages, cold start with APU, thrust vectoring, autothrottle, Auto-GCAS,
  fuel system, weapon bays and stores, ferry tank jettison, night lighting, failures and damage (FAIL pages 1 and 2)
- Voice warnings spoken by a freely licensed synthesiser (Kokoro-82M)
- Every switch, knob, key, thumbwheel and rocker of the cockpit is a moving, clickable part; those without a
  function yet are listed with their state names in COCKPIT_CONTROLS.md, ready for new logic in the scripts
- Each screen's right knob is its mode (OFF / NIGHT / DAY); a cold start leaves the screens at OFF
- ICP thumbwheels and rockers as the F-16's: BRT (UFDs and ICP), SYM (HUD, now with an OFF at the bottom), INC / DEC
  of the autothrottle target, map scale
- Known limit: altitude hold oscillates at low level above about 645 KIAS subsonic (see README)
