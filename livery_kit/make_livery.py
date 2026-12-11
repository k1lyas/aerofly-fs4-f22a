"""Your own F-22A livery in Aerofly FS 4 (see LIVERIES.md beside install.py).

    make_livery.bat  "My Squadron"  my_skin.png        Windows (or drag the PNG onto make_livery.bat)
    ./make_livery.command  "My Squadron"  my_skin.png  macOS / Linux (the converter itself runs under Wine / CrossOver)

1. checks your picture: a PNG, 4096 x 4096, painted on the template (template/f22_livery_base.png)
2. prepares the converter's folder: livery_kit/work/f22 with your livery in it
3. Windows: starts the Aerofly FS 4 Aircraft Converter (free, aerofly.com) on it - press Convert, close it when it
   says "all done"; then copies the finished livery into the game
   elsewhere: tells you how to run the converter, then run again with --install

    make_livery ... --install           copy the finished livery into the game (after converting by hand)
    make_livery --remove my_squadron    take one of your liveries out of the game again
    make_livery --converter "<path to aerofly_fs_4_aircraft_converter.exe>" ...   if it is not found by itself

The converter turns a livery made this way into a 2048 x 2048 texture (it can only make 4096 when it builds the whole
aircraft). Paint at 4096 all the same: liveries sent to UkrAF go into the release at full 4096.
"""
import argparse
import os
import re
import shutil
import struct
import subprocess
import sys

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, ROOT)
import install as I                                  # noqa: E402  (the package installer: folders, messages)

WORK = os.path.join(KIT, 'work')
MODEL = os.path.join(WORK, 'f22')
OUT = os.path.join(WORK, 'out', 'aircraft', 'f22')
TEXTURE = 'f_22a_default_color'
SIZE = 4096
MAX_NAME = 16                                        # longer names do not fit the aircraft menu's box
CONVERTER_URL = 'https://www.aerofly.com/developers/aircraft-sdk/'
RUN = 'make_livery.bat' if os.name == 'nt' else './make_livery.command'


def folder_of(name):
    f = re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')
    return f or 'my_livery'


def ours():
    """The liveries the package carries (they must not be replaced)."""
    pkg = os.path.join(ROOT, 'aircraft', 'f22')
    return {d for d in os.listdir(pkg) if os.path.isfile(os.path.join(pkg, d, 'option.tmc'))} if os.path.isdir(pkg) else set()


def check_png(path):
    if not os.path.isfile(path):
        I.stop('the picture "%s" was not found' % path)
    with open(path, 'rb') as fh:
        head = fh.read(33)
    if head[:8] != b'\x89PNG\r\n\x1a\n' or head[12:16] != b'IHDR':
        I.stop('"%s" is not a PNG picture - save your livery as PNG' % path)
    w, h, depth, colour = struct.unpack('>IIBB', head[16:26])
    if (w, h) != (SIZE, SIZE):
        I.stop('the picture is %d x %d - it must be %d x %d, painted on template/f22_livery_base.png' % (w, h, SIZE, SIZE))
    if depth != 8 or colour not in (2, 6):
        I.stop('the picture must be 8 bits per channel, RGB or RGBA (save it as a normal 24 / 32 bit PNG)')


def win(path):
    """The path as the converter reads it (Windows; under Wine the Mac / Linux disk is drive Z:)."""
    return path if os.name == 'nt' else 'Z:' + path.replace('/', '\\')


