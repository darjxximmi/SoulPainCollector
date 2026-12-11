# Greel — Enemies, Waves and the Cathedral Boss

This guide shows you how to build the fights on the Greel map (`/Game/Maps/L_Greel_Map_v2`). You will build:

- two melee enemies,
- a crystal enemy that shoots a laser,
- waves of enemies along the roads,
- the hero's auto-shooting dual pistols,
- the two-phase cathedral boss.

The boss uses **your own Cosmic Deity mesh**. Section 3.4 imports it. Section 9 puts it on the ritual circle and makes it move.

This guide is for someone who has never used Unreal Engine. Every step names the button or the panel to use. The guide uses **only the packs already in this project**. You do not need to download anything.

**Graph legend.** Each graph image uses the Unreal colours:

- red header = event,
- blue header = function,
- green header = pure function (no exec pins),
- grey header = flow (Branch, Sequence, Flip Flop),
- white wire = execution order,
- coloured dot = data.

The small grey text under a node is the value to type.

---

## 0. First: Actor or Character?

Not all of these assets are the same kind of Blueprint. **Four are new Character Blueprints. `BP_Hero` is an existing Character. Eight are new Actor Blueprints.**

- A **Character** is an Actor that can walk. It has a capsule, gravity, walking movement and a mesh.
- An **Actor** is a thing in the level. It does not walk. A projectile, a trigger or a wall is an Actor.

Section 4.1 also builds one component, `BPC_Health_Greel`. A component is not placed in the level. You drop it onto other Blueprints.

| Asset | Class to pick when you create it | Body art | Why |
| --- | --- | --- | --- |
| `BP_EnemyBase_Greel` | **Character** | Static Mesh Component `Body` (placeholder cube), skeletal `Mesh` left empty | All three enemies walk. They need gravity, a capsule and `CharacterMovement`. |
| `BP_Enemy_Melee_A` | **Child of `BP_EnemyBase_Greel`** (a Character) | **Static** `SM_Crystal` on `Body`; `Mesh` set to None | Inherits the walking setup. |
| `BP_Enemy_Melee_B` | **Child of `BP_EnemyBase_Greel`** (a Character) | **Static** `SM_Crystal2` on `Body`; `Mesh` set to None | Same setup, different mesh and numbers. |
| `BP_Enemy_Caster_Greel` | **Child of `BP_EnemyBase_Greel`** (a Character) | **Skeletal** `SK_CrystalMonster` on the inherited `Mesh`; `Body` set to None | It walks to keep its distance, so it stays a Character. |
| `BP_LaserBeam` | **Actor** | none (a Static Mesh `Glow` shows the bolt) | A projectile. `ProjectileMovement` moves it. |
| `BP_LightProjectile` | **Actor** | none (a Static Mesh `Glow` shows the bolt) | The boss's bolt. It is its own Blueprint, built in section 9.3. |
| `BP_HeroBullet` | **Actor** | none | The hero's bolt, built in section 8.5. |
| `BP_WaveDirector_Greel` | **Actor** | none | It holds a list and calls functions. It never moves. |
| `BP_ZoneWaveManager_Greel` | **Actor** | none | It spawns enemies at spawn points. |
| `BP_ZoneGate` | **Actor** | none | A wall. It turns collision on and off. |
| `BP_CathedralBossTrigger` | **Actor** | none | A trigger sphere. It detects the player. |
| `BP_CathedralBoss` | **Actor** | **Skeletal** `SKEL_Deity` on a Skeletal Mesh Component you add | The boss never walks. Its mesh is your Cosmic Deity (section 3.4). |
| `BP_Hero` | Existing **Character** (you edit it, you do not rebuild it) | Already has one | The player character. Section 8 adds aim-and-fire to it. |

**Two of the three enemies use static meshes. One enemy uses a skeletal mesh. The boss uses a skeletal mesh.** This decides which component holds the art:

| Art | Example | Component it must go on |
| --- | --- | --- |
| Static mesh (no bones) | `SM_Crystal`, `SM_Crystal2` | **Static Mesh Component** (`Body`) |
| Skeletal mesh (has bones, can play animations) | `SK_CrystalMonster`, `SKEL_Deity` | **Skeletal Mesh Component** (`Mesh` on a Character, or one you add to an Actor) |

These two kinds do not swap. A Static Mesh Component only lists static meshes in its dropdown. A child Blueprint can change a component's settings, but it cannot change the component's class. So a Static Mesh Component can never hold the crystal monster or the deity.

**How to check in the editor:** click the Blueprint in the Content Browser. The Details panel shows **Parent Class**. If it says `Character`, the Blueprint is a Character. If it says `Actor`, the Blueprint is an Actor.

**Every Blueprint here is built from scratch.** Each one starts from an empty **Add → Blueprint Class** window. You never open, copy or make a child of an older prototype Blueprint (`BP_EnemyBase`, `BP_EnemyBolt`, `BP_Bullet`, `BP_WaveManager`, `BP_ZoneWaveManager`, `BPC_Health`). Those are earlier tests. This guide does not use them.

The one asset this guide edits is `BP_Hero`, the playable character. It already has the flipbook art, the camera and the input. Section 8 adds two muzzle parts and an aim-and-fire graph to it. Nothing is copied from it.

---

## 1. Words you will see in this guide

| Word | What it means |
| --- | --- |
| **Content Browser** | The panel at the bottom of the editor. It holds every asset. |
| **Asset** | One file in the project, such as a Blueprint, a mesh or a material. |
| **Blueprint** | A visual program. You connect boxes (nodes) with wires instead of writing code. |
| **Actor Blueprint** | A Blueprint with no walking. A box, a trigger or a projectile. |
| **Character Blueprint** | An Actor Blueprint that can walk. It has a capsule and `CharacterMovement`. |
| **Component** | A part of a Blueprint, such as a mesh, a collision shape or a light. |
| **Details panel** | The panel on the right. It shows the settings of the thing you selected. |
| **Components panel** | The panel on the left of a Blueprint. It lists the parts of the Blueprint. |
| **My Blueprint panel** | The panel on the left of a Blueprint. It lists variables, functions and events. |
| **Event Graph** | The large grid where you place and wire nodes. |
| **Node** | One box in a graph. It does one job. |
| **Pin** | A small dot on a node. Wires join pins. |
| **Part tag** | A small label on a dashed wire. The wire goes on in another image. The tag says which part. |
| **Niagara system** | A visual effect asset. Its name starts with `NS_`. |
| **Material Instance** | A copy of a material with a changed colour or brightness. Its name starts with `MI_`. |
| **Compile** | Checks the Blueprint for errors. The button is at the top left of the Blueprint editor. |
| **Play** | Runs the game inside the editor. The button is at the top of the main editor. |

Common actions:

| Action | How to do it |
| --- | --- |
| Open an asset | Double-click it in the Content Browser. |
| Add a node | Right-click the Event Graph, type the name, click the result. |
| Connect two pins | Drag from one pin to the other pin. |
| Delete a node | Click the node, press `Delete`. |
| Rename a component | Click it in the Components panel, press `F2`, type the name, press `Enter`. |
| Save | Press `Ctrl+S`. |
| Compile | Click **Compile** at the top left of the Blueprint editor. |
| Play the level | Click **Play** at the top of the main editor, or press `Alt+P`. |
| Stop playing | Press `Esc`. |
| Find an asset by name | Press `Ctrl+P`, type the name, click the asset. |

---

## 2. The packs already in your project

These packs are already in `Content/`. Use them. Each row says where this guide uses the pack.

| Pack folder | What is in it | Where this guide uses it |
| --- | --- | --- |
| `Content/Greel` | The Greel kit: `SM_Crystal_Cluster`, `SM_Crystal_Shard`, `SM_Ritual_Circle`, `SM_Statue_Knight`, `SM_Arena_Floor`, `M_Crystal_Cyan`, `M_Crystal_Violet`, `M_Rune_Red`, `M_Neon_*` | Boss body, boss arena, ritual circle, crystal glow |
| `Content/FreeStylizedLaserBeamVFX` | `NS_Laser_01/02/03`, `NS_MuzzleFlash_01/02/03`, `NS_Hit_01/02/03`, `LaserCannon` mesh, `Glow` mesh, `MI_Cylinder_01` | Caster laser bolt, muzzle flash, hit impact, cannon body |
| `Content/Free_Magic` | `NS_Free_Magic_Projectile1/2`, `NS_Free_Magic_Hit1/2`, `NS_Free_Magic_Circle1/2`, `NS_Free_Magic_Area1/2` | Boss light projectiles, impacts, ring warning, phase-2 burst |
| `Content/FreeNiagaraPack` | `NS_ActiveAtom`, `NS_Worm-Hole`, `NS_StarTrack_Medium`, `NS_GridFigure`, `NS_EyeColor` | Optional phase-2 aura and boss spawn effect |
| `Content/StylizedCrystal` | `SM_Crystal1..7`, `SM_Crystals1..9`, `MI_Crystals` | The glow material `MI_Crystals` for the melee enemies |
| `Content/Meshes` | `SM_Crystal`, `SM_Crystal2` (yours) | **The two melee enemy bodies** (section 5.2) |
| `Content/Characters/Mannequins` | `SKM_Manny_Simple`, `SKM_Quinn_Simple`, `SK_Mannequin`, `ABP_Unarmed`, walk, run, idle, attack and death animations | An animated option for the enemies. **Also the skeleton the boss rig copies** (section 3.4) |
| `Content/Sci_Fi_Light` | Neon tubes, bollards, wall lights | Optional light strips in the cathedral |
| `Content/Gothic_Environment`, `Content/Gothic_props_1` | Gothic arches, columns, gates | Cathedral set dressing |
| `Content/Nimikko_WesternTown`, `Content/Scene_Bazaar_Vol1`, `Content/Fab/Wild_West_style_Town_Buildings`, `Content/Fab/Stylized_market`, `Content/Fab/MEGA_PACK_STREET_KITBASH` | Town buildings, market stalls, street props | The roads between waves |
| `Content/Ancient_Ruins`, `Content/FantasyRuins`, `Content/LP_RocksandCliffs`, `Content/FreePack-RocksStylized` | Ruins, rocks, cliffs | The desert around the roads |

