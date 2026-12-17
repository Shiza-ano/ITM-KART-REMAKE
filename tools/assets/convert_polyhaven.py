"""Converte texturas do Poly Haven (4K, jpg/exr) para 2K no formato do jogo.
Uso: python3 tools/assets/convert_polyhaven.py <pasta_raw> <saida res://art/textures>
Saída por textura: <nome>_albedo.jpg, <nome>_normal.jpg (OpenGL), <nome>_rough.jpg"""
import os, sys, glob
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2, numpy as np


def read_exr(p):
    """O OpenCV daqui não lê EXR: usa o Blender (bpy)."""
    import bpy
    img = bpy.data.images.load(p)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    a = px.reshape(h, w, 4)[::-1, :, :3]
    return np.ascontiguousarray(a[..., ::-1])  # RGB -> BGR como o OpenCV

src, dst = sys.argv[1], sys.argv[2]
SIZE = 2048
for d in sorted(glob.glob(os.path.join(src, "*"))):
    tex = glob.glob(os.path.join(d, "textures", "*"))
    name = os.path.basename(d).replace("_4k_blend_1", "").replace("_4k_blend", "").replace("_4k.blend", "")
    maps = {}
    for t in tex:
        b = os.path.basename(t).lower()
        for k in ("diff", "nor_gl", "rough", "arm", "ao"):
            if f"_{k}_" in b:
                maps[k] = t
    if "diff" not in maps:
        continue
    # modelos (árvores, rochas) têm várias texturas com sufixos próprios: tratados à parte
    os.makedirs(dst, exist_ok=True)
    def load(p, flags=cv2.IMREAD_UNCHANGED):
        im = read_exr(p) if p.lower().endswith(".exr") else cv2.imread(p, flags)
        if im is None:
            raise RuntimeError(p)
        return cv2.resize(im, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
    a = load(maps["diff"], cv2.IMREAD_COLOR)
    cv2.imwrite(os.path.join(dst, f"{name}_albedo.jpg"), a, [cv2.IMWRITE_JPEG_QUALITY, 90])
    if "nor_gl" in maps:
        n = load(maps["nor_gl"], cv2.IMREAD_UNCHANGED | cv2.IMREAD_ANYDEPTH)
        if n.dtype != np.uint8:
            n = np.clip(n[..., :3] * 255.0 + 0.5, 0, 255).astype(np.uint8)
        cv2.imwrite(os.path.join(dst, f"{name}_normal.jpg"), n, [cv2.IMWRITE_JPEG_QUALITY, 95])
    if "rough" in maps:
        r = load(maps["rough"], cv2.IMREAD_UNCHANGED | cv2.IMREAD_ANYDEPTH)
        if r.ndim == 3:
            r = r[..., 0]
        if r.dtype != np.uint8:
            r = np.clip(r * 255.0 + 0.5, 0, 255).astype(np.uint8)
        cv2.imwrite(os.path.join(dst, f"{name}_rough.jpg"), r, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("ok", name, sorted(maps))
