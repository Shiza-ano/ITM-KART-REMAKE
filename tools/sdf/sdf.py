"""Escultura por campos de distância (SDF) para os modelos do ITM Kart.

Ideia: cada forma (esfera, cápsula, caixa arredondada...) é uma função distância. As formas de um mesmo
material fundem-se com uniões SUAVES (como plasticina: as junções ficam com um "filete" contínuo), os
cortes (órbitas, boca, costuras) são subtrações suaves, e a malha final sai por marching cubes.
Eixos: Z para cima, +Y para a frente (o glTF do Blender passa para -Z à frente no Godot). Unidades: metros.
"""
from __future__ import annotations

import math
import numpy as np
from skimage import measure

F32 = np.float32


def V(*a) -> np.ndarray:
    if len(a) == 1:
        return np.asarray(a[0], F32)
    return np.asarray(a, F32)


# ----------------------------------------------------------------------------- rotações
def rot_euler(x=0.0, y=0.0, z=0.0) -> np.ndarray:
    """Matriz 3x3 (colunas = eixos locais no mundo), ângulos em graus, ordem X, Y, Z."""
    x, y, z = map(math.radians, (x, y, z))
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return (rz @ ry @ rx).astype(F32)


def basis_from(z_axis, y_hint=(0, 1, 0)) -> np.ndarray:
    z = V(z_axis)
    z = z / (np.linalg.norm(z) + 1e-9)
    y = V(y_hint)
    if abs(float(np.dot(y, z))) > 0.98:
        y = V(1, 0, 0)
    x = np.cross(y, z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return np.stack([x, y, z], axis=1).astype(F32)


def to_local(P, c, R=None):
    q = P - V(c)
    return q @ R if R is not None else q


# ----------------------------------------------------------------------------- primitivas (P: (N,3))
def length(q):
    return np.sqrt(np.einsum("ij,ij->i", q, q))


def sphere(c, r):
    c = V(c)
    return lambda P: length(P - c) - r


def ellipsoid(c, radii, R=None):
    c, rr = V(c), V(radii)

    def f(P):
        q = to_local(P, c, R)
        k0 = length(q / rr)
        k1 = length(q / (rr * rr))
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)
    return f


def capsule(a, b, ra, rb=None):
    """Cone arredondado entre a e b (raios ra -> rb)."""
    a, b = V(a), V(b)
    rb = ra if rb is None else rb
    ab = b - a
    L2 = float(np.dot(ab, ab)) + 1e-12

    def f(P):
        t = np.clip(((P - a) @ ab) / L2, 0.0, 1.0)
        q = P - (a + t[:, None] * ab)
        return length(q) - (ra + (rb - ra) * t)
    return f


def chain(points, radii, k=0.0):
    """Vários segmentos de cápsula seguidos (membros, caudas, tubos). k > 0 funde-os sem altos."""
    fs = [capsule(points[i], points[i + 1], radii[i], radii[i + 1]) for i in range(len(points) - 1)]

    def f(P):
        d = fs[0](P)
        for g in fs[1:]:
            d = smin(d, g(P), k) if k > 0 else np.minimum(d, g(P))
        return d
    return f


def rbox(c, half, r=0.0, R=None):
    c, b = V(c), V(half) - r

    def f(P):
        q = np.abs(to_local(P, c, R)) - b
        out = length(np.maximum(q, 0.0))
        inside = np.minimum(np.max(q, axis=1), 0.0)
        return out + inside - r
    return f


def cylinder(c, radius, half_h, r=0.0, R=None):
    """Cilindro arredondado com eixo Z local."""
    c = V(c)

    def f(P):
        q = to_local(P, c, R)
        dx = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2) - (radius - r)
        dy = np.abs(q[:, 2]) - (half_h - r)
        out = np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2)
        return out + np.minimum(np.maximum(dx, dy), 0) - r
    return f


def torus(c, R_major, r_minor, R=None):
    """Toro deitado no plano XY local."""
    c = V(c)

    def f(P):
        q = to_local(P, c, R)
        qx = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2) - R_major
        return np.sqrt(qx * qx + q[:, 2] ** 2) - r_minor
    return f


