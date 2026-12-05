# Soul Pain Collector: What's Done So Far

Dec 5, 2026 · @AD

## At a glance

Soul Pain Collector has a design doc, five beginner guides, a full set of pixel-art hero animations, and a first 2.5D test level running in your Unreal project. You can press Play in **L\_World25D** and walk the hero around a crystal world. There is no combat yet: no enemies, bullets or spawner exist in the SoulPainCollector project.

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

## Guides and docs written

All of these are written for a complete beginner, with every click spelled out and pictures of what the Unreal screens should look like.

| Doc | What it covers |
| --- | --- |
| [Game design doc](https://claude.ai/artifact/RiTrVQsouSt7cUXQGRjHnd) | The game's pillars from your Obsidian vault note, plus the decisions above |
| [First playable prototype guide](https://claude.ai/artifact/WE5hrDxBYt1iPcUBZjr9Tp) | 7 parts with 14 drawn Blueprint graphs: BP\_Hero with touch joystick, auto-aim auto-fire bullets, BP\_Crystal enemy that chases and dies, GM\_Prototype wave spawner (5 enemies, +3 per wave, max 40), Android preview. **Part 8** swaps in your Meshy character on the Manny skeleton |
| [4-direction flipbook guide](https://claude.ai/artifact/AryXoHa8suihF2r1wxYcWw) | Importing the hero's walk, run and idle flipbooks and switching them by direction in BP\_Hero's Event Graph (drawn to look like real Unreal nodes) |
| [2D Sprite Hero in a 2.5D World](https://claude.ai/artifact/8kCcHB6QNPH9WjRVb8uUHn) | Started as the "2D textures on 3D models" guide. Now: ortho 45° camera, upright sprite cards with 1.414x scale, BP\_Card with a footprint you bump into, blob shadows, sorting. Switched to LibreSprite with the art steps moved inline. Older 3D-texture sections kept as optional |
| [Pixel-3D Unreal starter guide](https://claude.ai/artifact/4g188CQ75XeiExkN9GqT73) | 10 parts from the earlier pixelated-3D plan: Top Down template, blockout, M\_Pixelate filter, camera, Blender crystal, Android. Partly replaced by the 2.5D guide |

## Art made

Everything below is in the project's shared files. Paths start from the project files folder.

| Art | Details | Where |
| --- | --- | --- |
| Hero from your photo (first version) | 64x64 sprite: wavy spiky hair, gold glasses, gray crewneck, baggy jeans. v3 has no guns and a front/left/back/right turnaround. Also an anime-style portrait | `hero-sprite/turnaround_v3.png`, `hero-sprite/anime_hero_v1.png` |
| Pixel hero from the Meshy rogue | 67x160 px, 48 colors, amber and cyan rim lights. Front-view walk and run (8 frames each) | `hero-pixel/hero_pixel_4x.png`, `hero-pixel/hero_walk_sheet_4x.png`, `hero-pixel/hero_run_sheet_4x.png` |
| **4-direction hero animations (current)** | Rendered from your Meshy FBX files. Walk (8 fps), run (12 fps) and idle breathing loop (6 fps), each in front, left, back and right: 12 flipbooks, 96 frames | `hero-pixel/4dir/frames/`, sheets and preview GIFs in `hero-pixel/4dir/`, all sheets zipped in `hero-pixel/4dir/hero_sheets_all.zip` |
| World art | Rock floor, metal wall, crystal tree, crystal rock, blob shadow, bullet, muzzle flash sheet, crystal enemy sheet | `world-art/` (T\_Floor\_Rock, T\_Wall\_Metal, T\_Tree\_Crystal, T\_Rock\_Crystal, T\_Shadow, T\_Bullet, T\_MuzzleFlash\_Sheet, T\_Enemy\_Crystal\_Sheet) |
| Meshy 3D character | Rigged rogue plus walking and running animations on the Manny skeleton | Three `Meshy_AI_RiggedAnimeSciFiRogue_...fbx` files at the top of project files |

Quick look: `hero-pixel/4dir/hero_walk_4dir_preview.gif`, `hero_run_4dir_preview.gif` and `hero_idle_4dir_preview.gif` show all four directions moving.

## Built in your Unreal project

This was set up directly in **SoulPainCollector** on your PC (`Documents\Solo Mobile Game Project\SoulPainCollector\SoulPainCollector`).

**To see it:** open Unreal, then Content Drawer, then **Maps**, double-click **L\_World25D**, and press **Play**.

- **New level L\_World25D.** Started as a copy of L\_PixelTest, then cleaned out: the old blue blocks, white block and streaky walls are gone. It has a rock floor, 4 metal walls around the edge (MI\_Wall, with a new stripe-free material M\_PixelWorldBox), and the start point sits on the floor.
- **Camera.** The hero's camera is orthographic and looks down at 45°.
- **Hero card.** The hero's flipbook stands upright facing the camera, stretched 1.414x taller, with a soft blob shadow and a capsule of 80 half height and 28 radius. All 96 hero sprites use 1 pixel per unit with the pivot at the feet. The hero's movement logic was not changed.
- **Crystal trees and rocks.** 8 crystal trees (real T\_Tree\_Crystal picture) and 8 crystal rocks, each a **BP\_Card** (in `/Game/Art/Environment`) with a footprint you bump into.
- **Ready but not used yet:** crystal enemy animation, muzzle flash and bullet sprite are imported and waiting.
- **Safety.** Your original level **L\_PixelTest** is unchanged. A full backup from before the changes is in the folder **Backup\_25D\_2026-12-04** next to the project. The setup scripts are in the project's `Tools` folder.

The last round of changes (upright cards, cleanup, real trees) hasn't been watched in Play yet, so give it a check.

## Not built yet

The prototype guide explains how to build these, but they don't exist in SoulPainCollector yet:

- **Enemy** (BP\_Crystal): chases the hero, takes damage, dies.
- **Bullets** (BP\_Bullet): auto-aim and auto-fire from the hero.
- **Spawner** (wave logic in GM\_Prototype): 5 enemies, then 3 more each wave, up to 40.
- **Phone build:** nothing has been tested on Android or iPhone.
- **Bigger features:** Ship Designer, ship battles, story, skill trees, gun upgrades, outfits and menus are design ideas only.
- **Code repo:** the GitHub repo has only a README; the Unreal project isn't in it.

## What's next

- [ ] Press Play in L\_World25D and check the hero, walls and trees look right (send a screenshot if not).
- [ ] Build the bullet, using the imported bullet sprite and muzzle flash (see the prototype guide).
- [ ] Build the crystal enemy as a sprite card, using the crystal enemy animation (see the prototype guide).
- [ ] Add the wave spawner (see the prototype guide).
- [ ] Try a first Android build on your phone (see the prototype guide's last part).
- [ ] Back up the Unreal project to the GitHub repo, so work is never lost.
