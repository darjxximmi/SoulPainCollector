"""Add UCX_ collision boxes to the buildings and walls, then re-export them."""

BUILDINGS = ["SM_Town_Saloon_A", "SM_Town_Shop_B", "SM_Town_Workshop_C",
             "SM_Town_Tower_D", "SM_Arena_Wall_4m"]


def add_collision():
    for name in BUILDINGS:
        obj = bpy.data.objects.get(name)
        if obj is None:
            print("missing:", name)
            continue
        old = bpy.data.objects.get("UCX_%s_00" % name)
        if old is not None:
            bpy.data.objects.remove(old, do_unlink=True)
        box = add_ucx(obj, name)
        parked = obj.location.copy()
        obj.location = (0, 0, 0)
        export_fbx(obj, name, extra=[box])
        obj.location = parked
        print("collision added:", name)
    save()
