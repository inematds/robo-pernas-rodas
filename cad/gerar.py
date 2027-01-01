"""Gera os STL (na posição de impressão) e os volumes dos componentes. Uso: python cad/gerar.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import modelo as mo
from geo import malha
from parametros import *

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def faz(nome):
    f, mat, qtd, r, cor = mo.PECAS[nome]
    p = f().simplify(0.002)          # junta vértices quase iguais, que o STL (float32) abriria
    os.makedirs(f"{RAIZ}/componentes/pecas", exist_ok=True)
    malha(p).export(f"{RAIZ}/componentes/pecas/{nome}.stl")          # no referencial de trabalho (montagem, renders)
    m = p.rotate(list(r))
    b = m.bounding_box()
    m = m.translate([-b[0], -b[1], -b[2]])
    malha(m).export(f"{RAIZ}/mecanica/stl/{nome}.stl")
    v = m.volume()
    return nome, dict(material=mat, qtd=qtd, dim=[round(b[i + 3] - b[i], 1) for i in range(3)], volume_mm3=round(v), massa_g=round(v * RHO[mat] * CHEIO, 1),
                      partes=len(p.decompose()))


if __name__ == "__main__":
    os.makedirs(f"{RAIZ}/mecanica/stl", exist_ok=True)
    with ProcessPoolExecutor(8) as ex:
        d = dict(ex.map(faz, mo.PECAS))
    for n, (m, massa, cor) in mo.componentes().items():
        malha(m).export(f"{RAIZ}/componentes/{n}.stl")
    json.dump(d, open(f"{RAIZ}/mecanica/pecas.json", "w"), indent=1, ensure_ascii=False)
    for n, i in d.items():
        print(f"{n:18} {i['material']:5} x{i['qtd']}  {i['dim']}  {i['massa_g']} g  partes={i['partes']}")
    print("filamento total:", round(sum(i["massa_g"] * i["qtd"] for n, i in d.items() if n != "cupom")), "g")