**Do not download anything to finish this guide.** The store packs in section 14 are optional upgrades.

Tip: press `Ctrl+P` and type part of a name to find any asset fast.

---

## 3. Prepare the folders and the meshes

Do this before you make a Blueprint. A Blueprint needs a mesh to show.

### 3.1 Make the folder

1. In the Content Browser, open `Content/Prototype/Blueprints`.
2. Right-click the empty space. Click **New Folder**.
3. Type `Greel`. Press `Enter`.

Every Blueprint in this guide goes in `Content/Prototype/Blueprints/Greel`, unless a step says otherwise.

### 3.2 Use meshes that are already in the project

You do not have to import anything for the enemies. The **Type** column tells you which component takes the mesh. See the rule table in section 0.

| Use | Asset | Type | Component | Path |
| --- | --- | --- | --- | --- |
| Melee enemy body A | `SM_Crystal` | Static | `Body` | `/Game/Meshes/SM_Crystal` |
| Melee enemy body B | `SM_Crystal2` | Static | `Body` | `/Game/Meshes/SM_Crystal2` |
| Melee enemy glow material | `MI_Crystals` | Material | — | `/Game/StylizedCrystal/Material/MI_Crystals` |
| Melee alternative (animated) | `SKM_Manny_Simple` | Skeletal | `Mesh` | `/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple` |
| Caster body (yours, section 6.1) | `SK_CrystalMonster` | Skeletal | `Mesh` | `/Game/Greel/Meshes/SK_CrystalMonster` |
| Caster animations (yours, section 6.1.2) | `A_CrystalMonster_Walk`, `A_CrystalMonster_Cast` | Animation | — | `/Game/Greel/Meshes/A_CrystalMonster_*` |
| Caster body, alternative | `SM_Crystal_Cluster` | Static | `Body` | `/Game/Greel/Meshes/SM_Crystal_Cluster` |
| Boss body (yours, section 3.4) | `SKEL_Deity` | Skeletal | Skeletal Mesh Component on the boss | `/Game/Greel/Meshes/SKEL_Deity` |
| Boss cast and idle (yours, section 3.4) | `A_Deity_Cast`, `A_Deity_Idle` | Animation | — | `/Game/Greel/Meshes/A_Deity_*` |
| Laser bolt | `Glow` | Static | Static Mesh Component | `/Game/FreeStylizedLaserBeamVFX/Meshes/Glow` |
| Cannon body | `LaserCannon` | Static | Static Mesh Component | `/Game/FreeStylizedLaserBeamVFX/Meshes/LaserCannon` |
| Ritual circle on the floor | `SM_Ritual_Circle` | Static | — | `/Game/Greel/Meshes/SM_Ritual_Circle` |

If a path does not work, press `Ctrl+P` and type the asset name.

The two skeletal enemies (`SK_CrystalMonster` and `SKEL_Deity`) and the mannequin do **not** appear in the **Static Mesh** dropdown of `Body`. If you drag one onto a Static Mesh Component, Unreal refuses it and the slot stays empty. This is expected. Use `Mesh` (section 6.2) or add a Skeletal Mesh Component (section 9.1).

### 3.3 Import your own character mesh

Use this only for a character that is not already in the project. A character mesh has bones, so it is a **Skeletal Mesh**.

1. Click **Import** at the top left of the Content Browser.
2. Pick the `.fbx` file. Click **Open**.
3. In the import window, open **Mesh**. Turn on **Skeletal Mesh**.
4. Open **Skeleton**. For a new character, click **Create New Skeleton** and type a name. For a mesh that matches an existing rig, pick that skeleton from the list.
5. Open **Animation**. Turn on **Import Animations** if the file has animations.
6. Click **Import All**.
7. Double-click the new Skeletal Mesh. In the preview, check that it stands upright and has the right size.

To make the mannequin walk and attack without any import:

1. Press `Ctrl+P`, type `SKM_Manny_Simple`, open it. It already has a skeleton.
2. Press `Ctrl+P`, type `ABP_Unarmed`, open it. This is the animation Blueprint for that skeleton.
3. In `BP_Enemy_Caster_Greel`, select the inherited `Mesh` (`CharacterMesh0`). Set **Skeletal Mesh Asset** to `SKM_Manny_Simple` and **Anim Class** to `ABP_Unarmed`. The mannequin now idles and walks. The two melee enemies cannot use it, because they are static meshes on the `Body` Static Mesh Component. To give one of them the mannequin, you must rebuild it on `Mesh`.

If the mesh is too big or too small, open it and change **Asset Details → Build Settings → Scale**. Meshy and Sketchfab files often import at 100 times the correct size.

### 3.4 Import the boss — your Cosmic Deity mesh

This is the boss body you already have on disk:

```
C:/Users/AumD/Downloads/Meshy_AI_RiggedCosmicDeity_20261206_animated_ue5_mannequin/Mesh/Meshy_AI_RiggedCosmicDeity_20261206_animated_ue5_mannequin.fbx
```

The mesh is rigged to the **UE5 mannequin skeleton**. It comes with an **idle** and a **cast** animation, each in four directions. The cast animation plays before every attack volley.

The folder also has a `Texture/` subfolder with BaseColor, Normal and ORM maps. Import them too. Without them, the boss shows a grey checker material.

**3.4.1 Import the mesh**

1. In the Content Browser, open `Content/Greel/Meshes`. If it does not exist, right-click the empty space in `Content/Greel`. Click **New Folder**. Type `Meshes`. Press `Enter`.
2. Drag the deity `.fbx` from the Downloads folder onto this Content Browser folder. (Or click **Import** and pick the file.)
3. In the import window:
   - **Mesh → Skeletal Mesh**: turn it **on**.
   - **Mesh → Import Bone Tracks**: keep it **on** (the default).
   - **Skeleton**: click **Create New Skeleton**. Type the name `SKEL_Deity`. Press `Enter`.
   - Click **Import All**. You get one asset: `SKEL_Deity` (icon with a purple person).
4. Double-click `SKEL_Deity`. In the preview, it should stand upright, about two men tall. Close it.

**3.4.2 Import the cast and idle animations**

The animation FBX files are in the same folder as the mesh:

```
.../Animations/Walking/..._animated.fbx     ← walk and idle takes
.../Animations/Casting/..._animated.fbx     ← cast take
```

Do this for each file:

1. Drag the file into `Content/Greel/Meshes`. (Or `Content/Greel/Animations`. One folder is enough.)
2. In the import window, set **Mesh → Skeletal Mesh: OFF**. This step matters. The file holds only animation. If this stays on, you import a second boss at the wrong size.
3. Set **Skeleton** to `SKEL_Deity`. Pick it from the dropdown. **Do not** create a new skeleton. Using the same skeleton lets the animation play on the boss.
4. Set **Animation → Import Animations: on**. Set **Animation Length** to Imported. Set **Frame Rate** to 30 fps (match the "Imported" value shown).
5. Click **Import All**. You get one or more assets with a green stick-figure icon. These are Animation Sequences.
6. Rename them (`F2`). The cast take becomes `A_Deity_Cast`. The idle take becomes `A_Deity_Idle`.
7. Double-click `A_Deity_Cast`. Press Play in the preview. The boss raises its arms and holds the casting pose. Close it.

**3.4.3 Import the textures and make the material**

1. In `Content/Greel/Materials`, drag the three textures from the deity's `Texture/` folder into it: BaseColor, Normal, and ORM (occlusion, roughness, metallic). Name them `T_Deity_BaseColor`, `T_Deity_Normal` and `T_Deity_ORM`.
2. Right-click the Content Browser. Click **Material**. Type `M_Deity`. Press `Enter`. Double-click it to open it.
3. Add three **Texture Sample** nodes. Hold `T` and click in the graph to add each one. Assign one texture to each node. Connect **RGB** of BaseColor to **Base Color**. Connect Normal to **Normal**. Connect the ORM map to the three inputs: a **Mask** node, channel R for Ambient Occlusion, channel G for Roughness, channel B for Metallic.
4. Click **Save**. Close the material.
5. Open `SKEL_Deity`. In the Details panel, under **Materials**, set element 0 to `M_Deity`. The preview now shows the textured boss.

**3.4.4 Retarget check (only if the animation does not play)**

The deity was rigged to the UE5 mannequin skeleton. Meshy exports sometimes use a slightly different bone list. If `A_Deity_Cast` shows a frozen boss on `SKEL_Deity`:

1. Double-click `A_Deity_Cast`.
2. If the editor shows a red banner about a **Retarget Source** or missing bones, click **Retarget Animation** in the toolbar.
3. Set **Target Skeletal Mesh** to `SKM_Quinn_Simple` (or `SKM_Manny_Simple`). Press **Export Animations**. Save the result as `A_Deity_Cast_Retarget`. Use that asset everywhere this guide says `A_Deity_Cast`.
4. If there is no red banner, skip this step. Nothing needs fixing.

### 3.5 Open a Blueprint and find the panels

1. Double-click a Blueprint in the Content Browser.
2. The **Components** panel is on the left, above **My Blueprint**.
3. The **Details** panel is on the right.
4. The **Event Graph** is in the middle. If you see another tab, click **Event Graph**.

---

## 4. The shared enemy parent — `BP_EnemyBase_Greel` (Character)

This section builds the parent **Character**. All three enemies inherit from it. It holds the health, the death report and the player reference. You write them once.

### 4.1 The health component — `BPC_Health_Greel` (Actor Component)

The two enemies and the boss all need health. So you build it once, as a component, and drop it onto each of them. This is a new asset. It is not copied from the prototype.

| Name | Type | Default value |
| --- | --- | --- |
| MaxHealth | Float | 100.0 |
| CurrentHealth | Float | 0.0 |
| bDead | Boolean | false |

Notes: turn on **Instance Editable** for `MaxHealth`. Each enemy then sets its own number in the Components panel. `CurrentHealth` starts at 0. BeginPlay fills it.