def plane(n, d0=0.0):
    """Meio-espaço: negativo do lado oposto à normal n (n.P > d0 é fora)."""
    n = V(n) / np.linalg.norm(V(n))
    return lambda P: P @ n - d0


# ----------------------------------------------------------------------------- operações
def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b + (a - b) * h - k * h * (1.0 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def union(*fs, k=0.0):
    def f(P):
        d = fs[0](P)
        for g in fs[1:]:
            d = smin(d, g(P), k)
        return d
    return f


def inter(f, g, k=0.0):
    return lambda P: smax(f(P), g(P), k)


def shell(f, thickness):
    return lambda P: np.abs(f(P)) - thickness


def offset(f, amount):
    return lambda P: f(P) - amount


def mirror_x(f):
    """Simetria esquerda/direita: avalia com |x|."""
    def g(P):
        Q = P.copy()
        Q[:, 0] = np.abs(Q[:, 0])
        return f(Q)
    return g


# ----------------------------------------------------------------------------- ruído (sem dependências)
_rng = np.random.default_rng(12345)
_DIRS = _rng.normal(size=(24, 3)).astype(F32)
_DIRS /= np.linalg.norm(_DIRS, axis=1, keepdims=True)
_PH = _rng.uniform(0, 2 * np.pi, 24).astype(F32)


def wave_noise(P, freq=20.0, octaves=3, seed=0):
    """Ruído suave em [-1,1] (soma de ondas em direções aleatórias)."""
    out = np.zeros(len(P), F32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        for i in range(6):
            j = (seed * 7 + o * 6 + i) % 24
            out += amp * np.sin((P @ _DIRS[j]) * freq * (1.0 + 0.37 * i) + _PH[j])
        tot += amp * 6
        amp *= 0.5
        freq *= 2.1
    return out / (tot * 0.35)


def _hash3(ci):
    h = (ci[:, 0] * 73856093) ^ (ci[:, 1] * 19349663) ^ (ci[:, 2] * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    h = h ^ (h >> 16)
    return np.stack([(h & 1023), ((h >> 10) & 1023), ((h >> 20) & 1023)], 1).astype(F32) / 1023.0


def worley(P, cell):
    """Distância à semente mais próxima (células de tamanho 'cell'): dá grãos, escamas, pedras."""
    g = P / cell
    base = np.floor(g).astype(np.int64)
    best = np.full(len(P), 9.0, F32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                ci = base + np.array([dx, dy, dz])
                pt = ci + _hash3(ci) * 0.8 + 0.1
                d = length(g - pt)
                best = np.minimum(best, d)
    return best * cell


# ----------------------------------------------------------------------------- modelo com materiais
class Model:
    """Junta formas por material. Dentro de um material: uniões suaves. Entre materiais: o mais à
    frente ganha (fronteiras limpas, como roupa por cima da pele). Cortes globais afetam tudo."""

    def __init__(self, name: str):
        self.name = name
        self.ops: dict[str, list] = {}
        self.disp: dict[str, list] = {}
        self.carves: list = []
        self.order: list[str] = []
        self.mat_of: dict[str, str] = {}

    def add(self, mat, f, k=0.0):
        self._ops(mat).append(("u", f, k))
        return self

    def sub(self, mat, f, k=0.0):
        self._ops(mat).append(("s", f, k))
        return self

    def clip(self, mat, f, k=0.0):
        self._ops(mat).append(("i", f, k))
        return self

    def displace(self, mat, fn):
        self.disp.setdefault(mat, []).append(fn)
        return self

    def carve(self, f, k=0.0, keep=()):
        self.carves.append((f, k, tuple(keep)))
        return self

    def _ops(self, mat):
        if mat not in self.ops:
            self.ops[mat] = []
            self.order.append(mat)
        return self.ops[mat]

    def fields(self, P):
        out = []
        for m in self.order:
            d = np.full(len(P), 1e3, F32)
            for kind, f, k in self.ops[m]:
                g = f(P)
                if kind == "u":
                    d = smin(d, g, k)
                elif kind == "s":
                    d = smax(d, -g, k)
                else:
                    d = smax(d, g, k)
            for fn in self.disp.get(m, []):
                d = d + fn(P)
            for f, k, keep in self.carves:
                if m not in keep:
                    d = smax(d, -f(P), k)
            out.append(d)
        return np.stack(out, 0)

    def field_of(self, m, P):
        d = np.full(len(P), 1e3, F32)
        for kind, f, k in self.ops[m]:
            g = f(P)
            if kind == "u":
                d = smin(d, g, k)
            elif kind == "s":
                d = smax(d, -g, k)
            else:
                d = smax(d, g, k)
        for fn in self.disp.get(m, []):
            d = d + fn(P)
        for f, k, keep in self.carves:
            if m not in keep:
                d = smax(d, -f(P), k)
        return d

    def sdf(self, P):
        return self.fields(P).min(0)

    def label(self, P):
        return self.fields(P).argmin(0)


def mesh_parts(model: Model, lo, hi, h=0.004):
    """Uma malha por material (a roupa fica por cima do corpo como peça própria, bordas limpas)."""
    out = {}
    for i, m in enumerate(model.order):
        class _One:
            pass
        one = _One()
        one.sdf = lambda P, m=m: model.field_of(m, P)
        one.label = lambda P, i=i: np.full(len(P), 0, np.int32)
        try:
            v, f, _ = mesh_model(one, lo, hi, h)
        except (ValueError, RuntimeError):
            continue
        out[m] = (v, f, np.zeros(len(v), np.int32), [model.mat_of.get(m, m)])
    return out


def mesh_model(model, lo, hi, h=0.004, block=4, chunk=400_000):
    """Marching cubes só onde a superfície passa (avaliação grossa primeiro, depois fina perto da casca)."""
    lo, hi = V(lo), V(hi)
    n = np.ceil((hi - lo) / h).astype(int) + 1
    n = ((n + block - 1) // block) * block + 1
    # grelha grossa
    cs = [np.arange(0, n[i], block) for i in range(3)]
    G = np.stack(np.meshgrid(*[lo[i] + cs[i] * h for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
    dc = np.concatenate([model.sdf(G[i:i + chunk]) for i in range(0, len(G), chunk)])
    dc = dc.reshape([len(c) for c in cs])
    near = np.abs(dc) < block * h * 2.0
    # um bloco é "perto" se algum canto o for
    nb = [len(c) - 1 for c in cs]
    blk = np.zeros(nb, bool)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                blk |= near[dx:dx + nb[0], dy:dy + nb[1], dz:dz + nb[2]]
        # sinal de cada bloco (para preencher longe da superfície)
    vol = np.repeat(np.repeat(np.repeat(np.sign(dc[:-1, :-1, :-1]) * 1.0, block, 0), block, 1), block, 2)
    vol = np.pad(vol, ((0, 1), (0, 1), (0, 1)), mode="edge").astype(F32) * (block * h * 3)
    bi = np.argwhere(blk)
    off = np.stack(np.meshgrid(*[np.arange(block + 1)] * 3, indexing="ij"), -1).reshape(-1, 3)
    for s in range(0, len(bi), max(1, chunk // len(off))):
        b = bi[s:s + max(1, chunk // len(off))]
        idx = (b[:, None, :] * block + off[None]).reshape(-1, 3)
        idx = np.unique(idx, axis=0)
        pts = lo + idx.astype(F32) * h
        vol[idx[:, 0], idx[:, 1], idx[:, 2]] = model.sdf(pts)
    verts, faces, normals, _ = measure.marching_cubes(vol, 0.0, spacing=(h, h, h))
    verts = verts.astype(F32) + lo
    lab = np.concatenate([model.label(verts[i:i + chunk]) for i in range(0, len(verts), chunk)])
    return verts, faces.astype(np.int32), lab.astype(np.int32)


def save(path, parts: dict):
    """parts: nome_objeto -> (verts, faces, labels, [nomes de material])"""
    data = {}
    for obj, (v, f, l, mats) in parts.items():
        data[f"{obj}__v"] = v
        data[f"{obj}__f"] = f
        data[f"{obj}__l"] = l
        data[f"{obj}__m"] = np.array(mats)
    np.savez_compressed(path, **data)
