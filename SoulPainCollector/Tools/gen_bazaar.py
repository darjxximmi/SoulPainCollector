# Generates Tools/bazaar_build_ue.py: the in-editor script that fills the bazaar.
# Reads the real asset paths from disk, so no name guessing.
import math
import os

CONTENT = "Content"
PACK = "Scene_Bazaar_Vol1"
CX, CY, YAW0 = 4400.0, -1850.0, -12.0
FLOOR_Z = 20.0            # top of the bazaar oval
ROW_V = 405.0             # distance of each shop row from the oval centre line

paths = {}
for root, dirs, files in os.walk(os.path.join(CONTENT, PACK)):
    for f in files:
        if f.startswith("SM_") and f.endswith(".uasset"):
            name = f[:-7]
            rel = os.path.relpath(root, CONTENT).replace(os.sep, "/")
            paths[name] = "/Game/%s/%s.%s" % (rel, name, name)

missing = []


def A(name):
    if name not in paths:
        missing.append(name)
        return "/MISSING/" + name
    return paths[name]


def W(u, v):
    """Oval-local (u, v) to world (x, y)."""
    th = math.radians(YAW0)
    return (CX + u * math.cos(th) - v * math.sin(th),
            CY + u * math.sin(th) + v * math.cos(th))


ops = []


def put(asset, label, u, v, x=None, y=None, z=0.0, yaw=0.0, s=1.0, sy=None, sz=None):
    if x is None:
        x, y = W(u, v)
    ops.append((asset, label, round(x, 1), round(y, 1), round(z + FLOOR_Z, 1),
                round(yaw, 1), s, s if sy is None else sy, s if sz is None else sz))


# ---------------------------------------------------------------- food per shop
foods = [
    ("Chilli", ["SM_His_Baz_Food_Spice_Chilli_Red_01", "SM_His_Baz_Food_Spice_Chilli_Red_02",
                "SM_His_Baz_Food_Spice_Chilli_Red_03"]),
    ("Spice", ["SM_His_Baz_Food_Spice_Powder_Pile_01", "SM_His_Baz_Food_Spice_Turmeric_Pile_01",
               "SM_His_Baz_Food_Seeds_Carom_Pile_01"]),
    ("Nuts", ["SM_His_Baz_Food_Nuts_Almond_Pile_01", "SM_His_Baz_Food_Nuts_Walnut_Pile_01",
              "SM_His_Baz_Food_Fruit_Dates_Pile_01"]),
    ("Bread", ["SM_His_Baz_Food_Bread_Naan_01", "SM_His_Baz_Food_Bread_Pita_01",
               "SM_His_Baz_Food_Bowl_Hummus_S_01"]),
    ("Legume", ["SM_His_Baz_Food_Legume_Chickpea_Pile_01", "SM_His_Baz_Food_Lentils_Red_01",
                "SM_His_Baz_Tools_Sifter_Wicker_S_01"]),
    ("Garlic", ["SM_Food_Vegetable_Garlic_Fresh_01", "SM_Food_Vegetable_Garilc_Clove_01",
                "SM_Food_Vegetable_Zucchini_Fresh_01"]),
    ("Fruit", ["SM_Food_Fruit_Quince_Fresh_01", "SM_Food_Vegetable_Carrot_Purple_01",
               "SM_Food_Vegetable_Zucchini_Fresh_02"]),
    ("Pottery", ["SM_His_Baz_Tableware_Plate_Clay_S_01", "SM_His_Baz_Tableware_Plate_Clay_S_02",
                 "SM_His_Baz_Tableware_Bowl_Bamboo_S_01"]),
    ("Clay", ["SM_His_Baz_Container_Pot_Clay_S_01", "SM_His_Baz_Container_Pot_Clay_S_02",
              "SM_His_Baz_Container_Jug_Jute_M_01"]),
    ("Textile", ["SM_His_Baz_Carpet_Roll_M_01", "SM_His_Baz_Carpet_Roll_M_02",
                 "SM_His_Baz_Furniture_Cushion_Cloth_Pattern_01"]),
]

storage_sets = [
    ["SM_His_Baz_Storage_Crate_Wood_S_01", "SM_His_Baz_Sack_Jute_Closed_03"],
    ["SM_His_Baz_Storage_Chest_Wood_M_01_A", "SM_His_Baz_Sack_Jute_Open_01"],
    ["SM_His_Baz_Container_CarryBox_Wood_M_01", "SM_His_Baz_Sack_Jute_Closed_06"],
    ["SM_His_Baz_Storage_Crate_Wood_M_01_A", "SM_His_Baz_Sack_Jute_Stack_02"],
    ["SM_His_Baz_Storage_Box_Wood_S_01_A", "SM_His_Baz_Sack_Jute_Open_07"],
]

