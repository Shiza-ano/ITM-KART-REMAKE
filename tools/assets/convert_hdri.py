"""HDRIs do Poly Haven (4K EXR) -> 2K Radiance .hdr (o Godot não lê os EXR comprimidos que o Blender escreve).
Uso: python3 tools/assets/convert_hdri.py <ficheiros .exr...>"""
import os, sys
import bpy
s = bpy.context.scene
s.render.image_settings.file_format = "HDR"
for f in sys.argv[1:]:
    n = os.path.basename(f).split("-")[-1].replace("_4k.exr", "")
    img = bpy.data.images.load(os.path.abspath(f))
    img.scale(2048, 1024)
    img.save_render(os.path.abspath(f"art/hdri/{n}_2k.hdr"), scene=s)
    print(n)
