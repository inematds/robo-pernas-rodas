"""Vista rápida sem Blender (z-buffer em numpy, 1 núcleo). Uso: python cad/espiar.py saida.png cena[:az:el] ... | stl:nome[:az:el]
     python cad/espiar.py --todas [nome ...]   grava as imagens do repositório em mecanica/imagens"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import trimesh
from PIL import Image
import cenas as ce

CAC = {}


def desenha(itens, az, el, W=760, H=600, linha=0):
    a, e = np.radians(az), np.radians(el)
    d = np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)])
    r = np.array([-np.sin(a), np.cos(a), 0])
    u = np.cross(d, r)
    V, C, O = [], [], []
    for k_, it in enumerate(itens):
        if it["arquivo"] not in CAC:
            CAC[it["arquivo"]] = trimesh.load(it["arquivo"]).triangles
        M = np.array(it["matriz"])
        t = CAC[it["arquivo"]] @ M[:3, :3].T + M[:3, 3]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * np.sign(np.linalg.det(M[:3, :3]))
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        k = n @ d > 0
        luz = 0.35 + 0.65 * np.clip(n[k] @ (d * .6 + u * .6 + r * .5) / 0.985, 0, 1)
        O.append(np.full(k.sum(), k_)); V.append(t[k]); C.append(np.clip(np.array(it["cor"])[None] * 0.85 + 0.12, 0, 1) * luz[:, None])
    V, C, O = np.concatenate(V), np.concatenate(C), np.concatenate(O)
    P = np.stack([V @ r, V @ u, V @ d], -1)
    lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
    s = min((W - 20) / (hi[0] - lo[0]), (H - 20) / (hi[1] - lo[1]))
    X = (P[..., 0] - (lo[0] + hi[0]) / 2) * s + W / 2
    Y = H / 2 - (P[..., 1] - (lo[1] + hi[1]) / 2) * s
    Z = P[..., 2]
    img, zb, ob = np.full((H, W, 3), 0.93), np.full((H, W), -1e9), np.full((H, W), -1)
    for i in range(len(X)):
        x, y, z = X[i], Y[i], Z[i]
        x0, x1, y0, y1 = int(max(x.min(), 0)), int(min(x.max() + 1, W - 1)), int(max(y.min(), 0)), int(min(y.max() + 1, H - 1))
        D = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if x1 < x0 or y1 < y0 or abs(D) < 1e-9:
            continue
        gy, gx = np.mgrid[y0:y1 + 1, x0:x1 + 1] + 0.5
        l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / D
        l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / D
        zz = l0 * z[0] + l1 * z[1] + (1 - l0 - l1) * z[2]
        m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l0 + l1 <= 1 + 1e-6) & (zz > zb[y0:y1 + 1, x0:x1 + 1])
        zb[y0:y1 + 1, x0:x1 + 1][m] = zz[m]
        img[y0:y1 + 1, x0:x1 + 1][m] = C[i]
        ob[y0:y1 + 1, x0:x1 + 1][m] = O[i]
    if linha:                       # contorno onde muda a peça, a profundidade ou o tom
        b = np.zeros((H, W), bool)
        for ax in (0, 1):
            d_ = (np.abs(np.diff(zb, axis=ax)) > 2.5) | (np.diff(ob, axis=ax) != 0) | (np.abs(np.diff(img.sum(2), axis=ax)) > 0.16)
            b[tuple(slice(1, None) if a_ == ax else slice(None) for a_ in (0, 1))] |= d_
        img[b] *= 0.35
    return Image.fromarray((img * 255).astype("uint8"))


def grava(x):
    n, c = x
    W, H = (v * 2 for v in c["res"])
    im = desenha(c["itens"], c["az"], c["el"], W, H, 1)
    im.resize((W // 2, H // 2), Image.LANCZOS).save(f"{ce.IMG}/{n}.jpg", quality=90)
    return n


if __name__ == "__main__" and sys.argv[1] == "--todas":
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(ce.IMG, exist_ok=True)
    with ProcessPoolExecutor(6) as ex:
        print(*ex.map(grava, [x for x in ce.cenas().items() if not sys.argv[2:] or any(x[0].startswith(a) for a in sys.argv[2:])]))
elif __name__ == "__main__":
    C, ims = ce.cenas(), []
    for a in sys.argv[2:]:
        p = a.split(":")
        if p[0] == "stl":
            it = [dict(arquivo=f"{ce.RAIZ}/mecanica/stl/{p[1]}.stl", matriz=np.eye(4), cor=(0.3, 0.55, 0.8))]
            az, el = (float(v) for v in (p[2:] or (35, 35)))
        else:
            it = C[p[0]]["itens"]
            az, el = (float(v) for v in (p[1:] or (C[p[0]]["az"], C[p[0]]["el"])))
        ims.append(desenha(it, az, el))
    n = min(3, len(ims)) if len(ims) != 4 else 2
    l = -(-len(ims) // n)
    o = Image.new("RGB", (n * 760, l * 600), "white")
    for i, m in enumerate(ims):
        o.paste(m, (i % n * 760, i // n * 600))
    o.save(sys.argv[1])
