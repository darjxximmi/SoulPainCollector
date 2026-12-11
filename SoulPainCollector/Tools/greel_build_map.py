"""Build /Game/Maps/L_Greel_Map: the Greel night map.

Layout comes from the solved Blender plan (ArtSource/Greel/greel_layout.json) and the
concept overview: western town row NW, two red-ring arenas, bazaar with fountain E,
gothic cathedral court SE, glowing roads, crystal groves, mesa rim.

All coordinates here are metres; M() converts to Unreal centimetres.
Set env GREEL_STAGE=smoke to build only ground/lighting (API smoke test).
"""
import json
import math
import os
import random
import unreal

M = 100.0
RNG = random.Random(20261209)
STAGE = os.environ.get("GREEL_STAGE", "full")
LEVEL = "/Game/Maps/L_Greel_Map"
KIT = "/Game/Greel/Meshes/"
GREEL = "/Game/Greel/Materials/"


FAB = {
 "sm_cliff_01":"/Game/LP_RocksandCliffs/sm_cliff_01","sm_cliff_05":"/Game/LP_RocksandCliffs/sm_cliff_05",
 "sm_cliff_11":"/Game/LP_RocksandCliffs/sm_cliff_11","sm_mountain_01":"/Game/LP_RocksandCliffs/sm_mountain_01",
 "sm_mountain_03":"/Game/LP_RocksandCliffs/sm_mountain_03","sm_rock_large_01":"/Game/LP_RocksandCliffs/sm_rock_large_01",
 "sm_rock_large_05":"/Game/LP_RocksandCliffs/sm_rock_large_05","sm_rock_flat_01":"/Game/LP_RocksandCliffs/sm_rock_flat_01",
 "sm_rock_flat_03":"/Game/LP_RocksandCliffs/sm_rock_flat_03","sm_rock_small_01":"/Game/LP_RocksandCliffs/sm_rock_small_01",
 "sm_rock_clump_01":"/Game/LP_RocksandCliffs/sm_rock_clump_01","sm_rock_arch_01":"/Game/LP_RocksandCliffs/sm_rock_arch_01",
 "SM_Rock_01":"/Game/FreePack-RocksStylized/SM_Rock_01","SM_Rock_03":"/Game/FreePack-RocksStylized/SM_Rock_03",
 "SM_Rock_07":"/Game/FreePack-RocksStylized/SM_Rock_07",
 "SM_Crystal1":"/Game/StylizedCrystal/SM_Crystal1","SM_Crystal3":"/Game/StylizedCrystal/SM_Crystal3",
 "SM_Crystal5":"/Game/StylizedCrystal/SM_Crystal5","SM_Crystals1":"/Game/StylizedCrystal/SM_Crystals1",
 "SM_Crystals4":"/Game/StylizedCrystal/SM_Crystals4","SM_Stone1":"/Game/StylizedCrystal/SM_Stone1",
 "SM_ISOA":"/Game/Ancient_Ruins/SM_ISOA","SM_ISOC":"/Game/Ancient_Ruins/SM_ISOC","SM_ISOD":"/Game/Ancient_Ruins/SM_ISOD",
 "SM_ISOE":"/Game/Ancient_Ruins/SM_ISOE","SM_ISOI":"/Game/Ancient_Ruins/SM_ISOI","SM_ISOL":"/Game/Ancient_Ruins/SM_ISOL",
 "SM_ArchA":"/Game/FantasyRuins/SM_ArchA","SM_Column_A":"/Game/FantasyRuins/SM_Column_A",
 "SM_Column1":"/Game/Gothic_props_1/SM_Column1","SM_Column3":"/Game/Gothic_props_1/SM_Column3",
 "SM_Pillar1":"/Game/Gothic_props_1/SM_Pillar1","SM_Arc":"/Game/Gothic_props_1/SM_Arc",
 "SM_Border1":"/Game/Gothic_props_1/SM_Border1","SM_Handrails1":"/Game/Gothic_props_1/SM_Handrails1",
 "SM_Steps":"/Game/Gothic_props_1/SM_Steps","SM_Gate":"/Game/Gothic_props_1/SM_Gate","SM_Block1":"/Game/Gothic_props_1/SM_Block1",
 "SM_Gothic_building_09":"/Game/Gothic_Environment/SM_Gothic_building_09",
 "SM_Shrub_01":"/Game/Nimikko_WesternTown/SM_Shrub_01","SM_Barrel_01":"/Game/Nimikko_WesternTown/SM_Barrel_01",
 "SM_Crate_01":"/Game/Nimikko_WesternTown/SM_Crate_01","SM_Lantern_01":"/Game/Nimikko_WesternTown/SM_Lantern_01",
 "SM_WagonWheel_01":"/Game/Nimikko_WesternTown/SM_WagonWheel_01","SM_Railing_01":"/Game/Nimikko_WesternTown/SM_Railing_01",
 "SM_PlankWall_01":"/Game/Nimikko_WesternTown/SM_PlankWall_01","SM_Door_01":"/Game/Nimikko_WesternTown/SM_Door_01",
 "SM_StoreSign_01":"/Game/Nimikko_WesternTown/SM_StoreSign_01","SM_Canopy_01":"/Game/Nimikko_WesternTown/SM_Canopy_01",
 "SM_His_Baz_Stall_Frame_Wood_02":"/Game/Scene_Bazaar_Vol1/Assets/MS/3D/SM_His_Baz_Stall_Frame_Wood_02",
 "SM_His_Baz_Stand_Wood_Worn_01":"/Game/Scene_Bazaar_Vol1/Assets/MS/3D/SM_His_Baz_Stand_Wood_Worn_01",
 "SM_His_Baz_Carpet_M_01":"/Game/Scene_Bazaar_Vol1/Assets/MS/3D/SM_His_Baz_Carpet_M_01",
 "SM_His_Baz_Sack_Jute_Stack_01":"/Game/Scene_Bazaar_Vol1/Assets/MS/3D/SM_His_Baz_Sack_Jute_Stack_01",
 "SM_His_Baz_Lamp_Metal_Ornate_02":"/Game/Scene_Bazaar_Vol1/Assets/MS/3D/SM_His_Baz_Lamp_Metal_Ornate_02",
 "SM_His_Baz_Container_Basket_Wicker_S_01":"/Game/Scene_Bazaar_Vol1/Assets/MS/3D/SM_His_Baz_Container_Basket_Wicker_S_01",
 "Elderberry_Dead_Large":"/Game/ProceduralNtr_vol2/pnp_v2_assets/Assets/eldeberry_bushes/Static_Meshes/Elderberry_Dead_Large",
 "Elderberry_Dead_Medium":"/Game/ProceduralNtr_vol2/pnp_v2_assets/Assets/eldeberry_bushes/Static_Meshes/Elderberry_Dead_Medium",
 "grass_clump_small01":"/Game/ProceduralNtr_vol2/pnp_v2_assets/Assets/grass/Static_Meshes/grass_clump_small01",
 "grass_patch_01":"/Game/ProceduralNtr_vol2/pnp_v2_assets/Assets/grass/Static_Meshes/grass_patch_01",
 "grass_patch_tall_01":"/Game/ProceduralNtr_vol2/pnp_v2_assets/Assets/grass/Static_Meshes/grass_patch_tall_01",
 "rock_a":"/Game/ProceduralNtr_vol2/pnp_v2_assets/Assets/rocks/rock_a/rock_a",

}

