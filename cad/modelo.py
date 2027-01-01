"""As peças e a montagem do robô. Cada função devolve a peça no referencial em que ela trabalha;
IMPRESSAO diz como girar para a mesa. Ver parametros.py para as medidas."""
import math
import numpy as np
from parametros import *
from geo import *

# ================= componentes comprados (volumes de conferência) ================================================

def servo():
    x0 = -SV_CURTO
    c = (SV_LONGO - SV_CURTO) / 2
    return soma(cx(x0, SV_LONGO, -SV_LARG / 2, SV_LARG / 2, 0, SV_TOPO),
                cx(c - SV_ABA_C / 2, c + SV_ABA_C / 2, -SV_LARG / 2, SV_LARG / 2, SV_ABA_Z, SV_ABA_Z + SV_ABA_E)
                - soma(*[cil(4.5, 0, 50, c + sx * SV_FUROS[0] / 2, sy * SV_FUROS[1] / 2, 20) for sx in (-1, 1) for sy in (-1, 1)]),
                cil(13, SV_TOPO, HORN_Z - HORN_E + 0.4),
                cx(x0 - 5, x0 + 1, -2, 2, 6, 10))          # saída do cabo, na ponta curta


def horn():
    d = cil(2 * HORN_R, HORN_Z - HORN_E, HORN_Z)
    return d - soma(cil(3, 0, 60), *[cil(2.5, 0, 60, HORN_PCD / 2 * math.cos(a), HORN_PCD / 2 * math.sin(a), 16)
                                    for a in np.radians([0, 90, 180, 270])])


def pino():
    """Conjunto do lado do rolamento: porca presa no berço, arruela, rolamento e parafuso M3 x 10."""
    return soma(cil(ROL_D, G_ZI1 - ROL_E, G_ZI1), cil(5, G_ZI1, -FUNDO), cil(3, -13, 0), cil(5.5, -13, G_ZI1 - ROL_E))


def motor():
    """Eixo em z, face da caixa em z = 0, corpo para -z."""
    r = soma(cil(MOT_D, -MOT_L, 0, n=64), cil(MOT_RESSALTO_D, 0, 2.5), cil(MOT_EIXO_D, 0, MOT_EIXO_L))
    return r - cx(MOT_EIXO_CHATO - MOT_EIXO_D / 2, 5, -5, 5, 3, 20)


# ================= módulos repetidos ===============================================================================

def berco():
    """Caixa aberta em +z que recebe o servo; a aba apoia em cima e 4 parafusos M3 x 10 mordem o plástico."""
    c, f = (SV_LONGO - SV_CURTO) / 2, FOLGA
    b = cx(B_X0, B_X1, -B_Y, B_Y, -FUNDO, SV_ABA_Z)
    tira = [cx(-SV_CURTO - f, SV_LONGO + f, -SV_LARG / 2 - f, SV_LARG / 2 + f, 0, 60),
            cx(B_X0 - 1, 0, -2.2, 2.2, 4, 60),                       # rasgo do cabo
            cil(3.4, -20, 1, n=24), hexa(5.8, -2.6, 1)]              # pino e porca M3
    tira += [cil(2.6, SV_ABA_Z - 12, 60, c + sx * SV_FUROS[0] / 2, sy * SV_FUROS[1] / 2, 20) for sx in (-1, 1) for sy in (-1, 1)]
    return b, soma(*tira)


def garfo_furos(meia=40):
    """O que se tira dos dois braços, no referencial do servo (eixo = z)."""
    f = [cil(9.5, G_ZH0 - 1, G_ZH1 + 1, n=32)]
    f += [cil(3.4, G_ZH0 - 1, G_ZH1 + 1, HORN_PCD / 2 * math.cos(a), HORN_PCD / 2 * math.sin(a), 20) for a in np.radians([0, 90, 180, 270])]
    f += [cil(ROL_D + 0.15, G_ZI1 - ROL_E, G_ZI1 + 1, n=48), cil(7.4, G_ZI0 - 1, G_ZI1, n=32)]
    return soma(*f)


