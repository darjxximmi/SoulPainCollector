import bpy, glob

base = r"C:/Users/AumD/Documents/Solo Mobile Game Project/SoulPainCollector/SoulPainCollector/Saved/GreelRenders/"
for f in sorted(glob.glob(base + "greel_*.exr")):
    img = bpy.data.images.load(f, check_existing=False)
    print("LOAD", f, img.size[0], img.size[1], img.has_data, img.depth)
    if img.size[0] == 0:
        img.reload()
    img.pixels[0]  # force upload
    scn = bpy.context.scene
    scn.render.image_settings.file_format = "PNG"
    scn.render.image_settings.color_mode = "RGB"
    img.filepath_raw = f.replace(".exr", ".png")
    img.file_format = "PNG"
    img.save()
    print("CONV", img.filepath_raw)
