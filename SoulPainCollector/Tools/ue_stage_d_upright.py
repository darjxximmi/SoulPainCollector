# Stage D: upright sprites (Roll 0 / Yaw 90, Z scale 1.414), crisp box-mapped wall/floor material,
# and clean L_World25D of leftover L_PixelTest blockout geometry (L_PixelTest itself is never touched).
import unreal, os

LOG = []
def P(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); unreal.log("[25D] " + s)

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
SUB = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SDL = unreal.SubobjectDataBlueprintFunctionLibrary
UP_ROT = unreal.Rotator(roll=0.0, pitch=0.0, yaw=90.0)
ZS = 1.414

def comps(bp):
    res = {}
    for h in SUB.k2_gather_subobject_data_for_blueprint(bp):
        d = SDL.get_data(h); o = SDL.get_object(d); n = str(SDL.get_variable_name(d))
        if o is not None and n not in res: res[n] = o
    return res

def save_bp(path, bp):
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    P("saved", path, EAL.save_loaded_asset(bp, False), bp.get_editor_property("status"))

# ---- 1. Upright hero + card template ----
HP = "/Game/Prototype/Blueprints/BP_Hero"
hero = EAL.load_asset(HP); c = comps(hero)
fb = c["HeroFlipbook"]
fb.set_editor_property("absolute_rotation", True)
fb.set_editor_property("relative_rotation", UP_ROT)
fb.set_editor_property("relative_scale3d", unreal.Vector(1, 1, ZS))
save_bp(HP, hero)

CP = "/Game/Art/Environment/BP_Card"
card = EAL.load_asset(CP); c = comps(card)
art = c["Art"]
art.set_editor_property("absolute_rotation", True)
art.set_editor_property("relative_rotation", UP_ROT)
art.set_editor_property("relative_scale3d", unreal.Vector(1, 1, ZS))
save_bp(CP, card)

# ---- 2. Tree sprite (only if a valid PNG was provided) ----
TREE = None
src = unreal.Paths.project_dir() + "ArtSource/World/T_Tree_Crystal.png"
if os.path.exists(src):
    if not EAL.does_asset_exist("/Game/Art/Environment/T_Tree_Crystal"):
        t = unreal.AssetImportTask(); t.filename = src; t.destination_path = "/Game/Art/Environment"
        t.destination_name = "T_Tree_Crystal"; t.automated = True; t.save = True
        AT.import_asset_tasks([t])
    tex = EAL.load_asset("/Game/Art/Environment/T_Tree_Crystal")
    if tex:
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_PIXELS2D)
        tex.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
        tex.set_editor_property("srgb", True)
        EAL.save_loaded_asset(tex, False)
        sp = "/Game/Art/Environment/SPR_Tree_Crystal"
        TREE = EAL.load_asset(sp) if EAL.does_asset_exist(sp) else AT.create_asset("SPR_Tree_Crystal", "/Game/Art/Environment", unreal.PaperSprite, unreal.PaperSpriteFactory())
        TREE.set_editor_property("source_texture", tex)
        TREE.set_editor_property("source_uv", unreal.Vector2D(0, 0))
        TREE.set_editor_property("source_dimension", unreal.Vector2D(tex.blueprint_get_size_x(), tex.blueprint_get_size_y()))
        TREE.set_editor_property("pixels_per_unreal_unit", 1.0)
        TREE.set_editor_property("pivot_mode", unreal.SpritePivotMode.BOTTOM_CENTER)
        TREE.set_editor_property("default_material", EAL.load_asset("/Paper2D/MaskedUnlitSpriteMaterial"))
        EAL.save_loaded_asset(TREE, False)
        P("tree sprite ready", tex.blueprint_get_size_x(), tex.blueprint_get_size_y())
else:
    P("no tree PNG - tree cards keep the rock stand-in")

