# Contributing to the F-22A add-on

The add-on is developed further at its own pace (1.0.1 brought the ground crew, rearming and vision under g), and
it is open to anyone who wants to take it further. This file says how the package is put together, what you can change without
any 3D work, and how to send a change in.

## How the package works

The aircraft is built on the game's stock F/A-18C. Its files belong to IPACS, so the package carries none of them:
the installer reads the F/A-18 of the player's own game and **generates** the F-22's configuration from it on the
player's computer.

| Folder / file | What it is |
|---|---|
| `aircraft/f22/` | what we made: the converted model, textures, our sounds, liveries, the stores add-on |
| `generator/` | the configuration generator: Python scripts the installer runs (`make_f22.py` and the modules it imports) |
| `install.py`, `install.bat`, `install.command` | the installer: finds the game, runs the generator, copies the stock sounds, installs |
| `livery_kit/` | the template and the script for players' own liveries (LIVERIES.md) |
| `source/` | the full build pipeline: model import, export, conversion, sound scripts, release tooling (its README) |

Each module in `generator/` starts with a description of what it does and why it is built that way. The main ones:

| Module | Covers |
|---|---|
| `make_f22.py` | the whole configuration: it reads the F/A-18's files and changes, adds and removes parts of them; ICAWS, ICP pages, checklists, the SMS page |
| `mfd_f22.py`, `mfd_symbols.py` | our MFD pages (ENG, FCS, SYS, FPAS, STAT, APPR, GROUND...) and the picture symbols (N2 gauges, the SMS front view) |
| `failures_f22.py`, `breakage_f22.py` | the FAIL page, random and flown failures; structural breakage, flutter, gear damage |
| `stations_f22.py`, `stores_f22.py`, `weapons_f22.py`, `loads_f22.py` | wing stations, store models' data, missile release, loads and jettison |
| `tvc_f22.py`, `airdata_f22.py` | thrust vectoring on the F/A-18's laws; the calibrated airspeed |
| `refuel_f22.py`, `ground_f22.py` | ground refuelling; the ground equipment and the ground crew |
| `comm_f22.py` | the crew chief's and the pilot's voices: which event says what |
| `shake_f22.py`, `gload_mix_f22.py`, `gload_f22.py`, `engine_sound_f22.py` | buffet shake, g-load sounds, vision under g and G-LOC, engine and APU sound |
| `apu_doors_f22.py`, `donor_pin_f22.py` | the APU doors; the F/A-18 gear values kept as tested across game updates |
| `cockpit_controls.py` | every cockpit control without a function yet (listed in COCKPIT_CONTROLS.md) |

## Changing the aircraft's logic (no 3D work, no converter)

Systems, displays, warnings, failures, sounds and the flight model are configuration, written by the generator:

1. Install the add-on as usual, so you know it works on your computer.
2. Change the scripts in the package's `generator/` folder.
3. **Close Aerofly FS 4**, then run the installer again: it builds the aircraft with your change. Do not copy new
   configuration files while the game runs - a changed aircraft loaded into a running game can misbehave until the
   game is restarted.
4. Fly it. The installer now warns that built files differ from the tested build - expected with your change.

A cockpit control without a function is the easiest start: COCKPIT_CONTROLS.md gives the name of its state, ready to
be read by new logic. The IPACS aircraft SDK and the stock aircraft's configuration files show what each object type
does.

## Changing the model or textures

That needs the whole pipeline in `source/`: Blender with the io_EDM importer, the original DCS model (Grinnelli
Designs, GPL-3), and the IPACS Aircraft Converter (Windows; the author runs it under CrossOver on macOS). See
`source/README.md`. Expect hours of setup; ask in the forum thread first.

## Liveries

See LIVERIES.md: paint on the template, build the livery with the kit's script, and send it in as a 4096 PNG with
its layered source - it is then built into the package at full resolution, with your name in CREDITS.md.

## Reporting a bug

In the forum thread or as a GitHub issue: what you did, what you expected, what happened; your system (Windows /
macOS), the game version and the add-on version (`aircraft/f22/f22_version.txt` in your Aerofly user folder). If the
installer failed, attach `f22_install.log` from your Aerofly user folder. A screenshot or a short video helps most.

## Sending a change

- A pull request on GitHub, or a zip / diff of the changed files in the forum thread. Say what it does and how you
  tested it in the game.
- The public repository is rebuilt from the development sources at each release, so a pull request is not merged as
  it is: its change is taken into the development sources and comes out in the next package, with your name in
  CREDITS.md.

## Rules

- **GPL-3.** Everything here is under the GNU General Public License version 3; what you send in is shared under it
  too.
- **No IPACS files.** Never put stock configuration files, sounds or textures of the game into the package - the
  installer takes them from the player's own game. The release tooling checks every package for them.
- **Only what may be shared.** No files from other add-ons or paid products. Sounds and pictures only under a free
  licence (CC0 preferred), with the source and the author named in CREDITS.md.
- **Real where it is known.** Use published data for the F-22 where it exists; where it does not, say that a number
  is an estimate - in the code and, where players meet it, in GUIDE.md.
- **Comments say why.** A short note on why something is done the way it is, and on what was tried and did not work,
  saves the next person the same hours.
