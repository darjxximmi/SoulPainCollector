# Soul Pain Collector: What's Done So Far

Updated Dec 6, 2026 · @AD

## At a glance

Soul Pain Collector has a design doc, six beginner guides, dialogue box art with character portraits, a full set of pixel-art hero animations, and a first playable 2.5D combat loop in your Unreal project. Press Play in **L\_World25D**: the hero auto-shoots the nearest enemy, crystal and shard enemies come in waves and path around obstacles and up ramps to reach him, and there's a health bar and wave counter. It has been played up to wave 4 in a test run.

The game itself: a 2.5D pixel-art mobile shooter for iPhone and Android, "Pokemon meets Diablo" (top-down overworld plus hordes of cosmic enemies). One hero, guns only, a Ship Designer, and a story about heartbreak and violence. The goal is a full app store release.

## Decisions made

| Decision | What we chose | Why |
| --- | --- | --- |
| Engine | **Unreal Engine 5.8**, mobile/scalable project, Lumen and Nanite off | Same skills carry over to Akasha |
| Pixel art tool | **LibreSprite** (not Aseprite) | Free; all guides are written for it |
| Art style | 2D directional sprite hero (front, left, back, right) in a 2.5D world of flat cards, HD-2D style | Replaced the earlier plan of pixelated 3D models |
| Hero skeleton | Meshy character uses Unreal's **Manny** (SK\_Mannequin) skeleton | Lets Unreal's mannequin animations (walk, run, idle) drive it |
| Camera | Orthographic, looking down at 45° (Pitch -45), Ortho Width 1600 | Classic top-down 2.5D look with no perspective warping |
| Sprite scale | 1 pixel = 1 Unreal unit (1 cm); pivot at Bottom Center (the feet) | Keeps every sprite the same size and on the ground |
| Card angle | Cards stand **upright** (Roll 0, Pitch 0, Yaw 90, World rotation) and are stretched **1.414x** taller (Scale Z) | The earlier tilt (X -45, Z 90) made the hero sink into walls and blocks behind him. Upright plus 1.414x looks the same from the camera without clipping |
| Platforms and price | iPhone and Android; paid up front plus paid cosmetics | Your choice from the design talk |
| Game type | **Story-driven**; the waves are one part of the gameplay, used as fights placed in the story | Your decision on Dec 5 |
| Enemy movement | Unreal's **navmesh** (Recast/Detour) with crowd avoidance, re-pathing every 0.25 s | Enemies must follow the hero up ramps and around trees, rocks and walls instead of walking in a straight line |
| Shoot animations | Separate shoot flipbooks (idle, walk, run × 4 directions) swapped in while firing, pivot at the feet like the others | The hero keeps moving and facing correctly while shooting |

## Guides and docs written

All of these are written for a complete beginner, with every click spelled out and pictures of what the Unreal screens should look like.

