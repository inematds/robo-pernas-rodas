"""Confronta a trajetória que o firmware gera com o CAD: interferência, equilíbrio e pontas no chão.
Uso: bash firmware/teste/rodar.sh && python cad/conferir_firmware.py"""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import modelo as mo
import verificar as ve
from parametros import *
RAIZ = ve.RAIZ
NOMES = ["DESARMADO", "PASSO", "DESCENDO", "RECOLHENDO", "RODA", "ABRINDO", "SUBINDO"]


def dentro(p, pts):
    """Distância com sinal do ponto à borda do casco convexo dos apoios."""
    from scipy.spatial import ConvexHull
    h = ConvexHull(np.array(pts))
    return float(-(h.equations[:, :2] @ p[:2] + h.equations[:, 2]).max())


def confere(l):
    q = {k: float(l[k]) for k in ("ge", "ce", "je", "qe", "gd", "cd", "jd", "qd")}
    modo = NOMES[int(l["modo"])]
    Q = mo.quadros(q)
    rodas = [(Q["roda" + s] @ np.array([0, 0, 5 + RODA_L / 2, 1]))[:3] for s in "ed"]
    ap = [r[:2] for r in rodas]
    chao = rodas[0][2] - RODA_R
    erro = 0.0
    for s in "ed":
        if l["apoio_" + s] == "1" and modo in ("PASSO", "DESCENDO", "SUBINDO"):
            p = mo.pe(q, s)
            ap.append(p[:2])
            erro = max(erro, abs(p[2] - chao))
    if modo in ("RECOLHENDO", "RODA", "ABRINDO"):
        ap.append(np.array([X_ESFERA, 0]))
        erro = abs(-ALT_RODA - chao)
    M, c = ve.cm(ve.massas(q))
    return modo, float(l["t"]), ve.choques(q), dentro(c, ap), erro


if __name__ == "__main__":
    L = [l for l in csv.DictReader(open(f"{RAIZ}/firmware/build/trajetoria.csv")) if l["modo"] != "0"]
    L = [l for i, l in enumerate(L) if i % 3 == 0]
    with ProcessPoolExecutor(8) as ex:
        R = list(ex.map(confere, L, chunksize=8))
    ok, res = True, {}
    for m in NOMES[1:]:
        r = [x for x in R if x[0] == m]
        ch, mg, er = [x for x in r if x[2]], min(r, key=lambda x: x[3]), max(x[4] for x in r)
        bom = not ch and mg[3] >= 5 and er < 0.6
        ok &= bom
        res[m] = dict(quadros=len(r), choques=len(ch), margem_mm=round(mg[3], 1), erro_apoio_mm=round(float(er), 2))
        print("PASSOU" if bom else "FALHOU", m, res[m], ch[0][1:3] if ch else "")
    res["tudo_passou"] = bool(ok)
    json.dump(res, open(f"{RAIZ}/firmware/conferencia-cad.json", "w"), indent=1, ensure_ascii=False)
    print("TUDO PASSOU" if ok else "HÁ FALHAS")
    sys.exit(not ok)