EAL = unreal.EditorAssetLibrary
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

_log = []
def P(*a):
    s = " ".join(str(x) for x in a)
    _log.append(s)
    unreal.log("[GREEL] " + s)


# ---------------------------------------------------------------- asset helpers
_cache = {}
NAME2PATH = {}
_reg = os.path.join(unreal.Paths.project_dir(), "Saved", "greel_pack_registry.json")
if os.path.exists(_reg):
    for _root, _rows in json.load(open(_reg)).items():
        for _pkg, _nm, _cls in (_rows or []):
            if _cls == "StaticMesh":
                NAME2PATH.setdefault(_nm, _pkg)


def mesh(name):
    if name not in _cache:
        path = (name if name.startswith("/")
                else KIT + name if name.startswith("SM_Town") or name.startswith("SM_Road")
                or name.startswith("SM_Arena") or name.startswith("SM_Bazaar") or name.startswith("SM_Stall")
                or name.startswith("SM_Well") or name.startswith("SM_Ritual") or name.startswith("SM_Cathedral")
                or name.startswith("SM_Statue") or name.startswith("SM_Gate_Broken") or name.startswith("SM_Lamp")
                or name.startswith("SM_Neon") or name.startswith("SM_Holo") or name.startswith("SM_Lantern")
                or name.startswith("SM_Brazier") or name.startswith("SM_BurnBarrel") or name.startswith("SM_Wagon")
                or name.startswith("SM_WaterTower") or name.startswith("SM_SatDish") or name.startswith("SM_Cable")
                or name.startswith("SM_StringLights") or name.startswith("SM_CrystalTree") or name.startswith("SM_Crystal_")
                or name.startswith("SM_Boardwalk") or name.startswith("SM_Fence") or name.startswith("SM_Crate")
                or name.startswith("SM_Barricade") or name.startswith("SM_Zone")
                else NAME2PATH.get(name) or FAB.get(name) or KIT + name)
        m = EAL.load_asset(path)
        if m is None:
            raise RuntimeError("missing mesh " + path)
        b = m.get_bounds()
        e = b.box_extent
        _cache[name] = (m, (e.x, e.y, e.z), (b.origin.x, b.origin.y, b.origin.z))
    return _cache[name]


