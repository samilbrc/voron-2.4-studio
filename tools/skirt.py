"""Straight skirt panels of the Voron 2.4 assembly -> skirt.pkl

usage: python skirt.py <work folder>   (reads v24.pkl)

Local axes of a side: t from its left end (end = -1) or right end (end = 1), v up (0 = underside of the frame), w outwards (0 = face of the frame).
Panels are cut into start / one 25 mm honeycomb pitch / end, so the page can repeat the pitch for other frame sizes.
"""
import os, pickle, sys
import numpy as np
from manifold3d import Manifold as Mf, Mesh

WORK = sys.argv[1]
PITCH = 25
d = pickle.load(open(os.path.join(WORK, "v24.pkl"), "rb"))
paths = {"/".join(x.split("|")[1] for x in i["path"][1:]): i for i in d["inst"]}
# CAD axes: x -78 (left) .. 332, y -38 (front) .. 372, z -58.1 = underside of the frame
F = {
    "ön-": lambda x, y, z: (x + 78, z + 58.1, -38 - y), "ön+": lambda x, y, z: (332 - x, z + 58.1, -38 - y),
    "arka-": lambda x, y, z: (332 - x, z + 58.1, y - 372),
    "sol+": lambda x, y, z: (y + 38, z + 58.1, -78 - x), "sol-": lambda x, y, z: (372 - y, z + 58.1, -78 - x),
    "sağ-": lambda x, y, z: (y + 38, z + 58.1, x - 332), "sağ+": lambda x, y, z: (372 - y, z + 58.1, x - 332),
}
SIDES = {"ön": (1, 0, 0), "arka": (-1, 0, 0), "sol": (0, 0, 1), "sağ": (0, 0, -1)}


def solid(t):
    u, i = np.unique(np.round(t, 3), axis=0, return_inverse=True)
    f = i.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    m = Mesh(u.astype("f4"), f.astype("u4"))
    m.merge()
    m = Mf(m)
    assert m.volume() > 0, m.status()
    return m.simplify(0.02)


def tris(m):
    k = m.to_mesh()
    return np.asarray(k.vert_properties)[:, :3].astype(float)[np.asarray(k.tri_verts)].reshape(-1, 3)


def panel(path, side, name, body, length, grow=0.5):
    """body: t where the honeycomb starts, length: from there to the end, grow: share of the frame growth it takes"""
    i = paths[path]
    v = np.vstack([s["v"][s["f"]].reshape(-1, 3) for s in d["protos"][i["proto"]]]) @ i["M"][:3, :3].T + i["M"][:3, 3]
    f = F[side]
    p = np.stack(f(*v.T), 1)
    if np.linalg.det(np.stack([np.subtract(f(*e), f(0, 0, 0)) for e in np.eye(3)], 1)) < 0: p = p.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3)
    m = solid(p)
    up = m.rotate((0, -90, 0))  # t becomes z
    at = {}
    def cut(t):
        if t not in at: at[t] = up.slice(t)
        return at[t]
    diff = lambda t: (cut(t) - cut(t + PITCH)).area() + (cut(t + PITCH) - cut(t)).area()
    a = min(np.arange(body + 2, body + length - PITCH - 2, 0.5).tolist(), key=diff)
    b, seg = a + PITCH, []
    for lo, hi in ((None, a), (a, b), (b, None)):
        q = m
        if lo is not None: q = q.trim_by_plane((1, 0, 0), lo)
        if hi is not None: q = q.trim_by_plane((-1, 0, 0), -hi)
        q = tris(q).reshape(-1, 3, 3)
        flat = np.any([np.all(np.abs(q[:, :, 0] - x) < 1e-3, 1) for x in (a, b)], 0)  # caps left by the cut
        seg.append(q[~flat].reshape(-1, 3))
    print(name, "t", p[:, 0].min().round(1), p[:, 0].max().round(1), "cut", a, "mismatch mm2", round(diff(a), 1), [len(x) // 3 for x in seg])
    return dict(names=[dict(side=SIDES[side[:-1]], end=-1 if side[-1] == "-" else 1, name=name)], body=body, length=length, grow=grow, seg=seg)


pickle.dump(dict(panels=[
    panel("Skirt/Front/Front Skirt A/250", "ön-", "Etek ön, sol", 90, 55.5),  # the first 45 mm hold the belt guard
    panel("Skirt/Front/Front Skirt B/250 (1)", "ön+", "Etek ön, sağ", 90, 55.5),
    panel("Skirt/Rear/Center/250 (2)", "arka-", "Etek arka, orta", 164, 82, 1),
    panel("Skirt/Sides/Side Skirt B/250 (3)", "sol+", "Etek yan, sol 1", 47, 69),
    panel("Skirt/Sides/Side Skirt A/250 (4)", "sol-", "Etek yan, sol 2", 47, 69),
    panel("Skirt/Sides/Side Skirt A (1)/250 (5)", "sağ-", "Etek yan, sağ 1", 47, 69),
    panel("Skirt/Sides/Side Skirt B (1)/250 (6)", "sağ+", "Etek yan, sağ 2", 47, 69),
]), open(os.path.join(WORK, "v24skirt.pkl"), "wb"))
