"""The donor's physics the F-22 was tested with, kept when the game's F/A-18 changes (2026-12-18).

make_f22.py builds the F-22 from the player's own stock F/A-18 (f18.tmd). Its logic (laws, screens, sounds) is what the
mod borrows; its physical numbers are not the F-22's to change: an update of the game reworked the F/A-18's main gear
(Aerofly FS 4 4.10.1.1, 2026-12-18) - the gear cylinders' K / D and the oleo dampers' forces, damping and attach points
(the old left damper sat on the right side and the right on the left; the update swapped them back). The F-22's gear,
its ground plane (ground_f22), the nose held on the ground and the touchdown checks were set up on the old values, and
a new install would have rebuilt it on the new ones without a word. So these fields are set back to the values every
F-22 release so far was tested with, right after the donor is read - all the F-22's own computation runs as before.

A field the donor no longer has, or an object gone, stops the build: the generator must not run on a donor it does not
know (the installer then asks the player to report it). tools/check_game_update.py lists what a game update changed.
"""

# donor object -> {field: value} (the F/A-18 of Aerofly FS 4 up to 4.10.0, as the F-22 1.0 was tested with)
PIN = {
    'LeftGearCyclinder': {'K': '50000000.0', 'D': '500000.0'},
    'RightGearCyclinder': {'K': '50000000.0', 'D': '500000.0'},
    'LeftGearDamper': {'R0': ' 0.1 -0.847 -0.803 ', 'R1': ' -0.251 -0.923 -1.307 ',
                       'ForceCompressed': ' 1200000.0', 'DampingCompressed': ' 1800000.0',
                       'ForceExtended': ' 4000.0', 'DampingExtended': ' 200000.0'},
    'RightGearDamper': {'R0': ' 0.1 0.847 -0.803 ', 'R1': ' -0.251 0.923 -1.307 ',
                        'ForceCompressed': ' 1200000.0', 'DampingCompressed': ' 1800000.0',
                        'ForceExtended': ' 4000.0', 'DampingExtended': ' 200000.0'},
}


def apply(dyn):
    """Set the pinned fields on the donor's dynamics objects; returns the fields that differed (name.field)."""
    objs = {o.name: o for o in dyn.children}
    changed = []
    for name, fields in PIN.items():
        o = objs.get(name)
        if o is None:
            raise SystemExit('donor pin: the F/A-18 has no %s any more - the game changed it; see donor_pin_f22.py' % name)
        for f, v in fields.items():
            node = o.find(f)
            if node is None:
                raise SystemExit('donor pin: %s has no field %s any more - see donor_pin_f22.py' % (name, f))
            if node.value.split() != v.split():
                changed.append('%s.%s' % (name, f))
                node.value = v
    if changed:
        print('donor pin: %d field(s) of this F/A-18 differ from the tested one, kept as tested: %s'
              % (len(changed), ', '.join(changed)))
    return changed
