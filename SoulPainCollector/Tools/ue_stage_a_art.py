# Stage A: import world art, texture settings, sprites, flipbooks, materials.
import unreal, os

LOG = []
def P(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    unreal.log("[25D] " + s)

EAL = unreal.EditorAssetLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
AR = unreal.AssetRegistryHelpers.get_asset_registry()
MEL = unreal.MaterialEditingLibrary
SRC = unreal.Paths.project_dir() + "ArtSource/World/"

ENV = {"T_Floor_Rock": True, "T_Wall_Metal": True, "T_Tree_Crystal": False, "T_Rock_Crystal": False}
FX = ["T_Bullet", "T_Enemy_Crystal_Sheet", "T_MuzzleFlash_Sheet", "T_Shadow"]

# Paper2D importer default PPU (runtime copy; ini is edited separately)
try:
    pis = unreal.get_default_object(unreal.PaperImporterSettings)
    pis.set_editor_property("default_pixels_per_unreal_unit", 1.0)
    P("PaperImporterSettings PPU", pis.get_editor_property("default_pixels_per_unreal_unit"))
except Exception as e:
    P("WARN PaperImporterSettings", e)

def pixel_settings(tex, wrap=False):
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_PIXELS2D)
    tex.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
    tex.set_editor_property("srgb", True)
    if wrap:
        tex.set_editor_property("address_x", unreal.TextureAddress.TA_WRAP)
        tex.set_editor_property("address_y", unreal.TextureAddress.TA_WRAP)
    EAL.save_loaded_asset(tex, False)

def import_tex(name, dest):
    f = SRC + name + ".png"
    if not os.path.exists(f):
        P("SKIP missing source", f); return None
    path = dest + "/" + name
    if EAL.does_asset_exist(path):
        P("exists", path)
        return EAL.load_asset(path)
    t = unreal.AssetImportTask()
    t.filename = f; t.destination_path = dest; t.destination_name = name
    t.automated = True; t.replace_existing = False; t.save = True
    AT.import_asset_tasks([t])
    a = EAL.load_asset(path)
    P("imported" if a else "IMPORT FAILED", path)
    return a

textures = {}
for n, wrap in ENV.items():
    tx = import_tex(n, "/Game/Art/Environment")
    if tx:
        pixel_settings(tx, wrap); textures[n] = tx
for n in FX:
    tx = import_tex(n, "/Game/Art/FX")
    if tx:
        pixel_settings(tx); textures[n] = tx

# Existing hero textures + sprites
hero_tex = 0; hero_spr = 0
for a in AR.get_assets_by_path("/Game/MC/Flipbooks", recursive=True):
    cls = str(a.asset_class_path.asset_name)
    if cls == "Texture2D":
        pixel_settings(a.get_asset()); hero_tex += 1
    elif cls == "PaperSprite":
        s = a.get_asset()
        s.set_editor_property("pixels_per_unreal_unit", 1.0)
        s.set_editor_property("pivot_mode", unreal.SpritePivotMode.BOTTOM_CENTER)
        EAL.save_loaded_asset(s, False); hero_spr += 1
P("hero textures set", hero_tex, "hero sprites set", hero_spr)

MASKED = EAL.load_asset("/Paper2D/MaskedUnlitSpriteMaterial")

def make_sprite(name, dest, tex, pivot, uv=None, dim=None):
    path = dest + "/" + name
    if EAL.does_asset_exist(path):
        s = EAL.load_asset(path)
    else:
        s = AT.create_asset(name, dest, unreal.PaperSprite, unreal.PaperSpriteFactory())
    s.set_editor_property("source_texture", tex)
    if uv is None:
        uv, dim = (0, 0), (tex.blueprint_get_size_x(), tex.blueprint_get_size_y())
    if True:
        s.set_editor_property("source_uv", unreal.Vector2D(*uv))
        s.set_editor_property("source_dimension", unreal.Vector2D(*dim))
    s.set_editor_property("pixels_per_unreal_unit", 1.0)
    s.set_editor_property("pivot_mode", pivot)
    s.set_editor_property("default_material", MASKED)
    EAL.save_loaded_asset(s, False)
    P("sprite", path, s.get_editor_property("source_uv"), s.get_editor_property("source_dimension"))
    return s

BC = unreal.SpritePivotMode.BOTTOM_CENTER
if "T_Tree_Crystal" in textures:
    make_sprite("SPR_Tree_Crystal", "/Game/Art/Environment", textures["T_Tree_Crystal"], BC)
if "T_Rock_Crystal" in textures:
    make_sprite("SPR_Rock_Crystal", "/Game/Art/Environment", textures["T_Rock_Crystal"], BC)