# ---- 3. Box-mapped pixel material (hard per-face projection, no smearing on side faces) ----
MP = "/Game/Art/Materials/M_PixelWorldBox"
if not EAL.does_asset_exist(MP):
    m = AT.create_asset("M_PixelWorldBox", "/Game/Art/Materials", unreal.Material, unreal.MaterialFactoryNew())
    wp = MEL.create_material_expression(m, unreal.MaterialExpressionWorldPosition, -900, 0)
    nrm = MEL.create_material_expression(m, unreal.MaterialExpressionVertexNormalWS, -900, 150)
    cu = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, -600, 0)
    cu.set_editor_property("code",
        "float3 n = abs(N);\n"
        "float2 uv = (n.z >= n.x && n.z >= n.y) ? Pos.xy : ((n.x >= n.y) ? float2(Pos.y, -Pos.z) : float2(Pos.x, -Pos.z));\n"
        "return uv / 128.0;")
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT2)
    i1 = unreal.CustomInput(); i1.set_editor_property("input_name", "Pos")
    i2 = unreal.CustomInput(); i2.set_editor_property("input_name", "N")
    cu.set_editor_property("inputs", [i1, i2])
    l1 = MEL.connect_material_expressions(wp, "", cu, "Pos")
    l2 = MEL.connect_material_expressions(nrm, "", cu, "N")
    ts = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -300, 0)
    ts.set_editor_property("parameter_name", "Tex")
    ts.set_editor_property("texture", EAL.load_asset("/Game/Art/Environment/T_Floor_Rock"))
    ts.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    l3 = MEL.connect_material_expressions(cu, "", ts, "UVs")
    l4 = MEL.connect_material_property(ts, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    r = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 250); r.set_editor_property("r", 1.0)
    l5 = MEL.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m); EAL.save_loaded_asset(m, False)
    P("M_PixelWorldBox links", l1, l2, l3, l4, l5)
box = EAL.load_asset(MP)
for n in ["MI_Floor", "MI_Wall"]:
    mi = EAL.load_asset("/Game/Art/Materials/" + n)
    tex = MEL.get_material_instance_texture_parameter_value(mi, "Tex")
    mi.set_editor_property("parent", box)
    MEL.set_material_instance_texture_parameter_value(mi, "Tex", tex)
    MEL.update_material_instance(mi); EAL.save_loaded_asset(mi, False)
    P("reparented", n, "->", MP, tex.get_name() if tex else None)

# ---- 4. Level L_World25D ----
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level("/Game/Maps/L_World25D")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if "L_World25D" not in world.get_path_name():
    raise RuntimeError("wrong world")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = eas.get_all_level_actors()

KEEP_MESHES = {"SM_Template_Map_Floor", "Plane", "SM_SkySphere"}
BLOCKOUT = {"SM_Cube", "SM_QuarterCylinder", "SM_QuarterCylinderOuter", "SM_Ramp", "SM_Cylinder", "SM_ChamferCube"}
deleted = []
for a in actors:
    if isinstance(a, unreal.StaticMeshActor):
        mesh = a.static_mesh_component.get_editor_property("static_mesh")
        mn = mesh.get_name() if mesh else ""
        if mn in BLOCKOUT and not a.get_actor_label().startswith("Wall25D_"):
            deleted.append(a.get_actor_label() or a.get_name())
            eas.destroy_actor(a)
P("deleted blockout actors", len(deleted))

# new edge walls (4000 x 4000 play area, matching the old boundary)
CUBE = EAL.load_asset("/Engine/BasicShapes/Cube")
MI_WALL = EAL.load_asset("/Game/Art/Materials/MI_Wall")
existing = {a.get_actor_label() for a in eas.get_all_level_actors()}
walls = [("Wall25D_N", (2050, 0, 100), (1, 42, 2)), ("Wall25D_S", (-2050, 0, 100), (1, 42, 2)),
         ("Wall25D_E", (0, 2050, 100), (40, 1, 2)), ("Wall25D_W", (0, -2050, 100), (40, 1, 2))]
for label, loc, sc in walls:
    if label in existing: continue
    w = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc), unreal.Rotator(0, 0, 0))
    w.set_actor_label(label)
    smc = w.static_mesh_component
    smc.set_static_mesh(CUBE)
    smc.set_material(0, MI_WALL)
    w.set_actor_scale3d(unreal.Vector(*sc))
    P("wall", label, loc, sc)

# cards upright
n = 0
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if not lab.startswith("Card_"): continue
    art = a.get_components_by_class(unreal.PaperSpriteComponent)[0]
    s = art.get_editor_property("relative_scale3d")
    base = s.x if s.x > 0 else 1.0
    if lab.startswith("Card_Tree") and TREE:
        art.set_sprite(TREE); base = 1.0
    art.set_editor_property("absolute_rotation", True)
    art.set_editor_property("relative_rotation", UP_ROT)
    art.set_relative_scale3d(unreal.Vector(base, base, base * ZS))
    a.modify()
    n += 1
P("cards made upright", n)

ps = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.PlayerStart)]
if ps:
    l = ps[0].get_actor_location(); ps[0].set_actor_location(unreal.Vector(l.x, l.y, 150), False, False)
    P("PlayerStart moved down to floor height (center platform removed)")

P("saved", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
open(unreal.Paths.project_dir() + "Tools/stage_d_out.txt", "w").write("\n".join(LOG))