def size(name):
    return mesh(name)[1]


def fit_scale(name, target_m):
    """Uniform scale that makes the mesh's larger footprint equal target_m metres."""
    ext = mesh(name)[1]
    cur = max(ext[0], ext[1]) * 2.0 / M
    if cur <= 0:
        return 1.0
    return target_m / cur


MISSING = set()
def spawn(mesh_name, loc_m, yaw=0.0, scale=1.0, label="", z_fit=True, pitch=0.0):
    """Spawn a static mesh actor. loc_m is metres; z is the pivot height unless z_fit."""
    try:
        m, ext, org = mesh(mesh_name)
    except Exception:
        MISSING.add(mesh_name)
        return None
    loc = unreal.Vector(loc_m[0] * M, loc_m[1] * M, loc_m[2] * M)
    ac = None
    if z_fit:
        loc.z -= (org[2] - ext[2]) * scale
    ac = EAS.spawn_actor_from_class(unreal.StaticMeshActor, loc, unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    if ac is None:
        raise RuntimeError("spawn failed: " + mesh_name)
    ac.static_mesh_component.set_static_mesh(m)
    if scale != 1.0:
        ac.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    if label:
        ac.set_actor_label(label)
    return ac


def spawn_fit(mesh_name, loc_m, target_m, yaw=0.0, label=""):
    """Spawn a mesh scaled so its larger footprint is target_m metres."""
    m, ext, org = mesh(mesh_name)
    cur = max(ext[0], ext[1]) * 2.0 / M
    s = target_m / cur if cur > 0 else 1.0
    ac = EAS.spawn_actor_from_class(unreal.StaticMeshActor,
                                    unreal.Vector(loc_m[0] * M, loc_m[1] * M, loc_m[2] * M),
                                    unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    ac.static_mesh_component.set_static_mesh(m)
    ac.set_actor_scale3d(unreal.Vector(s, s, s))
    loc = ac.get_actor_location()
    ac.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z - (org[2] - ext[2]) * s), False, False)
    if label:
        ac.set_actor_label(label)
    return ac


def scatter(mesh_names, count, region, scale_range, yaw_random=True, z=0.0, label="scatter",
            keep_out=None, min_dist=0.0):
    """Random placement inside (x0, y0, x1, y1) metres."""
    x0, y0, x1, y1 = region
    placed = []
    tries = 0
    while len(placed) < count and tries < count * 40:
        tries += 1
        x = RNG.uniform(x0, x1)
        y = RNG.uniform(y0, y1)
        if keep_out and any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in keep_out):
            continue
        if min_dist and any(math.hypot(x - px, y - py) < min_dist for px, py in placed):
            continue
        tgt = RNG.uniform(*scale_range)
        spawn_fit(RNG.choice(mesh_names), (x, y, z), tgt, RNG.uniform(0, 360) if yaw_random else 0.0, label)
        placed.append((x, y))
    return placed


def comp(ac, cls):
    c = ac.get_component_by_class(cls)
    if c is None:
        raise RuntimeError("no %s on %s" % (cls, ac.get_class().get_name()))
    return c


