"""Imagens do guia, tiradas do próprio modelo 3D, em fundo escuro. Uso: python cad/imagens_guia.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
import cenas as ce
import espiar as es
import modelo as mo
from parametros import *
SAI = f"{ce.RAIZ}/guia/assets"


def uma(x):
    nome, itens, az, el, W, H, luz, folga = x
    k = 2
    # cinzas muito escuros somem no fundo preto: clareia as peças de grafite
    itens = [dict(i, cor=tuple(np.clip(np.array(i["cor"]) * (1.0 if max(i["cor"]) > .3 else 1.0) + (0.0 if max(i["cor"]) > .3 else .10), 0, 1))) for i in itens]
    im = np.asarray(es.desenha(itens, az, el, int(W * k * folga), int(H * k * folga), 1)).astype(float) / 255
    h, w = im.shape[:2]
    Y, X = np.mgrid[0:H * k, 0:W * k]
    d = np.hypot((X / (W * k) - .62) / .62, (Y / (H * k) - .45) / .7)
    fundo = np.array([.047, .047, .063]) + np.clip(1 - d, 0, 1)[..., None] ** 1.6 * np.array(luz)
    y0, x0 = (H * k - h) // 2, (W * k - w) // 2
    masc = np.abs(im - 237 / 255).max(-1) > .012
    rec = fundo[y0:y0 + h, x0:x0 + w]
    rec[masc] = im[masc]
    Image.fromarray((np.clip(fundo, 0, 1) * 255).astype("uint8")).resize((W, H), Image.LANCZOS).save(f"{SAI}/{nome}.jpg", quality=88)
    return nome


if __name__ == "__main__":
    os.makedirs(SAI, exist_ok=True)
    C = ce.cenas()
    I = lambda n: C[n]["itens"]
    AZ, VD, VM, CI = (.05, .16, .34), (.04, .24, .16), (.30, .07, .08), (.04, .22, .28)
    L = [("hero", I("robo-passo"), 42, 14, 1100, 733, AZ, .94), ("parte-1", I("explodido"), 42, 24, 900, 505, AZ, .97), ("parte-2", I("esqueleto"), 40, 38, 900, 505, VD, .9),
         ("parte-3", I("robo-roda"), 40, 15, 900, 505, VM, .9), ("quem-1", I("passo-04-perna-dianteira"), 60, 16, 760, 507, CI, .9),
         ("quem-2", I("passo-02-rodizio-e-bateria"), 55, 40, 760, 507, VD, .86), ("quem-3", I("robo-passo"), 120, 12, 760, 507, VM, .88),
         ("modo-passo", I("robo-passo"), 75, 8, 900, 505, AZ, .9), ("modo-roda", I("robo-roda"), 75, 8, 900, 505, VM, .9)]
    with ProcessPoolExecutor(5) as ex:
        print(*ex.map(uma, L))
