# Soul Pain Collector: What's Done So Far

Updated Dec 11, 2026 · @AD

## At a glance

Soul Pain Collector has a design doc, six beginner guides, dialogue box art with character portraits, a full set of pixel-art hero animations, and a first playable 2.5D combat loop in your Unreal project. Press Play in **L\_World25D**: the hero auto-shoots the nearest enemy, crystal and shard enemies come in waves and path around obstacles and up ramps to reach him, and there's a health bar and wave counter. It has been played up to wave 4 in a test run.

**New on Dec 10:** only 5 waves play now, and then the **Cosmic Deity boss** walks in. It walks (never runs), telegraphs each attack with a magic circle, and cycles through 5 ranged patterns: single aimed shots, a fan, a ring, a spiral and homing seekers. Below half health it gets faster and meaner. It was playtested in the editor from wave start to boss death.

**New on Dec 11:** a new level, **L\_GreelTown**, built from your concept-art map. It is a 900 m night road (about 90 s to walk) from a neon wild-west town, past 3 red combat circles, through a crystal forest, to a gothic cathedral where the Cosmic Deity boss waits. Scene 1 plays at the start, scene 2 after circle 3, scene 3 at the cathedral and scene 4 after the boss.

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
- **Waves (BP\_WaveManager).** Placed in the level with 6 spawn points. Wave 1 has 5 enemies, each wave adds 3 more, up to 40. The next wave starts 3 seconds after the last enemy dies. Since Dec 10 only 5 waves play (MaxWaves, which you can change on the WaveManager in the level); after wave 5 the Cosmic Deity boss appears instead of wave 6.
- **HUD (WBP\_HUD).** A red health bar at the top left and "WAVE N" at the top centre.
- **Fixes along the way.** BPC\_Health was an Actor instead of a component (fixed). The shoot sprites had their pivot in the middle, which made the hero sink halfway into the floor while shooting (fixed to the feet).
- **Backups.** `Backup_Combat_2026-12-05` (next to the project) has everything from before the combat work, plus `beforeNav` and `MC_Flipbooks_beforePivotFix` from before the later fixes.
- **On-screen joystick.** A one-stick touch interface (**TI\_OneStick** in `/Game/Prototype/Input`) is set as the project's Default Touch Interface. It feeds the gamepad left stick, which IMC\_Hero maps to IA\_Move. *Always Show Touch Interface* and *Use Mouse for Touch* are on, so you can drag it with the mouse in Play on PC.
- **Tested:** a play run reached wave 4 with no errors. Enemies reached the hero on the raised centre, and he took damage and killed them. **Not tested yet:** big late waves (do enemies pile up on one ramp?), the hero dying and the level reloading, and fine-tuning of numbers.

### Boss fight: the Cosmic Deity (added Dec 10, built through the Unreal MCP)

The boss Blueprints are in `/Game/Prototype/Blueprints/Combat/Boss`. The art is in `/Game/Art/Boss/CosmicDeity`.

- **Art.** Your Cosmic Deity pixel sheets (idle, walk and cast, each in front, left, back and right) became 12 flipbooks with 96 sprites, pixel-sharp, pivot at the feet. Source sheets are in `ArtSource\Characters\CosmicDeity`. The run sheets were left out on purpose, because the deity only walks.
- **Boss (BP\_CosmicDeityBoss).** 1200 HP (lowered from 3000 after your first play), uses BPC\_Health and the Enemy tag, so the hero's auto-fire targets it. It walks at 140 speed to keep about 550 units from the hero and strafes around him between attacks. It faces where it walks, or the hero when standing, and plays the cast animation while attacking. It flashes red when hit.
- **Attack rhythm.** Each attack starts with a magic circle under the boss and a purple glow for 0.75 s (the telegraph), then a burst, then a 1.7 s rest. The order is fixed: aimed shot, fan, ring, seeker, spiral, fan, aimed shot, ring, then it repeats.
- **Phase 2.** Below 50% health a burst of magic plays, it walks faster (190), shoots 25% faster, telegraphs in 0.45 s, rests only 1 s, and the spiral gets a 4th arm.
- **Death.** It stops, all its orbs vanish, a magic burst plays, and it disappears after 1.2 s. The screen shows "THE COSMIC DEITY HAS FALLEN".
- **Orbs (BP\_DeityOrb).** Magenta energy balls, 10 damage to the hero, pass through walls, gone after 5 s. Seekers are bigger gold orbs that curve toward the hero.
- **Dialogue.** The boss waits while a dialogue box is open, just like the waves. The dialogue box itself was not changed.
- **Backup.** `Backup_Boss_2026-12-10` (next to the project) has everything from before the boss work.
- **Tested:** wave 1 to boss spawn, every pattern firing, orbs hurting the hero, the hero hurting the boss, phase 2 and the death, with no Blueprint errors. **Not tested yet:** how it feels with you playing and dodging, and whether 1200 HP feels right.