def braco(x1, y0, y1, z0, z1, ch=G_CHANFRO):
    """Braço do garfo de x = -meia até x1, com os cantos da ponta cortados a 45° (gira sem bater, imprime sem suporte)."""
    m = -(G_MEIA)
    return prisma([(m + ch, y0), (x1, y0), (x1, y1), (m + ch, y1), (m, y1 - ch), (m, y0 + ch)], z0, z1)


# ================= peças ============================================================================================

def coxa():
    """Perna ESQUERDA. Referencial do servo de giro com x = para fora: garfo do giro + berço do servo da coxa."""
    y0, y1 = -FUNDO - B_ZC, SV_ABA_Z - B_ZC        # largura igual à do berço: imprime deitada em y0
    g = soma(braco(G_R1, y0, y1, G_ZI0, G_ZI1, 9), braco(G_R1, y0, y1, G_ZH0, G_ZH1, 9),
             cx(G_R0, G_R1, y0, y1, G_ZI0, G_ZH1))
    b, t = berco()
    A = coxa_servo()
    janela = cx(G_R0 - 1, G_R1 - 0.01, -6, 6, 3, 17)             # alívio: fundo cego, a parede do berço fica
    return (g + leva(b, A)) - garfo_furos() - leva(t, A) - (janela ^ cx(G_R0 - 1, G_R1 - 2.5, -50, 50, -50, 90))


def coxa_servo():
    """Servo da coxa no referencial da coxa: eixo = +y, lado comprido para baixo."""
    return T([[0, 0, -1], [-1, 0, 0], [0, 1, 0]], (COXA, -B_ZC, Z_FEMUR))


def femur():
    """Elo em H entre dois garfos. Referencial do servo da coxa, x = ao longo do elo. Igual nos dois lados."""
    w, ch, L = G_MEIA, G_CHANFRO, FEMUR
    oct_ = [(-w + ch, -w), (L + w - ch, -w), (L + w, -w + ch), (L + w, w - ch), (L + w - ch, w), (-w + ch, w), (-w, w - ch), (-w, -w + ch)]
    h = soma(prisma(oct_, G_ZI0, G_ZI1), prisma(oct_, G_ZH0, G_ZH1), cx(G_R0, L - G_R0, -w, w, G_ZI0, G_ZH1))
    f = garfo_furos()
    return h - f - f.translate([L, 0, 0]) - cx(0, L, -7, 7, 8, 30)     # janela dos cabos


def contorno_canela(rec=0.0):
    """Perfil facetado da canela no plano xy do servo do joelho (x = para a ponta)."""
    r = rec
    return [(B_X1 - 3, -B_Y + r), (62, -19 + r), (84, -17 + r), (CANELA - 10 - 2 * r, -5 + 0.3 * r), (CANELA - 10 - 2 * r, 5 - 0.3 * r),
            (96, 13 - r), (B_X1 - 3, B_Y - r)]


def espiga(f):
    """Fim da canela onde entra a ponteira; f = folga."""
    z0, z1, k = -FUNDO, 21.0, CANELA - 10
    zc = (z0 + z1) / 2
    return casco([(k - 1, sy * (3 + f), z) for sy in (-1, 1) for z in (z0 + 1 - f, z1 - 1 + f)] +
                 [(k + 5 + f, sy * (3 + f), zc + sz * (6 + f)) for sy in (-1, 1) for sz in (-1, 1)])


def canela():
    b, t = berco()
    z0, z1 = -FUNDO, 21.0
    lam = prisma(contorno_canela(), z0, z1)
    oco = prisma([(x if x > B_X1 else B_X1 + 2, y) for x, y in contorno_canela(3.2)], z0 + 3, 60)
    nerv = soma(cx(70, 73, -30, 30, z0, z1 - 2.2), cx(100, 103, -30, 30, z0, z1 - 2.2))
    torre = soma(cil(8, z0, z1 - 2.2, 57, -9), cil(8, z0, z1 - 2.2, 111, -1))
    lam = (lam - oco) + ((nerv + torre) ^ prisma(contorno_canela(1), z0, z1))
    ponta = espiga(0.0)                      # a ponteira de TPU veste esta espiga
    k = CANELA - 10
    furos = soma(cil(2.6, z1 - 13, 60, 57, -9, 20), cil(2.6, z1 - 13, 60, 111, -1, 20), cx(B_X1 - 4, B_X1 + 4, -4, 4, 6, 60))
    return (b + lam + ponta) - t - furos - cil(2.2, -20, 60, k + 2.5, 0, 16)


