import bpy


def go():
    ok = export_named("SM_Town_Saloon_A")
    obj = bpy.data.objects.get("SM_Town_Saloon_A")
    print("ONE", ok, tuple(round(v, 3) for v in obj.dimensions))
