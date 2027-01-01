"""Todas as medidas do robô (mm, graus, gramas). Mudou aqui → `python cad/gerar.py && python cad/verificar.py`.

Referencial do corpo: origem no meio do eixo dos quadris traseiros; x = frente, y = esquerda, z = cima.
"""
MESA = (220.0, 220.0, 220.0)

# ---- servo padrão 40 x 20 (referência cotada: DSSERVO DS3235, ficha do fabricante) ----------------------------
# Referencial do servo: eixo = z (saída para cima), x = lado comprido, origem no eixo, z = 0 no fundo da caixa.
SV_CURTO, SV_LONGO = 10.0, 30.0     # do eixo até as duas pontas da caixa (soma 40). NÃO COTADO na ficha: conferir
SV_LARG = 20.0
SV_ABA_Z, SV_ABA_E, SV_ABA_C = 27.7, 2.5, 54.5   # altura da aba (ficha), espessura (conferir), comprimento (ficha)
SV_FUROS = (49.5, 10.0)             # entre furos da aba (ficha)
SV_TOPO = 40.4                      # altura da caixa (ficha)
SV_MASSA = 60.0
HORN_Z = 45.5                       # face de fora do disco: topo da caixa (40,4) + 0,6 + disco (4,5). Estimada: medir o seu
HORN_R, HORN_PCD, HORN_E = 10.0, 14.0, 4.5       # raio, círculo dos 4 furos M3, altura (ficha Handsontec 25T Servo Disc)

FOLGA = 0.3                         # folga por lado do servo no berço
PAR = 3.0                           # parede do berço
FUNDO = 5.0                         # fundo do berço (recebe a porca do pino)
B_X0, B_X1 = -19.5, 39.5            # pontas do berço no eixo x do servo
B_Y = SV_LARG / 2 + FOLGA + PAR     # meia largura do berço (13,3)
B_ZC = (SV_ABA_Z - FUNDO) / 2       # meio do berço no eixo z do servo (11,35)

# ---- garfo (abraça o servo pela ponta curta) ------------------------------------------------------------------
ROL_D, ROL_E = 10.0, 4.0            # rolamento 623ZZ 3 x 10 x 4
G_ZI0, G_ZI1 = -11.0, -6.0          # braço do rolamento
G_ZH0, G_ZH1 = HORN_Z, HORN_Z + 4.5 # braço do disco
G_R0, G_R1 = 25.0, 29.0             # alma do garfo, medida do eixo
G_MEIA = 15.0                       # meia largura
G_CHANFRO = 8.0

# ---- elos ------------------------------------------------------------------------------------------------------
COXA = 39.5                         # eixo do giro → eixo da coxa
Z_FEMUR = 32.0                      # altura do eixo da coxa no referencial do servo de giro
FEMUR = 60.0
CANELA = 140.0
L_TRAS = 85.0                       # eixo do quadril → eixo da roda
RODA_R, RODA_L = 40.0, 22.0
PNEU_E = 4.0

# ---- motor com caixa de 25 mm (geometria: Pololu 25D, rev 2.0; 47:1 com encoder) ------------------------------
MOT_D, MOT_L, MOT_EIXO_L, MOT_EIXO_D, MOT_EIXO_CHATO = 25.0, 66.5, 12.5, 4.0, 3.5
MOT_RESSALTO_D, MOT_FUROS = 7.0, 17.0
MOT_MASSA = 104.0

# ---- corpo -----------------------------------------------------------------------------------------------------
Y0 = 24.0                           # fundo do servo do quadril até o plano do meio
XG, YG = 132.0, 45.0                # eixos do giro dianteiro
Z_MESA = -B_Y                       # face de baixo do chassi
ZG = Z_MESA + FUNDO                 # z = 0 do servo de giro no corpo
BAT = (35.0, 106.0, 25.0)           # bateria LiPo 3S 2200 mAh deitada (x, y, z)
BAT_MASSA = 180.0
ESFERA_D = 16.0
X_ESFERA = 112.0
ALT_RODA = 55.0                     # altura do quadril no modo RODA

# ---- postura de trabalho (achada por varredura de equilíbrio) ------------------------------------------------------
ALT_PASSO = 120.0                   # altura do quadril traseiro no modo PASSO
X_PE, Y_PE = 245.0, 72.0            # ponta das pernas da frente, no corpo
PASSO, LEVANTA = 40.0, 25.0         # comprimento do passo e altura da ponta no ar

# ---- juntas: limites (graus) ------------------------------------------------------------------------------------
LIM = {"giro": (5, 60), "coxa": (-20, 75), "joelho": (20, 118), "quadril": (5, 75)}
# giro: + para fora · coxa: + para cima do horizonte · joelho: ângulo entre fêmur e canela (0 = esticado)
# quadril: quanto a perna traseira aponta para baixo do horizonte

RHO = {"PETG": 1.27e-3, "PLA": 1.24e-3, "TPU": 1.21e-3}   # g/mm³
CHEIO = 0.85                        # fração sólida estimada (4 paredes, 30%); estimativa, sem fatiador