def canela_tampa():
    """Tampa da canela: encaixa no rebaixo (2,2 mm abaixo da borda) e prende com 2 parafusos M3 x 8."""
    z1 = 21.0
    p = prisma([(x if x > B_X1 else B_X1 + 2.4, y) for x, y in contorno_canela(3.6)], z1 - 2.2, z1 + 0.6)
    return p - soma(cil(3.4, 0, 60, 57, -9, 20), cil(3.4, 0, 60, 111, -1, 20))


def ponteira():
    """Ponta de borracha (TPU) que veste o fim da canela; referencial da canela."""
    z0, z1, k = -FUNDO, 21.0, CANELA - 10
    zc = (z0 + z1) / 2
    fora = casco([(k + 0.2, sy * 6, z) for sy in (-1, 1) for z in (z0, z1)] + [(k + 4, sy * 6, zc + sz * 10) for sy in (-1, 1) for sz in (-1, 1)] +
                 [(CANELA, sy * 2.5, zc + sz * 5) for sy in (-1, 1) for sz in (-1, 1)])
    return fora - espiga(0.15) - cil(2.2, -20, 60, k + 2.5, 0, 16)


def perna_tras():
    """Garfo do quadril + sela do motor. Referencial do servo do quadril, x = ao longo da perna. Igual nos dois lados."""
    w, ch, L = 16.0, G_CHANFRO, L_TRAS
    fim = L + 15
    placa = prisma([(-G_MEIA + ch, -w), (fim - ch, -w), (fim, -w + ch), (fim, w - ch), (fim - ch, w), (-G_MEIA + ch, w),
                    (-G_MEIA, w - ch), (-G_MEIA, -w + ch)], G_ZH0, G_ZH1)
    dentro = prisma([(-G_MEIA + ch, -w), (G_R1, -w), (G_R1, w), (-G_MEIA + ch, w), (-G_MEIA, w - ch), (-G_MEIA, -w + ch)], G_ZI0, G_ZI1)
    alma = cx(G_R0, G_R1, -w, w, G_ZI0, G_ZH1)
    sela = cx(G_R0, L - 9, -w, w, 6, G_ZH1)
    mot = cil(MOT_D + 0.6, -50, G_ZH0, L, 0, 64)
    f = [garfo_furos(), mot, cx(34, L - 17.5, -50, 50, 11, 41),                          # alívio vazado na vertical da impressão
         cil(MOT_RESSALTO_D + 0.6, 40, 60, L, 0, 32), cil(30, G_ZH0 + 3, 60, L, 0, 64),  # rebaixo: sobra 3 mm na face do motor
         *[cil(3.4, 40, 60, L + s * MOT_FUROS / 2, 0, 20) for s in (-1, 1)],
         *[cx(L - 15, L - 11.5, -50, 50, z, z + 4) for z in (14, 32)],                   # passagem da abraçadeira
         cx(0, 34, -7, 7, 8, 30)]
    return soma(placa, dentro, alma, sela) - soma(*f)


