"""Arruma as peças em mesas de 220 x 220 por material e grava um 3MF por mesa. Uso: python cad/mesas.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trimesh
from parametros import MESA

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRUPOS = [("01-cupom", ["cupom"]), ("02-chassi", ["chassi", "rodizio"]),
          ("03-pernas-da-frente", ["coxa-esq", "coxa-dir", "femur", "femur"]),
          ("04-canelas", ["canela-esq", "canela-dir", "canela-tampa-esq", "canela-tampa-dir"]),
          ("05-pernas-de-tras-e-rodas", ["perna-roda", "roda", "perna-roda", "roda"]),
          ("06-prateleira", ["deck"]), ("07-capa", ["capa"]),
          ("08-borracha-TPU", ["pneu", "pneu", "ponteira", "ponteira"])]
FOLGA, BORDA = 6, 8

P = json.load(open(f"{RAIZ}/mecanica/pecas.json"))
os.makedirs(f"{RAIZ}/mecanica/mesas", exist_ok=True)
falta = {n: i["qtd"] for n, i in P.items()}
res = []
for nome, ps in GRUPOS:
    cena, x, y, alt = trimesh.Scene(), BORDA, BORDA, 0
    for i, n in enumerate(ps):
        t = trimesh.load(f"{RAIZ}/mecanica/stl/{n}.stl")
        e = t.extents
        if x + e[0] > MESA[0] - BORDA:
            x, y, alt = BORDA, y + alt + FOLGA, 0
        assert x + e[0] <= MESA[0] - BORDA and y + e[1] <= MESA[1] - BORDA, f"{n} não cabe na mesa {nome}"
        t.apply_translation([x, y, 0])
        cena.add_geometry(t, node_name=f"{n}-{i}", geom_name=f"{n}-{i}")
        x, alt = x + e[0] + FOLGA, max(alt, e[1])
        falta[n] -= 1
    cena.export(f"{RAIZ}/mecanica/mesas/{nome}.3mf")
    mats = {P[n]["material"] for n in ps}
    assert len(mats) == 1
    res.append(dict(mesa=nome, pecas=ps, material=mats.pop(), filamento_g=round(sum(P[n]["massa_g"] for n in ps)),
                    altura=max(P[n]["dim"][2] for n in ps)))
assert all(v == 0 for v in falta.values()), falta
json.dump(res, open(f"{RAIZ}/mecanica/mesas.json", "w"), indent=1, ensure_ascii=False)
for r in res:
    print(r)
