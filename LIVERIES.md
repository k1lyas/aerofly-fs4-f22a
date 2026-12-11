# Your own F-22A livery

Paint the F-22A your way, fly it in Aerofly FS 4 on your own computer, and when it is finished, send it in: good
liveries go into the next release for everybody, with your name on them.

## What you need

- An image editor that saves PNG at 4096 x 4096 (GIMP, Krita, Photoshop, Paint.NET ...).
- The **Aerofly FS 4 Aircraft Converter** (free, Windows): download it from the
  [Aerofly aircraft SDK page](https://www.aerofly.com/developers/aircraft-sdk/). On macOS and Linux it runs under
  Wine or CrossOver.
- The F-22A installed with `install.bat` / `install.command`.

## The template (folder `livery_kit/template/`)

- `f22_livery_base.png` - the skin as the aircraft wears it, 4096 x 4096. Paint over it.
- `f22_livery_guide.png` - a transparent layer to put on top while you paint: every area named (LEFT WING TOP,
  RIGHT FIN OUTER, NOSE ...). **Red hatching:** these texels show on two surfaces (the left and the right side, a
  fin's outer and inner skin ...), so text or numbers there read mirrored on one of them. Hide the guide before you
  save.
- `f22_livery_preview.png` - both together, small, to look at.

Tips:
- Paint on your own layers and keep the base's panel lines and grime (for example a paint layer set to Multiply or
  Overlay over the base).
- Only the colour changes. Gloss, metal and the panel relief stay the add-on's.
- The formation lights are lit panels of their own: no need to paint the strips.
- Save as PNG, 8 bits per channel (normal 24 or 32 bit), exactly 4096 x 4096.
- 4096 is the most the game loads. You may work at 8192 in your editor (cleaner small lettering) and save a
  4096 copy for the game.

## Put it in the game

1. Close Aerofly FS 4.
2. Windows: drag your PNG onto `make_livery.bat` (or double click it and answer its two questions). macOS / Linux:
   `./make_livery.command "My Squadron" my_skin.png` in a terminal.
3. The name is what the livery list shows: up to 16 characters.
4. The converter opens: press **Convert**, wait until it says **all done**, close its window. The livery is copied
   into the game by itself.
   - Converter not found: install it, or start it yourself on the folder `livery_kit/work/f22` and afterwards run
     `make_livery.bat "My Squadron" --install`.
   - macOS / Linux: the script prints the folder to give the converter under Wine / CrossOver, then run
     `./make_livery.command "My Squadron" --install`.
5. Start the game and pick your livery in the F-22A's livery list. Its picture in the list is the same for every
   custom livery (CUSTOM LIVERY).

Change the picture and run it again: the livery is replaced. Remove one with
`make_livery.bat --remove my_squadron` (the folder name: lower case, `_` for spaces). Installing a new version of the
add-on keeps your liveries.

The converter makes a livery built this way 2048 x 2048. Paint at 4096 all the same: liveries sent in are built with
the aircraft at the full 4096.

## Send it in

When you are happy with it, post in the forum thread (https://www.aerofly.com/community/forum/index.php?thread/30495-f-22a-raptor-for-aerofly-fs4-work-in-progress-videos-updates-feedback-welcome/) or open an issue at https://github.com/k1lyas/aerofly-fs4-f22a with:

- the PNG, 4096 x 4096;
- your source file with its layers (PSD, KRA, XCF ...);
- the name for the list, and how you want to be credited.

The base skin comes from the GPL-3 F-22A model by Grinnelli Designs, so a livery painted on it is shared under the
same licence: it goes into the free package with your credit in CREDITS.md.