def roda():
    """Cubo da roda. Referencial do motor (face em z = 0); a face externa é a da mesa."""
    z0, z1 = MOT_EIXO_L - 11 + 4.0, 0
    a, b = 5.0, 5.0 + RODA_L                       # roda entre z = 5 e 27 da face do motor
    R = RODA_R - PNEU_E
    aro = cil(2 * R, a, b, n=96) - cil(2 * (R - 3.5), a - 1, b - 3.5, n=96)
    furos = soma(*[cil(13, 0, 60, 21.5 * math.cos(t), 21.5 * math.sin(t), 6) for t in np.radians(range(0, 360, 60))])
    anel = cil(2 * R + 2.4, (a + b) / 2 - 1.2, (a + b) / 2 + 1.2, n=96, d2=2 * R + 2.4)
    anel = soma(cil(2 * R, (a + b) / 2 - 2.4, (a + b) / 2 - 1.2, n=96, d2=2 * R + 2.4), anel,
                cil(2 * R + 2.4, (a + b) / 2 + 1.2, (a + b) / 2 + 2.4, n=96, d2=2 * R))
    anel = anel - cil(2 * R - 7, 0, 60, n=96)
    miolo = cil(20, 3.2, b, n=48)
    eixo = cil(MOT_EIXO_D + 0.2, 0, 14, n=32) - cx(MOT_EIXO_CHATO - MOT_EIXO_D / 2 + 0.1, 9, -9, 9, 0, 60)
    trava = soma(cil_x(3.2, 0, 60, z=8.2, n=20), cx(4.6, 7.2, -2.85, 2.85, 0, 8.2 + 2.9))   # M3 x 8 sem cabeça + porca por baixo
    return soma((aro - furos), anel, miolo) - soma(eixo, trava, cil_x(6, 10, 60, z=8.2, n=6))


def pneu():
    a, b = 5.0, 5.0 + RODA_L
    R = RODA_R - PNEU_E
    m = (a + b) / 2
    vao = soma(cil(2 * R + 0.2, a - 1, b + 1, n=96), cil(2 * R, m - 2.5, m - 1.2, n=96, d2=2 * R + 2.6),
               cil(2 * R + 2.6, m - 1.2, m + 1.2, n=96), cil(2 * R + 2.6, m + 1.2, m + 2.5, n=96, d2=2 * R))
    riscos = soma(*[cx(RODA_R - 1.6, RODA_R + 1, -1.2, 1.2, a - 1, b + 1).rotate([0, 0, t]) for t in range(0, 360, 15)])
    return cil(2 * RODA_R, a, b, n=120) - vao - riscos


DECK_Z = 18.0
POSTES = [(84.0, 51.0), (84.0, -51.0), (33.0, 10.0), (33.0, -10.0)]


def chassi():
    zb = Z_MESA
    b, t = berco()
    Aq, Ag = quadril_servo(1), giro_servo(1)
    sol = [leva(b, Aq), leva(b, ESP_Y @ Aq), leva(b, Ag), leva(b, ESP_Y @ Ag)]
    tira = [leva(t, Aq), leva(t, ESP_Y @ Aq), leva(t, Ag), leva(t, ESP_Y @ Ag)]
    # baia da bateria e da eletrônica
    sol += [cx(22, 93, -58, 58, zb, zb + 3), cx(90, 93, -58, 58, zb, DECK_Z),
            cx(39.5, 93, -58, -55, zb, DECK_Z), cx(78, 93, 55, 58, zb, DECK_Z),          # lado esquerdo aberto: a bateria sai por ali
            cx(39.5, 42, -52, 52, zb, B_Y),
            cx(39.5, 42, 49, 58, zb, DECK_Z)]
    sol += [cx(28, 39.5, -15, 15, zb, DECK_Z)]
    sol += [cx(31.5, 40.5, sy * 37 - 12, sy * 37 + 12, B_Y - 1, DECK_Z) for sy in (-1, 1)]       # apoio da prateleira sobre os berços
    sol += [cx(80, 90, sy * 53 - 5, sy * 53 + 5, zb, DECK_Z) for sy in (-1, 1)]
    # língua da frente, que liga os dois berços do giro e leva a esfera
    sol += [cx(92, 124, -YG + B_Y + 1, YG - B_Y - 1, zb, zb + 4), cx(92, 118, -33, -30, zb, 8), cx(92, 118, 30, 33, zb, 8),
            cx(97, 100, -32, 32, zb, 4)]
    tira += [cil(2.6, DECK_Z - 12, 60, x, y, 20) for x, y in POSTES]
    tira += [cil(3.4, zb - 1, zb + 9, X_ESFERA + 9 * math.cos(a), 9 * math.sin(a), 20) for a in np.radians([90, 210, 330])]
    tira += [cil_y(2.6, s * 59 if s < 0 else 59 - 12, s * 59 + 12 if s < 0 else 59, 88, 4, 20) for s in (-1, 1)]      # capa, pelos lados
    tira += [cil_x(2.6, 20, 37, 0, 5, 20)]                                                                            # capa, por trás
    tira += [cx(46, 50, s * 30 - 2, s * 30 + 2, zb - 1, zb + 9).translate([dx, 0, 0]) for s in (-1, 1) for dx in (-2, 29)]   # cinta da bateria
    tira += [cx(38, 44, -8, 8, 0, 11), cx(88, 95, -12, 12, -4, 11)]                                                   # passagem de cabos
    # berços de trás sem teto: o servo apoia no chão e nas pontas, a aba prende; assim não há ponte de 40 mm para imprimir
    tira += [cx(-SV_CURTO - FOLGA, SV_LONGO + FOLGA, sy * 38 - 14, sy * 38 + 14, 0, 60) for sy in (-1, 1)]
    # a ponta curta desses berços fica só com a metade de baixo: a de cima nasceria no ar (o servo prende com 3 parafusos)
    tira += [cx(B_X0 - 1, -SV_CURTO - FOLGA, min(sy * Y0, sy * 60), max(sy * Y0, sy * 60), -2.2, 60) for sy in (-1, 1)]
    return soma(*sol) - soma(*tira)