| Dispatcher | Inputs | Called in | Bound in |
| --- | --- | --- | --- |
| OnDied | none | `BPC_Health_Greel`, event `HandleDamage` | `BP_EnemyBase_Greel`, event `OnDied` (4.6) |
| OnHealthChanged | Health (Float), Max Health (Float) | `BPC_Health_Greel`, event `HandleDamage` | `BP_CathedralBoss`, event `OnHealthChanged` (9.5) |

1. In the Content Browser, open `Content/Prototype/Blueprints/Greel`. If the folder does not exist, right-click `Content/Prototype/Blueprints`. Click **New Folder**. Name it `Greel`.
2. Click **Add**, then click **Blueprint Class**.
3. In the **Pick Parent Class** window, open **All Classes**. Type `ActorComponent` in the search box. Click **Actor Component**. Click **Select**.
4. Type the name `BPC_Health_Greel`. Press `Enter`. Double-click it to open it. There is no Components panel. A component holds no mesh. It holds only variables, functions and graphs.
5. In **My Blueprint**, click **+** next to **Variables**. Add the three variables. For each one: click **+**, type the name, press `Enter`, then set **Variable Type** in the Details panel.
6. In **My Blueprint**, click **+** next to **Event Dispatchers**. Add the two dispatchers. To add an input, open the dispatcher, click **+** next to **Inputs**, then set the name and type.
7. Build the Event Graph from the images below.

![Health component, BeginPlay](<IMG>)

*BPC_Health_Greel, Event Graph: BeginPlay fills CurrentHealth and binds the owner's OnTakeAnyDamage event to HandleDamage.*

![Health component, HandleDamage, part 1 of 2](<IMG>)

*BPC_Health_Greel, HandleDamage (part 1 of 2): a dead owner ignores the hit; otherwise subtract and clamp.*

![Health component, HandleDamage, part 2 of 2](<IMG>)

*BPC_Health_Greel, HandleDamage (part 2 of 2): broadcast the new health, and at zero set bDead and fire OnDied once.*

Why the component binds the owner's event: `Apply Damage` is a built-in function. It calls `OnTakeAnyDamage` on the actor it hits. `Get Owner` returns the enemy that holds the component. So the damage reaches this graph without the enemy's Blueprint needing any health nodes. `bDead` is the guard. It stops a dead enemy from taking damage again, and stops `OnDied` from firing twice.

### 4.2 Create the parent Character

1. In the Content Browser, open `Content/Prototype/Blueprints/Greel`.
2. Click **Add**, then click **Blueprint Class**.
3. In the **Pick Parent Class** window, click **Character**. Do not click Actor.
4. Type the name `BP_EnemyBase_Greel`. Press `Enter`.
5. Double-click the new asset to open it.

### 4.3 Components

| Component | Class | Parent | Key properties |
| --- | --- | --- | --- |
| Capsule | Capsule Component (already there) | — | Generate Overlap Events: true. Half Height 88, Radius 34 |
| Body | Static Mesh Component (you add it) | Capsule | Placeholder cube. The two **static** melee meshes go here. Relative Location Z = −88 |
| CharacterMesh0 | Skeletal Mesh Component (already there) | Capsule | Left empty in the parent. The **skeletal** caster puts `SK_CrystalMonster` here. Melee children set it to None |
| BPC_Health_Greel | BPC_Health_Greel (the Actor Component from 4.1) | — | Max Health: 40 for melee, 80 for the caster |

Steps:

1. In the Components panel, click **+ Add**.
2. Search `Static Mesh`. Click **Static Mesh Component**.
3. Press `F2`. Type `Body`. Press `Enter`.
4. With `Body` selected, find **Static Mesh** in the Details panel. Click the dropdown. Pick `Cube` from the Engine folder. This is a placeholder. The melee children replace it.
5. Find **Transform → Location**. Set `Z` to `-88`. The cube now sits on the floor.
6. Click **+ Add** again. Search `BPC_Health_Greel`. Click it.
7. Click `BPC_Health_Greel`. In the Details panel, set **Max Health** to `40`.

Why two mesh components? The parent has a Static Mesh Component **and** a Skeletal Mesh Component, because its children need both kinds of art. `Body` is the static slot (Melee A and B). `Mesh`, which is the inherited `CharacterMesh0`, is the skeletal slot (the caster). You cannot put a skeletal mesh on `Body`. Its dropdown lists only static meshes, and a child cannot change a component's class. The boss does not use this Blueprint. It is an Actor, and it adds its own Skeletal Mesh Component in section 9.1.

If `BPC_Health_Greel` does not appear in the **+ Add** search, it is not compiled yet. Open `Content/Prototype/Blueprints/Greel/BPC_Health_Greel`. Click **Compile**. Press `Ctrl+S`. Close it, then reopen the enemy Blueprint.

### 4.4 Variables

| Name | Type | Default value |
| --- | --- | --- |
| ContactDamage | Float | 15.0 |
| bCanHit | Boolean | true |
| PlayerRef | Actor Object Reference | none |
| MoveSpeed | Float | 300.0 |

Notes: turn on `Instance Editable` for `ContactDamage` and `MoveSpeed`. Each child can then change the value without opening the parent.

Steps for each variable:

1. In **My Blueprint**, click the **+** next to **Variables**.
2. Type the name. Press `Enter`.
3. In the Details panel, click the **Variable Type** dropdown.
4. Type the type from the table and click it. For `PlayerRef`, type `Actor`, then pick **Actor Object Reference**.
5. Set **Default Value**.
6. For `ContactDamage` and `MoveSpeed`, turn on **Instance Editable**.

### 4.5 BeginPlay

1. Right-click the Event Graph. Type `Event BeginPlay`. Click it.
2. Drag from the white arrow on the right of the node. Release in empty space. Type `Get Player Character`. Click it.
3. Drag from **Return Value** to the `PlayerRef` variable in **My Blueprint**. A **Set PlayerRef** node appears. Connect the white wire from BeginPlay to it.
4. Drag from the white arrow after **Set PlayerRef**. Type `Get Character Movement`. Click it. Connect its **Return Value** to a new **Set Max Walk Speed** node. Set the speed to `MoveSpeed`.

![Enemy base BeginPlay](<IMG>)

*BP_EnemyBase_Greel, Event BeginPlay: Get Player Character fills PlayerRef, then Character Movement takes MoveSpeed as its top speed.*

The enemy does not need to know where the wave manager is. Section 7.1 binds the enemy's `OnEnemyDied` dispatcher when the enemy spawns.

### 4.6 Death report and death effect

1. In the Components panel, click `BPC_Health_Greel`.
2. In the Details panel, find **Events**. Click **+** next to **OnDied**.
3. The editor opens a red event node named `OnDied`.
4. Build the graph in the image below.
5. For the death effect, use `NS_Free_Magic_Hit1` from your library. In the `Spawn Emitter at Location` node, click **Emitter Template** and pick `NS_Free_Magic_Hit1`.

![OnDied](<IMG>)

*BP_EnemyBase_Greel, event OnDied: death Niagara, broadcast this enemy's OnEnemyDied so the zone manager can count the kill, then destroy the actor.*

Custom events and overridden events:

| Event | Trigger | Purpose |
| --- | --- | --- |
| OnDied | Bound to the `BPC_Health_Greel` dispatcher `OnDied` | Broadcast this enemy's `OnEnemyDied`, then clean up |
| OnEnemyDied | Event dispatcher on this actor | The wave manager listens to count the remaining enemies |

Dispatcher table:

| Dispatcher | Inputs | Called in | Bound in |
| --- | --- | --- | --- |
| OnEnemyDied | none | `BP_EnemyBase_Greel`, event `OnDied` | `BP_ZoneWaveManager_Greel`, function `SpawnEnemy` |

To make the dispatcher: in **My Blueprint**, click **+** next to **Event Dispatchers**. Name it `OnEnemyDied`. Drag it into the graph. Click **Call OnEnemyDied**.

### 4.7 Movement settings

1. Click `CharacterMovement` in the Components panel.
2. In the Details panel, find **Character Movement: Walking**.
3. Turn on **Orient Rotation to Movement**.
4. Set **Rotation Rate** to `0, 540, 0`.
5. Leave **Gravity Scale** at `1`.
6. Leave **Auto Possess AI** at **Disabled**. The chase comes from Tick, so no AI controller is needed.
7. Click **Compile**. Press `Ctrl+S`.

---


## 5. The two melee enemies — `BP_Enemy_Melee_A` and `BP_Enemy_Melee_B` (Characters)

Both enemies are children of `BP_EnemyBase_Greel`, so both are Characters.

| Enemy | MoveSpeed | ContactDamage | Mesh |
| --- | --- | --- | --- |
| `BP_Enemy_Melee_A` | 300 | 15.0 | `SM_Crystal` |
| `BP_Enemy_Melee_B` | 420 | 20.0 | `SM_Crystal2` |

### 5.1 Create the child Blueprints

1. In the Content Browser, right-click `BP_EnemyBase_Greel`.
2. Click **Create Child Blueprint Class**.
3. Type `BP_Enemy_Melee_A`. Press `Enter`.
4. Do the same for `BP_Enemy_Melee_B`.

The child opens without the parent's components in its list. This is correct. To see the parent's variables, click **Show Inherited Variables** in My Blueprint.

### 5.2 Put a crystal mesh on each enemy

`BP_Enemy_Melee_A` uses `SM_Crystal`. `BP_Enemy_Melee_B` uses `SM_Crystal2`. Both are already in the project, in `/Game/Meshes/`.

Both are **static meshes**. They have no bones and no animations. Both go on the parent's **Static Mesh Component**, `Body`. The inherited skeletal `Mesh` is emptied in each child. Do not put `SK_CrystalMonster` or `SKEL_Deity` here. Those are skeletal meshes. They go on `Mesh` (section 6.2) or on a Skeletal Mesh Component (section 9.1).

**Melee A — `BP_Enemy_Melee_A` with `SM_Crystal`:**