def prepare(name, folder, png):
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(os.path.join(MODEL, folder))
    os.makedirs(os.path.dirname(OUT))
    with open(os.path.join(WORK, 'config.tmc'), 'w', encoding='utf-8', newline='\n') as fh:
        out = win(os.path.join(WORK, 'out')) + '\\'
        fh.write('<[file][][]\n    <[convert_aircraft_settings][][]\n'
                 '        <[string8][UserFolder][%s]>\n        <[string8][DesktopFolder][%s]>\n    >\n>\n' % (out, out))
    # (the livery only: no model, no aircraft textures - the converter makes the livery folder from this alone)
    with open(os.path.join(MODEL, 'model.tmc'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('<[file][][]\n    <[convert_model_settings][][]\n        <[float64][BumpMapScaling][1]>\n'
                 '        <[list_convert_target_settings][Targets][]\n'
                 '            <[convert_target_settings][element][0]\n'
                 '                <[string8][Target][Desktop]>\n'
                 '                <[list_string8][Repaints][ %s ]>\n'
                 '                <[list_convert_texture_settings][FileOptions][]\n'
                 '                    <[convert_texture_settings][element][0]\n'
                 '                        <[int32][MaxTextureSize][%d]>\n'
                 '                        <[float64][BumpMapScaling][1.0]>\n'
                 '                        <[list_string8][Files][ %s preview_f22 ]>\n'
                 '                    >\n                >\n            >\n        >\n    >\n>\n' % (folder, SIZE, TEXTURE))
    shutil.copy2(os.path.join(KIT, 'kit', 'option.tmc'), os.path.join(MODEL, 'option.tmc'))
    with open(os.path.join(MODEL, folder, 'option.tmc'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('<[file][][]\n  <[object][][]\n    <[string8][Description][%s]>\n    <[string8][Type][repaint]>\n'
                 '  >\n>\n' % name)
    shutil.copy2(png, os.path.join(MODEL, folder, TEXTURE + '.png'))
    shutil.copy2(os.path.join(KIT, 'kit', 'preview_f22.tif'), os.path.join(MODEL, folder, 'preview_f22.tif'))


def find_converter(arg):
    if arg:
        if not os.path.isfile(arg):
            I.stop('the converter "%s" was not found' % arg)
        return arg
    if os.name != 'nt':
        return None
    rel = os.path.join('Aerofly FS 4 Aircraft Converter', 'bin64', 'aerofly_fs_4_aircraft_converter.exe')
    for base in (os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs'), os.environ.get('ProgramFiles', ''),
                 os.environ.get('ProgramFiles(x86)', '')):
        p = os.path.join(base, rel)
        if base and os.path.isfile(p):
            return p
    return None


def user_aircraft():
    game = I.find_game(None) if sys.platform.startswith('linux') else ''
    target = os.path.join(I.find_user(None, game), 'aircraft', 'f22')
    if not os.path.isdir(target):
        I.stop('the F-22 is not installed (%s) - run the installer first' % target)
    return target


def install(folder):
    src = os.path.join(OUT, folder)
    if not os.path.isfile(os.path.join(src, TEXTURE + '.ttx')):
        I.stop('no converted livery in %s - convert first (the converter has to say "all done")' % src)
    if I.game_running():
        I.stop('Aerofly FS 4 is running - close it and run again with --install')
    dest = os.path.join(user_aircraft(), folder)
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns('preview_f22.*'))   # (the game reads preview / preview_small)
    I.say('\nINSTALLED: %s\nStart Aerofly FS 4 and pick it in the F-22A\'s livery list.' % dest)


def main():
    ap = argparse.ArgumentParser(description='Your own F-22A livery in Aerofly FS 4 (see LIVERIES.md)')
    ap.add_argument('name', nargs='?', help='the name in the livery list (up to %d characters)' % MAX_NAME)
    ap.add_argument('png', nargs='?', help='your painted texture: PNG, 4096 x 4096')
    ap.add_argument('--install', action='store_true', help='copy the converted livery into the game')
    ap.add_argument('--remove', metavar='FOLDER', help='take one of your liveries out of the game')
    ap.add_argument('--converter', help='path to aerofly_fs_4_aircraft_converter.exe')
    a = ap.parse_args()
    if a.remove:
        if a.remove in ours():
            I.stop('"%s" comes with the add-on - it is not one of yours' % a.remove)
        if I.game_running():
            I.stop('Aerofly FS 4 is running - close it and run again')
        dest = os.path.join(user_aircraft(), a.remove)
        if not os.path.isfile(os.path.join(dest, 'option.tmc')):
            I.stop('there is no livery "%s" in %s' % (a.remove, os.path.dirname(dest)))
        shutil.rmtree(dest)
        I.say('removed: %s' % dest)
        return
    if not a.name and os.path.isdir(OUT) and a.install:
        done = sorted(os.listdir(OUT))
        if len(done) == 1:
            return install(done[0])
    if not a.name:
        a.name = input('Name of your livery in the list (up to %d characters): ' % MAX_NAME).strip()
    if a.png is None and not a.install:
        a.png = input('Your PNG (drag it into this window, then Enter): ').strip().strip('"\'')
    if not a.name or len(a.name) > MAX_NAME:
        I.stop('the name must have 1 to %d characters (it is shown in the aircraft menu)' % MAX_NAME)
    folder = folder_of(a.name)
    if folder in ours():
        I.stop('"%s" is the folder of a livery that comes with the add-on - pick another name' % folder)
    if a.install:
        return install(folder)
    check_png(a.png)
    prepare(a.name, folder, a.png)
    I.say('prepared: %s  (livery folder "%s")' % (MODEL, folder))
    conv = find_converter(a.converter)
    if conv:
        I.say('\nThe Aerofly FS 4 Aircraft Converter opens now: press Convert, wait for "all done", close its window.')
        subprocess.run([conv, "dir='%s'" % os.path.dirname(os.path.dirname(conv)), "model='%s'" % win(MODEL)])
        return install(folder)
    if os.name == 'nt':
        I.say('\nThe Aerofly FS 4 Aircraft Converter was not found. Install it (free) from\n  %s\n'
              'then run this again - or start it on the folder\n  %s\nyourself and afterwards run:\n  %s "%s" --install'
              % (CONVERTER_URL, MODEL, RUN, a.name))
    else:
        I.say('\nThe converter is a Windows program. Under Wine / CrossOver start it with the folder\n  model=\'%s\'\n'
              'press Convert, wait for "all done", close it, then run:\n  %s "%s" --install' % (win(MODEL), RUN, a.name))


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        I.say('\ncancelled')