def quadril_servo(lado=1):
    """Servo do quadril esquerdo no corpo: eixo = +y, lado comprido para a frente."""
    return T([[1, 0, 0], [0, 0, -1], [0, 1, 0]], (0, Y0, 0))


def giro_servo(lado=1):
    """Servo de giro esquerdo no corpo: eixo = +z, lado comprido para trás."""
    return T([[-1, 0, 0], [0, -1, 0], [0, 0, 1]], (XG, YG, ZG))


def deck():
    """Prateleira da eletrônica: fecha a baia por cima."""
    z = DECK_Z
    p = cx(28, 92, -58, 58, z, z + 3)
    f = [cil(3.4, z - 1, z + 5, x, y, 20) for x, y in POSTES]
    f += [cx(56, 76, -8, 8, z - 1, z + 5), cx(40, 48, -30, -14, z - 1, z + 5), cx(40, 48, 14, 30, z - 1, z + 5)]       # cabos
    # rasgos de abraçadeira: fixam ESP32, PCA9685, ponte H e conversores sem depender da furação da placa comprada
    for x in (34, 52, 72, 88):
        for y in (-44, -28, 28, 44):
            if abs(x - 88) < 1 and abs(y) > 40:
                continue
            f.append(cx(x - 1.5, x + 1.5, y - 3, y + 3, z - 1, z + 5))
    return p - soma(*f)


def capa():
    """Capa facetada (desenho próprio). Imprime de cabeça para baixo, aberta."""
    zb = DECK_Z + 3

    def solido(e):
        pts = [(22 + e, s * (60.6 - e), zb) for s in (-1, 1)] + [(91.5 - e, s * (60.6 - e), zb) for s in (-1, 1)]
        pts += [(-25 + e, s * (52 - e), 30) for s in (-1, 1)] + [(8, s * (62 - e), 31) for s in (-1, 1)] + [(91.5 - e, s * (62 - e), 31) for s in (-1, 1)]
        pts += [(0 + e, s * (30 - e * .6), 62 - e) for s in (-1, 1)] + [(112 - 1.6 * e, s * (22 - e * .6), 62 - e) for s in (-1, 1)]
        pts += [(104 - 1.4 * e, s * (37 - e * .8), 62 - e) for s in (-1, 1)]
        return casco(pts)
    c = solido(0) - solido(2.4) - cx(-60, 150, -90, 90, 0, zb)
    c = c - cx(-60, 21.9, -90, 90, 0, 30.5) - solido(2.4).translate([0, 0, -1.5])
    abas = [cx(83, 93 - 1.5, s * 59.4 - 1.2, s * 59.4 + 1.2, -2, zb + 4) for s in (-1, 1)]
    c = c + soma(*abas) + (cx(22, 24.4, -70, 70, zb, 62) ^ solido(0))      # vai até o teto: impressa de cabeça para baixo, nasce na mesa
    c = c + cx(22, 24.4, -9, 9, 0, zb + 1)
    f = [cil_y(3.4, s * 60 - 5, s * 60 + 5, 88, 4, 20) for s in (-1, 1)] + [cil_x(3.4, 20, 27, 0, 5, 20)]
    f += [cx(12 + 13 * i, 17 + 13 * i, -16, 16, 50, 70) for i in range(3)]                  # respiros do teto
    f += [cx(70, 89.2, -6.5, 6.5, 50, 70)]                                                   # interruptor de painel 19 x 13
    f += [cx(22, 25, -50 + 24 * i, -38 + 24 * i, zb + 2, zb + 8) for i in (0, 1, 3, 4)]
    return c - soma(*f)