1. Open `BP_Enemy_Melee_A`.
2. Click `Body` in the Components panel.
3. In the Details panel, set **Static Mesh** to `SM_Crystal`. (Press `Ctrl+P`, type `SM_Crystal`, or use the dropdown.)
4. Set **Transform → Location → Z** so the bottom of the crystal sits on the floor. If Z is too high, the crystal floats.
5. Set **Transform → Scale** so the crystal is about 150–180 units tall, like an enemy.
6. Click `Mesh` (the inherited `CharacterMesh0`). Set **Skeletal Mesh Asset** to **None**.
7. Set **Collision Presets** on `Body` to **NoCollision**. The capsule does the hitting, not the art.

**Melee B — `BP_Enemy_Melee_B` with `SM_Crystal2`:**

1. Open `BP_Enemy_Melee_B`. Repeat the same seven steps, but pick `SM_Crystal2` on `Body`.
2. B is faster and hits harder. A scale about 1.2 times A's makes it look like the tougher enemy.

Give both enemies a glow, so they match the map's crystals:

1. With `Body` selected, under **Materials**, set **Element 0** to `MI_Crystals` from `/Game/StylizedCrystal/Material/`. For variety, use `M_Crystal_Cyan` on A and `M_Crystal_Violet` on B. Both are in `/Game/Greel/Materials/`.

Then, for both enemies:

1. Click `Capsule`. In the Details panel, turn on **Generate Overlap Events**.
2. Set `MoveSpeed` and `ContactDamage` in the Details panel or in My Blueprint.
3. Click **Compile**. Press `Ctrl+S`.

Other meshes that work, for later variety: `SKM_Manny_Simple` (animated mannequin, see section 2) and `SM_Statue_Knight` at `/Game/Greel/Meshes/SM_Statue_Knight`.

### 5.3 Contact damage

Functions (in `BP_EnemyBase_Greel`; both children inherit them):

| Function | Inputs | Outputs | Pure | Purpose |
| --- | --- | --- | --- | --- |
| TickMove | none | none | no | Local function on Tick. Steps toward `PlayerRef`. |
| TryHit | DamagedActor: Actor Object Reference | none | no | Local function. Applies contact damage with a cooldown. |

Steps:

1. In `BP_EnemyBase_Greel`, click **+** next to **Functions** in My Blueprint. Name it `TryHit`.
2. In the function's Details panel, click **Inputs → +**. Name it `DamagedActor`. Type `Actor`.
3. Build the graph from the images below.
4. In the child Blueprint, click `Capsule`. In the Details panel, click **+** next to **On Component Begin Overlap**.
5. Connect that event to the parent function `TryHit`. Pass `Other Actor` into `DamagedActor`.
6. Add the hit effect. After `Apply Damage`, add **Spawn System at Location**. Pick `NS_Free_Magic_Hit2`. Connect it before the cooldown.

![Contact, part 1 of 2](<IMG>)

*BP_Enemy_Melee, event graph (part 1 of 2): the overlap is filtered to the Player tag, then the
bCanHit cooldown gate.*

![Contact, part 2 of 2](<IMG>)

*BP_Enemy_Melee, event graph (part 2 of 2): apply the damage, disarm, wait, re-arm.*

The second Branch checks `bCanHit`. When a hit lands, the graph turns `bCanHit` off, applies the damage, waits one second and turns it back on. `Apply Damage` is a built-in function. The hero's own health handling runs in `BP_Hero`, outside this section.

### 5.4 Chasing the player

1. Open `BP_EnemyBase_Greel`.
2. Right-click the Event Graph. Type `Event Tick`. Click it.
3. Build the graph from the images below.
4. On the move node, set `Sweep` to `true`. This stops the enemies from walking through fences and stall props.

![Tick move, part 1 of 2](<IMG>)

*BP_Enemy_Melee, event Tick (part 1 of 2): guard the tick with IsValid on PlayerRef.*

![Tick move, part 2 of 2](<IMG>)

*BP_Enemy_Melee, event Tick (part 2 of 2): direction to the player, scaled by MoveSpeed and Delta
Seconds, applied with sweep.*

Use **Add Movement Input** with the direction to the player. Do not move the actor with a raw world offset. That way Character Movement keeps gravity, step-up and collision working.

---

## 6. The crystal enemy — `BP_Enemy_Caster_Greel` (Character)

This section builds the ranged enemy. It charges, then fires a laser bolt from the top of its body. It is a **Character** with a **Skeletal Mesh**: your rigged crystal monster. It walks with `A_CrystalMonster_Walk` and casts with `A_CrystalMonster_Cast`.

### 6.1 Import the rigged crystal monster (yours)

You have three files. The first is the body. The other two hold only animation:

```
c9530917-..._character_meshyrig.fbx          ← body, 48 bones
e84fc3ba-..._mage_soell_cast_1.fbx           ← cast animation
142f36c1-..._Slow_Orc_Walk.fbx               ← walk animation
```

The older remeshed file, `1e09d7a4-..._remesh_tri.fbx`, has no bones and no animations. Ignore it now that you have the rigged file.

**6.1.1 The body**

1. In the Content Browser, open `Content/Greel/Meshes`. Section 3.4.1 shows how to make it if it is missing.
2. Drag `..._character_meshyrig.fbx` into that folder.
3. In the import window:
   - **Mesh → Skeletal Mesh**: on (the default when bones are present).
   - **Skeleton**: click **Create New Skeleton**. Type `SKEL_CrystalMonster`. Press `Enter`.
   - Click **Import All**.
4. You get `SK_CrystalMonster`. Double-click it. It should stand upright in a T-pose. Its textures import next to it (`Image_0`, `Image_1`, `texture_0_roughness`, `texture_0_metallic`). Meshy puts them inside the FBX.
5. Make the material `M_CrystalMonster` as in section 3.4.3, using these textures. Then set element 0 on `SK_CrystalMonster` to it.

**6.1.2 The animations**

Do this twice: once for the cast file, once for the walk file.

1. Drag the FBX into `Content/Greel/Meshes`.
2. In the import window, set **Mesh → Skeletal Mesh: OFF**. This step matters. If it stays on, you import a second, duplicate monster.
3. Set **Skeleton** to `SKEL_CrystalMonster`. Pick it from the dropdown. Do not create a new skeleton.
4. Set **Animation → Import Animations: on**, **Frame Rate** 30 fps, **Animation Length** Imported.
5. Click **Import All**. You get assets with a green stick-figure icon. These are the animation takes.
6. Rename them (`F2`). The cast take becomes `A_CrystalMonster_Cast`. The walk take becomes `A_CrystalMonster_Walk`.
7. Open each one and press Play. For the cast, the monster raises its arms. For the walk, it steps forward. If either looks frozen or twisted, the bones did not match. Import it again and check that you picked `SKEL_CrystalMonster`, not a new skeleton.

### 6.2 Create the caster and put the rigged monster on it

1. Right-click `BP_EnemyBase_Greel`. Click **Create Child Blueprint Class**. Name it `BP_Enemy_Caster_Greel`.
2. Open it. Click `Body`, the static mesh from the parent. Set **Static Mesh** to **None**. The crystal body no longer uses it. Leave the component in place. Only clear its mesh, so the placeholder cube does not show through the monster.
3. Click the inherited `Mesh` (`CharacterMesh0`). This is the Skeletal Mesh Component. The caster is the only skeletal enemy of the three, so this is the correct slot for its body. Set **Skeletal Mesh Asset** to `SK_CrystalMonster` (`/Game/Greel/Meshes/SK_CrystalMonster`).
4. Set **Materials → Element 0** to `M_CrystalMonster` if it is not already set.
5. Set **Transform → Location → Z** to `-88`. Set **Scale** to fit the capsule. Start at `0.6`, because Meshy meshes import large.
6. With `Mesh` still selected, set **Animation Mode** to **Use Animation Asset**. Set **Anim to Play** to `A_CrystalMonster_Walk`, with **Looping** on. The monster now steps in place while Character Movement carries it. Its walk never snaps back to the T-pose.
7. Leave **Anim Class** empty. The graph in 6.5 plays the cast animation. That is simpler than an Animation Blueprint and works with any clip.

Why the rig goes on `Mesh` and not `Body`: `Body` is a **Static Mesh Component**. Its **Static Mesh** dropdown lists only static meshes, so `SK_CrystalMonster` (a skeletal mesh) never appears there. A child Blueprint can change a parent component's settings, but it cannot change that component's class. So `Body` cannot become skeletal either. The caster is the one skeletal enemy of the three. The two melee enemies stay static on `Body`.

### 6.3 Add the `Core` socket

The laser comes out of the top of the body. So put a socket on the skeleton:

1. Double-click `SKEL_CrystalMonster`. In the Content Browser it has a skeleton icon.
2. In the **Skeleton Tree** panel, expand the bones. Find the head (the highest bone above the neck). Right-click it. Click **Add Socket**.
3. Name the socket `Core`. In the Details panel, set **Relative Location** to lift it above the head, for example `X = 0, Y = 0, Z = 20`.
4. Click **Save**. The `Get Socket Transform` node in 6.5 reads this socket while the game runs.

If you cannot find the right bone, put the socket on the chest. The beam then starts lower on the body.

### 6.4 Variables

| Name | Type | Default value |
| --- | --- | --- |
| AttackRange | Float | 2000.0 |
| FireInterval | Float | 2.5 (seconds, looping) |
| ChargeTime | Float | 0.6 (seconds) |
| LaserDamage | Float | 20.0 |

Notes: turn on `Instance Editable` for all four.

### 6.5 The shot and the charge effect

Custom events and overridden events:

| Event | Trigger | Purpose |
| --- | --- | --- |
| FireLaser | `Set Timer by Event`, `FireInterval`, looping | One cannon shot, if the player is in range |

Steps:

1. Right-click the Event Graph. Type `Event BeginPlay`. Click it.
2. Add **Set Timer by Event**. Set **Time** to `FireInterval`. Tick **Looping**.
3. Drag the red delegate pin into empty space. Click **Create Event**. Name it `FireLaser`.
4. Build the graph from the images below.
5. Add the charge effect. Click **+ Add**. Search `Niagara`. Click **Niagara**. Set **Niagara System Asset** to `NS_StarTrack_Medium`. Tick **Auto Activate**. In the Details panel, tick **Auto Destroy** so the effect does not stay on.
6. The two **Play Animation** nodes give the monster its cast. One plays `A_CrystalMonster_Cast` as the charge starts. The other restores `A_CrystalMonster_Walk` after the bolt fires.

![Laser cannon, part 1 of 3](<IMG>)

*BP_Enemy_Caster_Greel, event FireLaser (part 1 of 3): the looping timer only checks range.*

![Laser cannon, part 2 of 3](<IMG>)

*BP_Enemy_Caster_Greel, event FireLaser (part 2 of 3): the cast animation, the charge star at the
Core socket and the charge sound, then a ChargeTime wait.*

![Laser cannon, part 3 of 3](<IMG>)

*BP_Enemy_Caster_Greel, event FireLaser (part 3 of 3): the beam spawns from the Core socket, and the
walk loop resumes so the monster never freezes in the cast pose.*

### 6.6 `BP_LaserBeam` — the bolt (Actor)

This is an **Actor**. A projectile does not walk.

1. Click **Add → Blueprint Class**. Pick **Actor**. Name it `BP_LaserBeam`.
2. Click **+ Add**. Search `Sphere Collision`. Set **Sphere Radius** to `24`.
3. Click **+ Add**. Search `Static Mesh`. Set **Static Mesh** to `Glow` (`/Game/FreeStylizedLaserBeamVFX/Meshes/Glow`).
4. Set **Material** on the mesh to `MI_Cylinder_01`. Scale the mesh to a long, thin bolt, for example `0.4, 0.4, 3.0`.
5. Click **+ Add**. Search `Projectile Movement`. Set **Initial Speed** to `2400`, **Gravity Scale** to `0`, and **Projectile Gravity Scale** to `0`.
6. Click **+ Add**. Search `Niagara`. Set **Niagara System Asset** to `NS_Laser_01`. Tick **Auto Activate**. This is the beam glow that travels with the bolt.
7. Set **Collision Presets** on the sphere to **Overlap All Dynamic**. Tick **Generate Overlap Events**.
8. Add a Float variable `Damage`, default `20`.
9. Build the graph from the images below. For the impact, use **Spawn System at Location** with `NS_Hit_01`.

![Laser beam, part 1 of 2](<IMG>)

*BP_LaserBeam, BeginPlay (part 1 of 2): ProjectileMovement velocity and a lifespan cap.*

![Laser beam, part 2 of 2](<IMG>)

*BP_LaserBeam, On Component Begin Overlap (part 2 of 2): only the Player tag takes damage; every
impact spawns the impact Niagara before the actor dies.*

Only the `Player` tag takes damage. Walls and other enemies stop the bolt. You build this graph by hand on this Blueprint. No node in it is copied from another asset.

### 6.7 Put the cannon on the enemy (optional)

The pack has a cannon mesh. Use it if you want a visible weapon.

1. Open `BP_Enemy_Caster_Greel`.
2. Click **+ Add**. Search `Static Mesh`. Click **Static Mesh Component**.
3. Set **Static Mesh** to `LaserCannon` (`/Game/FreeStylizedLaserBeamVFX/Meshes/LaserCannon`).
4. Set **Transform → Location** so it sits on the front of the monster. Drag the component onto `Mesh` so it follows the body.
5. Set **Collision Presets** to **NoCollision**.

---

## 7. Waves until the cathedral — three Actor Blueprints

The level is a chain of zones along the roads: town row, west arena, centre arena and bazaar approach. Each zone is a `BP_ZoneWaveManager_Greel` actor on the road. One `BP_WaveDirector_Greel` runs the chain. When the last zone clears, the cathedral gate opens and the boss trigger arms.

All three assets in this section are **Actor Blueprints**. None of them moves.

### 7.1 `BP_ZoneWaveManager_Greel` (Actor, one per zone)

Each zone manager sits on one stretch of road and runs one fight. It spawns a wave, counts the kills and moves on when the last enemy falls.

| Name | Type | Default value |
| --- | --- | --- |
| EnemyClasses | Array of `BP_EnemyBase_Greel` class reference | Mix per zone |
| WaveSize | Integer | 4 |
| MaxWaves | Integer | 3 |
| TimeBetweenWaves | Float | 4.0 (seconds) |
| SpawnTag | Name | The zone's spawn-point tag |
| Wave | Integer | 1 |
| AliveCount | Integer | 0 |

To make an array: click the **Variable Type** dropdown. Search `BP_EnemyBase_Greel`. Pick **Class Reference**. Then click the grid icon to the right of the type and pick **Array**.

Function table. All four are local functions on `BP_ZoneWaveManager_Greel`. They are not in a Blueprint Function Library.

| Function | Inputs | Outputs | Pure | Purpose |
| --- | --- | --- | --- | --- |
| StartZone | none | none | no | Reset the counters, then spawn the first wave |
| SpawnWave | none | none | no | Loop `WaveSize` times, calling `SpawnEnemy` |
| SpawnEnemy | none | none | no | Spawn one random enemy at a random spawn point |
| StartNextWave | none | none | no | Wait, grow the wave, or end the zone |

Custom event table:

| Event | Trigger | Purpose |
| --- | --- | --- |
| OnEnemyDied | Called by each spawned enemy's `OnEnemyDied` dispatcher, bound in `SpawnEnemy` | Lower `AliveCount`. At zero, start the next wave |

Dispatcher table:

| Dispatcher | Inputs | Called in | Bound in |
| --- | --- | --- | --- |
| OnZoneCleared | none | `BP_ZoneWaveManager_Greel`, function `StartNextWave` | `BP_WaveDirector_Greel`, function `StartNextZone` |

Component table:

| Component | Class | Parent | Key properties |
| --- | --- | --- | --- |
| ZoneVolume | Sphere Collision | DefaultSceneRoot | Sphere Radius `2000`, Generate Overlap Events `true` |

Steps:

1. Click **Add → Blueprint Class**. Pick **Actor**. Name it `BP_ZoneWaveManager_Greel`.
2. Click **+ Add**. Search `Sphere`. Click **Sphere Collision**. This is the zone volume.
3. Set **Sphere Radius** to `2000`. Tick **Generate Overlap Events** in the Details panel.
4. Add the seven variables from the table above. Use **My Blueprint → +** next to **Variables**.
5. Add the four functions with **My Blueprint → +** next to **Functions**. Give each one no inputs and no outputs.
6. Add the custom event. Right-click the Event Graph. Click **Add Custom Event**. Name it `OnEnemyDied`.
7. Build the graph from the drawings below.

![StartZone](<IMG>)

*BP_ZoneWaveManager_Greel, function StartZone: counters reset, then the first wave goes out.*

![SpawnWave](<IMG>)

*BP_ZoneWaveManager_Greel, function SpawnWave: one loop body per enemy in the wave.*

![Spawn enemy, part 1 of 2](<IMG>)

*BP_ZoneWaveManager_Greel, function SpawnEnemy (part 1 of 2): a random class from EnemyClasses and a random actor carrying SpawnTag.*

![Spawn enemy, part 2 of 2](<IMG>)

*BP_ZoneWaveManager_Greel, function SpawnEnemy (part 2 of 2): spawn at the marker's transform, bind the new enemy's dispatcher, raise AliveCount.*

![OnEnemyDied](<IMG>)

*BP_ZoneWaveManager_Greel, custom event OnEnemyDied: each death lowers AliveCount, the last one asks for the next wave.*

![Next wave, part 1 of 2](<IMG>)

*BP_ZoneWaveManager_Greel, function StartNextWave (part 1 of 2): a beat between waves, then the wave counter goes up.*

![Next wave, part 2 of 2](<IMG>)

*BP_ZoneWaveManager_Greel, function StartNextWave (part 2 of 2): out of waves it fires OnZoneCleared, otherwise a bigger wave spawns.*

How one zone runs, in order:

1. The director calls `StartZone`. `Wave` becomes 1 and `AliveCount` becomes 0. Then `SpawnWave` runs.
2. `SpawnWave` calls `SpawnEnemy` `WaveSize` times. Each call picks a random class from `EnemyClasses`. It spawns that enemy at a random actor carrying the zone's `SpawnTag`. It binds the enemy's `OnEnemyDied` to the zone's own event. Then it raises `AliveCount` by 1.
3. Each kill lowers `AliveCount` by 1. At zero, `StartNextWave` runs.
4. `StartNextWave` waits `TimeBetweenWaves` and raises `Wave`. It compares `Wave` with `MaxWaves`. Past the limit, it fires `OnZoneCleared` and the zone ends. Otherwise `WaveSize` grows by 2 (4, then 6, then 8 enemies) and the next wave spawns.

Where the spawn points come from: place plain **Empty Actor** markers on the road in front of the player. Select one in the level. Open **Details → Actor → Tags**. Click **+** and type a tag such as `GreelZone1`. Put the same text in the zone's `SpawnTag`. `Get All Actors With Tag` finds the markers while the game runs. So dragging a marker in the level moves its spawn point.

### 7.2 `BP_WaveDirector_Greel` (Actor, one per level)

1. Click **Add → Blueprint Class**. Pick **Actor**. Name it `BP_WaveDirector_Greel`.
2. Add the variables below.

| Name | Type | Default value |
| --- | --- | --- |
| Zones | Array of Actor Object Reference | Zone managers, in road order |
| ZoneIndex | Integer | 0 |

3. Add the functions below. Click **+** next to **Functions**. Name each function. Then add inputs and outputs in the Details panel.

| Function | Inputs | Outputs | Pure | Purpose |
| --- | --- | --- | --- | --- |
| StartNextZone | none | none | no | Bind the current zone's dispatcher, then start the zone |
| HandleZoneCleared | none | none | no | Move to the next zone, or open the cathedral |
| ArmBossTrigger | none | none | no | Turn on the cathedral overlap |

