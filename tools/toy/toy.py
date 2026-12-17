"""Modelação POR PEÇAS no Blender (estilo jogo): cada peça é um objeto com arestas arredondadas mas definidas,
nada se funde. Z para cima, +Y para a frente. No fim junta tudo num objeto (as peças continuam ilhas separadas),
coze a oclusão + gradiente pintado nas cores dos vértices e exporta .glb."""
from __future__ import annotations

import math

import bpy  # noqa: F401 (tem de vir antes do bmesh)
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

MATS: dict = {}
PARTS: list = []
BONE: list = ["root"]   # osso a que as peças novas ficam presas (peças rígidas = sem deformações estranhas)


class on:
    """with T.on("forearm.L"): ... -> tudo o que for criado dentro fica preso a esse osso."""
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        BONE.append(self.name)

    def __exit__(self, *a):
        BONE.pop()


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    PARTS.clear()
    del BONE[1:]


def _lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def mat(name, color, rough=0.6, metal=0.0, coat=0.0, emit=0.0):
    if name in MATS:
        return name
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*_lin(color), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    if emit:
        b.inputs["Emission Color"].default_value = (*_lin(color), 1)
        b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m
    return name


def _finish(ob, m, smooth=True, sharp=None):
    ob["bone"] = BONE[-1]
    ob.data.materials.append(MATS[m])
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    PARTS.append(ob)
    return ob


def _rot(rot):
    if rot is None:
        return Matrix.Identity(3)
    if isinstance(rot, Matrix):
        return rot
    if isinstance(rot, np.ndarray):
        return Matrix(rot.tolist())
    return (Matrix.Rotation(math.radians(rot[2]), 3, "Z") @ Matrix.Rotation(math.radians(rot[1]), 3, "Y")
            @ Matrix.Rotation(math.radians(rot[0]), 3, "X"))


def basis(z_axis, y_hint=(0, 1, 0)):
    z = Vector(z_axis).normalized()
    y = Vector(y_hint)
    if abs(y.normalized().dot(z)) > 0.98:
        y = Vector((1, 0, 0))
    x = y.cross(z).normalized()
    y = z.cross(x)
    return Matrix((x, y, z)).transposed()


def _place(ob, c, rot):
    R = _rot(rot).to_4x4()
    ob.matrix_world = Matrix.Translation(Vector(c)) @ R
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    ob.select_set(False)


def _apply_mods(ob):
    bpy.context.view_layer.objects.active = ob
    for md in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)


def rbox(m, c, size, r=0.02, rot=None, segs=3, subd=1, taper=None):
    """Caixa de arestas arredondadas (tamanho total). taper=(sx,sy) encolhe o topo (forma de trapézio)."""
    me = bpy.data.meshes.new("b")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if taper and v.co.z > 0:
            v.co.x *= taper[0]
            v.co.y *= taper[1]
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("b", me)
    bpy.context.collection.objects.link(ob)
    bv = ob.modifiers.new("bev", "BEVEL")
    bv.width = min(r, min(size) * 0.49)
    bv.segments = segs
    bv.limit_method = "NONE"
    if subd:
        sd = ob.modifiers.new("sd", "SUBSURF")
        sd.levels = subd
    _apply_mods(ob)
    _place(ob, c, rot)
    return _finish(ob, m)


def ell(m, c, radii, rot=None, segs=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=segs, ring_count=segs // 2)
    ob = bpy.context.object
    ob.scale = radii
    bpy.ops.object.transform_apply(scale=True)
    _place(ob, c, rot)
    return _finish(ob, m)


def ball(m, c, r, segs=24):
    return ell(m, c, (r, r, r), segs=segs)


def cyl(m, c, r, depth, rot=None, bevel=0.01, verts=32, r_top=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r_top is None else r_top, depth=depth)
    ob = bpy.context.object
    if bevel:
        bv = ob.modifiers.new("bev", "BEVEL")
        bv.width = bevel
        bv.segments = 3
        bv.limit_method = "ANGLE"
        bv.angle_limit = math.radians(40)
        _apply_mods(ob)
    _place(ob, c, rot)
    ob = _finish(ob, m)
    _auto_smooth(ob, 40)
    return ob


def _auto_smooth(ob, ang):
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
    except Exception:
        pass
    ob.select_set(False)


def torus(m, c, R, r, rot=None, maj=48, minr=16):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=maj, minor_segments=minr)
    ob = bpy.context.object
    _place(ob, c, rot)
    return _finish(ob, m)