def rodizio():
    """Poste com a esfera de aço de 16 mm: terceiro apoio do modo RODA. Referencial do corpo."""
    topo, pe = Z_MESA, -ALT_RODA
    zc = pe + ESFERA_D / 2
    boca = zc - 2.6
    r = soma(cil(26, topo - 5, topo, X_ESFERA), cil(22, boca, topo - 2, X_ESFERA))
    f = [M.sphere(ESFERA_D / 2 + 0.25, 64).translate([X_ESFERA, 0, zc]), cil(7, zc, topo - 14, X_ESFERA, n=24)]
    f += [cx(X_ESFERA - 20, X_ESFERA + 20, -0.8, 0.8, boca - 1, zc + 5).translate([-X_ESFERA, 0, 0]).rotate([0, 0, a]).translate([X_ESFERA, 0, 0]) for a in (0, 90)]
    f += [cil(2.6, topo - 12, topo + 1, X_ESFERA + 9 * math.cos(a), 9 * math.sin(a), 20) for a in np.radians([90, 210, 330])]
    return soma(*r.decompose()) - soma(*f)


def cupom():
    """Peça de teste: imprimir ANTES de tudo. Confere aba/largura do servo, rolamento, porca, disco, motor e eixo D."""
    b, t = berco()
    parte = (b - t) ^ cx(B_X0 - 1, 4, -50, 50, -FUNDO, 12)
    chapa = cx(8, 76, -B_Y, B_Y, -FUNDO, 0)
    f = garfo_furos()
    fu = [(f ^ cx(-20, 20, -20, 20, G_ZH0 - 1, 60)).translate([24, 0, -50]), cil(ROL_D + .15, -4, 1, 42, 6, 48), cil(7.4, -9, 1, 42, 6, 32),
          cil(MOT_RESSALTO_D + .6, -9, 1, 62, 0, 32), *[cil(3.4, -9, 1, 62 + s * MOT_FUROS / 2, 0, 20) for s in (-1, 1)],
          cil(2.6, -9, 1, 42, -7, 20),
          (cil(MOT_EIXO_D + .2, -9, 1, 0, 0, 32) - cx(MOT_EIXO_CHATO - 2 + .1, 9, -9, 9, -20, 20)).translate([50, -9, 0])]
    return soma(parte, cx(3, 9, -B_Y, B_Y, -FUNDO, 0), chapa) - soma(*fu)


# nome: (função, material, quantidade, rotação xyz para a mesa, cor)
LIMAO, GRAFITE, AMBAR, BORRACHA = (0.16, 0.42, 0.62), (0.13, 0.14, 0.16), (0.98, 0.72, 0.08), (0.05, 0.05, 0.055)
AZUL = LIMAO
PECAS = {
    "chassi": (chassi, "PETG", 1, (0, 0, 0), GRAFITE),
    "deck": (deck, "PETG", 1, (0, 0, 0), (0.55, 0.57, 0.6)),
    "capa": (capa, "PETG", 1, (180, 0, 0), AZUL),
    "coxa-esq": (coxa, "PETG", 1, (90, 0, 0), AMBAR),
    "coxa-dir": (lambda: leva(coxa(), ESP_Y), "PETG", 1, (-90, 0, 0), AMBAR),
    "femur": (femur, "PETG", 2, (90, 0, 0), GRAFITE),
    "canela-esq": (canela, "PETG", 1, (0, 0, 0), AZUL),
    "canela-dir": (lambda: leva(canela(), ESP_Y), "PETG", 1, (0, 0, 0), AZUL),
    "canela-tampa-esq": (canela_tampa, "PETG", 1, (0, 0, 0), AMBAR),
    "canela-tampa-dir": (lambda: leva(canela_tampa(), ESP_Y), "PETG", 1, (0, 0, 0), AMBAR),
    "ponteira": (ponteira, "TPU", 2, (0, -90, 0), BORRACHA),
    "perna-roda": (perna_tras, "PETG", 2, (90, 0, 0), AMBAR),
    "roda": (roda, "PETG", 2, (180, 0, 0), GRAFITE),
    "pneu": (pneu, "TPU", 2, (0, 0, 0), BORRACHA),
    "rodizio": (rodizio, "PETG", 1, (180, 0, 0), GRAFITE),
    "cupom": (cupom, "PETG", 1, (0, 0, 0), GRAFITE),
}