4. Build both functions from the drawings below.

![StartNextZone, part 1 of 2](<IMG>)

*BP_WaveDirector_Greel, function StartNextZone (part 1 of 2): the guard is ZoneIndex against
Zones.Length.*

![StartNextZone, part 2 of 2](<IMG>)

*BP_WaveDirector_Greel, function StartNextZone (part 2 of 2): bind HandleZoneCleared to the zone
element, then start it.*

![HandleZoneCleared, part 1 of 2](<IMG>)

*BP_WaveDirector_Greel, function HandleZoneCleared (part 1 of 2): the last zone opens the
cathedral gate instead of advancing.*

![HandleZoneCleared, part 2 of 2](<IMG>)

*BP_WaveDirector_Greel, function HandleZoneCleared (part 2 of 2): arm the boss trigger; other
zones increment ZoneIndex and continue.*

The `Zones.Length - 1` branch stops the loop. The last entry in `Zones` is the cathedral court. Clearing it does not start another zone. It opens the gate and arms the boss trigger.

### 7.3 `BP_ZoneGate` (Actor, one per gap)

1. Click **Add → Blueprint Class**. Pick **Actor**. Name it `BP_ZoneGate`.
2. Click **+ Add**. Search `Cube`. Click **Static Mesh Component**. Set **Static Mesh** to `SM_Arena_Wall_4m` (`/Game/Greel/Meshes/SM_Arena_Wall_4m`), or to `Cube`.
3. Scale it to fill the arch or the road gap. Set **Collision Presets** to **BlockAll**.
4. Add two custom events: `Close` and `Open`.
5. `Close` sets **Actor Hidden In Game** to `false`, and **Collision Enabled** to **Query and Physics**.
6. `Open` sets **Actor Hidden In Game** to `true`, and **Collision Enabled** to **No Collision**.

![Zone gate](<IMG>)

*BP_ZoneGate, the two events: Close shows the wall and turns collision on; Open hides it and turns collision off.*

---


## 8. The hero — auto-shoot dual pistols (Character)

`BP_Hero` is a Character. It uses pixel-art flipbooks from `/Game/MC/Flipbooks/`. This section adds a target scan, an alternating shot and a muzzle flash, using assets from your library. **Do not make a new Blueprint.** Open the existing one at `/Game/Prototype/Blueprints/BP_Hero`.

### 8.1 Add the two muzzles

The hero art is a sprite. A sprite has no bones, so use two Scene Components as the muzzle points.

1. Open `BP_Hero`.
2. Click **+ Add**. Search `Scene`. Click **Scene Component**.
3. Press `F2`. Type `Muzzle_L`. Press `Enter`.
4. Set **Transform → Location** to the left pistol barrel. Start with `X = 40, Y = -20, Z = 0`. Adjust it in the viewport.
5. Do the same for `Muzzle_R`, with `Y = 20`.
6. Drag `Muzzle_L` and `Muzzle_R` onto the `Mesh` component, so they move with the hero.

### 8.2 Add the muzzle flash effect

1. Click **+ Add**. Search `Niagara`. Click **Niagara**.
2. Set **Niagara System Asset** to `NS_MuzzleFlash_02`.
3. Turn **Auto Activate** off. The flash must start on each shot, not when the game starts.
4. Set **Transform → Location** to `Muzzle_L`. Name the component `Flash_L`.
5. Copy it for `Muzzle_R`. Name it `Flash_R`.
6. In the graph, drag `Flash_L` into the event and call **Activate**. Do the same for `Flash_R` on the other Flip Flop branch. If the flash loops, call **Deactivate** after 0.1 s.

![Muzzle flash](<IMG>)

*BP_Hero, FireDualPistols: the Flip Flop sends each shot to one flash, so the two pistols flash in turn.*

For a pixel-art flash that matches the hero, use `FB_MuzzleFlash` (`/Game/Art/FX/FB_MuzzleFlash`) on a Paper Flipbook component instead.

### 8.3 Variables

| Name | Type | Default value |
| --- | --- | --- |
| AutoRange | Float | 2200.0 |
| BestTarget | Actor Object Reference | none |
| BestDistance | Float | 100000000.0 |
| TimeSinceLastShot | Float | 0.0 |
| FireCooldown | Float | 0.18 (seconds) |

### 8.4 Events

Custom events and overridden events:

| Event | Trigger | Purpose |
| --- | --- | --- |
| AutoShoot | `Set Timer by Event`, 0.15 s, looping | One target scan |
| FireDualPistols | Called by `AutoShoot` when a target exists | One alternating pistol shot |

Steps:

1. On **Event BeginPlay**, add **Set Timer by Event**. Set **Time** to `0.15`. Tick **Looping**. Drag the red delegate pin into empty space and click **Create Event**. Name it `AutoShoot`.
2. Build the graph from the images below.

![AutoShoot find, part 1 of 2](<IMG>)

*BP_Hero, event AutoShoot (part 1 of 2): BeginPlay starts the scan timer; each scan clears
BestTarget and loops over every BP_EnemyBase.*

![AutoShoot find, part 2 of 2](<IMG>)

*BP_Hero, event AutoShoot (part 2 of 2): keep the closest enemy inside AutoRange; when the loop
completes, fire.*

The Branch inside the loop keeps the **closest** enemy in range. It replaces `BestTarget` when the current target is none **or** when the new distance is smaller.

![Fire pistols, part 1 of 2](<IMG>)

*BP_Hero, event FireDualPistols (part 1 of 2): IsValid on BestTarget, then Flip Flop picks the left
or right muzzle.*

![Fire pistols, part 2 of 2](<IMG>)

*BP_Hero, event FireDualPistols (part 2 of 2): aim at BestTarget, spawn BP_HeroBullet, start the
muzzle flash.*

**Flip Flop** alternates between the left and right muzzle on every shot. The pistols fire left, right, left. `Make Rot From X` aims the bolt.

### 8.5 `BP_HeroBullet` (Actor)

| Name | Type | Default value |
| --- | --- | --- |
| Damage | Float | 10.0 |

Notes: turn on **Instance Editable** for `Damage`. You can then change the bolt's damage on each placed actor without opening the Blueprint.

1. Click **Add → Blueprint Class**. Pick **Actor**. Name it `BP_HeroBullet`.
2. Add a **Sphere Collision**. Set the radius to `12`.
3. Add a **Static Mesh**. Set it to `Glow` from the laser pack, scaled small. Set **Material** to `MI_Cylinder_01`.
4. Add **Projectile Movement**. Set **Initial Speed** to `3000` and **Gravity Scale** to `0`.
5. Add the variable from the table above.
6. On overlap, check for the `Enemy` tag. Call **Apply Damage** with `Damage`. Spawn `NS_Free_Magic_Hit1` at the impact. Then call **Destroy Actor**.
7. On BeginPlay, set **Life Span** to `2.0`. A bolt that hits nothing still disappears.
8. Build the graph from the drawings below.

![Bullet, part 1 of 2](<IMG>)

*BP_HeroBullet, Event Graph (part 1 of 2): a bolt that never hits anything is destroyed after two seconds.*

![Bullet, part 2 of 2](<IMG>)

*BP_HeroBullet, Event Graph (part 2 of 2): only actors tagged Enemy take damage; the hit spawns the magic impact, then the bolt destroys itself.*

---

## 9. The boss — `BP_CathedralBoss` (Actor)

The boss is an **Actor**. It never walks. It stands on the sigil circle and casts. Its body is **your Cosmic Deity mesh** from section 3.4 (`SKEL_Deity`). It is a **skeletal mesh**, so it plays `A_Deity_Cast` before every volley.

Because it is an Actor and not a Character, it has **no** `Mesh` component. There is no skeletal slot waiting for you. You add one yourself in step 2. That one component holds the boss's whole body: mesh, material, animation and the `Core` attach point.

### 9.1 Create the boss and add its body

1. Click **Add → Blueprint Class**. Pick **Actor**. Name it `BP_CathedralBoss`.
2. Click **+ Add**. Search `Skeletal Mesh`. Click **Skeletal Mesh Component**. Do not pick **Static Mesh**. `SKEL_Deity` has bones, so a Static Mesh Component cannot hold it. Rename the component `Body` if you like.
3. With that component selected, set **Mesh → Skeletal Mesh Asset** to `SKEL_Deity` (`/Game/Greel/Meshes/SKEL_Deity`).
4. Set **Animation → Animation Mode** to **Use Animation Asset**. Set **Anim to Play** to `A_Deity_Idle`. The boss breathes in place before the fight starts.
5. Check **Transform → Scale**. The deity imports at about mannequin size. Set it to `3.0` to make it boss-sized. Set **Location → Z** so its feet touch the floor. About `400` at scale 3 is a start. Adjust it in the viewport.
6. Still on the mesh component, set **Materials → Element 0** to `M_Deity`, if the import did not already set it.
7. Click **+ Add**. Search `Scene`. Click **Scene Component**. Name it `Core`. Set **Z** to the middle of the chest, about `300`. Drag `Core` onto the skeletal mesh. Light projectiles and the charge effect start here, at the centre of the body.
8. Click **+ Add**. Search `Sphere`. Click **Sphere Collision**. Set **Sphere Radius** to `250`. Set **Collision Presets** to **BlockAll**. This is the body the bullets hit.
9. Click **+ Add**. Search `BPC_Health_Greel`. Click it. Set **Max Health** to `1000`.
10. Add the variables below.

| Name | Type | Default value |
| --- | --- | --- |
| bAttacking | Boolean | false |
| bPhase2 | Boolean | false |
| AttackInterval | Float | 0.35 (seconds) |
| RingCount | Integer | 12 |
| SpinOffset | Float | 0.0 (degrees) |
| LightDamage | Float | 12.0 |

Notes: `Apply Phase2 Config` sets `AttackInterval = 0.22` and `RingCount = 16` when phase 2 starts. Turn on `Instance Editable` for the tuning values.