def light(loc_m, color, intensity, radius, label="", cone=0.0):
    ac = EAS.spawn_actor_from_class(unreal.PointLight, unreal.Vector(loc_m[0] * M, loc_m[1] * M, loc_m[2] * M))
    c = comp(ac, unreal.PointLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_light_color(unreal.LinearColor(color[0], color[1], color[2], 1.0))
    c.set_intensity(intensity)
    c.set_attenuation_radius(radius * M)
    c.set_editor_property("cast_shadows", False)
    if cone:
        c.set_editor_property("source_radius", cone * M)
    ac.set_actor_label(label or "L")
    return ac


AMBER = (1.0, 0.52, 0.16)
PINK = (1.0, 0.18, 0.66)
CYAN = (0.18, 0.82, 1.0)
VIOLET = (0.62, 0.34, 1.0)
FIRE = (1.0, 0.42, 0.12)
RED = (1.0, 0.12, 0.16)


# ---------------------------------------------------------------- map layout (metres)
TOWN_Y = -160.0
TOWN_X0, TOWN_X1 = -168.0, 10.0
ARENA_A = (-96.0, -66.0, 16.0)
ARENA_B = (12.0, -26.0, 13.0)
BAZAAR = (76.0, -72.0, 27.0)
CATHEDRAL = (136.0, 138.0)
SIGIL = (136.0, 106.0, 17.0)

ROAD_MAIN = [(-210, -152), (-150, -150), (-96, -140), (-40, -128), (10, -112),
             (44, -92), (52, -70), (34, -52), (2, -40), (-16, -18), (-6, 14),
             (24, 44), (66, 62), (104, 76), (128, 98), (136, 122)]
ROAD_SPUR = [(44, -92), (60, -60), (70, -30), (74, 0), (78, 40), (90, 76)]
ROAD_RING_C = BAZAAR


def catmull(pts, samples):
    out = []
    p = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(len(p) - 3):
        p0, p1, p2, p3 = p[i], p[i + 1], p[i + 2], p[i + 3]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(tuple(pts[-1]))
    return out


def resample(path, step):
    pts = [path[0]]
    acc = 0.0
    for i in range(1, len(path)):
        ax, ay = path[i - 1]
        bx, by = path[i]
        seg = math.hypot(bx - ax, by - ay)
        while acc + seg >= step:
            t = (step - acc) / seg
            ax, ay = ax + (bx - ax) * t, ay + (by - ay) * t
            seg = math.hypot(bx - ax, by - ay)
            pts.append((ax, ay))
            acc = 0.0
        acc += seg
    return pts


def angle(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


# ---------------------------------------------------------------- build sections
def build_ground():
    plane = EAL.load_asset("/Engine/BasicShapes/Plane")
    mat = EAL.load_asset(GREEL + "M_Dirt_Road")
    pe = plane.get_bounds().box_extent
    gw, gh = 520.0 * M / (pe.x * 2.0), 560.0 * M / (pe.y * 2.0)
    for (label, sx, sy) in [("G_Ground", gw, gh)]:
        ac = EAS.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
        ac.static_mesh_component.set_static_mesh(plane)
        ac.set_actor_scale3d(unreal.Vector(sx, sy, 1))
        ac.set_actor_label(label)
        if mat:
            ac.static_mesh_component.set_material(0, mat)
    # dark under-skirt beyond the mesa rim
    ac = EAS.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, -150 * M, -200), unreal.Rotator(0, 0, 0))
    ac.static_mesh_component.set_static_mesh(plane)
    ac.set_actor_scale3d(unreal.Vector(gw * 3.0, gh * 3.0, 1))
    ac.set_actor_label("G_Abyss")
    if mat:
        ac.static_mesh_component.set_material(0, mat)


