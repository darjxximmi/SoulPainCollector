Neon Sign Lite 1.0.0 - KATSU UE Tools
Copyright KATSU 2026 All Rights Reserved.

Type text and get a glowing neon sign. Free.
Unreal Engine 5.3 - 5.8, Windows (Win64), C++ source plugin. Uses the engine plugin Procedural Mesh Component (enabled automatically).

QUICK START
1. Enable "Neon Sign Lite" in Edit > Plugins and restart the editor.
2. Place Actors > search "Neon Sign" and drag it into the level. The sign faces +X (its front); put it against a wall.
3. Type the Text (Shift+Enter for a new line), pick a Font, a Color and a Pattern - all at the top of the Details panel.

LETTERING
- Fonts: Sans, Retro, Script (the letters of a word join into one tube) and Bold Outline (traces bold letters).
- Text Height, letter and line spacing, alignment, rounded corners (Lettering), tube radius and the clear glass tube (Tube).

PATTERNS
- Steady: always on.
- Flicker On: sputters for a moment when the sign is turned on, then stays on.
- Blink: on and off (Speed = blinks per second, Blink On Part).
- Broken Letter: one letter flickers, the rest stay on (Broken Letter = which letter, -1 = from the Seed).
- Type On: the letters light one after another (Speed = letters per second, Loop / Hold Time).
- Replay Turn On (button) plays the turn-on again. Turn On At Start plays it when the game starts.

LIGHT
- Cast Light adds a light in front of the sign that colours the wall around it and follows the pattern.

BLUEPRINT
- Turn On, Turn Off, Toggle, Set Text, Set Color, Set Pattern, Replay Turn On, Get Lit Amount.
- Events On Turned On / On Turned Off.

SEQUENCER AND MOVIE RENDER QUEUE
- On, Color, Brightness, Speed and Light Intensity can be keyed (add the sign to a Level Sequence).
- Turning On with a key plays the turn-on. For the same result in every render, set Time Source to Manual and key Manual Time.

NOTES
- Characters: the usual ASCII set (A-Z, a-z, 0-9 and signs). Other characters are skipped.
- The tube mesh is built from the settings and is not stored in the level file (small levels, fast saving).

THE FULL VERSION: NEON TUBE FX
- 34 lettering styles and your own TTF / OTF fonts (also Japanese), neon along any spline, 13 shapes,
  supports, power cables and acrylic backplates, 17 light patterns and a controller for groups of signs.

Manual (PDF): https://drive.google.com/file/d/18j3mEGRek9PW71tjoH-V2Bej8lX5PDNX/view
Support: katsu.ue.tools@gmail.com
Font licenses: Docs/ThirdPartyNotices.txt
