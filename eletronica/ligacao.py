"""Desenha eletronica/ligacao.<lg>.svg. Uso: python eletronica/ligacao.py"""
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
TX = {
 "pt": dict(t="Ligação elétrica", bat="Bateria LiPo 3S|11,1 V · XT60", fus="Fusível|10 A", chave="Interruptor|10 A CC", ubec="Conversor 6 V|10 A ou mais", buck="Conversor 5 V|3 A", pca="PCA9685|8 servos", esp="ESP32|DevKit", tb="TB6612FNG|ponte H", me="Motor + encoder|ESQUERDO", md="Motor + encoder|DIREITO", div="4 divisores|10k / 20k", serv="8 servos|canais 0 a 7", vb="Divisor|100k / 22k",
   leg=["bateria (11,1 V)", "6 V dos servos", "5 V", "sinal"], gnd="Todos os negativos (GND) são ligados juntos: bateria, conversores, ESP32, PCA9685, TB6612 e encoders."),
 "en": dict(t="Wiring", bat="3S LiPo battery|11.1 V · XT60", fus="Fuse|10 A", chave="Switch|10 A DC", ubec="6 V converter|10 A or more", buck="5 V converter|3 A", pca="PCA9685|8 servos", esp="ESP32|DevKit", tb="TB6612FNG|H-bridge", me="Motor + encoder|LEFT", md="Motor + encoder|RIGHT", div="4 dividers|10k / 20k", serv="8 servos|channels 0 to 7", vb="Divider|100k / 22k",
   leg=["battery (11.1 V)", "6 V for servos", "5 V", "signal"], gnd="All negatives (GND) are joined: battery, converters, ESP32, PCA9685, TB6612 and encoders."),
 "es": dict(t="Conexión eléctrica", bat="Batería LiPo 3S|11,1 V · XT60", fus="Fusible|10 A", chave="Interruptor|10 A CC", ubec="Convertidor 6 V|10 A o más", buck="Convertidor 5 V|3 A", pca="PCA9685|8 servos", esp="ESP32|DevKit", tb="TB6612FNG|puente H", me="Motor + encoder|IZQUIERDO", md="Motor + encoder|DERECHO", div="4 divisores|10k / 20k", serv="8 servos|canales 0 a 7", vb="Divisor|100k / 22k",
   leg=["batería (11,1 V)", "6 V de los servos", "5 V", "señal"], gnd="Todos los negativos (GND) van unidos: batería, convertidores, ESP32, PCA9685, TB6612 y encoders."),
}
COR = ["#ef4444", "#FACC15", "#fb923c", "#38bdf8"]
CX = dict(bat=(30, 90), fus=(230, 90), chave=(430, 90), ubec=(660, 90), serv=(1060, 90), pca=(860, 90), buck=(430, 260), vb=(230, 260), esp=(660, 300), tb=(660, 480), div=(430, 480), me=(1060, 420), md=(1060, 540))
W, H = 160, 74


ROT = []


def seta(pts, c, nome="", dx=0, dy=0):
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    x = (pts[0][0] + pts[1][0]) / 2 + dx
    y = (pts[0][1] + pts[1][1]) / 2 - 7 + dy
    ROT.append(f'<text x="{x}" y="{y}" class="p">{nome}</text>' if nome else '')
    return f'<path d="{d}" fill="none" stroke="{COR[c]}" stroke-width="3.5" marker-end="url(#m{c})"/>'


for lg, t in TX.items():
    ROT.clear()
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1260 700" font-family="Inter,Arial,sans-serif">',
         "<style>.n{fill:#fff;font-size:16px;font-weight:700;text-anchor:middle}.s{fill:#cbd5e1;font-size:13px;text-anchor:middle}.p{fill:#e5e7eb;font-size:12px;text-anchor:middle;paint-order:stroke;stroke:#0c0c10;stroke-width:5px}.l{fill:#e5e7eb;font-size:14px}</style><defs>",
         *[f'<marker id="m{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for i, c in enumerate(COR)],
         f'</defs><rect width="1260" height="700" fill="#0c0c10"/><text x="30" y="48" fill="#FACC15" font-size="26" font-weight="800">{t["t"]}</text>']
    a = lambda k, lado: {"d": (CX[k][0] + W, CX[k][1] + H / 2), "e": (CX[k][0], CX[k][1] + H / 2), "b": (CX[k][0] + W / 2, CX[k][1] + H), "c": (CX[k][0] + W / 2, CX[k][1])}[lado]
    o += [seta([a("bat", "d"), a("fus", "e")], 0), seta([a("fus", "d"), a("chave", "e")], 0), seta([a("chave", "d"), a("ubec", "e")], 0),
          seta([a("chave", "b"), a("buck", "c")], 0), seta([(600, 127), (625, 127), (625, 505), (660, 505)], 0), seta([(480, 164), (480, 210), (310, 210), a("vb", "c")], 0),
          seta([a("ubec", "d"), a("pca", "e")], 1, "V+"), seta([a("pca", "d"), a("serv", "e")], 1),
          seta([a("buck", "d"), (660, 320)], 2, "5V"), seta([(540, 334), (540, 400), (1010, 400), (1010, 445), (1060, 445)], 2), seta([(1010, 445), (1010, 562), (1060, 562)], 2),
          seta([(820, 325), (940, 325), a("pca", "b")], 3, "SDA 21 · SCL 22 · OE 4", 62, 2), seta([a("esp", "b"), a("tb", "c")], 3, "GPIO 13 14 25 26 27 32 33", 0, 34), seta([(310, 334), (310, 390), (700, 390), (700, 374)], 3, "GPIO 36", 0, 6),
          seta([a("tb", "d"), (940, 517), (940, 457), a("me", "e")], 0), seta([(940, 517), (940, 585), (1060, 585)], 0),
          seta([(1220, 457), (1240, 457), (1240, 650), (1140, 650)], 3), seta([(1140, 614), (1140, 650), (510, 650), a("div", "b")], 3, "A · B", 24, 12), seta([a("div", "c"), (510, 360), (660, 360)], 3, "GPIO 34 35 18 19", 0, -24)]
    o += ROT
    for k, (x, y) in CX.items():
        n, s = t[k].split("|")
        o.append(f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="12" fill="#1b1c22" stroke="#4b5563" stroke-width="2"/><text x="{x + W / 2}" y="{y + 33}" class="n">{n}</text><text x="{x + W / 2}" y="{y + 55}" class="s">{s}</text>')
    for i, n in enumerate(t["leg"]):
        o.append(f'<rect x="{30}" y="{420 + i * 28}" width="26" height="5" fill="{COR[i]}"/><text x="66" y="{428 + i * 28}" class="l">{n}</text>')
    o.append(f'<text x="30" y="684" class="l">{t["gnd"]}</text></svg>')
    open(f"{AQUI}/ligacao.{lg}.svg", "w").write("\n".join(o))
print("ok")