def build_lighting():
    sun = EAS.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000 * M))
    c = comp(sun, unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_intensity(0.55)
    c.set_light_color(unreal.LinearColor(0.42, 0.46, 0.95, 1))
    sun.set_actor_rotation(unreal.Rotator(roll=0, pitch=-52, yaw=200), False)
    sun.set_actor_label("L_Moon")

    sky = EAS.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 1500 * M))
    sc = comp(sky, unreal.SkyLightComponent)
    sc.set_mobility(unreal.ComponentMobility.MOVABLE)
    sc.set_intensity(0.32)
    sc.set_light_color(unreal.LinearColor(0.30, 0.26, 0.62, 1))
    sky.set_actor_label("L_Sky")

    fog = EAS.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0))
    fc = comp(fog, unreal.ExponentialHeightFogComponent)
    fc.set_editor_property("fog_density", 0.018)
    fc.set_editor_property("fog_height_falloff", 0.12)
    fc.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.10, 0.07, 0.24, 1))
    fc.set_editor_property("start_distance", 2000.0)
    fc.set_editor_property("enable_volumetric_fog", True)
    fc.set_editor_property("volumetric_fog_scattering_distribution", 0.4)
    fog.set_actor_label("L_Fog")

    ppv = EAS.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 100 * M))
    ppv.set_editor_property("unbound", True)
    s = ppv.get_editor_property("settings")
    for key, val in [("override_bloom_intensity", True), ("bloom_intensity", 2.2),
                     ("override_bloom_threshold", True), ("bloom_threshold", -0.4),
                     ("override_vignette_intensity", True), ("vignette_intensity", 0.55),
                     ("override_color_grading_lut", False),
                     ("override_auto_exposure_min_brightness", True), ("auto_exposure_min_brightness", 0.9),
                     ("override_auto_exposure_max_brightness", True), ("auto_exposure_max_brightness", 1.4),
                     ("override_scene_color_tint", True),
                     ("scene_color_tint", unreal.LinearColor(0.94, 0.92, 1.05, 1)),
                     ("override_film_slope", True), ("film_slope", 0.92),
                     ("override_film_toe", True), ("film_toe", 0.4)]:
        try:
            s.set_editor_property(key, val)
        except Exception as ex:
            P("pp skip", key, ex)
    ppv.set_editor_property("settings", s)
    ppv.set_actor_label("PP_Night")


def build_roads():
    road = "SM_Road_Straight_8m"
    rail = "SM_Fence_Rail_4m"
    for path, name in [(ROAD_MAIN, "RdMain"), (ROAD_SPUR, "RdSpur")]:
        pts = resample(catmull(path, 12), 3.9)
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            spawn(road, (b[0], b[1], 0), angle(a, b), 1.0, "%s_%03d" % (name, i))
            for side in (-1, 1):
                ax = a[0] + math.cos(math.radians(angle(a, b) + 90 * side)) * 5.0
                ay = a[1] + math.sin(math.radians(angle(a, b) + 90 * side)) * 5.0
                if i % 2 == 0:
                    spawn(rail, (ax, ay, 0), angle(a, b), 1.0, "%s_S%d_%03d" % (name, side, i))
        # lamp posts along the road
        for i in range(0, len(pts), 9):
            p = pts[i]
            spawn("SM_Lamp_Post", (p[0] + 6, p[1] + 6, 0), 0, 1.0, "%s_Lamp%03d" % (name, i))
            light((p[0] + 6, p[1] + 6, 4.4), AMBER, 2200, 26, "%s_LampL%03d" % (name, i))

    # bazaar ring road
    cx, cy, r = ROAD_RING_C
    n = 92
    for i in range(n):
        a0 = 360.0 * i / n
        a1 = 360.0 * (i + 1) / n
        p0 = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
        p1 = (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))
        spawn(road, (p0[0], p0[1], 0), angle(p0, p1), 1.0, "RdBazaar_%03d" % i)


