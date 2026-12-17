"""Constrói um piloto v3 (por peças) e exporta .glb + .face.json.
Uso: python3 tools/toy/build_toy.py <nome> pe|kart:<kart>"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "sdf"))
import toy as T
import toy_chars as C

name, pz = sys.argv[1], sys.argv[2]
t0 = time.time()
T.reset()
pose = "pe"
tag = name
if pz.startswith("kart:"):
    import toy_karts as K
    pose = K.SEATS[pz.split(":")[1]]
    tag = f"{name}_{pz.split(':')[1]}"
fc, body = C.BUILDERS[name](pose)
out = f"art/chars/{tag}.glb"
T.export(os.path.abspath(out))
json.dump(fc, open(out.replace(".glb", ".face.json"), "w"), indent=1)
if body is not None and hasattr(body, "seat"):
    os.makedirs("build/sdf", exist_ok=True)
    json.dump({"seat": [float(x) for x in body.seat]}, open(f"build/sdf/{tag}.seat.json", "w"))
print(f"[toy] {tag} em {time.time()-t0:.1f}s")
