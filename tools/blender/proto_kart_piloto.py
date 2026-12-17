"""Gera o kart e o piloto de TESTE da fase 1 (provas de estilo).
Uso: python3 tools/blender/proto_kart_piloto.py <variante a|b|c> <saida.glb>
O piloto é um boneco genérico de teste, não é nenhum dos pilotos do jogo."""
import sys, math
import bpy, bmesh
from mathutils import Vector

variant, out = sys.argv[1], sys.argv[2]
V = {
    # cabeça (raio m), olho (raio), corpo (escala), olhar (sobrancelha), pneus
    "a": dict(head=0.27, eye=0.062, body=1.00, brow=0.25, tyre=1.00, sub=2),
    "b": dict(head=0.34, eye=0.095, body=0.90, brow=0.45, tyre=1.10, sub=2),
    "c": dict(head=0.30, eye=0.055, body=1.18, brow=0.15, tyre=1.18, sub=2),
}[variant]

bpy.ops.wm.read_factory_settings(use_empty=True)
MATS = {}
def mat(name, rgb):
    if name not in MATS:
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf: bsdf.inputs["Base Color"].default_value = (*rgb, 1)
        MATS[name] = m
    return MATS[name]

PAL = {"paint": (0.9, 0.18, 0.1), "paint2": (1.0, 0.75, 0.1), "rubber": (0.05, 0.05, 0.06),
       "rim": (0.85, 0.85, 0.9), "metal": (0.6, 0.6, 0.65), "seat": (0.1, 0.1, 0.12),
       "skin": (0.78, 0.55, 0.4), "eye_white": (1, 1, 1), "pupil": (0.03, 0.03, 0.05),
       "cap": (1.0, 0.45, 0.05), "jacket": (0.1, 0.35, 0.85), "glove": (1, 1, 1),
       "pants": (0.15, 0.15, 0.2), "hair": (0.08, 0.05, 0.04), "accent": (1.0, 0.85, 0.1),
       "light": (1, 0.95, 0.7), "mouth": (0.35, 0.05, 0.08)}

def finish(o, m, sub=0, bevel=0.0, smooth=True):
    o.data.materials.append(mat(m, PAL[m]))
    if bevel > 0:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 2
    if sub > 0:
        s = o.modifiers.new("sub", "SUBSURF"); s.levels = sub; s.render_levels = sub
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o

def box(name, size, loc, m, sub=2, bevel=0.04, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, sub, bevel)

def sphere(name, r, loc, m, scale=(1, 1, 1), seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m)

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), verts=24, sub=0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name
    return finish(o, m, sub, smooth=True)

def limb(name, a, b, r, m):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a + b) / 2, vertices=16)
    o = bpy.context.object; o.name = name
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    finish(o, m)
    sphere(name + "_j", r * 1.02, b, m, seg=16)
    return o

