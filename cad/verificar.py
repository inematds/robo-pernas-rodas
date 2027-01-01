"""Confere o projeto inteiro. Uso: python cad/verificar.py   (sai 0 só se TUDO passar; grava mecanica/verificacao.json)"""
import itertools, json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import trimesh
import modelo as mo
from geo import *
from parametros import *

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = 9.81
# contatos previstos (encostam ou se encaixam de propósito): não contam como interferência
ENCAIXE = [{"*servo", "*horn"}, {"*horn", "*pino"}, {"*motor", "roda"}]
LIMIAR = 1.0     # mm³: abaixo disso é ruído de faceta
_S = {}


def solidos():
    if not _S:
        for n, (f, *_r) in mo.PECAS.items():
            _S[n] = f()
        for n, (m, massa, cor) in mo.componentes().items():
            _S["*" + n] = m
    return _S


def caixa(m):
    b = m.bounding_box()
    return np.array(b[:3]), np.array(b[3:])


def choques(q, minimo=LIMIAR):
    S = solidos()
    L = [(n, g, leva(S[n], A)) for n, g, A in mo.montagem(q)]
    B = [caixa(m) for _, _, m in L]
    r = []
    for i, j in itertools.combinations(range(len(L)), 2):
        if (B[i][0] > B[j][1]).any() or (B[j][0] > B[i][1]).any():
            continue
        if {L[i][0], L[j][0]} in ENCAIXE:
            continue
        v = (L[i][2] ^ L[j][2]).volume()
        if v > minimo:
            r.append((L[i][0] + "@" + L[i][1], L[j][0] + "@" + L[j][1], round(v, 1)))
    return r


def folgas(a):
    """Menor distância entre grupos que se movem um em relação ao outro. Fora: os pares da própria junta (disco, pino, aro)."""
    nome, q = a
    S = solidos()
    L = [(n, g, leva(S[n], A)) for n, g, A in mo.montagem(q)]
    B = [caixa(m) for _, _, m in L]
    pior = (9.0, "")
    for i, j in itertools.combinations(range(len(L)), 2):
        (a1, g1, m1), (a2, g2, m2) = L[i], L[j]
        if g1 == g2 or {a1, a2} & {"*horn", "*pino"} or {g1[:-1], g2[:-1]} == {"tras", "roda"} or (B[i][0] - 3 > B[j][1]).any() or (B[j][0] - 3 > B[i][1]).any():
            continue
        d = m1.min_gap(m2, 3.0)
        if d < pior[0]:
            pior = (round(float(d), 2), f"{a1} × {a2} em {nome}")
    return pior


def _pose(a):
    nome, q = a
    return nome, choques(q)


def malhas():
    r = {}
    for n in mo.PECAS:
        t = trimesh.load(f"{RAIZ}/mecanica/stl/{n}.stl")
        area = t.area_faces
        nz = t.face_normals[:, 2]
        zc = t.triangles_center[:, 2]
        bal = (nz < -math.cos(math.radians(44))) & (zc > 0.25)
        r[n] = dict(fechada=bool(t.is_watertight and t.is_winding_consistent), cabe=bool((t.extents <= np.array(MESA)).all()),
                    dim=[round(float(v), 1) for v in t.extents], partes=len(t.split(only_watertight=False)),
                    apoio_mm2=round(float(area[(nz < -0.999) & (zc < 0.05)].sum())), balanco_mm2=round(float(area[bal].sum())))
    return r


def massas(q):
    """Lista (massa g, centro no corpo, grupo). STL das peças com a fração sólida estimada; 60 g de fios e parafusos no corpo."""
    S = solidos()
    comp = mo.componentes()
    r = []
    for n, g, A in mo.montagem(q):
        t = malha(S[n])
        c = (A @ np.append(t.center_mass, 1))[:3]
        m = comp[n[1:]][1] if n[0] == "*" else S[n].volume() * RHO[mo.PECAS[n][1]] * CHEIO
        r.append((m, c, g))
    r.append((60.0, np.array([60.0, 0, 5]), "corpo"))
    return r


def cm(L):
    M = sum(m for m, _, _ in L)
    return M, sum(m * c for m, c, _ in L) / M


def margem(p, tri):
    """Distância (mm) do ponto à borda do triângulo de apoio; negativa = fora."""
    t = [np.array(v[:2]) for v in tri]
    a = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])
    if a < 0:
        t = t[::-1]
    d = []
    for i in range(3):
        u = t[(i + 1) % 3] - t[i]
        w = np.array(p[:2]) - t[i]
        d.append((u[0] * w[1] - u[1] * w[0]) / np.hypot(*u))
    return min(d)