| Pattern | Kind | What it does |
| --- | --- | --- |
| Aimed shot | Single | 3 fast orbs, one after another, straight at the hero |
| Fan | Multi | 3 waves of 7 orbs in a 72° cone, each wave shifted so the gaps move |
| Ring | Multi | 3 rings of 16 orbs in every direction, each ring turned half a step |
| Spiral | Multi | 3 arms (4 in phase 2) that rotate as they fire, 30 shots |
| Seeker | Single | 2 slow gold orbs that home in on the hero |

### Story scenes during the fight (added Dec 10, built through the Unreal MCP)

The four prologue scenes (`/Game/UI/Dialogue/Data/DT_Prologue_Scene1`–`4`) now play at set points in **L\_World25D**:

| Scene | When it plays | Started by |
| --- | --- | --- |
| Scene 1 | When the level starts (as before) | **Trig\_Scene1**, Play On Start |
| Scene 2 | When wave 3 is cleared | **Trig\_Scene2**, from BP\_WaveManager |
| Scene 3 | When wave 5 (the last wave) is cleared, right before the boss walks in | **Trig\_Scene3**, from BP\_WaveManager |
| Scene 4 | When the boss dies **or** when the hero loses the boss fight | **Trig\_Scene4**, from BP\_WaveManager |

- **New triggers.** Trig\_Scene2, Trig\_Scene3 and Trig\_Scene4 are BP\_DialogueTrigger\_NEW actors placed above the arena. Play On Start is off and their trigger box doesn't react to the hero, so only the wave manager starts them. BP\_DialogueTrigger\_NEW itself was not changed.
- **BP\_WaveManager.** New instance-editable settings: Scene2Trigger, Scene3Trigger, Scene4Trigger and Scene2AfterWave (3). When a wave is cleared, CheckStoryScene plays scene 2 after wave 3, or scene 3 after the last wave. The next wave, or the boss, waits until the dialogue is closed. When the boss dies, BossDefeated plays scene 4.
- **Losing to the boss.** When the boss spawns, the wave manager sets the hero's health component to "defer death". If the hero's HP then hits 0, the hero doesn't die and reload. The health component sends a new **OnDefeated** event instead, and scene 4 plays. BP\_Hero was not changed.
- **After scene 4.** If the hero lost, the level reloads so you can try again. If the boss was beaten, "PROLOGUE COMPLETE" shows. This is a placeholder until we know what comes next.
- **BPC\_Health.** New: a bDeferDeath setting (off by default, so every other enemy and the hero during the waves die as before) and the OnDefeated dispatcher.
- **Backup.** `SoulPainCollector\Backup_Scenes_2026-12-10` has BP\_WaveManager, BPC\_Health and the level from before this work.
- **Tested in Play:** scene 2 after a cleared wave, scene 3 after the last wave, and scene 4 when the hero lost to the boss (no reload behind it). For the tests the wave numbers were set lower and the start dialogue was skipped; all of that was set back afterwards. **Not tested:** scene 4 after beating the boss (it uses the same path), and the full run with the real wave numbers while you click through the dialogue.

### Crystal ranged enemy sprites (Dec 11)