if "T_Bullet" in textures:
    make_sprite("SPR_Bullet", "/Game/Art/FX", textures["T_Bullet"], unreal.SpritePivotMode.CENTER_CENTER)

def make_flipbook(name, dest, tex, fw, fh, n, fps, pivot):
    frames = [make_sprite("%s_F%d" % (name.replace("FB_", "SPR_"), i), dest, tex, pivot, (i * fw, 0), (fw, fh)) for i in range(n)]
    path = dest + "/" + name
    if EAL.does_asset_exist(path):
        fb = EAL.load_asset(path)
    else:
        fb = AT.create_asset(name, dest, unreal.PaperFlipbook, unreal.PaperFlipbookFactory())
    kfs = []
    for s in frames:
        k = unreal.PaperFlipbookKeyFrame()
        k.set_editor_property("sprite", s); k.set_editor_property("frame_run", 1)
        kfs.append(k)
    fb.set_editor_property("key_frames", kfs)
    fb.set_editor_property("frames_per_second", float(fps))
    fb.set_editor_property("default_material", MASKED)
    EAL.save_loaded_asset(fb, False)
    P("flipbook", path, fb.get_num_frames(), fps)

if "T_Enemy_Crystal_Sheet" in textures:
    make_flipbook("FB_Crystal", "/Game/Art/FX", textures["T_Enemy_Crystal_Sheet"], 64, 96, 4, 8, BC)
if "T_MuzzleFlash_Sheet" in textures:
    make_flipbook("FB_MuzzleFlash", "/Game/Art/FX", textures["T_MuzzleFlash_Sheet"], 32, 32, 4, 20, unreal.SpritePivotMode.CENTER_CENTER)

# ---------- Materials ----------
MD = "/Game/Art/Materials"
def new_material(name):
    path = MD + "/" + name
    if EAL.does_asset_exist(path):
        P("exists", path); return EAL.load_asset(path), False
    return AT.create_asset(name, MD, unreal.Material, unreal.MaterialFactoryNew()), True

m, fresh = new_material("M_PixelWorld")
if fresh:
    tobj = MEL.create_material_expression(m, unreal.MaterialExpressionTextureObjectParameter, -700, 0)
    tobj.set_editor_property("parameter_name", "Tex")
    tobj.set_editor_property("texture", textures.get("T_Floor_Rock"))
    tobj.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    size = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 200)
    size.set_editor_property("constant", unreal.LinearColor(128, 128, 128, 1))
    wat = MEL.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, -350, 0)
    wat.set_editor_property("material_function", EAL.load_asset("/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedTexture"))
    ok1 = MEL.connect_material_expressions(tobj, "", wat, "TextureObject")
    ok2 = MEL.connect_material_expressions(size, "", wat, "TextureSize")
    ok3 = MEL.connect_material_property(wat, "XYZ Texture", unreal.MaterialProperty.MP_BASE_COLOR)
    rough = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -350, 250)
    rough.set_editor_property("r", 1.0)
    ok4 = MEL.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    P("M_PixelWorld links", ok1, ok2, ok3, ok4)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)
pw = m

def mi(name, tex):
    path = MD + "/" + name
    if EAL.does_asset_exist(path):
        inst = EAL.load_asset(path)
    else:
        inst = AT.create_asset(name, MD, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    inst.set_editor_property("parent", pw)
    if tex:
        MEL.set_material_instance_texture_parameter_value(inst, "Tex", tex)
    MEL.update_material_instance(inst)
    EAL.save_loaded_asset(inst, False)
    P("MI", path, tex)
mi("MI_Floor", textures.get("T_Floor_Rock"))
mi("MI_Wall", textures.get("T_Wall_Metal"))

m, fresh = new_material("M_Shadow")
if fresh:
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    ts = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSample, -600, 0)
    ts.set_editor_property("texture", textures.get("T_Shadow"))
    ts.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -600, 250)
    k.set_editor_property("r", 0.4)
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, 100)
    a1 = MEL.connect_material_expressions(ts, "A", mul, "A")
    a2 = MEL.connect_material_expressions(k, "", mul, "B")
    a3 = MEL.connect_material_property(mul, "", unreal.MaterialProperty.MP_OPACITY)
    blk = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, -150)
    blk.set_editor_property("constant", unreal.LinearColor(0, 0, 0, 1))
    a4 = MEL.connect_material_property(blk, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    P("M_Shadow links", a1, a2, a3, a4)
    MEL.recompile_material(m)
    EAL.save_loaded_asset(m, False)

open(unreal.Paths.project_dir() + "Tools/stage_a_out.txt", "w").write("\n".join(LOG))
