"""Leva as medidas do CAD para o firmware (geometria.h): uma fonte só. Uso: python cad/exporta_h.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parametros import *
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
v = dict(G_COXA=COXA, G_FEMUR=FEMUR, G_CANELA=CANELA, G_ZFEMUR=ZG + Z_FEMUR, G_XG=XG, G_YG=YG, G_EPE=-3.35, G_LTRAS=L_TRAS, G_RODA=RODA_R,
         G_YRODA=Y0 + HORN_Z + 5 + RODA_L / 2, G_ALT_PASSO=ALT_PASSO, G_ALT_RODA=ALT_RODA, G_XPE=X_PE, G_YPE=Y_PE, G_PASSO=PASSO, G_LEVANTA=LEVANTA)
t = "// GERADO por cad/exporta_h.py a partir de cad/parametros.py. Não editar à mão. Milímetros e graus.\n#pragma once\n"
t += "".join(f"static const float {k} = {x:.3f}f;\n" for k, x in v.items())
t += "static const float G_LIM[4][2] = {" + ", ".join("{%.0ff, %.0ff}" % LIM[k] for k in ("giro", "coxa", "joelho", "quadril")) + "};  // giro, coxa, joelho, quadril\n"
t = t.replace("%.0ff", "")
import re
t = re.sub(r"\{(-?\d+)f, (-?\d+)f\}", r"{\1.0f, \2.0f}", t)
open(f"{RAIZ}/firmware/robo_pernas_rodas/geometria.h", "w").write(t)
print(t)