def torus(name, R, r, loc, m, rot=(0, math.radians(90), 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot,
                                     major_segments=40, minor_segments=16)
    o = bpy.context.object; o.name = name
    return finish(o, m)

# ---------------- KART (frente = +Y no Blender = -Z no Godot) ----------------
t = V["tyre"]
box("chassis", (1.0, 1.75, 0.22), (0, 0.0, 0.30), "paint")
box("nose", (0.72, 0.55, 0.2), (0, 0.95, 0.28), "paint", rot=(math.radians(-8), 0, 0))
box("nose_stripe", (0.2, 0.62, 0.05), (0, 0.97, 0.395), "paint2", rot=(math.radians(-8), 0, 0))
for s in (-1, 1):
    box(f"pod{s}", (0.26, 0.95, 0.24), (s * 0.58, -0.05, 0.30), "paint2")
    torus(f"tyre_f{s}", 0.17 * t, 0.10 * t, (s * 0.66, 0.78, 0.25 * t), "rubber")
    cyl(f"rim_f{s}", 0.15 * t, 0.16, (s * 0.66, 0.78, 0.25 * t), "rim", rot=(0, math.radians(90), 0))
    torus(f"tyre_r{s}", 0.20 * t, 0.12 * t, (s * 0.70, -0.70, 0.30 * t), "rubber")
    cyl(f"rim_r{s}", 0.18 * t, 0.20, (s * 0.70, -0.70, 0.30 * t), "rim", rot=(0, math.radians(90), 0))
    sphere(f"headlight{s}", 0.06, (s * 0.22, 1.22, 0.32), "light")
    limb(f"exhaust{s}", (s * 0.18, -0.85, 0.45), (s * 0.26, -1.12, 0.62), 0.055, "metal")
    cyl(f"strut{s}", 0.025, 0.35, (s * 0.3, -0.98, 0.75), "metal")
cyl("bumper", 0.055, 1.25, (0, 1.25, 0.16), "metal", rot=(0, math.radians(90), 0))
box("seat", (0.48, 0.42, 0.12), (0, -0.30, 0.44), "seat")
box("seat_back", (0.5, 0.12, 0.5), (0, -0.52, 0.66), "seat", rot=(math.radians(-12), 0, 0))
box("engine", (0.6, 0.35, 0.3), (0, -0.85, 0.48), "metal", sub=1)
box("spoiler", (1.0, 0.22, 0.05), (0, -1.0, 0.94), "paint", sub=1, bevel=0.02)
limb("column", (0, 0.62, 0.42), (0, 0.32, 0.70), 0.03, "metal")
torus("wheel", 0.14, 0.025, (0, 0.30, 0.72), "seat", rot=(math.radians(55), 0, 0))

# ---------------- PILOTO de teste ----------------
b, H = V["body"], V["head"]
sphere("torso", 0.21, (0, -0.24, 0.80), "jacket", scale=(1.05 * b, 0.82 * b, 1.15 * b))
torus("scarf", 0.13 * b, 0.05, (0, -0.22, 0.98), "accent", rot=(0, 0, 0))
hc = Vector((0, -0.18, 0.97 + 0.12 * b + H * 0.78))
sphere("head", H, hc, "skin", scale=(1.0, 0.95, 1.0), seg=32)
fy = hc.y + H * 0.86
for s in (-1, 1):
    e = Vector((s * H * 0.36, fy, hc.z + H * 0.10))
    sphere(f"eye{s}", V["eye"], e, "eye_white", scale=(1, 0.6, 1.2))
    sphere(f"pupil{s}", V["eye"] * 0.55, e + Vector((-s * 0.004, V["eye"] * 0.42, 0.0)), "pupil", scale=(1, 0.5, 1.2))
    bpy.ops.mesh.primitive_cube_add(size=1, location=e + Vector((0, 0.01, V["eye"] * 1.6)),
                                    rotation=(0, s * V["brow"], 0))
    o = bpy.context.object; o.name = f"brow{s}"; o.scale = (V["eye"] * 2.4, 0.03, V["eye"] * 0.45)
    bpy.ops.object.transform_apply(scale=True); finish(o, "hair", sub=1, bevel=0.01)
    sphere(f"ear{s}", H * 0.2, hc + Vector((s * H * 0.97, 0, 0)), "skin", scale=(0.5, 1, 1.2))
sphere("nose", H * 0.13, hc + Vector((0, H * 0.98, -H * 0.12)), "skin")
torus("mouth", H * 0.2, H * 0.045, hc + Vector((0, H * 0.84, -H * 0.3)), "mouth", rot=(math.radians(90), 0, 0))
o = bpy.context.object
bm = bmesh.new(); bm.from_mesh(o.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=hc + Vector((0, 0, -H * 0.33)),
                       plane_no=Vector((0, 0, 1)), clear_outer=True)
bm.to_mesh(o.data); bm.free()
# boné (só a metade de cima) + caracóis à volta da nuca
sphere("cap", H * 1.06, hc + Vector((0, -0.01, 0)), "cap", seg=32)
o = bpy.context.object
bm = bmesh.new(); bm.from_mesh(o.data)
cut_n = Vector((0, -0.28, 1)).normalized()
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=hc + Vector((0, 0, H * 0.12)),
                       plane_no=cut_n, clear_inner=True)
bm.to_mesh(o.data); bm.free()
s_ = o.modifiers.new("solid", "SOLIDIFY"); s_.thickness = 0.02
o.modifiers.move(len(o.modifiers) - 1, 0)
bpy.ops.mesh.primitive_cylinder_add(radius=H * 0.62, depth=0.025, vertices=32,
    location=hc + Vector((0, H * 0.86, H * 0.34)), rotation=(math.radians(-10), 0, 0))
o = bpy.context.object; o.name = "brim"; o.scale = (1.0, 0.72, 1); bpy.ops.object.transform_apply(scale=True)
finish(o, "cap", sub=1, bevel=0.01)
sphere("cap_logo", H * 0.2, hc + Vector((0, H * 0.84, H * 0.58)), "accent", scale=(1, 0.3, 1))
k = 0
for ring, (zf, rf) in enumerate(((0.18, 1.0), (-0.08, 1.0), (-0.34, 0.88))):
    for i in range(12):
        a = math.radians(150 + i * 20 + ring * 9)
        if math.sin(a) > -0.05 and ring > 0:
            continue
        if math.sin(a) > 0.35:
            continue
        sphere(f"curl{k}", H * 0.21, hc + Vector((math.cos(a) * H * rf, math.sin(a) * H * rf, H * zf)), "hair")
        k += 1
limb("neck", (0, -0.2, 0.92), hc + Vector((0, 0, -H * 0.6)), 0.07 * b, "skin")
# braços até ao volante, pernas para a frente
for s in (-1, 1):
    sh = (s * 0.24 * b, -0.22, 0.95 * (0.9 + 0.1 * b))
    el = (s * 0.30, -0.02, 0.78)
    ha = (s * 0.13, 0.24, 0.76)
    sphere(f"shoulder{s}", 0.075 * b, sh, "jacket")
    limb(f"uparm{s}", sh, el, 0.062 * b, "jacket")
    limb(f"forearm{s}", el, ha, 0.055 * b, "jacket")
    sphere(f"glove{s}", 0.07 * b, ha, "glove")
    limb(f"thigh{s}", (s * 0.12, -0.25, 0.58), (s * 0.15, 0.18, 0.60), 0.08 * b, "pants")
    limb(f"shin{s}", (s * 0.15, 0.18, 0.60), (s * 0.15, 0.52, 0.42), 0.065 * b, "pants")
    box(f"shoe{s}", (0.16, 0.24, 0.13), (s * 0.15, 0.6, 0.40), "eye_white", sub=2, bevel=0.03)

bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True)
print("OK", out, len(bpy.data.objects), "objetos")
