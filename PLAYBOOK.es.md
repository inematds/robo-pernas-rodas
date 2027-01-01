# Playbook: de la carpeta vacía al robot caminando

## 1. Qué vas a construir

Un robot de mesa de trabajo con dos patas adelante y dos patas con ruedas atrás. Al final tienes las piezas impresas, la electrónica conectada y un robot que camina desde el celular.

```
parametros.py ──► gerar.py ──► STL ──► mesas.py ──► 3MF ──► impresora ──► ensamblaje ─┐
      │              └──► verificar.py (¿encaja? ¿se cae? ¿aguanta?)                  ├─► robot
      └──► exporta_h.py ──► geometria.h ──► nucleo.h ──► ESP32 ───────────────────────┘
                                               └──► prueba en la PC ──► conferir_firmware.py
```

El punto central: **las medidas viven en un solo archivo.** Las piezas, las pruebas y el programa leen del mismo lugar.

**Hasta dónde se ha ejecutado esto:** los pasos 1 a 5 se ejecutaron el 01/01/2027, excepto la grabación en la placa. Los pasos 6 a 9 son el plan de la mesa de trabajo y **nadie los ha hecho todavía**.

## 2. Antes de empezar

| Necesitas | Detalle |
|---|---|
| Computadora | probado en Linux (Ubuntu, ARM64) con Python 3.12, g++ y `arduino-cli` |
| Impresora 3D | cama de 220 × 220 mm, PETG y TPU |
| Piezas | [LISTA-DE-COMPRAS.md](LISTA-DE-COMPRAS.es.md), con los precios vistos y la fecha |
| Cautín y multímetro | para la parte eléctrica |
| IA | opcional. Los pedidos listos de abajo sirven para Claude Code o Codex |

## 3. El árbol final

```
robo-pernas-rodas/
├── cad/
│   ├── parametros.py          todas las medidas, masas y límites de las articulaciones
│   ├── geo.py                 formas básicas (caja, cilindro, prisma, casco)
│   ├── modelo.py              las piezas, el ensamblaje y la cinemática
│   ├── gerar.py               genera los STL en la posición de impresión
│   ├── verificar.py           malla, cama, colisiones, holgura, equilibrio, esfuerzo
│   ├── mesas.py               acomoda las piezas en camas de 220 mm
│   ├── espiar.py              imágenes rápidas, sin Blender
│   ├── cenas.py, render.py    render realista en Blender (opcional)
│   ├── imagens_guia.py        imágenes de la guía
│   ├── exporta_h.py           lleva las medidas al programa
│   └── conferir_firmware.py   compara el programa con el diseño
├── mecanica/                  STL, 3MF, imágenes, manual, resultado de las pruebas
├── eletronica/                manual, esquema, consumo
├── firmware/
│   ├── robo_pernas_rodas/     programa del ESP32
│   └── teste/                 pruebas que se ejecutan en la computadora
├── guia/                      página del proyecto
└── LISTA-DE-COMPRAS.md, ANALISE-DO-VIDEO.md, FALHAS.md
```

## 4. Pasos

### Paso 1 · Preparar el entorno ⚙️

