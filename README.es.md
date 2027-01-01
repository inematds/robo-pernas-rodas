# robo-pernas-rodas — el robot que pisa con las piernas y empuja con las ruedas

[![robo-pernas-rodas](guia/assets/banner-es.jpg)](https://inematds.github.io/robo-pernas-rodas/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

robo-pernas-rodas es el proyecto completo de un robot de mesa, de 33 cm y 1,9 kg, para que lo imprimas en 3D y lo armes en casa. Tiene dos piernas adelante, que dan pasos, y dos piernas atrás con ruedas motorizadas, que empujan. También sabe bajar el cuerpo y andar como un carrito. Viene con las piezas listas para imprimir, la lista de tornillos, el ensamblaje con figuras, la conexión cable por cable y el programa. Sirve para quien quiere aprender robótica construyendo. Una advertencia honesta: **es un proyecto digital, verificado en la computadora. Nadie ha impreso ni encendido este robot todavía.**

![El robot de pie](mecanica/imagens/robo-passo.jpg)

## 📖 Guía de uso

Guía completa, en lenguaje sencillo: **https://inematds.github.io/robo-pernas-rodas/guia/es/**

Construir desde cero, de la carpeta vacía al robot: **[PLAYBOOK.md](PLAYBOOK.es.md)**

## De dónde surgió la idea

De un video corto con un robot enorme caminando por un túnel. Todo indica que ese robot es una imagen hecha con IA: no hay ficha técnica, y las letras de la carrocería cambian de un lado a otro. Lo que se vio y lo que es suposición está en [ANALISE-DO-VIDEO.md](ANALISE-DO-VIDEO.md). De ahí salió solo el concepto; el diseño es propio.

## Pídeselo a tu IA

Pégalo en Claude Code o en Codex:

```text
Lee el repositorio https://github.com/inematds/robo-pernas-rodas (README, LISTA-DE-COMPRAS, mecanica/README y eletronica/README).
Explícame en lenguaje sencillo qué voy a armar y qué todavía no se ha probado. Pregúntame qué impresora, qué servo y qué
motor tengo o quiero comprar y verifica, medida por medida, si sirven. No cambies ni compres nada antes de que yo diga que sí.
Después acompáñame en este orden: cupón de prueba, piezas, ensamblaje, conexión y primeras pruebas con el robot en el soporte.
```

## Cuánto cuesta

El proyecto, los archivos y el programa son gratis, sin cobro por uso. Tú pagas las piezas y necesitas acceso a una impresora 3D con cama de 220 mm. Algunos precios vistos el 01/01/2027: ESP32 R$ 62,00, placa de los servos R$ 43,90, puente H R$ 22,01, batería R$ 265,05, disco del servo R$ 8,50 y rodamiento R$ 4,99 cada uno. **No hay total**, porque de lo que más pesa (8 servos, 2 motores con encoder y el convertidor de 6 V) no se confirmó el precio. Fuentes en [LISTA-DE-COMPRAS.md](LISTA-DE-COMPRAS.es.md).

El robot no usa IA ni servicios de internet.

## Qué incluye el kit

Este kit te sirve para construir un robot que camina y rueda, sabiendo de antemano qué comprar, qué imprimir y adónde va cada cable. Para eso, recibes:

- **[15 modelos de pieza y 1 cupón de prueba](mecanica/)**: dan las 20 piezas de un robot, cada modelo en un archivo STL, ya acostada del lado correcto.
- **[8 camas listas](mecanica/mesas/)**: las piezas ya acomodadas para una cama de 220 mm, en 3MF.
- **[Manual de la mecánica](mecanica/README.es.md)**: impresión, tornillos, ensamblaje con 7 figuras y el esfuerzo de cada articulación.
- **[Manual de la electrónica](eletronica/README.es.md)**: esquema, tabla cable por cable, consumo y el orden seguro del primer encendido.
- **[Programa del robot](firmware/robo_pernas_rodas/)**: camina, gira, cambia de modo y crea una página de control en el celular.
- **[Lista de compras](LISTA-DE-COMPRAS.es.md)**: qué comprar, qué verificar y los precios encontrados, con fecha.
- **[Diseño en código](cad/)**: cambia una medida y genera todas las piezas de nuevo.
- **[Pruebas](firmware/teste/)**: verifican el diseño y el programa sin necesidad del robot.
- **[Playbook](PLAYBOOK.es.md)**: el camino completo, de la carpeta vacía al robot.

---

## Instalación técnica

Para solo imprimir y armar, descarga las camas y sigue los manuales. Para cambiar el diseño o grabar el programa:

- **Diseño:** Python 3.12 y las bibliotecas de [`requirements.txt`](requirements.txt). La geometría usa `manifold3d`, que entrega una malla cerrada por construcción. Blender es opcional, solo para render realista (`cad/cenas.py`) (este camino todavía no se ha probado).
- **Programa:** `arduino-cli` o Arduino IDE, con el núcleo `esp32:esp32` (probado en el 3.3.12). Ninguna biblioteca extra. La instalación desde cero está en [Grabar el programa](eletronica/README.es.md#grabar-el-programa).
- **Pruebas:** `g++` con C++17.

| Carpeta | Contenido |
|---|---|
| `cad/parametros.py` | todas las medidas, en un solo archivo |
| `cad/modelo.py` | las piezas, el ensamblaje y la cinemática |
| `cad/verificar.py` | las pruebas de la mecánica |
| `cad/conferir_firmware.py` | pasa la trayectoria del programa por el diseño 3D |
| `mecanica/` | STL, 3MF, imágenes, manual y resultado de las pruebas |
| `eletronica/` | esquema, consumo y manual |
| `firmware/robo_pernas_rodas/` | programa del ESP32; `nucleo.h` es la lógica, `config.h` son los pines |

## O processo, do início ao fim

🧠 você · ⚙️ comando ou programa. Nenhum passo usa `claude -p`.

| # | Paso | Comando o lugar | Quién |
|---|---|---|---|
| 1 | Comprar 1 servo, 1 disco, 1 motor y 1 rodamiento | [LISTA-DE-COMPRAS.md](LISTA-DE-COMPRAS.es.md) | 🧠 |
| 2 | Imprimir el cupón y probar los encajes | `mecanica/mesas/01-cupom.3mf` | 🧠 |
| 3 | No encajó: cambiar la medida | `cad/parametros.py` | 🧠 |
| 4 | Generar, verificar y acomodar las mesas | `.venv/bin/python cad/gerar.py && .venv/bin/python cad/verificar.py && .venv/bin/python cad/mesas.py` | ⚙️ |
| 5 | Pasar las medidas al programa y probar | `.venv/bin/python cad/exporta_h.py && bash firmware/teste/rodar.sh && .venv/bin/python cad/conferir_firmware.py` | ⚙️ |
| 6 | Comprar el resto e imprimir las mesas 2 a 8 | `mecanica/mesas/` | 🧠 |
| 7 | Cambiar la contraseña del Wi-Fi y grabar el ESP32 | [eletronica/README.md](eletronica/README.es.md#grabar-el-programa) | ⚙️ |
| 8 | Poner los servos en el centro, todavía sueltos | comando `c` en el monitor serial | 🧠 |
| 9 | Armar | [mecanica/README.md](mecanica/README.es.md#montar-paso-a-paso) | 🧠 |
| 10 | Encender en el orden seguro, con el robot en el soporte | [eletronica/README.md](eletronica/README.es.md#encender-por-primera-vez-en-este-orden) | 🧠 |
| 11 | Ajustar las articulaciones y guardar | comandos `j` y `g` | 🧠 |
| 12 | Caminar en el piso | celular en `http://192.168.4.1` | 🧠 |
| 13 | Publicar un cambio | `git push` (GitHub Pages con Actions) | 🧠 |

## Estado

| | |
|---|---|
| Diseño 3D | pasó todas las pruebas del [verificador](mecanica/verificacao-saida.txt) el 01/01/2027 |
| Programa | compila para el ESP32; 26 pruebas pasan en la computadora |
| Impresión, armado, cableado, robot caminando | **no realizados** |

Lo que solo el banco de trabajo dirá: holgura real de los encajes, adherencia de la goma, calentamiento de los servos, flexión del plástico y tirón del paso.

Fallas ya corregidas: [FALHAS.md](FALHAS.md). Licencia: [MIT](LICENSE).

---

Hecho por [INEMA.CLUB](https://inema.club).
