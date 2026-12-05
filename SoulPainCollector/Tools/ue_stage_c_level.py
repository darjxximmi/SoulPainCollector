# Stage C: duplicate L_PixelTest -> /Game/Maps/L_World25D and dress it.
import unreal, math

LOG = []
def P(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    unreal.log("[25D] " + s)

EAL = unreal.EditorAssetLibrary
SRC_MAP = "/Game/L_PixelTest"
DST_MAP = "/Game/Maps/L_World25D"

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not EAL.does_asset_exist(DST_MAP):
    # Save-As copy (duplicate_asset does not copy World Partition external actors)
    les.load_level(SRC_MAP)
    src_world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    n_src = len(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())
    P("source actors", n_src)
    r = unreal.EditorLoadingAndSavingUtils.save_map(src_world, DST_MAP)
    P("save_map as copy", r)
else:
    P("map copy already exists")

ok = les.load_level(DST_MAP)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
P("loaded", ok, world.get_path_name())
if "L_World25D" not in world.get_path_name():
    raise RuntimeError("wrong world loaded, stopping")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = eas.get_all_level_actors()
P("actor count", len(actors))
if len(actors) < 50:
    raise RuntimeError("copy looks empty, stopping")

MI_FLOOR = EAL.load_asset("/Game/Art/Materials/MI_Floor")
MI_WALL = EAL.load_asset("/Game/Art/Materials/MI_Wall")

floors = walls = 0
for a in actors:
    if isinstance(a, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        mesh = smc.get_editor_property("static_mesh")
        mname = mesh.get_name() if mesh else ""
        s = a.get_actor_scale3d()
        if mname in ("SM_Template_Map_Floor", "Plane"):
            for i in range(smc.get_num_materials()):
                smc.set_material(i, MI_FLOOR)
            floors += 1
        elif mname == "SM_Cube" and max(s.x, s.y) >= 30:
            for i in range(smc.get_num_materials()):
                smc.set_material(i, MI_WALL)
            walls += 1
    if isinstance(a, unreal.PostProcessVolume):
        st = a.settings
        wb = st.weighted_blendables
        arr = list(wb.array)
        changed = False
        for b in arr:
            o = b.object
            if o and ("Pixelate" in o.get_name()):
                b.weight = 0.0; changed = True
        if changed:
            wb.array = arr; st.weighted_blendables = wb; a.settings = st
        P("postprocess pixelate weight->0", changed, [(x.object.get_name() if x.object else None, x.weight) for x in a.settings.weighted_blendables.array])
P("floors retextured", floors, "walls retextured", walls)

# ---- Place cards on free spots ----
CARD = EAL.load_blueprint_class("/Game/Art/Environment/BP_Card")
ROCK = EAL.load_asset("/Game/Art/Environment/SPR_Rock_Crystal")
TREE = EAL.load_asset("/Game/Art/Environment/SPR_Tree_Crystal") if EAL.does_asset_exist("/Game/Art/Environment/SPR_Tree_Crystal") else None

blockers = []
for a in actors:
    if isinstance(a, unreal.StaticMeshActor):
        mesh = a.static_mesh_component.get_editor_property("static_mesh")
        if mesh and mesh.get_name() in ("SM_Template_Map_Floor", "Plane", "SM_SkySphere"):
            continue
        o, e = a.get_actor_bounds(False)
        blockers.append((o, e))
    if isinstance(a, unreal.PlayerStart):
        blockers.append((a.get_actor_location(), unreal.Vector(350, 350, 200)))

def free(x, y, r):
    for o, e in blockers:
        if abs(x - o.x) < e.x + r and abs(y - o.y) < e.y + r:
            return False
    return True

def ground_z(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 2000), unreal.Vector(x, y, -500),
                                                 unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True)
    if hit:
        t = hit.to_tuple()
        return t[4].z if hasattr(t[4], "z") else 20.0
    return 20.0

placed = []
def place(kind, n, ring, r_block, extent, sprite, scale):
    cands = []
    for rad in ring:
        for k in range(48):
            ang = (k / 48.0) * 2 * math.pi + (0.3 if kind == "Rock" else 0.0)
            cands.append((rad * math.cos(ang), rad * math.sin(ang)))
    got = 0
    for (x, y) in cands:
        if got >= n: break
        if not free(x, y, r_block): continue
        if any((x - px) ** 2 + (y - py) ** 2 < 450 ** 2 for px, py in placed): continue
        z = ground_z(x, y)
        act = eas.spawn_actor_from_class(CARD, unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0))
        act.set_actor_label("Card_%s_%02d" % (kind, got + 1))
        art = [c for c in act.get_components_by_class(unreal.PaperSpriteComponent)][0]
        if sprite:
            art.set_sprite(sprite)
        art.set_relative_scale3d(unreal.Vector(scale, scale, scale))
        fp = [c for c in act.get_components_by_class(unreal.BoxComponent)][0]
        fp.set_box_extent(unreal.Vector(*extent))
        fp.set_relative_location(unreal.Vector(0, 0, extent[2]), False, False)
        blockers.append((unreal.Vector(x, y, z), unreal.Vector(extent[0], extent[1], extent[2])))
        placed.append((x, y)); got += 1
        P("placed", kind, round(x), round(y), round(z))
    return got

# Trees: real tree sprite if it exists, else rock sprite at 1.6x as a stand-in
nt = place("Tree", 8, [1000, 1250, 800, 1650], 120, (40, 40, 50), TREE or ROCK, 1.0 if TREE else 1.6)
nr = place("Rock", 8, [650, 900, 1150, 1450], 80, (25, 25, 30), ROCK, 1.0)
P("trees placed", nt, "(stand-in rock art)" if not TREE else "", "rocks placed", nr)

# Nav rebuild
try:
    unreal.SystemLibrary.execute_console_command(world, "RebuildNavigation")
    P("nav rebuild requested")
except Exception as e:
    P("WARN nav", e)

saved = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
P("saved dirty packages", saved)
open(unreal.Paths.project_dir() + "Tools/stage_c_out.txt", "w").write("\n".join(LOG))