# ================= cinemática ========================================================================================

def rot(eixo, g):
    a = math.radians(g)
    c, s = math.cos(a), math.sin(a)
    A = np.eye(4)
    A[:3, :3] = {"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[eixo]
    return A


def quadros(q):
    """Matrizes de cada elo no corpo. q = {'ge','ce','je','qe','gd','cd','jd','qd'} (graus). Lado direito = espelho do esquerdo."""
    Q = {"corpo": np.eye(4)}
    for s in "ed":
        E = np.eye(4) if s == "e" else ESP_Y
        C = T(t=(XG, YG, ZG)) @ rot("z", q["g" + s])
        th, ph = math.radians(q["c" + s]), math.radians(q["c" + s] - q["j" + s])
        def elo(a, o):      # x ao longo do elo, z = +y da coxa
            return T([[math.cos(a), 0, math.sin(a)], [math.sin(a), 0, -math.cos(a)], [0, 1, 0]], o)
        U = C @ elo(th, (COXA, -B_ZC, Z_FEMUR))
        K = C @ elo(ph, (COXA + FEMUR * math.cos(th), -B_ZC, Z_FEMUR + FEMUR * math.sin(th)))
        a = math.radians(180 + q["q" + s])        # perna traseira: aponta para trás e para baixo
        H = T([[math.cos(a), 0, math.sin(a)], [math.sin(a), 0, -math.cos(a)], [0, 1, 0]], (0, Y0, 0))
        Q.update({"coxa" + s: E @ C, "femur" + s: E @ U, "canela" + s: E @ K, "tras" + s: E @ H,
                  "roda" + s: E @ H @ T(t=(L_TRAS, 0, G_ZH0))})
    return Q


def pe(q, s="e"):
    """Ponta da canela no corpo (no plano do meio da canela)."""
    return (quadros(q)["canela" + s] @ np.array([CANELA, 0, B_ZC - 3.35, 1]))[:3]


def ik(x, y, z):
    """Ponta (x, y, z) no corpo, perna esquerda → (giro, coxa, joelho). A ponta fica a E_PE do plano do giro."""
    dx, dy = x - XG, y - YG
    e = -3.35
    r = math.hypot(dx, dy)
    g = math.atan2(dy, dx) - math.asin(e / r)
    rr = math.sqrt(r * r - e * e) - COXA
    zz = z - ZG - Z_FEMUR
    d2 = rr * rr + zz * zz
    cj = (d2 - FEMUR ** 2 - CANELA ** 2) / (2 * FEMUR * CANELA)
    if abs(cj) > 1:
        raise ValueError("fora do alcance")
    j = math.acos(cj)
    c = math.atan2(zz, rr) + math.atan2(CANELA * math.sin(j), FEMUR + CANELA * math.cos(j))
    return tuple(math.degrees(v) for v in (g, c, j))


def montagem(q):
    """Lista (nome, grupo, tipo, matriz, espelhado) de tudo o que está no robô. Peças por nome de PECAS; componentes com '*'."""
    Q = quadros(q)
    I = np.eye(4)
    L = [("chassi", "corpo", I), ("deck", "corpo", I), ("capa", "corpo", I), ("rodizio", "corpo", I)]
    Aq, Ag = quadril_servo(), giro_servo()
    for s, lado in (("e", "esq"), ("d", "dir")):
        E = I if s == "e" else ESP_Y
        for A in (Aq, Ag):
            L += [("*servo", "corpo", E @ A)]
        # peças da direita já saem espelhadas: desfaz o espelho local
        d = I if s == "e" else ESP_Y
        L += [("coxa-" + lado, "coxa" + s, Q["coxa" + s] @ d), ("*servo", "coxa" + s, Q["coxa" + s] @ coxa_servo()),
              ("*horn", "coxa" + s, Q["coxa" + s]), ("*pino", "coxa" + s, Q["coxa" + s]),
              ("femur", "femur" + s, Q["femur" + s]), ("*horn", "femur" + s, Q["femur" + s]), ("*pino", "femur" + s, Q["femur" + s]),
              ("*horn", "femur" + s, Q["femur" + s] @ T(t=(FEMUR, 0, 0))), ("*pino", "femur" + s, Q["femur" + s] @ T(t=(FEMUR, 0, 0))),
              ("canela-" + lado, "canela" + s, Q["canela" + s] @ d), ("canela-tampa-" + lado, "canela" + s, Q["canela" + s] @ d),
              ("ponteira", "canela" + s, Q["canela" + s]), ("*servo", "canela" + s, Q["canela" + s]),
              ("perna-roda", "tras" + s, Q["tras" + s]), ("*horn", "tras" + s, Q["tras" + s]), ("*pino", "tras" + s, Q["tras" + s]),
              ("*motor", "tras" + s, Q["roda" + s]), ("roda", "roda" + s, Q["roda" + s]), ("pneu", "roda" + s, Q["roda" + s])]
    z = DECK_Z + 3
    L += [("*bateria", "corpo", I), ("*esfera", "corpo", I), ("*esp32", "corpo", I), ("*pca9685", "corpo", I), ("*ponte-h", "corpo", I),
          ("*ubec", "corpo", I), ("*buck5", "corpo", I)]
    return L


def componentes():
    z = DECK_Z + 3
    bx, by, bz = BAT
    return {
        "servo": (servo(), SV_MASSA, (0.10, 0.10, 0.12)), "horn": (horn(), 8.0, (0.75, 0.76, 0.78)), "pino": (pino(), 2.6, (0.8, 0.8, 0.82)),
        "motor": (motor(), MOT_MASSA, (0.62, 0.63, 0.65)),
        "bateria": (cx(42.5, 42.5 + bx, -by / 2, by / 2, Z_MESA + 3.1, Z_MESA + 3.1 + bz), BAT_MASSA, (0.15, 0.3, 0.75)),
        "esfera": (M.sphere(ESFERA_D / 2, 48).translate([X_ESFERA, 0, -ALT_RODA + ESFERA_D / 2]), 16.7, (0.8, 0.8, 0.82)),
        "esp32": (cx(30, 85, -56, -28, z, z + 13), 10.0, (0.05, 0.2, 0.12)),
        "pca9685": (cx(27, 89.5, 28, 53.5, z, z + 14), 12.0, (0.1, 0.2, 0.5)),
        "ponte-h": (cx(66, 87, -13, 13, z, z + 12), 6.0, (0.5, 0.08, 0.1)),
        "ubec": (cx(30, 55, -25, 25, z, z + 15), 45.0, (0.08, 0.08, 0.1)),
        "buck5": (cx(57, 65, -25, 20, z, z + 12), 12.0, (0.1, 0.35, 0.6)),
    }


def pose_passo(h=ALT_PASSO, x_pe=X_PE, y_pe=Y_PE):
    """Em pé: quadril traseiro na altura h; pontas em (x_pe, y_pe)."""
    q = math.degrees(math.asin((h - RODA_R) / L_TRAS))
    g, c, j = ik(x_pe, y_pe, -h)
    return dict(ge=g, ce=c, je=j, qe=q, gd=g, cd=c, jd=j, qd=q)


def pose_roda():
    q = math.degrees(math.asin((ALT_RODA - RODA_R) / L_TRAS))
    return dict(ge=10, ce=72, je=112, qe=q, gd=10, cd=72, jd=112, qd=q)