- Rendered from your Meshy Crystal Monster FBX files (Slow Orc Walk and mage spell cast) with the same Blender + pixel pipeline as the hero and the Deity: 1 render pixel = same density, k-means palette, dark outline, amber/cyan rim light.
- **Walk** (8 fps), **cast** (10 fps) and **idle breathing** (6 fps, made from the cast's first pose), each in front, left, back and right: 12 sheets, 96 frames. The cast is turned so the body always faces its direction (the source animation starts side-on). The projectile should leave on cast frame 6 of 8.
- Files: `ArtSource\Characters\CrystalMage` (sheets, frames, preview GIFs, `crystalmage_all.zip`). About 158 px tall, a bit over half the Deity.
- **In Unreal (Dec 11):** art in `/Game/Art/Enemies/CrystalMage/{Idle,Walk,Cast}` (12 flipbooks, pixel-sharp, pivot at feet). **BP\_CrystalMage** (`/Game/Prototype/Blueprints/Combat`, child of BP\_EnemyBase so it has the Enemy tag, health and death) keeps about 550 units from the MC, backs off if you get close, strafes around you, and every 2.2 to 2.8 s stops, plays the cast and fires **BP\_CrystalBolt** on cast frame 6 (cyan orb, 10 damage, speed 480, ice-crystal cast sound, crystal hit sound). Sprite shown at 0.8 scale.
- **Waves:** BP\_GreelEncounter now has **MageChance** (0.4, instance editable), so about 2 in 5 enemies in every Greel Town wave are mages; the rest are still crystals and shards. L\_World25D's waves are unchanged. Tested in Play: mages spawned in wave 5 and fired bolts with no errors.

### Sound effects (Dec 11)

- **Packs added by you:** Sci-Fi Shots Pack2 (`/Game/Sci-Fi_Shots_Pack2_Game_Of_Weapons`) and Free Modular Magic SFX (`/Game/FreeModularMagicSFX`).
- **MC gunshot:** BP\_Bullet BeginPlay plays `SciFi_Shot_P2__64__Cue` (volume 0.35, pitch 0.9 to 1.1 so rapid fire doesn't sound identical).
- **Boss shots:** BP\_CosmicDeityBoss FireShot plays `SW_MagicCast_Projectile1_1` once per volley (volume 0.8). BP\_DeityOrb plays `SW_MagicImpact_Crystal_1` when an orb hits the hero (volume 0.9).
- To swap a sound, change the Sound pin on the Play Sound 2D node in those spots. Backup: `Backup_Sounds_2026-12-11`. Played in Play with no errors; the sounds were picked by type, not by ear.

### Greel Town level (Dec 11)

- **Level:** `/Game/Maps/L_GreelTown`. Same camera, hero and dialogue setup as L\_World25D. About 2,590 actors in folders under `GreelTown` (Town, Circles, Market, Forest, Cathedral, Backdrop, Lights, Billboards, Signs, Collision, Gameplay).
- **Walkable area:** only the road and the red circles. 497 hidden walls (folder `GreelTown/Collision`) keep the player on them. The navmesh covers the whole route.
- **Look:** night lighting (blue moon light, purple sky light and fog, bloom), glowing road dashes, two neon **GREEL TOWN** signs (pink and cyan) and two flickering billboards. The billboards use the Cosmic Deity portraits for now: swap the texture in `MI_GT_Billboard_A/_B` when Greel's portrait exists.
- **New Blueprints** in `/Game/Prototype/Blueprints/GreelTown`: **BP\_GreelEncounter** (one per circle; closes the gates when you step in, runs 4 waves of 3 to 6 crystal or shard enemies, then opens the gates and can start a scene) and **BP\_GreelBossArena** (closes the cathedral gate, plays scene 3, spawns the boss, plays scene 4, reloads the level if you lose).
- **Waves (changed Dec 11):** 5 waves in all, counted 1 to 5 on the HUD across the map. Circle 1 = wave 1, circle 2 = wave 2, circle 3 = waves 3 and 4 (then scene 2), cathedral = wave 5, then scene 3, then the boss. Each circle's `Wave` (start number) and `NumWaves` (end number) are set on the placed actor. A hidden **WaveCounter** (`BP_GreelWaveCounter`, a child of BP\_WaveManager with its wave logic turned off) feeds the HUD. The boss arena's `PreWave` points at **Encounter\_Cathedral**, so the boss waits until wave 5 is cleared. Tested in Play: circle 3 ran waves 3 and 4, the cathedral ran wave 5 and then the boss came. Backup: `Backup_Waves_2026-12-11`.
- **Harder fights (changed Dec 11):** each wave has 10 more enemies than before: 13, 14, 15, 16 and 16 (`BaseCount` 13, `MaxPerWave` 16). Wave enemies have 100 health (`EnemyHealth` on each circle) and the boss has 3000 (`BossHealth` on BossArena). Both are set when they spawn, so L\_World25D is not changed. Scene 3 now plays after wave 5 is cleared, then the boss comes. Tested in Play: wave 5, then scene 3, then the boss with 3000 health. With 16 enemies the hero died when standing still, so this may need tuning. Backup: `Backup_Health_2026-12-11`.
- **Title card (Dec 11):** after scene 4, win or lose, **WBP\_TitleCard** (`/Game/UI/TitleCard`) fades in over about 2 seconds. It shows "SOUL PAIN COLLECTOR" in pink pixel letters (the dialogue font, Jersey) on a dark purple screen, the hero's controls are switched off and the game pauses behind it (so the boss stops firing). Losing no longer reloads the level. Tested in Play by firing the end event directly (not by beating the boss).
- **Materials and meshes:** `/Game/GreelTown/Materials` and `/Game/GreelTown/Meshes`.
- **Tested in Play:** scene 1 at the start; circle 1 ran all 4 waves and opened; the boss spawned at the cathedral. **Not tested:** a full run from start to scene 4 with you clicking through the dialogue.
- **Backup:** `Backup_GreelTown_2026-12-10` next to the project.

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
- **Dialogue box:** you finished it and it works (Dec 10); the boss work did not touch it.
- **Phone build:** nothing has been tested on Android or iPhone.
- **Bigger features:** Ship Designer, ship battles, story, skill trees, gun upgrades, outfits and menus are design ideas only.
- **Code repo:** the Unreal project is on GitHub (main branch). Everything above, including combat and navmesh pathfinding, is in the "Test 1" commit.

## What's next

- [x] Build the bullet, the crystal enemy and the wave spawner.
- [x] Back up the Unreal project to the GitHub repo.
- [x] Name the cast and answer the main story questions (Damien, Herox, Greel, Driya, 15 deities, 10 Herox bosses).
- [ ] Answer what's still open in the story outline (Herox's leader, Anka's fate, which deities get full chapters, the Herox bosses' names).
- [x] Build the animated dialogue box with the [dialogue guide](https://claude.ai/artifact/B4onzcih9MoBSYwqCbAQbT) (portraits, name plate, typewriter, lines in a data table). The art is already in `ArtSource\Dialogue` on your PC.
- [x] Turn the wave manager into story encounters (start in a zone, set waves, open the way when cleared). Done in L\_GreelTown.
- [ ] Play L\_GreelTown start to finish and tune wave sizes, walk time and the boss.
- [ ] Paint a Greel portrait for the billboards.
- [ ] Commit L\_GreelTown and its Blueprints to GitHub.
- [ ] Play for 5 minutes with the editor in focus. Check waves 6–10, fire rate against enemy health, contact damage, and the hero dying.
- [ ] Add soul pickups and infusion with a pain effect (prologue beat P7). Then add upgrades.
- [x] Add an on-screen touch joystick (TI\_OneStick).
- [ ] Check the joystick in Play by dragging it with the mouse. Before a phone build, turn off *Use Mouse for Touch* (and optionally *Always Show Touch Interface*).
- [ ] Commit the joystick setup (DefaultInput.ini and TI\_OneStick) to GitHub.
- [ ] Swap the placeholder enemy and bullet shapes for the pixel art that's already imported.
- [ ] Add a game over screen showing the wave reached.
- [ ] Try a first Android build on your phone (see the prototype guide's last part).
- [ ] Play the boss fight yourself and tune it: boss HP (1200), orb damage (10), rest time between attacks.
- [x] Play scenes 2, 3 and 4 after wave 3, after wave 5 and after the boss fight (win or lose).
- [ ] Save the level (File → Save Current Level) so the three new scene triggers and the wave manager links are kept.
- [x] Decide what happens after scene 4: the title card (done in L\_GreelTown).
- [ ] Add a boss health bar to the HUD.
- [ ] Commit the boss work (Boss folder, CosmicDeity art, BP\_WaveManager) to GitHub.

## Title screen, pause menu and saving (Dec 11)

- **Title screen:** new map `/Game/Maps/L_Title` (now the game's default start map). Its game mode `BP_TitleGameMode` (picked by the `L_Title` map prefix in Project Settings > Maps & Modes) shows `/Game/UI/Menus/WBP_TitleScreen`: pixel-art background (blood moon, neon skyline, cathedral, rain), the MC's idle-front flipbook playing at 4x on a glowing circle, the SOUL PAIN COLLECTOR logo, and NEW GAME, CONTINUE, SETTINGS. New Game opens L_GreelTown. Continue loads the most recent save (greyed out when there is none) and shows its area and time. Settings is a "coming soon" panel.
- **Pause menu:** the HUD has a pause button at the top left (health bar moved right). It opens `/Game/UI/Menus/WBP_PauseMenu` and pauses the game. Left list: Stats, Skills, Settings, Save Game, Load Game, Resume, Quit to Title. Stats shows health, area, play time and circles cleared. Skills lists Twin Pistols plus a locked slot. Save/Load shows Log 1-3 plus Autosave with area, date and play time. Quit to Title autosaves first.
- **Saving:** `BP_SoulPainSave` stores map, position, health, play time, cleared encounters and played dialogue scenes. GM_Prototype autosaves every 20 s (not during dialogue or pause) and on Quit to Title. Loading reopens the map with `?load=<slot>`: played scenes don't replay, cleared circles stay cleared, and the MC is put back where they were with their health.
- On PC the mouse cursor is now shown in game so the pause button can be clicked. Backup: `Backup_Menus_2026-12-11`.
- **Play starts on the title (Dec 11):** pressing Play in L_GreelTown (or L_World25D) now jumps to the title screen first. New Game reopens Greel Town with `?newgame`, and loads use `?load=<slot>`, so those don't bounce back. To skip the title while testing, tick **SkipTitle** in GM_Prototype's Class Defaults.
- Fix (Dec 11): the title screen's menu-only input mode carried into Greel Town and froze the MC; GM_Prototype now sets Game and UI input when a level starts.
- **After the prologue (Dec 11):** 6 seconds after the title card appears, WBP_TitleCard opens the new blank level `/Game/Maps/L_Chapter1` (a copy of the engine's default template: floor, sky, sun). It uses GM_Prototype through the `L_Chapter` map prefix, so the MC, HUD, pause menu and saves work there.
- **The gift awakens (Dec 11):** after the final scene (win or lose), BP_GreelBossArena's PrologueEnd now spawns `/Game/Prototype/Blueprints/GreelTown/BP_GiftAwakening` at the MC. Input is off the whole time. The MC lies on the ground at 3 HP (invulnerable, not firing) while 30 enemies (crystals, shards, mages) rush in. After about 2.6 s the screen flashes white (`/Game/UI/Menus/WBP_Flash`), and every enemy bursts into a soul orb (`BP_Soul`, with a Niagara hit burst). The souls float up, then rush into the MC and heal him to full over about 2 s. He gets up, then the title card plays and the game moves on to L_Chapter1.
- **Longer ending (Dec 11):** the awakening now lasts about 21 s (3 s down, horde rushes for 5 s, flash, souls hover then fly in, heal over about 6 s, then 4 s standing). The title card fades in over about 6 s and holds; Chapter 1 loads 28 s after it appears.
- **Chapter 1 space backdrop (Dec 12):** `/Game/Maps/L_Chapter1` has a layered pixel-art space scene built from AD's reference: a deep-space nebula, a sun, a ringed planet, a 3-ring station, and asteroids. It's `/Game/Prototype/Blueprints/Space/BP_SpaceBackdrop`, placed at Z 30000. Each layer is a Paper2D sprite at its own depth (9000 down to 2200 units) in front of the actor's own camera (looking -Y, FOV 50, auto exposure locked), so panning the camera gives parallax. With **Take Camera** ticked, the view switches to this camera on BeginPlay. `/Game/Prototype/Blueprints/Space/BP_SpaceShip` is the Light Interceptor as a pixel sprite with flickering engine flames. It flies along its forward direction at Speed (420) and loops after LoopDistance (2600). `Ship_Demo` is placed in the level for testing. Art is in `/Game/Art/Space`; the source PNGs and generator are in `ArtSource/Space`. Layers are spaced to fit phone screens about 2.2:1 wide.
- **Testing Chapter 1 (Dec 12):** the jump to the title screen now only happens in L_GreelTown. Open L_Chapter1 (or any other level) and press Play to start there directly.
- **Ship warp-in and approach (Dec 12):** BP_SpaceShip now has an approach mode (bApproach, StartDelay 1.5 s, Duration 13 s, EndLoc; all editable per ship). The ship is hidden, then warps in with a white-cyan streak, a stretch and a sound. It glides from its placed spot (near the camera) to EndLoc just in front of the station, slowing as it goes. Being farther from the camera makes it shrink, and its engine flames die down. On arrival it fires the **OnArrived** event dispatcher, which is where the next cutscene will start. With bApproach off, the old looping flight still works.
- Ship stop tweak (Dec 12): the ship now stops to the left of the station without overlapping it, and shrinks to about 45% of its size during the approach. At the end it's about a sixth of the station's width.
