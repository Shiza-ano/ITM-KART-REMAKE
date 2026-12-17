"""HDRIs do Poly Haven (4K EXR) -> 2K EXR meia precisão com compressão ZIP (o Godot não lê DWAA).
Uso: python3 tools/assets/convert_hdri.py <ficheiros .exr...>"""
import os, sys
import bpy
s = bpy.context.scene
s.render.image_settings.file_format = "OPEN_EXR"
s.render.image_settings.color_depth = "16"
s.render.image_settings.exr_codec = "ZIP"
for f in sys.argv[1:]:
    n = os.path.basename(f).split("-")[-1].replace("_4k.exr", "")
    img = bpy.data.images.load(os.path.abspath(f))
    img.scale(2048, 1024)
    img.save_render(os.path.abspath(f"art/hdri/{n}_2k.exr"), scene=s)
    print(n)
