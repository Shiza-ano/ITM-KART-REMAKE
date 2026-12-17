"""Esculpe um piloto ou kart e exporta para .glb.
Uso: python3 tools/sdf/build.py <nome> <pose: pe|kart:<kart>> [h=0.0035]"""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import chars
import chars2
from sdf import mesh_parts, save

name, pose = sys.argv[1], sys.argv[2]
h = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0035
kart_pose = "pe"
import karts
IS_KART = name in karts.BUILDERS
if pose.startswith("kart:"):
    import karts
    kart_pose = karts.SEATS[pose.split(":")[1]]
t0 = time.time()
STYLE2 = os.environ.get("ITM_STYLE", "2") == "2"
CB = chars2.BUILDERS if STYLE2 else chars.BUILDERS
model, spheres, mats, (lo, hi), *extra = (karts.BUILDERS[name] if IS_KART else CB[name])(kart_pose)
face = extra[1] if len(extra) > 1 else None
parts = mesh_parts(model, lo, hi, h)
tag = name if pose == "pe" else f"{name}_{pose.split(':')[1]}"
os.makedirs("build/sdf", exist_ok=True)
npz = f"build/sdf/{tag}.npz"
save(npz, parts)
nv = sum(len(p[0]) for p in parts.values())
budget = {m: max(4000, int(160000 * len(p[1]) / max(1, sum(len(q[1]) for q in parts.values())))) for m, p in parts.items()}
total = 160000 if IS_KART else 36000
budget = {m: max(1200 if not IS_KART else 4000, int(total * len(p[1]) / max(1, sum(len(q[1]) for q in parts.values())))) for m, p in parts.items()}
spec = dict(materials=mats, spheres=spheres, paint=not IS_KART, ao_floor=0.6 if not IS_KART else 0.45,
            objects={m: {"smooth": 5 if IS_KART else 9, "tris": budget[m]} for m in parts})
json.dump(spec, open(f"build/sdf/{tag}.json", "w"))
print(f"[sdf] {tag}: {len(parts)} malhas, {nv} vértices em {time.time()-t0:.1f}s")
out = f"art/{'karts' if IS_KART else 'chars'}/{tag}.glb"
os.makedirs(os.path.dirname(out), exist_ok=True)
r = subprocess.run([sys.executable, "tools/blender/sdf_to_glb.py", npz, f"build/sdf/{tag}.json", out],
                   capture_output=True, text=True)
print("\n".join(x for x in r.stdout.splitlines() if x.startswith(("OK", "AO", "Error", "Traceback"))))
if r.returncode != 0:
    print(r.stderr[-3000:])
if pose != "pe" and extra and hasattr(extra[0], "seat"):
    json.dump({"seat": [float(x) for x in extra[0].seat]}, open(f"build/sdf/{tag}.seat.json", "w"))
    print("[sdf] banco do piloto:", [round(float(x), 3) for x in extra[0].seat])
if face:
    json.dump(face, open(out.replace(".glb", ".face.json"), "w"), indent=1)
print(f"[sdf] total {time.time()-t0:.1f}s -> {out}")