def build_town():
    front = 180.0  # buildings face the road (+Y)
    xs = [-158, -132, -108, -84, -58, -32, -6]
    kinds = ["SM_Town_Saloon_A", "SM_Town_Shop_B", "SM_Town_Tower_D",
             "SM_Town_Workshop_C", "SM_Town_Shop_B", "SM_Gate_Broken", "SM_Town_Saloon_A"]
    for i, (x, k) in enumerate(zip(xs, kinds)):
        spawn(k, (x, TOWN_Y, 0), front + RNG.uniform(-4, 4), 1.0, "Town_%02d_%s" % (i, k))
        spawn("SM_Boardwalk_4m", (x, TOWN_Y + 9.5, 0), front, 1.0, "Walk_%02d" % i)
        if i % 2 == 0:
            spawn("SM_NeonSign_Bull", (x + 2, TOWN_Y + 10.5, 7.2), front, 1.0, "Neon_%02d" % i)
            light((x + 2, TOWN_Y + 12, 6.5), PINK, 3200, 22, "NeonL_%02d" % i, 0.6)
        else:
            spawn("SM_HoloBillboard", (x, TOWN_Y + 14, 11.5), front, 1.0, "Holo_%02d" % i)
            light((x, TOWN_Y + 16, 10.0), VIOLET, 3800, 30, "HoloL_%02d" % i, 1.2)
        spawn("SM_Lantern", (x - 4, TOWN_Y + 9.0, 3.6), front, 1.0, "Lantern_%02d" % i)
        light((x - 4, TOWN_Y + 9.0, 3.4), AMBER, 1500, 16, "LanternL_%02d" % i)
        # porch clutter
        for j in range(3):
            spawn(RNG.choice(["SM_Crate", "SM_Barricade_Scrap", "SM_SatDish"]),
                  (x + RNG.uniform(-7, 7), TOWN_Y + RNG.uniform(8, 13), 0),
                  RNG.uniform(0, 360), RNG.uniform(0.85, 1.15), "TownProp_%02d_%d" % (i, j))
    spawn("SM_WaterTower", (-176, TOWN_Y - 6, 0), 0, 1.0, "WaterTower")
    spawn("SM_SatDish", (14, TOWN_Y - 2, 0), 20, 1.0, "SatDish")
    spawn("SM_CableBundle", (-40, TOWN_Y + 8, 6.0), 0, 1.0, "Cables")
    for x in (-120, -60, 0):
        spawn("SM_StringLights", (x, TOWN_Y + 9, 5.2), front, 1.0, "Lights_%d" % x)
        light((x, TOWN_Y + 10, 4.6), AMBER, 900, 14, "LightsL_%d" % x)


def build_arena(center, label, gate=False):
    cx, cy, r = center
    spawn("SM_Arena_Floor", (cx, cy, 0), 0, fit_scale("SM_Arena_Floor", r * 2.0), label + "_Floor")
    n = 18
    for i in range(n):
        a = 360.0 * i / n
        px = cx + r * math.cos(math.radians(a))
        py = cy + r * math.sin(math.radians(a))
        spawn("SM_Arena_Wall_4m", (px, py, 0), a + 90, 1.0, "%s_Wall%02d" % (label, i))
        if i % 3 == 0:
            spawn("SM_Arena_Pillar", (px, py, 0), a + 90, 1.0, "%s_Pillar%02d" % (label, i))
    # red ritual ring on the ground
    spawn("SM_Ritual_Circle", (cx, cy, 0.4), 0, fit_scale("SM_Ritual_Circle", r * 2.0), label + "_Ring")
    light((cx, cy, 1.2), RED, 2600, r * 0.9, label + "_RingL")
    spawn("SM_BurnBarrel", (cx + r * 0.45, cy - r * 0.2, 0), 0, 1.0, label + "_Barrel")
    light((cx + r * 0.45, cy - r * 0.2, 1.8), FIRE, 2200, 12, label + "_FireL")
    spawn("SM_Wagon", (cx - r * 0.55, cy + r * 0.15, 0), RNG.uniform(0, 360), 1.0, label + "_Wagon")
    if gate:
        spawn("SM_Gate_Broken", (cx - r * 0.9, cy, 0), 90, 1.0, label + "_Gate")
        light((cx - r * 0.9, cy, 5.0), VIOLET, 3000, 14, label + "_GateL")
    for i in range(4):
        a = 90 * i + 30
        spawn("SM_Brazier", (cx + r * 0.78 * math.cos(math.radians(a)),
                             cy + r * 0.78 * math.sin(math.radians(a)), 0), 0, 1.0,
              "%s_Brazier%d" % (label, i))
        light((cx + r * 0.78 * math.cos(math.radians(a)),
               cy + r * 0.78 * math.sin(math.radians(a)), 2.0), FIRE, 1400, 10, "%s_BrL%d" % (label, i))


