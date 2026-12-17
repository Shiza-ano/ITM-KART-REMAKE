"""Esqueleto simples para posar os pilotos antes de esculpir (de pé ou a conduzir).
Z para cima, +Y para a frente, +X para a esquerda do piloto (vista de frente fica à direita do ecrã)."""
from __future__ import annotations

import numpy as np

from sdf import V


def norm(v):
    v = V(v)
    return v / (np.linalg.norm(v) + 1e-9)


def ik2(a, target, l1, l2, pole):
    """IK de 2 ossos: devolve (cotovelo/joelho, ponta). A ponta fica no alvo se chegar, senão estica."""
    a, target, pole = V(a), V(target), V(pole)
    d_vec = target - a
    d = float(np.linalg.norm(d_vec))
    d = min(max(d, 1e-4), (l1 + l2) * 0.999)
    dirv = d_vec / (np.linalg.norm(d_vec) + 1e-9)
    end = a + dirv * d
    x = (l1 * l1 + d * d - l2 * l2) / (2 * d)
    h = float(np.sqrt(max(l1 * l1 - x * x, 0.0)))
    p = pole - a
    p = p - dirv * float(np.dot(p, dirv))
    p = norm(p)
    mid = a + dirv * x + p * h
    return mid, end


class Body:
    """Proporções (metros) e pose. As personagens não humanas usam as mesmas articulações com outros números."""

    def __init__(self, **p):
        d = dict(hip_h=0.48, pelvis_w=0.085, torso=0.22, neck=0.10, head_up=0.20, head_fwd=0.01,
                 shoulder_w=0.15, shoulder_dz=-0.02, upper=0.17, fore=0.15, thigh=0.21, shin=0.21,
                 foot_h=0.06, lean=0.0)
        d.update(p)
        self.p = d
        self.j: dict[str, np.ndarray] = {}

    def stand(self, arm_out=18.0, elbow=15.0, wide=0.03, head_tilt=0.0, hand_fwd=0.02):
        p, j = self.p, {}
        j["pelvis"] = V(0, 0, p["hip_h"])
        j["chest"] = j["pelvis"] + V(0, p["lean"], p["torso"])
        j["neck"] = j["chest"] + V(0, 0.0, p["neck"])
        j["head"] = j["neck"] + V(0, p["head_fwd"] + head_tilt, p["head_up"])
        for s, k in ((1, "L"), (-1, "R")):
            sh = j["chest"] + V(s * p["shoulder_w"], 0, p["shoulder_dz"])
            a = np.radians(arm_out)
            el = sh + V(s * np.sin(a), 0, -np.cos(a)) * p["upper"]
            b = np.radians(arm_out * 0.6)
            e2 = np.radians(elbow)
            ha = el + V(s * np.sin(b) * np.cos(e2), np.sin(e2) + hand_fwd, -np.cos(b) * np.cos(e2)) * p["fore"]
            hip = j["pelvis"] + V(s * p["pelvis_w"], 0, -0.02)
            foot = V(s * (p["pelvis_w"] + wide), 0.02, p["foot_h"])
            kn, ft = ik2(hip, foot, p["thigh"], p["shin"], hip + V(0, 1, 0))
            j["sh" + k], j["el" + k], j["ha" + k] = sh, el, ha
            j["hip" + k], j["kn" + k], j["ft" + k] = hip, kn, ft
        self.j = j
        return self

    def drive(self, seat, grip_c, grip_half, grip_axis, pedal_y, pedal_z, lean_back=8.0, head_tilt=0.0):
        """seat: ponto da bacia; grip_c: centro do volante; mãos a grip_half para cada lado ao longo de grip_axis."""
        p, j = self.p, {}
        seat = V(seat)
        # chega o banco à frente até os ombros ficarem a ~85 % do comprimento do braço do volante
        reach = (p["upper"] + p["fore"]) * 0.96
        for _ in range(40):
            lb0 = np.radians(lean_back)
            chest = seat + V(0, -np.sin(lb0) * p["torso"], np.cos(lb0) * p["torso"])
            sh = chest + V(p["shoulder_w"], 0, p["shoulder_dz"])
            hand = V(grip_c) + norm(grip_axis) * grip_half
            if np.linalg.norm(hand - sh) <= reach:
                break
            seat = seat + V(0, 0.01, 0)
        self.seat = seat
        j["pelvis"] = seat
        lb = np.radians(lean_back)
        j["chest"] = j["pelvis"] + V(0, -np.sin(lb) * p["torso"], np.cos(lb) * p["torso"])
        j["neck"] = j["chest"] + V(0, -np.sin(lb) * p["neck"] * 0.5 + 0.01, p["neck"])
        j["head"] = j["neck"] + V(0, p["head_fwd"] + 0.02 + head_tilt, p["head_up"])
        ax = norm(grip_axis)
        for s, k in ((1, "L"), (-1, "R")):
            sh = j["chest"] + V(s * p["shoulder_w"], 0, p["shoulder_dz"])
            hand = V(grip_c) + ax * s * grip_half
            el, ha = ik2(sh, hand, p["upper"], p["fore"], sh + V(s * 0.6, 0.1, -0.5))
            hip = j["pelvis"] + V(s * p["pelvis_w"], 0.02, 0)
            foot = V(s * (p["pelvis_w"] + 0.02), pedal_y, pedal_z)
            kn, ft = ik2(hip, foot, p["thigh"], p["shin"], hip + V(s * 0.15, 0.2, 1.0))
            j["sh" + k], j["el" + k], j["ha" + k] = sh, el, ha
            j["hip" + k], j["kn" + k], j["ft" + k] = hip, kn, ft
        self.j = j
        return self

    def bounds(self, pad=0.25):
        pts = np.stack(list(self.j.values()))
        return pts.min(0) - pad, pts.max(0) + pad