def tube(m, pts, radii, res=12, caps=True, smooth_path=True):
    """Tubo por uma linha de pontos com raio a variar (membros, caudas, cordas, alças)."""
    cu = bpy.data.curves.new("t", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = max(2, res // 4)
    cu.use_fill_caps = caps
    sp = cu.splines.new("BEZIER" if smooth_path else "POLY")
    if smooth_path:
        sp.bezier_points.add(len(pts) - 1)
        for bp, p, r in zip(sp.bezier_points, pts, radii):
            bp.co = Vector(p)
            bp.handle_left_type = bp.handle_right_type = "AUTO"
            bp.radius = r
    else:
        sp.points.add(len(pts) - 1)
        for pt, p, r in zip(sp.points, pts, radii):
            pt.co = (*p, 1)
            pt.radius = r
    cu.resolution_u = 8
    ob = bpy.data.objects.new("t", cu)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.object
    ob.select_set(False)
    if caps:
        # tampas redondas: bolas nas pontas
        pass
    return _finish(ob, m)


def limb(m, pts, radii, res=16):
    """Tubo com pontas em bola (sem tampas chatas)."""
    ob = tube(m, pts, radii, res=res, caps=True)
    ball(m, pts[0], radii[0] * 0.999)
    ball(m, pts[-1], radii[-1] * 0.999)
    return ob


def cone(m, base, tip, r, r_tip=0.0, verts=24, bevel=0.0):
    base, tip = Vector(base), Vector(tip)
    d = tip - base
    ob = cyl(m, (base + tip) / 2, r, d.length, rot=basis(d), bevel=bevel, verts=verts, r_top=max(r_tip, 0.0005))
    return ob


def lathe(m, c, profile, rot=None, steps=48):
    """Sólido de revolução à volta de Z local. profile = [(raio, z), ...] de baixo para cima."""
    bm = bmesh.new()
    rings = []
    for (r, z) in profile:
        ring = []
        for i in range(steps):
            a = 2 * math.pi * i / steps
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(steps):
            a, b = rings[k][i], rings[k][(i + 1) % steps]
            c2, d = rings[k + 1][(i + 1) % steps], rings[k + 1][i]
            bm.faces.new((a, b, c2, d))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    me = bpy.data.meshes.new("l")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("l", me)
    bpy.context.collection.objects.link(ob)
    _place(ob, c, rot)
    return _finish(ob, m)


def cut(ob, co, no, keep_above=True):
    """Corta uma peça por um plano (mantém o lado para onde aponta 'no') e tapa o buraco."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector(co), plane_no=Vector(no),
                                 clear_inner=keep_above, clear_outer=not keep_above)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if edges:
        try:
            bmesh.ops.holes_fill(bm, edges=edges)
        except Exception:
            pass
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def loft(m, sections, steps=32, sub=1, cap=True, axis="y"):
    """Corpo por secções: [(centro, raio_x, raio_z, expoente)] ao longo de uma linha. expoente 2 = elipse,
    >2 = mais quadrado. Bom para cascos, bananas, gotas, fuselagens."""
    bm = bmesh.new()
    rings = []
    for (c, rx, rz, e) in sections:
        ring = []
        for i in range(steps):
            a = 2 * math.pi * i / steps
            ca, sa = math.cos(a), math.sin(a)
            x = rx * math.copysign(abs(ca) ** (2 / e), ca)
            z = rz * math.copysign(abs(sa) ** (2 / e), sa)
            if axis == "y":
                ring.append(bm.verts.new((c[0] + x, c[1], c[2] + z)))
            else:
                ring.append(bm.verts.new((c[0] + x, c[1] + z, c[2])))
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(steps):
            a, b = rings[k][i], rings[k][(i + 1) % steps]
            c2, d = rings[k + 1][(i + 1) % steps], rings[k + 1][i]
            bm.faces.new((a, d, c2, b))
    if cap:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("lo")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("lo", me)
    bpy.context.collection.objects.link(ob)
    if sub:
        sd = ob.modifiers.new("sd", "SUBSURF")
        sd.levels = sub
        _apply_mods(ob)
    return _finish(ob, m)


def mirror_x(fn, *a, **k):
    """Chama fn para x e -x (peças simétricas): a função recebe s=+1/-1."""
    for s in (1, -1):
        fn(s, *a, **k)


def export(path, ao=True, floor=0.62, paint=True, samples=20, dist=0.08, bones=None, keep_open=False):
    """Junta as peças por material, coze AO + gradiente nas cores dos vértices e exporta.
    bones = [(nome, cabeça, cauda, pai)] -> cria esqueleto; cada peça fica com peso 1 no osso dela."""
    scene = bpy.context.scene
    objs = [o for o in bpy.context.collection.objects if o.type == "MESH"]
    if bones:
        names = {b[0] for b in bones}
        for o in objs:
            bn = o.get("bone", "root")
            if bn not in names:
                raise ValueError(f"peça presa a um osso que não existe: {bn}")
            vg = o.vertex_groups.new(name=bn)
            vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
    by_mat = {}
    for o in objs:
        key = o.data.materials[0].name if o.data.materials else "x"
        by_mat.setdefault(key, []).append(o)
    final = []
    for key, group in by_mat.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in group:
            o.select_set(True)
        bpy.context.view_layer.objects.active = group[0]
        if len(group) > 1:
            bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        ob.name = key
        final.append(ob)
    if ao:
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.world = bpy.data.worlds.new("w")
        scene.world.light_settings.distance = dist
        zs = np.concatenate([np.array([(o.matrix_world @ v.co).z for v in o.data.vertices]) for o in final])
        z0, z1 = float(zs.min()), float(zs.max())
        for ob in final:
            attr = ob.data.color_attributes.new("ao", "FLOAT_COLOR", "POINT")
            ob.data.color_attributes.active_color = attr
            for o in final:
                o.select_set(False)
            ob.select_set(True)
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
            n = len(attr.data)
            c = np.zeros(n * 4, np.float32)
            attr.data.foreach_get("color", c)
            c = c.reshape(-1, 4)
            c[:, :3] = floor + (1 - floor) * c[:, :3]
            if paint:
                co = np.zeros(len(ob.data.vertices) * 3, np.float32)
                ob.data.vertices.foreach_get("co", co)
                g = np.clip((co.reshape(-1, 3)[:, 2] - z0) / max(z1 - z0, 1e-4), 0, 1)
                c[:, :3] *= (0.82 + 0.18 * g)[:, None]
            c[:, 3] = 1
            attr.data.foreach_set("color", c.ravel())
    arm = None
    if bones:
        ad = bpy.data.armatures.new("Esqueleto")
        arm = bpy.data.objects.new("Esqueleto", ad)
        bpy.context.collection.objects.link(arm)
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = arm
        arm.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        eb = {}
        for (n, h, t, par) in bones:
            b = ad.edit_bones.new(n)
            b.head, b.tail = Vector(h), Vector(t)
            if par:
                b.parent = eb[par]
            eb[n] = b
        bpy.ops.object.mode_set(mode="OBJECT")
        for ob in final:
            ob.parent = arm
            md = ob.modifiers.new("arm", "ARMATURE")
            md.object = arm
    bpy.ops.object.select_all(action="DESELECT")
    for o in final:
        o.select_set(True)
    if arm:
        arm.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                              export_skins=True, export_animations=False)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in final)
    print("OK", path, len(final), "materiais", tris, "triângulos")