| Doc | What it covers |
| --- | --- |
| [Game design doc](https://claude.ai/artifact/RiTrVQsouSt7cUXQGRjHnd) | The game's pillars from your Obsidian vault note, plus the decisions above |
| [First playable prototype guide](https://claude.ai/artifact/WE5hrDxBYt1iPcUBZjr9Tp) | 7 parts with 14 drawn Blueprint graphs: BP\_Hero with touch joystick, auto-aim auto-fire bullets, BP\_Crystal enemy that chases and dies, GM\_Prototype wave spawner (5 enemies, +3 per wave, max 40), Android preview. **Part 8** swaps in your Meshy character on the Manny skeleton |
| [4-direction flipbook guide](https://claude.ai/artifact/AryXoHa8suihF2r1wxYcWw) | Importing the hero's walk, run and idle flipbooks and switching them by direction in BP\_Hero's Event Graph (drawn to look like real Unreal nodes) |
| [2D Sprite Hero in a 2.5D World](https://claude.ai/artifact/8kCcHB6QNPH9WjRVb8uUHn) | Started as the "2D textures on 3D models" guide. Now: ortho 45° camera, upright sprite cards with 1.414x scale, BP\_Card with a footprint you bump into, blob shadows, sorting. Switched to LibreSprite with the art steps moved inline. Older 3D-texture sections kept as optional |
| [Story outline](Soul%20Pain%20Collector%20Story.md) | Hero **Damien** ("Soul Pain Collector" is the title Driya gives him), Anka, Greel the illusion-bard deity, the mercenary group **Herox** (with 10 bosses of its own), 15 deities, last deity **Driya** (quasars), dry one-liner humor. Includes 3 acts, a 9-beat prologue (the Betrayal), what's still open, and the build order |
| [Pixel-3D Unreal starter guide](https://claude.ai/artifact/4g188CQ75XeiExkN9GqT73) | 10 parts from the earlier pixelated-3D plan: Top Down template, blockout, M\_Pixelate filter, camera, Blender crystal, Android. Partly replaced by the 2.5D guide |
| [Animated dialogue box guide](https://claude.ai/artifact/B4onzcih9MoBSYwqCbAQbT) | 11 sections, 25 drawn pictures plus a preview GIF: importing the frames, portraits and Jersey 10 font, speaker and line data tables, WBP\_Dialogue with letters that pop, shake and wave, typewriter speed per mood, left/right speaker sides, tap to skip or continue, and BP\_DialogueTrigger to start a conversation |

## Art made

Everything below is in the project's shared files. Paths start from the project files folder.

| Art | Details | Where |
| --- | --- | --- |
| Hero from your photo (first version) | 64x64 sprite: wavy spiky hair, gold glasses, gray crewneck, baggy jeans. v3 has no guns and a front/left/back/right turnaround. Also an anime-style portrait | `hero-sprite/turnaround_v3.png`, `hero-sprite/anime_hero_v1.png` |
| Pixel hero from the Meshy rogue | 67x160 px, 48 colors, amber and cyan rim lights. Front-view walk and run (8 frames each) | `hero-pixel/hero_pixel_4x.png`, `hero-pixel/hero_walk_sheet_4x.png`, `hero-pixel/hero_run_sheet_4x.png` |
| **4-direction hero animations (current)** | Rendered from your Meshy FBX files. Walk (8 fps), run (12 fps) and idle breathing loop (6 fps), each in front, left, back and right: 12 flipbooks, 96 frames | `hero-pixel/4dir/frames/`, sheets and preview GIFs in `hero-pixel/4dir/`, all sheets zipped in `hero-pixel/4dir/hero_sheets_all.zip` |
| World art | Rock floor, metal wall, crystal tree, crystal rock, blob shadow, bullet, muzzle flash sheet, crystal enemy sheet | `world-art/` (T\_Floor\_Rock, T\_Wall\_Metal, T\_Tree\_Crystal, T\_Rock\_Crystal, T\_Shadow, T\_Bullet, T\_MuzzleFlash\_Sheet, T\_Enemy\_Crystal\_Sheet) |
| Meshy 3D character | Rigged rogue plus walking and running animations on the Manny skeleton | Three `Meshy_AI_RiggedAnimeSciFiRogue_...fbx` files at the top of project files |
| **Dialogue box art (Dec 6)** | Bold pixel frames, name plates, portrait frames and next arrows in hero cyan, necromancer purple, deity gold and a plain white set. 12 expression portraits: hero, necromancer and Cosmic Deity, each neutral, angry, smirk and hurt. Jersey 10 pixel font (free license). Animated preview of a full conversation | `dialogue/` (textures\_1x, textures\_3x, fonts, dialogue\_preview.gif). Also copied to your PC in `SoulPainCollector\ArtSource\Dialogue` |

Quick look: `hero-pixel/4dir/hero_walk_4dir_preview.gif`, `hero_run_4dir_preview.gif` and `hero_idle_4dir_preview.gif` show all four directions moving.

## Built in your Unreal project

This was set up directly in **SoulPainCollector** on your PC (`Documents\Solo Mobile Game Project\SoulPainCollector\SoulPainCollector`).

**To see it:** open Unreal, then Content Drawer, then **Maps**, double-click **L\_World25D**, and press **Play**.

- **New level L\_World25D.** Started as a copy of L\_PixelTest, then cleaned out: the old blue blocks, white block and streaky walls are gone. It has a rock floor, 4 metal walls around the edge (MI\_Wall, with a new stripe-free material M\_PixelWorldBox), and the start point sits on the floor.
- **Camera.** The hero's camera is orthographic and looks down at 45°.
- **Hero card.** The hero's flipbook stands upright facing the camera, stretched 1.414x taller, with a soft blob shadow and a capsule of 80 half height and 28 radius. All 96 hero sprites use 1 pixel per unit with the pivot at the feet. The hero's movement logic was not changed.
- **Crystal trees and rocks.** 8 crystal trees (real T\_Tree\_Crystal picture) and 8 crystal rocks, each a **BP\_Card** (in `/Game/Art/Environment`) with a footprint you bump into.
- **Ready but not used yet:** crystal enemy animation, muzzle flash and bullet sprite are imported and waiting. The enemies and bullet currently use simple 3D shapes instead.
- **Safety.** Your original level **L\_PixelTest** is unchanged. A full backup from before the changes is in the folder **Backup\_25D\_2026-12-04** next to the project. The setup scripts are in the project's `Tools` folder.

### Combat (added Dec 5, built through the Unreal MCP)

All combat Blueprints are in `/Game/Prototype/Blueprints/Combat`.

- **Health (BPC\_Health).** A reusable health component with damage, a short invincibility window, and "health changed" and "died" events. Used by the hero and every enemy.
- **Hero (BP\_Hero).** 100 HP. Flashes red when hit. On death he stops shooting, input turns off, and the level reloads after 2 seconds.
- **Auto-fire.** Every 0.3 s the hero targets the nearest enemy within 900 units, faces it, and fires. While shooting, the shoot idle, walk and run flipbooks replace the normal ones.
- **Bullet (BP\_Bullet).** A glowing cyan ball, speed 2000, 25 damage, disappears after 2 seconds.
- **Enemies.** BP\_EnemyBase is the shared parent. It does contact damage every second while touching the hero and dies when its health runs out.
  - **BP\_Crystal:** 50 HP, 10 damage, normal speed.
  - **BP\_Shard:** a fast cone, 20 HP, 5 damage.
- **Pathfinding.** Enemies use the navmesh to chase the hero: up ramps onto the raised centre, around trees, rocks and crystals, and around walls. They steer around each other so they don't jam.
- **Waves (BP\_WaveManager).** Placed in the level with 6 spawn points. Wave 1 has 5 enemies, each wave adds 3 more, up to 40. The next wave starts 3 seconds after the last enemy dies.
- **HUD (WBP\_HUD).** A red health bar at the top left and "WAVE N" at the top centre.
- **Fixes along the way.** BPC\_Health was an Actor instead of a component (fixed). The shoot sprites had their pivot in the middle, which made the hero sink halfway into the floor while shooting (fixed to the feet).
- **Backups.** `Backup_Combat_2026-12-05` (next to the project) has everything from before the combat work, plus `beforeNav` and `MC_Flipbooks_beforePivotFix` from before the later fixes.
- **On-screen joystick.** A one-stick touch interface (**TI\_OneStick** in `/Game/Prototype/Input`) is set as the project's Default Touch Interface. It feeds the gamepad left stick, which IMC\_Hero maps to IA\_Move. *Always Show Touch Interface* and *Use Mouse for Touch* are on, so you can drag it with the mouse in Play on PC.
- **Tested:** a play run reached wave 4 with no errors. Enemies reached the hero on the raised centre, and he took damage and killed them. **Not tested yet:** big late waves (do enemies pile up on one ramp?), the hero dying and the level reloading, and fine-tuning of numbers.

### Dialogue box (in progress, Dec 6)

Assets are in `/Game/UI/Dialogue` (Data, Fonts, Textures, Widgets).

- **WBP\_DialogueBox** has the box, portrait group (background, portrait, flash, frame), name plate, text wrap box, next arrow and a full-screen tap catcher. You built the hierarchy (guide Steps 3–4).
- **Animations (guide Step 5, added by Claude):** Intro (0.25 s, box slides up from 300 and portrait fades in), PortraitIn (0.2 s scale pop 0.8 → 1.06 → 1), ShakeAngry (0.3 s shake of box and portrait plus a red portrait tint), HurtFlash (0.25 s white flash plus a side jolt), Hop (0.3 s portrait hop of 12) and ArrowBob (0.6 s arrow bob of 6). Compiled with no errors and saved.
- **Backup:** `Backup_Dialogue_20261206` (next to the project) has WBP\_DialogueBox from before the animations.
- **Not done yet:** the widget's graph (typewriter, playing these animations, tap to continue) and BP\_DialogueTrigger.

## Not built yet

These don't exist in SoulPainCollector yet:

- **Collecting:** enemies don't drop souls or anything else yet, and there are no upgrades.
- **Game over screen:** death just reloads the level.
- **Enemy art:** enemies and bullets are 3D placeholder shapes, not the pixel crystal enemy, bullet sprite and muzzle flash.
- **Dialogue box:** WBP\_DialogueBox has its layout and animations, but its logic (typewriter, tap to continue) and BP\_DialogueTrigger aren't built yet.
- **Phone build:** nothing has been tested on Android or iPhone.
- **Bigger features:** Ship Designer, ship battles, story, skill trees, gun upgrades, outfits and menus are design ideas only.
- **Code repo:** the Unreal project is on GitHub (main branch). Everything above, including combat and navmesh pathfinding, is in the "Test 1" commit.

## What's next

- [x] Build the bullet, the crystal enemy and the wave spawner.
- [x] Back up the Unreal project to the GitHub repo.
- [x] Name the cast and answer the main story questions (Damien, Herox, Greel, Driya, 15 deities, 10 Herox bosses).
- [ ] Answer what's still open in the story outline (Herox's leader, Anka's fate, which deities get full chapters, the Herox bosses' names).
- [ ] Build the animated dialogue box with the [dialogue guide](https://claude.ai/artifact/B4onzcih9MoBSYwqCbAQbT) (portraits, name plate, typewriter, lines in a data table). The art is already in `ArtSource\Dialogue` on your PC.
- [ ] Turn the wave manager into story encounters (start in a zone, set waves, open the way when cleared).
- [ ] Play for 5 minutes with the editor in focus. Check waves 6–10, fire rate against enemy health, contact damage, and the hero dying.
- [ ] Add soul pickups and infusion with a pain effect (prologue beat P7). Then add upgrades.
- [x] Add an on-screen touch joystick (TI\_OneStick).
- [ ] Check the joystick in Play by dragging it with the mouse. Before a phone build, turn off *Use Mouse for Touch* (and optionally *Always Show Touch Interface*).
- [ ] Commit the joystick setup (DefaultInput.ini and TI\_OneStick) to GitHub.
- [ ] Swap the placeholder enemy and bullet shapes for the pixel art that's already imported.
- [ ] Add a game over screen showing the wave reached.
- [ ] Try a first Android build on your phone (see the prototype guide's last part).