def reacoes(p, tri):
    """Fração do peso em cada apoio do triângulo."""
    A = np.vstack([np.array([v[:2] for v in tri]).T, np.ones(3)])
    return np.linalg.solve(A, [p[0], p[1], 1])


def passo_estatico(h, passo, n=9):
    """Uma ponta no ar, a outra percorre o passo no chão. Devolve a pior margem e os piores torques (kgf·cm)."""
    pior, tq = 1e9, dict(coxa=0, joelho=0, quadril=0)
    fmin = 1.0
    for u in np.linspace(-1, 1, n):
        apoio = mo.ik(X_PE + u * passo / 2, Y_PE, -h)
        ar = mo.ik(X_PE - u * passo / 2, Y_PE, -h + LEVANTA)
        k = math.degrees(math.asin((h - RODA_R) / L_TRAS))
        q = dict(ge=apoio[0], ce=apoio[1], je=apoio[2], qe=k, gd=ar[0], cd=ar[1], jd=ar[2], qd=k)
        L = massas(q)
        M, c = cm(L)
        Q = mo.quadros(q)
        re, rd = [(Q["roda" + s] @ np.array([0, 0, 5 + RODA_L / 2, 1]))[:3] for s in "ed"]
        p = mo.pe(q, "e")
        pior = min(pior, margem(c, (re, rd, p)))
        f = reacoes(c, (re, rd, p)) * M
        fmin = min(fmin, f.min() / M)
        # torque = reação do chão vezes braço horizontal, menos o peso do que vem depois da junta
        C = Q["coxae"]
        rad = C[:3, 0]
        for junta, grupos, o in (("coxa", ("femure", "canelae"), Q["femure"][:3, 3]), ("joelho", ("canelae",), Q["canelae"][:3, 3])):
            t = f[2] * np.dot(p - o, rad) - sum(m * np.dot(cc - o, rad) for m, cc, g in L if g in grupos)
            tq[junta] = max(tq[junta], abs(t) / 1e4)
        for s, i, w in (("e", 0, re), ("d", 1, rd)):
            t = f[i] * abs(w[0]) - sum(m * abs(cc[0]) for m, cc, g in L if g in ("tras" + s, "roda" + s))
            tq["quadril"] = max(tq["quadril"], abs(t) / 1e4)
    return dict(altura_quadril=h, passo=passo, margem_mm=round(float(pior), 1), menor_apoio=round(float(fmin), 3), massa_g=round(M),
                cm=[round(float(v), 1) for v in c], torque_kgfcm={k: round(float(v), 2) for k, v in tq.items()})


def poses():
    """Poses de trabalho + varredura das juntas. Cada junta é varrida com as outras em pé e com as outras dobradas."""
    P = []
    base, roda = mo.pose_passo(), mo.pose_roda()
    P += [("em pé", base), ("modo roda", roda)]
    for h in (112, 120):
        for dx in (-20, 0, 20):
            for dz in (0, LEVANTA):
                try:
                    g, c, j = mo.ik(X_PE + dx, Y_PE, -h + dz)
                except ValueError:
                    continue
                k = math.degrees(math.asin((h - RODA_R) / L_TRAS))
                assert all(LIM[n][0] <= v <= LIM[n][1] for n, v in (("giro", g), ("coxa", c), ("joelho", j))), ("passo fora do curso", g, c, j)
                P.append((f"passo h{h} dx{dx} dz{dz}", dict(base, ge=g, ce=c, je=j, qe=k, qd=k)))
    for k in np.linspace(*LIM["quadril"], 8):
        P.append((f"quadril {k:.0f}", dict(base, qe=k, qd=k)))
    for g in np.linspace(*LIM["giro"], 6):
        for c in np.linspace(*LIM["coxa"], 5):
            for j in np.linspace(*LIM["joelho"], 4):
                P.append((f"giro {g:.0f} coxa {c:.0f} joelho {j:.0f}", dict(base, ge=g, ce=c, je=j, gd=g, cd=c, jd=j)))
    for i in range(12):       # transição em pé → modo roda
        u = i / 11
        P.append((f"transição {u:.2f}", {k: base[k] + (roda[k] - base[k]) * u for k in base}))
    return P