def build_bazaar():
    cx, cy, r = BAZAAR
    spawn("SM_Bazaar_Floor", (cx, cy, 0), 0, fit_scale("SM_Bazaar_Floor", r * 2.2), "Bazaar_Floor")
    spawn("SM_Well_Center", (cx, cy, 0), 0, 1.0, "Bazaar_Well")
    light((cx, cy, 3.2), AMBER, 3000, 20, "Bazaar_WellL")
    stalls = ["SM_Stall_Tent", "SM_Stall_Goods", "SM_Awning"]
    for i in range(12):
        a = 360.0 * i / 12
        px = cx + (r * 0.62) * math.cos(math.radians(a))
        py = cy + (r * 0.62) * math.sin(math.radians(a))
        yaw = a + 90
        spawn(stalls[i % 3], (px, py, 0), yaw, 1.0, "Bazaar_Stall%02d" % i)
        spawn("SM_Stall_Tent", (px * 1.06 - cx * 0.06, py * 1.06 - cy * 0.06, 0), yaw, 0.9,
              "Bazaar_Tent%02d" % i)
        if i % 2 == 0:
            light((px, py, 3.0), AMBER, 1500, 12, "Bazaar_L%02d" % i)
        for j in range(2):
            spawn(RNG.choice(["SM_Crate", "SM_Stall_Goods", "SM_Stall_Tent"]),
                  (px + RNG.uniform(-3, 3), py + RNG.uniform(-3, 3), 0),
                  RNG.uniform(0, 360), RNG.uniform(0.7, 1.0), "Bazaar_P%02d_%d" % (i, j))
    for i in range(10):
        a = 36 * i
        spawn("SM_Lantern", (cx + (r * 1.02) * math.cos(math.radians(a)),
                             cy + (r * 1.02) * math.sin(math.radians(a)), 4.0),
              a, 1.0, "Bazaar_Lantern%d" % i)
        light((cx + (r * 1.02) * math.cos(math.radians(a)),
               cy + (r * 1.02) * math.sin(math.radians(a)), 4.0), AMBER, 1200, 14, "Bazaar_LantL%d" % i)


def build_cathedral():
    cx, cy = CATHEDRAL
    spawn("SM_Gothic_building_09", (cx, cy - 14, 0), 0, 2.2, "Cath_Building")
    spawn("SM_Cathedral", (cx, cy - 14, 0), 0, 1.0, "Cath_Kit")
    light((cx, cy - 26, 16.0), RED, 5200, 34, "Cath_RoseL")
    # court floor
    sx, sy = SIGIL[0], SIGIL[1]
    spawn("SM_Bazaar_Floor", (sx, sy, 0), 0, fit_scale("SM_Bazaar_Floor", 62.0), "Cath_Court")
    spawn("SM_Ritual_Circle", (sx, sy, 0.5), 0, fit_scale("SM_Ritual_Circle", SIGIL[2] * 2.0), "Cath_Sigil")
    light((sx, sy, 1.4), RED, 4200, 26, "Cath_SigilL")
    # columns and statues framing the court
    for i, x in enumerate([sx - 26, sx - 14, sx + 14, sx + 26]):
        spawn("SM_Arena_Pillar", (x, sy + 20, 0), 0, 1.0, "Cath_Col%d" % i)
        spawn("SM_Statue_Knight", (x, sy - 20, 0), 180, 1.25, "Cath_Statue%d" % i)
    spawn("SM_Gate_Broken", (sx, sy - 26, 0), 0, 1.5, "Cath_Gate")
    for i in range(6):
        a = 0 + 60 * i
        px = sx + 24 * math.cos(math.radians(a))
        py = sy + 24 * math.sin(math.radians(a))
        spawn("SM_Brazier", (px, py, 0), 0, 1.1, "Cath_Brazier%d" % i)
        light((px, py, 2.2), FIRE, 1600, 11, "Cath_BrL%d" % i)
    for i in range(4):
        spawn("SM_Crate", (sx + RNG.uniform(-20, 20), sy + RNG.uniform(-18, 18), 0),
              RNG.uniform(0, 360), RNG.uniform(0.9, 1.3), "Cath_Prop%d" % i)


