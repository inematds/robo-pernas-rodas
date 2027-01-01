"""Formas básicas sobre manifold3d. Toda peça é um Manifold: sai fechada por construção, e o verificador confere no STL."""
import numpy as np
import manifold3d as m3
import trimesh

M = m3.Manifold


def cx(x0, x1, y0, y1, z0, z1):
    return M.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cil(d, z0, z1, x=0, y=0, n=48, d2=None):
    return M.cylinder(z1 - z0, d / 2, (d if d2 is None else d2) / 2, n).translate([x, y, z0])


def cil_y(d, y0, y1, x=0, z=0, n=48):
    return M.cylinder(y1 - y0, d / 2, d / 2, n).rotate([-90, 0, 0]).translate([x, y0, z])


def cil_x(d, x0, x1, y=0, z=0, n=48):
    return M.cylinder(x1 - x0, d / 2, d / 2, n).rotate([0, 90, 0]).translate([x0, y, z])


def hexa(ch, z0, z1, x=0, y=0):
    return M.cylinder(z1 - z0, ch / np.sqrt(3), ch / np.sqrt(3), 6).rotate([0, 0, 30]).translate([x, y, z0])


def prisma(pts, z0, z1):
    p = np.asarray(pts, float)
    a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    return m3.CrossSection([p if a > 0 else p[::-1]]).extrude(z1 - z0).translate([0, 0, z0])


def casco(pts):
    return M.hull_points(np.asarray(pts, float))


def soma(*ps):
    return M.batch_boolean([p for p in ps if p is not None], m3.OpType.Add)


def T(R=None, t=(0, 0, 0)):
    A = np.eye(4)
    if R is not None:
        A[:3, :3] = np.asarray(R, float).T   # R dado como lista dos eixos (colunas) no referencial de destino
    A[:3, 3] = t
    return A


def leva(m, A):
    """Aplica a matriz 4x4 (aceita espelho)."""
    return m.transform(np.asarray(A, float)[:3, :4])


ESP_Y = np.diag([1.0, -1.0, 1.0, 1.0])


def malha(m):
    g = m.to_mesh64() if hasattr(m, "to_mesh64") else m.to_mesh()
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)