If you do not want to import your own mesh, replace the Skeletal Mesh Component with a Static Mesh Component that holds `SM_Crystal_Cluster` and `M_Crystal_Violet`. A static mesh cannot play `A_Deity_Cast`. So in section 9.1.1, add a 0.5 s **Delay** instead of the cast animation. Everything else in the boss (health, projectiles, phase 2) stays the same.

### 9.1.1 Telegraph every attack with the cast animation

In `BP_CathedralBoss`, make a small function called `CastWindup`. Call it from the pattern timer **instead of** calling `PickAttack` directly.

1. Click **+ Add → Function**. Name it `CastWindup`.
2. Add these nodes in order:

| Node | Set to |
| --- | --- |
| Play Animation (Target = the skeletal mesh) | `A_Deity_Cast`, **Looping** off |
| Spawn System at Location | `NS_StarTrack_Medium` at `Core`, the charging light star |
| Set Actor Scale 3D | `(1.05, 1.05, 1.05)`, then back to `1.0` after the delay. A small "inhale". |
| Delay | `0.45` seconds |
| then call | `PickAttack` |

![CastWindup, part 1 of 2](<IMG>)

*BP_CathedralBoss CastWindup (part 1 of 2): the cast animation and the charge star start together.*

![CastWindup, part 2 of 2](<IMG>)

*BP_CathedralBoss CastWindup (part 2 of 2): after the 0.45 s windup the real attack roll runs.*

Why this matters: `A_Deity_Cast` is about half a second long, the same length as the Delay. The player sees the boss raise its arms and the light star grow at its chest. Then the volley fires. This is the "hard to read, but fair" warning for the whole fight.

### 9.2 The trigger — `BP_CathedralBossTrigger` (Actor)

1. Click **Add → Blueprint Class**. Pick **Actor**. Name it `BP_CathedralBossTrigger`.
2. Add a **Sphere Collision**. Set **Sphere Radius** to `2500`. Turn on **Generate Overlap Events**.
3. Build the graph from the images below.

![Boss trigger, part 1 of 2](<IMG>)

*BP_CathedralBossTrigger, On Actor Begin Overlap (part 1 of 2): only the Player tag starts the
fight.*

![Boss trigger, part 2 of 2](<IMG>)

*BP_CathedralBossTrigger, On Actor Begin Overlap (part 2 of 2): seal the gate, start the boss,
remove the trigger so it cannot fire twice.*

### 9.3 The light projectile — `BP_LightProjectile` (Actor)

This is a new Actor Blueprint built from scratch, the same way as `BP_LaserBeam` in section 6.6. Do **not** make it a child of `BP_LaserBeam`. The boss bolt must change without changing the caster's bolt.

Components, in this order:

| Component | Class | Key properties |
| --- | --- | --- |
| Sphere | Sphere Collision | Sphere Radius `20`, Collision Presets **Overlap All Dynamic**, Generate Overlap Events `true` |
| Mesh | Static Mesh | `Glow` (`/Game/FreeStylizedLaserBeamVFX/Meshes/Glow`), Material `M_Rune_Red` (`/Game/Greel/Materials/M_Rune_Red`) or `M_Crystal_Cyan`, scale `0.3, 0.3, 2.0` |
| Movement | Projectile Movement | Initial Speed `900`, Gravity Scale `0`, Projectile Gravity Scale `0` |
| Trail | Niagara | `NS_Free_Magic_Projectile1`, Auto Activate `true` |

Steps:

1. Click **Add → Blueprint Class**. Pick **Actor**. Name it `BP_LightProjectile`.
2. Click **+ Add**. Search `Sphere Collision`. Set **Sphere Radius** to `20`. Set **Collision Presets** to **Overlap All Dynamic**. Turn on **Generate Overlap Events**.
3. Click **+ Add**. Search `Static Mesh`. Set **Static Mesh** to `Glow`. Set **Material** to `M_Rune_Red`. Set **Scale** to `0.3, 0.3, 2.0`, so the bolt is long and thin.
4. Click **+ Add**. Search `Projectile Movement`. Set **Initial Speed** to `900`, **Gravity Scale** to `0`, and **Projectile Gravity Scale** to `0`. This is slower than the caster's bolt, so the ring is easy to read.
5. Click **+ Add**. Search `Niagara`. Set **Niagara System Asset** to `NS_Free_Magic_Projectile1`. Turn on **Auto Activate**.
6. Add a Float variable `LightDamage`, default `12`.
7. Build the graph from the drawings below. The impact effect is `NS_Free_Magic_Hit1`.

![Light projectile, part 1 of 2](<IMG>)

*BP_LightProjectile, BeginPlay (part 1 of 2): ProjectileMovement carries the bolt at 900, and a
lifespan cap removes any bolt that never hits anything.*

![Light projectile, part 2 of 2](<IMG>)

*BP_LightProjectile, On Component Begin Overlap (part 2 of 2): only the Player tag takes
LightDamage; every impact spawns the magic impact before the actor dies.*

### 9.4 Attack patterns — hard to read, but fair

The goal: *extremely difficult to read, but possible*. You get that from **overlapping timings**, not from unfair attacks. Each pattern alone can be dodged. But the patterns drift out of step with each other.

![PickAttack, part 1 of 2](<IMG>)

*BP_CathedralBoss, event PickAttack (part 1 of 2): bAttacking blocks re-entry while a pattern is
still running.*

![PickAttack, part 2 of 2](<IMG>)

*BP_CathedralBoss, event PickAttack (part 2 of 2): the roll is wider in phase 2, so the harder
patterns start showing up before the switch itself.*

Phase 1 rolls `0..1`. Phase 2 rolls `0..3`.

**Pattern 0 — RingBurst** (the main attack):

![RingBurst, part 1 of 2](<IMG>)

*BP_CathedralBoss, event RingBurst (part 1 of 2): one evenly spaced ring of light projectiles.*

![RingBurst, part 2 of 2](<IMG>)

*BP_CathedralBoss, event RingBurst (part 2 of 2): the yaw grows by SpinOffset every volley, so the
gaps of one ring never line up with the gaps of the next.*

`RingCount = 12` projectiles form a circle. `SpinOffset` grows on every volley (`+17°` in phase 1, `+23°` in phase 2), so the safe gaps rotate. In phase 2, run the loop twice, with a second offset.

Before each volley, add the warning ring: **Spawn System at Location** with `NS_Free_Magic_Circle1` on the floor at the boss. It warns the player that a ring is coming, without showing the gaps.

**Pattern 1 — SpiralBeam:** a `Timeline` (float track 0→1, 2 s) drives a yaw that sweeps a beam around the arena once. Add the beam Niagara `NS_Laser_02` to a long `Glow` mesh. In phase 2, add a second, slower beam offset by 180°.

**Pattern 2 — SummonAdds:** spawns 3 `BP_Enemy_Melee_A` at the `SM_Arena_Pillar` meshes. In phase 2, also spawn one caster. Set a cap: if more than 6 enemies are alive, the roll picks again.

**Pattern 3 — CrossLaser** (phase 2 only): four beam actors from `Core`, along the four main directions, rotating slowly. The safe zones are the diagonals.

Timing: `AttackInterval = 0.35` s in phase 1, `0.22` s in phase 2. Patterns overlap because `bAttacking` covers only the moment of firing, not the flight of the projectiles.

### 9.5 Phase 2 at half health

Bound to `BPC_Health_Greel`'s `OnHealthChanged` dispatcher.

![Phase 2, part 1 of 3](<IMG>)

*BP_CathedralBoss, event OnHealthChanged (part 1 of 3): the half-health check, guarded by bPhase2
so it fires once.*

![Phase 2, part 2 of 3](<IMG>)

*BP_CathedralBoss, event OnHealthChanged (part 2 of 3): stop the current volley, clear the attack
timer.*

![Phase 2, part 3 of 3](<IMG>)

*BP_CathedralBoss, event OnHealthChanged (part 3 of 3): the sigil burst, camera shake and the
phase-2 config.*

Steps:

1. Add **Spawn System at Location** with `NS_Free_Magic_Area1` on the ritual circle.
2. Add **Spawn System at Location** with `NS_ActiveAtom` from `FreeNiagaraPack`, above the boss.
3. Call **Client Start Camera Shake** with a camera shake asset you choose. Leave it out if you have none.
4. Apply the phase-2 settings: `AttackInterval` 0.35 → 0.22, `RingCount` 12 → 16. Restart the timer.

The `bPhase2` guard stops the phase change from firing again on every hit after the half-health mark.

When the boss dies, run the win sequence: clear the timers, destroy every `BP_LightProjectile`, open the gate and start the victory dialogue.

---


## 10. Put it all in the level

Open the map `/Game/Maps/L_Greel_Map_v2`. This is the only map the guide uses.

1. Double-click `L_Greel_Map_v2` in the Content Browser to open it.
2. Open the Content Browser folder that holds your Blueprints.
3. Drag `BP_WaveDirector_Greel` into the viewport. It appears in the **Outliner** panel.
4. Drag one `BP_ZoneWaveManager_Greel` onto each road section, in the order the player walks.
5. Place the spawn markers. Drag one plain **Empty Actor** onto the road in front of each zone. Give it a tag: select it, click **Details → Actor → Tags → +**, and type `GreelZone1`. Click each zone manager and type the same text into its **Spawn Tag** variable in the Details panel.
6. Drag `BP_ZoneGate` into each arch between zones. Rotate and scale it with the **Scale** tool (press `R`).
7. Drag `BP_CathedralBossTrigger` over the cathedral court.
8. Drag `BP_CathedralBoss` onto `SM_Ritual_Circle`. If the circle is not in the map, drag `SM_Ritual_Circle` from `Content/Greel/Meshes` onto the floor first.
9. Select the director. In the Details panel, open **Zones**. Add each zone manager in road order. The last one is the cathedral court.
10. Press `Ctrl+S`.

Tags: give every enemy the tag `Enemy`. Give the hero the tag `Player`.

Damage numbers:

| Source | Damage | Where to change it |
| --- | --- | --- |
| Melee A | 15 | `BP_Enemy_Melee_A → ContactDamage` |
| Melee B | 20 | `BP_Enemy_Melee_B → ContactDamage` |
| Laser cannon | 20 | `BP_Enemy_Caster_Greel → LaserDamage` |
| Hero pistol bolt | 10 | `BP_HeroBullet → Damage` |
| Boss light projectile | 12 | `BP_LightProjectile → LightDamage` |

Tune them after the first playtest.

---

## 11. First test

1. Click **Compile** in every Blueprint you changed. Fix every red error.
2. Click **Play**.
3. Walk into the first zone. Enemies must spawn.
4. Let a melee enemy touch the hero. Health must drop once per second.
5. Let the caster see the hero. It must charge, then fire a glowing bolt.
6. Kill every enemy in the zone. The next wave must start after 4 seconds.
7. Clear every zone. The cathedral gate must open.
8. Walk into the court. The boss must start and the gate must close.
9. Shoot the boss to half health. The screen must shake and the attacks must speed up.
10. Press `Esc`.

If a step fails, look at section 13.

---

## 12. Optional effects from your library

Use this table when a section says "add an effect". Each effect is a Niagara system. Add it as a **Niagara** component, or spawn it with **Spawn System at Location**.

| Moment | Asset | Path |
| --- | --- | --- |
| Caster charge | `NS_MuzzleFlash_01` | `/Game/FreeStylizedLaserBeamVFX/VFX/MuzzleFlash/NS_MuzzleFlash_01` |
| Caster bolt glow | `NS_Laser_01` | `/Game/FreeStylizedLaserBeamVFX/VFX/NS_Laser_01` |
| Bolt hits a wall | `NS_Hit_01` | `/Game/FreeStylizedLaserBeamVFX/VFX/Hit/NS_Hit_01` |
| Hero pistol flash | `NS_MuzzleFlash_02` | `/Game/FreeStylizedLaserBeamVFX/VFX/MuzzleFlash/NS_MuzzleFlash_02` |
| Melee hit on hero | `NS_Free_Magic_Hit2` | `/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Hit2` |
| Enemy death | `NS_Free_Magic_Hit1` | `/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Hit1` |
| Boss ring warning | `NS_Free_Magic_Circle1` | `/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Circle1` |
| Boss projectile | `NS_Free_Magic_Projectile1` | `/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Projectile1` |
| Boss projectile hit | `NS_Free_Magic_Hit1` | `/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Hit1` |
| Phase-2 floor burst | `NS_Free_Magic_Area1` | `/Game/Free_Magic/VFX_Niagara/NS_Free_Magic_Area1` |
| Phase-2 sky burst | `NS_ActiveAtom` | `/Game/FreeNiagaraPack/Effects/NS_ActiveAtom` |
| Boss spawn portal | `NS_Worm-Hole` | `/Game/FreeNiagaraPack/Effects/NS_Worm-Hole` |

How to add a Niagara effect as a component:

1. Open the Blueprint.
2. Click **+ Add**. Search `Niagara`. Click **Niagara**.
3. In the Details panel, click **Niagara System Asset** and pick the effect.
4. Tick **Auto Activate** for a loop. Leave it off for a one-shot.
5. Set **Transform → Location** so the effect sits in the right place.

How to play a one-shot effect in the graph:

1. Add the node **Spawn System at Location**.
2. Click **System Template** and pick the effect.
3. Connect the white execution wire where the effect must play.
4. Feed **Location** from the actor location, or from `Get Socket Transform` or the `Core` component.

How to change a colour:

1. Find the `MI_` asset, for example `MI_Cylinder_01`, in the Content Browser.
2. Right-click it. Click **Create Material Instance**. Name it `MI_Cylinder_Caster`.
3. Open the new asset. In the Details panel, find the parameter group.
4. Tick the box next to a colour parameter. Click the colour bar and pick the colour.
5. Click **Save**. Assign the new material to the mesh.

---

## 13. When it breaks

| Symptom | Cause |
| --- | --- |
| The enemy does not move | `PlayerRef` is empty. Check the BeginPlay nodes. |
| The enemy moves but does not chase | `Add Movement Input` is missing. |
| The enemy falls through the floor | The mesh has collision. Set the mesh **Collision Presets** to **NoCollision**. |
| The mesh floats or sinks | Wrong `Z` offset. Adjust **Transform → Location → Z** on the body. |
| The mesh is tiny or huge | Import scale, or a wrong **Scale** value on the component. |
| A skeletal mesh will not appear in the **Static Mesh** dropdown | It never will. A Static Mesh Component holds only static meshes, and a child cannot change a component's class. Put skeletal art on `Mesh` (caster, section 6.2) or add a Skeletal Mesh Component (boss, section 9.1). |
| A grey cube shows through the caster | `Body` still holds the parent's placeholder `Cube`. Open `BP_Enemy_Caster_Greel`, select `Body`, and set **Static Mesh** to **None** (section 6.2 step 2). |
| A melee enemy is invisible | Its `Body` mesh was cleared instead of `Mesh`. Static melee art belongs on `Body`. The inherited `Mesh` is the one you empty (section 5.2 step 6). |
| The caster's mesh is missing | `SK_CrystalMonster` was put on `Body` and refused. Set it on the inherited `Mesh` (section 6.2 step 3). |
| The mannequin does not animate | **Anim Class** is empty. Set it to `ABP_Unarmed`. |
| The crystal monster T-poses | `Mesh` has no animation. Set **Animation Mode → Use Animation Asset** and **Anim to Play** to `A_CrystalMonster_Walk` (section 6.2 step 6). |
| The crystal monster is a duplicate or the wrong size | The animation FBX was imported with **Skeletal Mesh** on. Import it again with it off, onto `SKEL_CrystalMonster`. |
| The cast never plays | `A_CrystalMonster_Cast` was imported onto a different skeleton. Re-import it and pick `SKEL_CrystalMonster`. |
| The beam comes out of the feet | The `Core` socket is missing from `SKEL_CrystalMonster`, so `Get Socket Transform` returns the mesh origin (section 6.3). |
| The boss mesh does not animate | **Animation Mode** is not **Use Animation Asset**, or **Anim to Play** is empty. Set both (section 9.1 step 4). |
| `A_Deity_Cast` plays frozen or shows a wrong pose | Retarget it to the mannequin skeleton (section 3.4.4). |
| The boss is grey or checker | The textures are not imported, or `M_Deity` is not assigned to the mesh (section 3.4.3). |
| The effect plays at the wrong place | The Niagara component is not a child of the mesh. Drag it onto the mesh. |
| The effect never shows | **Auto Activate** is off, and nothing calls **Activate**. |
| The overlap never fires | **Generate Overlap Events** is off. |
| The bolt goes through enemies | Set **Collision Presets** to **Overlap All Dynamic**. |
| Nothing spawns in a zone | `EnemyClasses` is empty, or `SpawnTag` does not match a tagged marker. |
| Enemies spawn at the origin | No actor carries the zone's `SpawnTag`, so `Random Array Item` returned nothing. |
| A wave never ends | `SpawnEnemy` is not binding `OnEnemyDied`, or `AliveCount` is not going down. |

---

## 14. Optional store packs

You do not need these. Everything above works with your library. These are store links only if you want a different look later.

- Stylized Laser Beam VFX – Free (QP Phantom), free: [https://www.fab.com/listings/e63c140a-4ef9-448a-8e58-133ae1487534](https://www.fab.com/listings/e63c140a-4ef9-448a-8e58-133ae1487534)
- Niagara Laser Beam Weapon V3 (UEDEV), paid: [https://www.fab.com/listings/b776d3d2-5d87-4f8b-8466-d7bbb17ab2a4](https://www.fab.com/listings/b776d3d2-5d87-4f8b-8466-d7bbb17ab2a4)
- NEON WEX Free Muzzle Flash FX (Night447 Studios), free: [https://www.fab.com/listings/f81d7b34-525f-4700-9794-cb436a71dfb0](https://www.fab.com/listings/f81d7b34-525f-4700-9794-cb436a71dfb0)
- Ultimate Magic Projectiles VFX (maslow), paid: [https://www.fab.com/listings/79a29b77-25fb-41d1-bc46-148a2ce913cc](https://www.fab.com/listings/79a29b77-25fb-41d1-bc46-148a2ce913cc)

---

## 15. What I assumed

1. **Of the three enemies, two are static and one is skeletal.** Melee A and Melee B hold static meshes (`SM_Crystal`, `SM_Crystal2`) on the `Body` Static Mesh Component. The caster is the only skeletal enemy of the three. It holds `SK_CrystalMonster` on the inherited `Mesh`. The boss is skeletal as well. Every section that assigns a mesh states which component it uses. No section asks you to put a skeletal mesh on a Static Mesh Component.
2. **The crystal caster uses your rigged `SK_CrystalMonster`** (section 6.1) with your two clips (`A_CrystalMonster_Walk`, `A_CrystalMonster_Cast`). Its skeleton is `SKEL_CrystalMonster`, made at import. The older remeshed FBX (`1e09d7a4-..._remesh_tri`) has no bones and no takes. This guide ignores it.
3. **The boss is an Actor** with its own Skeletal Mesh Component holding your Cosmic Deity (`SKEL_Deity`). It never walks, so it does not need a Character or an AI controller.
4. **The map is `L_Greel_Map_v2`.**
5. **The damage numbers are starting values.**
6. **The health component is yours.** Section 4.1 builds `BPC_Health_Greel` from scratch, and every enemy and the boss use it. The prototype `BPC_Health` in `Content/Prototype/Blueprints/Combat/` is not used by this guide. `BP_Hero` keeps the health component it already has, because the hero's damage handling and HUD are outside this guide.
7. **Nothing is copied from an older Blueprint.** Every asset the guide creates starts from an empty **Add → Blueprint Class** and is built node by node. No step says "same graph as" another asset. The wave manager, director, zone manager, caster, bolts, laser beam, gate, trigger and boss are all new assets. The only existing asset the guide edits is `BP_Hero`, the playable character.