def build_nature():
    # mesa rim: cliffs + mountains ringing the map
    rim = []
    for i in range(46):
        a = 360.0 * i / 46
        r = RNG.uniform(238, 268)
        rim.append((r * math.cos(math.radians(a)), r * math.sin(math.radians(a))))
    for i, (x, y) in enumerate(rim):
        spawn_fit(RNG.choice(["sm_cliff_01", "sm_cliff_05", "sm_mountain_01", "sm_mountain_03",
                              "sm_rock_large_01", "sm_rock_large_05", "sm_cliff_11"]),
                  (x, y, -4), RNG.uniform(50.0, 95.0), RNG.uniform(0, 360), "Rim_%02d" % i)

    keep = [(x, TOWN_Y) for x in (-158, 0)] + [(BAZAAR[0], BAZAAR[1]), (CATHEDRAL[0], CATHEDRAL[1]),
                                               (ARENA_A[0], ARENA_A[1]), (ARENA_B[0], ARENA_B[1])]
    keep_out = [(x, y, 30) for x, y in keep]

    # crystal groves in the south and west
    groves = [(-190, 40, -110, 150), (-60, 90, 40, 210), (60, 150, 190, 235), (-40, -40, 60, 40)]
    for g in groves:
        scatter(["SM_CrystalTree_A", "SM_CrystalTree_B"], 16, g, (9.0, 15.0), keep_out=keep_out, min_dist=6)
        scatter(["SM_Crystal_Cluster", "SM_Crystal_Shard"], 22, g, (3.0, 6.0), keep_out=keep_out, min_dist=3)
        scatter(["SM_Crystal1", "SM_Crystal3", "SM_Crystal5", "SM_Crystals1", "SM_Crystals4"],
                22, g, (3.0, 7.0), keep_out=keep_out, min_dist=4)
    for i in range(14):
        x = RNG.uniform(-200, 200)
        y = RNG.uniform(-60, 220)
        if any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in keep_out):
            continue
        light((x, y, 2.4), VIOLET, RNG.uniform(900, 1800), RNG.uniform(9, 16), "CrysGlow%02d" % i)

    # scattered rocks and sand dunes across the open ground
    scatter(["sm_rock_flat_01", "sm_rock_flat_03", "sm_rock_small_01", "sm_rock_clump_01",
             "SM_Rock_01", "SM_Rock_03", "SM_Rock_07", "SM_Stone1"],
            110, (-210, -210, 210, 235), (4.0, 12.0), keep_out=keep_out, min_dist=5)
    scatter(["SM_Shrub_01", "grass_clump_small01", "grass_patch_01", "grass_patch_tall_01"],
            180, (-210, -210, 210, 235), (1.0, 2.2), keep_out=keep_out, min_dist=2)
    scatter(["Elderberry_Dead_Medium", "Elderberry_Dead_Large"], 26, (-200, -190, 200, 60),
            (7.0, 12.0), keep_out=keep_out, min_dist=12)
    scatter(["SM_ISOA", "SM_ISOC", "SM_ISOD", "SM_ISOE", "SM_ISOI", "SM_ISOL", "SM_ArchA", "SM_Column_A"],
            16, (-190, -180, 200, 60), (10.0, 18.0), keep_out=keep_out, min_dist=14)
    scatter(["SM_Column1", "SM_Column3", "SM_Pillar1", "SM_Arc", "SM_Border1", "SM_Handrails1"],
            26, (60, 80, 205, 215), (7.0, 12.0), keep_out=keep_out, min_dist=6)
    scatter(["SM_His_Baz_Stall_Frame_Wood_02", "SM_His_Baz_Stand_Wood_Worn_01"],
            9, (40, -96, 116, -46), (4.0, 6.0), keep_out=[(BAZAAR[0], BAZAAR[1], 8)])
    scatter(["SM_His_Baz_Carpet_M_01", "SM_His_Baz_Sack_Jute_Stack_01",
             "SM_His_Baz_Container_Basket_Wicker_S_01", "SM_His_Baz_Lamp_Metal_Ornate_02"],
            26, (40, -100, 118, -42), (1.2, 2.2), keep_out=[(BAZAAR[0], BAZAAR[1], 6)],
            yaw_random=True)


def build_player_start():
    ac = EAS.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-60 * M, -120 * M, 120))
    ac.set_actor_label("PS_Greel")


# ---------------------------------------------------------------- run
def main():
    build_ground()
    build_lighting()
    if STAGE == "smoke":
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        P("smoke save", unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL))
        return
    build_roads()
    build_town()
    build_arena(ARENA_A, "ArenaA", gate=False)
    build_arena(ARENA_B, "ArenaB", gate=True)
    build_bazaar()
    build_cathedral()
    build_nature()
    build_player_start()
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ok = unreal.EditorLoadingAndSavingUtils.save_map(world, LEVEL)
    target = LEVEL
    if not ok:
        target = LEVEL + "_v2"
        ok = unreal.EditorLoadingAndSavingUtils.save_map(world, target)
    P("saved", target, ok, "actors", len(EAS.get_all_level_actors()), "missing", sorted(MISSING))


main()
open(unreal.Paths.project_dir() + "Saved/greel_build_log.txt", "w").write("\n".join(_log))
