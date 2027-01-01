"""Monta as cenas e chama o Blender, 3 por vez. Uso: python cad/cenas.py [nome ...] [--rapido]"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import modelo as mo
from geo import *
from parametros import *
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = f"{RAIZ}/mecanica/imagens"
COMP = mo.componentes()


def itens(q, filtro=lambda n, g: True, desloca=None, alfa=None):
    r = []
    for n, g, A in mo.montagem(q):
        if not filtro(n, g):
            continue
        A = np.array(A)
        if desloca:
            A = T(t=desloca(n, g, A)) @ A
        arq = f"{RAIZ}/componentes/{n[1:]}.stl" if n[0] == "*" else f"{RAIZ}/componentes/pecas/{n}.stl"
        r.append(dict(arquivo=arq, matriz=A.tolist(), cor=COMP[n[1:]][2] if n[0] == "*" else mo.PECAS[n][4], alfa=(alfa or {}).get(n, 1)))
    return r


def explode(n, g, A):
    lado = 1 if g.endswith("e") else -1
    d = {"corpo": (0, 0, 0), "coxa": (55, 45 * lado, 0), "femur": (115, 75 * lado, 40), "canela": (165, 110 * lado, -40), "tras": (-45, 70 * lado, -50), "roda": (-45, 130 * lado, -50)}
    v = np.array(d["corpo" if g == "corpo" else g[:-1]], float)
    v += {"capa": (0, 0, 130), "deck": (0, 0, 52), "rodizio": (0, 0, -50), "*esfera": (0, 0, -75), "*bateria": (0, 0, 26), "pneu": (0, 45 * lado, 0)}.get(n, (0, 0, 0))
    if n in ("*esp32", "*pca9685", "*ponte-h", "*ubec", "*buck5"):
        v += (0, 0, 75)
    if n == "*servo":
        v += 50 * A[:3, 2] if g != "corpo" else 42 * A[:3, 2]
    if n == "*horn":
        v += 22 * A[:3, 2] if False else 0
    if n.startswith("canela-tampa"):
        v += 45 * A[:3, 2] * (1 if g.endswith("e") else -1) * (1 if g.endswith("e") else -1)
    if n == "ponteira":
        v += 30 * A[:3, 0]
    if n == "*motor":
        v += -60 * A[:3, 2] * 1
    return v


def cenas():
    b, r = mo.pose_passo(), mo.pose_roda()
    k = ALT_PASSO
    meio = dict(b)
    g, c, j = mo.ik(X_PE + 20, Y_PE, -ALT_PASSO + LEVANTA)
    meio.update(ge=g, ce=c, je=j)
    C = {
        "robo-passo": dict(itens=itens(meio), az=38, el=16, res=[1600, 1200], chao=-k),
        "robo-tras": dict(itens=itens(b), az=145, el=24, res=[1600, 1200], chao=-k),
        "robo-lado": dict(itens=itens(b), az=90, el=0.5, res=[1600, 1000], orto=True, chao=-k),
        "robo-cima": dict(itens=itens(b), az=0, el=89.9, res=[1200, 1200], orto=True, chao=-k),
        "robo-roda": dict(itens=itens(r), az=40, el=16, res=[1600, 1200], chao=-ALT_RODA),
        "explodido": dict(itens=itens(b, desloca=explode), az=42, el=24, res=[2000, 1700], chao=-260),
        "esqueleto": dict(itens=itens(b, lambda n, g: n != "capa"), az=40, el=35, res=[1600, 1200], chao=-k),
        "por-baixo": dict(itens=itens(b), az=35, el=-35, res=[1400, 1100], chao=-900),
    }
    # montagem passo a passo: cada quadro soma o que entra
    so_e = lambda g: g.endswith("e")
    P = [
        ("01-servos-no-chassi", lambda n, g: n in ("chassi",) or (n == "*servo" and g == "corpo"), 35, 40),
        ("02-rodizio-e-bateria", lambda n, g: n in ("chassi", "rodizio", "*esfera", "*bateria") or (n == "*servo" and g == "corpo"), 60, 32),
        ("03-perna-traseira", lambda n, g: g == "trase" or g == "rodae", 120, 22),
        ("04-perna-dianteira", lambda n, g: g in ("coxae", "femure", "canelae"), 60, 18),
        ("05-pernas-no-corpo", lambda n, g: n not in ("capa", "deck", "*esp32", "*pca9685", "*ponte-h", "*ubec", "*buck5"), 50, 30),
        ("06-prateleira-da-eletronica", lambda n, g: n != "capa", 50, 42),
        ("07-capa", lambda n, g: True, 50, 26),
    ]
    for n, f, az, el in P:
        C["passo-" + n] = dict(itens=itens(b, f), az=az, el=el, res=[1400, 1050])
    for i in C:
        C[i]["saida"] = f"{IMG}/{i}.jpg"
    return C


if __name__ == "__main__":
    os.makedirs(IMG, exist_ok=True)
    args = [a for a in sys.argv[1:] if a[0] != "-"]
    C = {n: c for n, c in cenas().items() if not args or any(n.startswith(a) for a in args)}
    os.makedirs("/tmp/rpr/cenas", exist_ok=True)

    def roda(x):
        n, c = x
        c["threads"] = 6
        if "--rapido" in sys.argv:
            c["amostras"], c["res"] = 16, [v // 2 * 1 for v in c["res"]]
        arq = f"/tmp/rpr/cenas/{n}.json"
        json.dump(c, open(arq, "w"))
        s = subprocess.run(["blender", "-b", "--python", f"{RAIZ}/cad/render.py", "--", arq], capture_output=True, text=True, timeout=900)
        return n, "RENDER_OK" in s.stdout, s.stderr[-600:]
    with ThreadPoolExecutor(3) as ex:
        for n, ok, e in ex.map(roda, C.items()):
            print("ok" if ok else "FALHOU " + e, n)
