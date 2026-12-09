import bpy
def go():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    scene.view_settings.exposure = -0.2
    try:
        scene.view_settings.view_transform = 'AgX'
    except TypeError:
        pass
    bpy.ops.wm.save_as_mainfile(
        filepath=r"C:\Users\AumD\Documents\Solo Mobile Game Project\SoulPainCollector\SoulPainCollector\ArtSource\Greel\Greel_Layout.blend")
    print("FINAL_SAVE", len(bpy.data.collections["LEVEL"].objects))