# ------------------------------------------------------------------------ shops
SHOP_U = [-1400.0, -700.0, 0.0, 700.0, 1400.0]
for idx, (tag, food) in enumerate(foods):
    row = 0 if idx < 5 else 1              # row 0 faces the aisle from the front side
    n = idx % 5
    yaw_shop = 180.0 if row == 0 else 0.0
    v_row = -ROW_V if row == 0 else ROW_V

    def shop_put(asset, part, px, py, z=0.0, yaw=0.0, s=1.0, sy=None, sz=None):
        if yaw_shop == 180.0:
            px, py = -px, -py
        put(asset, "Baz_S%02d_%s" % (idx, part), SHOP_U[n] + px, v_row + py,
            z=z, yaw=yaw_shop + yaw, s=s, sy=sy, sz=sz)

    lab = "%s%d" % (tag, idx)
    shop_put(A("SM_His_Baz_Stand_Frame_Wood_Covered_01"), "Body", 0, 80, s=1.95, sy=1.15, sz=1.0)
    shop_put(A("SM_His_Baz_Stall_Frame_Wood_02"), "Canopy", 0, -75, s=1.8, sy=1.7, sz=1.2)
    shop_put(A("SM_His_Baz_Platform_Wood_Old_01"), "Counter", 0, -140, s=1.55, sy=1.5, sz=1.05)
    for k, mesh in enumerate(food):
        fx = -115.0 + 115.0 * k
        shop_put(A(mesh), "Food%d" % k, fx, -140, z=72.0, s=1.5 if "SM_His" in mesh else 4.0,
                 yaw=(k * 37.0))
    shop_put(A("SM_His_Baz_Container_Basket_Wicker_S_01"), "Basket1", -150, -230, s=1.6, yaw=12)
    shop_put(A("SM_His_Baz_Container_Basket_Jute_Woven_01"), "Basket2", 150, -230, s=1.8, yaw=-20)
    st = storage_sets[idx % len(storage_sets)]
    shop_put(A(st[0]), "Store1", 225, 40, s=1.25, yaw=8)
    shop_put(A(st[1]), "Store2", -225, 150, s=1.1, yaw=-14)

    # hanging side curtains from the canopy beam
    if idx in (0, 2, 5, 7):
        for side in (-1, 1):
            shop_put(A("SM_His_Baz_Hanging_Fabric_02"), "Drape%d" % side, 200 * side, -70,
                     z=93.0, s=1.1, sy=1.0, sz=1.0)

    # carpet in front of some shops
    if idx in (1, 3, 6, 8):
        shop_put(A("SM_His_Baz_Carpet_M_01"), "Carpet", 0, -215, s=1.7, sy=1.5, sz=1.0, yaw=2)

# ------------------------------------------------------------------- loose stock
put(A("SM_His_Baz_Carpet_M_02"), "Baz_X_CenterCarpet", 0, 0, s=2.0, sy=1.8, sz=1.0, yaw=-12)
put(A("SM_His_Baz_Pile_Rope_Tangle_01"), "Baz_X_RopeTangle", 430, 20, s=1.3, yaw=30)
put(A("SM_His_Baz_Pile_Rope_Rolled_01"), "Baz_X_RopeRoll", -430, -30, s=1.4, yaw=-24)
put(A("SM_His_Baz_Pole_Bundle_Wood_Old_01"), "Baz_X_PoleBundleW", -1050, 330, s=1.0, yaw=8)
put(A("SM_His_Baz_Pole_Bundle_Wood_Old_01"), "Baz_X_PoleBundleE", 1050, -330, s=1.0, yaw=-6)

end_w = [("SM_His_Med_Storage_Barrel_Wood_Worn_01", -1780, -120, 1.1, 0),
         ("SM_His_Med_Storage_Barrel_Wood_Worn_01", -1720, -20, 1.0, 25),
         ("SM_His_Baz_Sack_Jute_Stack_01", -1800, 110, 1.1, -18),
         ("SM_His_Baz_Storage_Crate_Wood_M_01_A", -1700, 165, 1.2, 10),
         ("SM_His_Baz_Container_CarryBox_Wood_M_01", -1660, -230, 1.0, 44),
         ("SM_His_Baz_Lamp_Metal_Ornate_02", -1600, 0, 2.4, 0)]
end_e = [("SM_His_Med_Storage_Barrel_Wood_Worn_01", 1790, -60, 1.1, 12),
         ("SM_His_Baz_Sack_Jute_Stack_02", 1760, 120, 1.1, -22),
         ("SM_His_Baz_Storage_Chest_Wood_M_01_A", 1700, 175, 1.2, 6),
         ("SM_His_Baz_Storage_Crate_Wood_S_01", 1660, -210, 1.1, 30),
         ("SM_His_Baz_Container_Bottle_Leather_S_01", 1620, -150, 1.4, 70),
         ("SM_His_Baz_Lamp_Metal_Ornate_02", 1600, 0, 2.4, 0)]
for i, (mesh, u, v, s, yaw) in enumerate(end_w):
    put(A(mesh), "Baz_X_West%d" % i, u, v, s=s, yaw=yaw)
for i, (mesh, u, v, s, yaw) in enumerate(end_e):
    put(A(mesh), "Baz_X_East%d" % i, u, v, s=s, yaw=yaw)

# lamps in the two aisle corners of each row
for i, u in enumerate((-380.0, 380.0)):
    put(A("SM_His_Baz_Lamp_Metal_Ornate_02"), "Baz_X_LampN%d" % i, u, -330, s=2.2, yaw=0)
    put(A("SM_His_Baz_Lamp_Metal_Ornate_02"), "Baz_X_LampS%d" % i, u, 330, s=2.2, yaw=0)

print("assets scanned:", len(paths), "ops:", len(ops))
if missing:
    print("MISSING:", sorted(set(missing)))

body = ["# generated by Tools/gen_bazaar.py - do not edit by hand",
        "import json",
        'ST = "editor_toolset.toolsets.scene.SceneTools."',
        'AT = "editor_toolset.toolsets.actor.ActorTools."',
        "OPS = ["]
for o in ops:
    body.append("    %r," % (o,))
body.append("]")
body.append(open("Tools/bazaar_build_tail.py", encoding="utf-8").read())
open("Tools/bazaar_build_ue.py", "w", encoding="utf-8").write("\n".join(body))
print("wrote Tools/bazaar_build_ue.py")