```bash
git clone https://github.com/inematds/robo-pernas-rodas.git && cd robo-pernas-rodas
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

La herramienta del ESP32 solo se usa en el paso 5. Para instalarla en una computadora limpia, sigue [Grabar el programa](eletronica/README.es.md#grabar-el-programa), puntos 1 y 2.

Verificación: `.venv/bin/python -c "import manifold3d, trimesh; print('ok')"` → `ok`

### Paso 2 · Medir y anotar las medidas 🧠

Mide el servo, el disco y el motor que compraste y ajusta [`cad/parametros.py`](cad/parametros.py). Lo que más cambia de una marca a otra:

```python
SV_ABA_Z, SV_ABA_E, SV_ABA_C = 27.7, 2.5, 54.5   # altura, espesor y largo de la pestaña del servo
SV_TOPO = 40.4                                   # altura de la caja
HORN_Z = 45.5                                    # desde el fondo del servo hasta la cara exterior del disco
HORN_R, HORN_PCD, HORN_E = 10.0, 14.0, 4.5       # disco: radio, círculo de los agujeros, altura
MOT_D, MOT_L = 25.0, 66.5                        # motor: diámetro y largo con encoder
```

Pedido para la IA:

```text
Lee cad/parametros.py y cad/modelo.py. Mi servo es <MODELO>, con estas medidas: <MEDIDAS>. Cambia solo parametros.py,
ejecuta cad/gerar.py y cad/verificar.py y muéstrame la salida completa. Si alguna prueba falla, explica qué pieza y por qué
antes de tocar modelo.py. No aflojes el límite de ninguna prueba.
```

### Paso 3 · Generar y verificar la mecánica ⚙️

```bash
.venv/bin/python cad/gerar.py
.venv/bin/python cad/verificar.py
.venv/bin/python cad/mesas.py
```
Verificación: la última línea del verificador → `TUDO PASSOU · massa 1897 g`. Tarda unos 5 segundos.

Las pruebas que vale la pena copiar para cualquier robot:

- **Choque entre piezas:** comprueba si hay interferencia entre cada par de piezas en 154 posiciones, con servos, motores y batería en su lugar.
- **Control negativo:** pone la rodilla en un ángulo imposible y exige que la prueba lo detecte. Una prueba que nunca falla no demuestra nada.
- **Equilibrio:** encuentra el centro de masa con una punta en el aire y mide la distancia hasta el borde del triángulo de apoyo.
- **Esfuerzo:** calcula cuánto sostiene cada servo en el peor momento y exige como máximo el 25% de lo que aguanta bloqueado.

**Mira también las piezas.** La rueda salió maciza por dentro y todas las pruebas pasaban:

```bash
.venv/bin/python cad/espiar.py /tmp/ver.png stl:roda stl:chassi robo-passo explodido
```

### Paso 4 · Verificar el programa sin robot ⚙️

```bash
.venv/bin/python cad/exporta_h.py
bash firmware/teste/rodar.sh
.venv/bin/python cad/conferir_firmware.py
```
Verificación: las dos últimas terminan en `TUDO PASSOU`.

Cómo funciona esto: toda la lógica está en [`nucleo.h`](firmware/robo_pernas_rodas/nucleo.h), sin nada de Arduino. El mismo archivo se ejecuta en el ESP32 y en la computadora. La prueba graba cada posición que el programa enviaría, y `conferir_firmware.py` coloca esa trayectoria en el diseño 3D.

Pedido para la IA, si quieres cambiar la forma de caminar:

```text
Lee firmware/robo_pernas_rodas/nucleo.h y firmware/teste/teste.cpp. Quiero <QUÉ CAMBIAR>. Escribe primero la prueba que
falla hoy, después cambia el núcleo. Al final ejecuta firmware/teste/rodar.sh y cad/conferir_firmware.py y muéstrame las salidas.
```

### Paso 5 · Compilar y grabar ⚙️

Cambia `WIFI_SENHA` en `firmware/robo_pernas_rodas/config.h` y ejecuta:

```bash
arduino-cli compile --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
```
Verificación: `Sketch uses 1002000 bytes (76%)`, o algo cercano.

Con el ESP32 conectado al cable USB, y nada más conectado a él, averigua el puerto y graba:

```bash
arduino-cli board list
PORTA=/dev/ttyACM0   # cámbielo por el que apareció en la lista
arduino-cli upload -p $PORTA --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
arduino-cli monitor -p $PORTA -c baudrate=115200
```
Verificación: el monitor muestra `PCA9685 AUSENTE. Rede robo-pernas-rodas…`. Aquí `AUSENTE` es lo correcto, porque la placa de los servos todavía no está conectada. **La compilación fue probada; la grabación en una placa, no.**

### Paso 6 · Cupón, después las piezas 🧠 (aún no hecho)

Imprime `mecanica/mesas/01-cupom.3mf` y sigue [Qué verificar en el cupón](mecanica/README.es.md#qué-verificar-en-el-cupón). Si el encaje salió mal, vuelve al paso 2. Si salió bien, imprime las camas 2 a 8.

Verificación: el servo entra sin forzar, los 4 agujeros coinciden con el disco y el rodamiento entra con el dedo.

### Paso 7 · Banco de pruebas 🧠 (aún no hecho)

Arma la parte eléctrica **fuera del robot** y haz las pruebas 1 a 4 de [Encender por primera vez](eletronica/README.es.md#encender-por-primera-vez-en-este-orden).

Verificación: 6,0 V y 5,0 V en el multímetro; `PCA9685 ok` en el monitor, con el ESP32 y el PCA9685 conectados; cada motor hacia adelante.

### Paso 8 · Armar 🧠 (aún no hecho)

Con los servos en el centro (`c`), sigue [Montar, paso a paso](mecanica/README.es.md#montar-paso-a-paso).

Verificación: sin energía, cada articulación gira con la mano de extremo a extremo y no roza.

### Paso 9 · Caminar 🧠 (aún no hecho)

En el soporte: `a`, `p 20 0`, `d`. Después en el piso, con el celular.

Verificación: el comando `?` muestra `"modo":"PASSO"` y `"ik":0`.

## 5. Programación y monitoreo

No hay nada programado en un horario: el programa se ejecuta dentro del robot. Para hacer seguimiento, usa el comando `?` en el monitor serial o la página del celular. Para detenerlo: botón DESARMAR, comando `d` o el interruptor. Si el celular pierde la señal, el robot deja de caminar en 0,6 segundos.

## 6. Cuando algo sale mal

| Señal | Qué hacer |
|---|---|
| `FALHOU 5 sem interferência` | la salida indica las dos piezas y la posición. Revíselas con `cad/espiar.py` |
| `FALHOU 1 malha fechada` | dos formas se tocan solo en una arista: superpóngalas 1 mm |
| `PCA9685 AUSENTE` | SDA y SCL intercambiados, o faltan 3,3 V en `VCC` |
| `motor …: parei, sem contagem` | rueda trabada, encoder sin energía o divisor intercambiado |
| `encoder invertido` | cambie `SINAL_ENC` en `config.h` |
| `bateria em … V: ligue ou carregue antes` | por debajo de 10,5 V no se arma ni mueve nada |
| `DESARMADO: roda travada ou encoder sem sinal` | libere la rueda; si gira libremente, revise el encoder y el divisor |
| El ESP32 se reinicia cuando se mueven los servos | el convertidor de 6 V no da abasto, o falta el capacitor de 1000 µF |

El historial de lo que ya se ha roto está en [FALHAS.md](FALHAS.md).

## 7. Próximos pasos

- Medir la corriente y la temperatura en el banco y corregir `eletronica/consumo.py`.
- Sensor de inclinación (IMU) para caminar sobre pisos desnivelados.
- Sensor de distancia en la nariz.
- Otro tamaño: cambie `FEMUR`, `CANELA` y `L_TRAS` y deje que el verificador indique si se mantiene en pie.
