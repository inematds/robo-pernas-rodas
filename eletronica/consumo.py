"""Consumo e dimensionamento, a partir do torque calculado no CAD. Uso: python eletronica/consumo.py"""
import json, os, sys
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = json.load(open(f"{RAIZ}/mecanica/verificacao.json"))
t = [p for p in V["passo"] if p["altura_quadril"] == 120][0]["torque_kgfcm"]
STALL_T, STALL_I, REPOUSO = 32.0, 2.1, 0.005          # DS3235 a 6 V (ficha do fabricante)
ATRITO = 0.15                                         # A por servo em movimento. ESTIMATIVA: medir na bancada
VB, EF, CAP = 11.1, 0.85, 2.2                         # bateria nominal, rendimento do conversor (estimado), Ah
M_STALL_I, M_LIVRE_I = 0.9, 0.05                      # Pololu 25D 47:1 LP 12 V
LOGICA_W = 1.5                                        # ESP32 com Wi-Fi + PCA9685 + encoders. ESTIMATIVA
i = lambda tq: STALL_I * tq / STALL_T                 # corrente cresce com o torque (aproximação linear)
caso = {}
parado = 2 * i(t["coxa"] * .6) + 2 * i(t["joelho"] * .6) + 2 * i(t["quadril"]) + 8 * REPOUSO
andando = i(t["coxa"]) + i(t["joelho"]) + 2 * i(t["quadril"]) + 8 * ATRITO
esforco = 2 * STALL_I + andando                       # dois servos travados e o resto andando
tudo = 8 * STALL_I
def linha(n, i6, im):
    p = 6 * i6 / EF + VB * im + LOGICA_W / EF
    caso[n] = dict(servos_A_em_6V=round(i6, 2), motores_A=round(im, 2), bateria_A=round(p / VB, 2), potencia_W=round(p, 1),
                   autonomia_min=round(CAP * .8 / (p / VB) * 60))
linha("parado em pé", parado, 0)
linha("modo PASSO", andando, 2 * 0.12)
linha("modo RODA", 2 * i(t["quadril"]) + 6 * REPOUSO, 2 * 0.2)
linha("esforço (2 servos travados, 2 motores travados)", esforco, 2 * M_STALL_I)
linha("tudo travado ao mesmo tempo", tudo, 2 * M_STALL_I)
for k, v in caso.items():
    print(f"{k:50} {v}")
json.dump(caso, open(f"{RAIZ}/eletronica/consumo.json", "w"), indent=1, ensure_ascii=False)