def main():
    t0 = time.time()
    R, ok = {}, True

    def teste(nome, passou, txt):
        nonlocal ok
        ok &= bool(passou)
        print(("PASSOU " if passou else "FALHOU ") + nome + " — " + txt)

    R["malhas"] = m = malhas()
    teste("1 malha fechada", all(v["fechada"] for v in m.values()), f"{len(m)} STL")
    teste("2 cabe na mesa 220", all(v["cabe"] for v in m.values()), "maior: " + str(max((v["dim"] for v in m.values()), key=max)))
    teste("3 peça única", all(v["partes"] == 1 for v in m.values()), str({n: v["partes"] for n, v in m.items() if v["partes"] > 1}))
    teste("4 apoio na mesa", all(v["apoio_mm2"] >= 60 for v in m.values()), "menor: %s" % min((v["apoio_mm2"], n) for n, v in m.items()).__str__())
    print("       balanço > 46° (mm²):", {n: v["balanco_mm2"] for n, v in m.items()})
    P = poses()
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(_pose, P, chunksize=4))
    ruins = {n: c for n, c in res if c}
    pares = {}
    for n, c in ruins.items():
        for a, b, v in c:
            k = a + " × " + b
            if v > pares.get(k, (0, ""))[0]:
                pares[k] = (v, n)
    R["poses"], R["interferencias"] = len(P), pares
    teste("5 sem interferência no curso", not pares, f"{len(P)} poses, {len(ruins)} com choque")
    for k, v in sorted(pares.items(), key=lambda x: -x[1][0])[:25]:
        print("       ", k, v)
    trab = [p for p in P if p[0].startswith(("em pé", "modo", "passo", "trans", "quadril"))]
    with ProcessPoolExecutor(8) as ex:
        fo = min(ex.map(folgas, trab))
    R["folga_minima"] = fo
    teste("5b folga entre partes móveis nas poses de trabalho", fo[0] >= 0.8, f"menor {fo[0]} mm: {fo[1]}")
    # 6: o teste enxerga defeito? empurra a canela para dentro do fêmur e exige que acuse
    neg = [c for c in choques(dict(mo.pose_passo(), je=150)) if c[0].startswith("femur@") and c[1].startswith("canela")]
    teste("6 controle negativo", bool(neg), "joelho a 150° tem de bater fêmur × canela: " + str(neg[:1]))
    R["passo"] = [passo_estatico(h, PASSO) for h in (112, 120)]
    p = R["passo"][1]
    teste("7 equilíbrio com uma ponta no ar", all(x["margem_mm"] >= 8 for x in R["passo"]), str([(x["altura_quadril"], x["margem_mm"]) for x in R["passo"]]))
    R["servo_stall_kgfcm_6V"] = 32.0
    tmax = max(max(x["torque_kgfcm"].values()) for x in R["passo"])
    teste("8 torque ≤ 25% do travamento (32 kgf·cm a 6 V)", tmax * 4 <= 32, f"pior junta {tmax} kgf·cm; em {p['torque_kgfcm']}")
    q = mo.pose_roda()
    L = massas(q)
    M, c = cm(L)
    Q = mo.quadros(q)
    re, rd = [(Q["roda" + s] @ np.array([0, 0, 5 + RODA_L / 2, 1]))[:3] for s in "ed"]
    tri = (re, rd, (X_ESFERA, 0))
    f = reacoes(c, tri)
    pez = mo.pe(q)[2] + ALT_RODA
    R["roda"] = dict(margem_mm=round(float(margem(c, tri)), 1), cm=[round(float(v), 1) for v in c], carga_esfera_pct=round(float(f[2] * 100)), ponta_acima_do_chao=round(float(pez), 1))
    teste("9 modo roda estável e pontas no ar", R["roda"]["margem_mm"] >= 8 and pez >= 15, str(R["roda"]))
    e = 0
    for x in (225, 245, 260):
        for y in (62, 72, 90):
            for z in (-120, -95):
                a = mo.ik(x, y, z)
                e = max(e, np.abs(mo.pe(dict(mo.pose_passo(), ge=a[0], ce=a[1], je=a[2])) - np.array([x, y, z])).max())
    teste("10 cinemática inversa = direta", e < 1e-6, f"erro {e:.1e} mm")
    R["massa_total_g"] = round(M)
    R["tudo_passou"] = bool(ok)
    json.dump(R, open(f"{RAIZ}/mecanica/verificacao.json", "w"), indent=1, ensure_ascii=False)
    print(("TUDO PASSOU" if ok else "HÁ FALHAS") + f" · massa {M:.0f} g · {time.time() - t0:.0f} s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
