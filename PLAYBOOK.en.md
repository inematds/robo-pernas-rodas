# Playbook: from an empty folder to a walking robot

## 1. What you are going to build

A benchtop robot with two legs in front and two wheeled legs in the back. At the end you have the printed parts, the wired electronics and a robot that walks, controlled from your phone.

```
parametros.py ──► gerar.py ──► STL ──► mesas.py ──► 3MF ──► printer ──► assembly ────┐
      │              └──► verificar.py (fits? falls? holds up?)                       ├─► robot
      └──► exporta_h.py ──► geometria.h ──► nucleo.h ──► ESP32 ───────────────────────┘
                                               └──► test on PC ──► conferir_firmware.py
```

The central point: **the measurements live in a single file.** The parts, the tests and the program all read from the same place.

**How far this has been run:** steps 1 to 5 were run on 01/01/2027, except for flashing the board. Steps 6 to 9 are the bench plan and **nobody has done them yet**.

## 2. Before you start

| You need | Detail |
|---|---|
| Computer | tested on Linux (Ubuntu, ARM64) with Python 3.12, g++ and `arduino-cli` |
| 3D printer | 220 × 220 mm bed, PETG and TPU |
| Parts | [LISTA-DE-COMPRAS.md](LISTA-DE-COMPRAS.en.md), with the prices seen and the date |
| Soldering iron and multimeter | for the electrical part |
| AI | optional. The ready-made prompts below work with Claude Code or Codex |

## 3. The final tree

```
robo-pernas-rodas/
├── cad/
│   ├── parametros.py          all dimensions, masses and joint limits
│   ├── geo.py                 basic shapes (box, cylinder, prism, hull)
│   ├── modelo.py              the parts, the assembly and the kinematics
│   ├── gerar.py               writes the STLs in print orientation
│   ├── verificar.py           mesh, bed, collisions, clearance, balance, load
│   ├── mesas.py               arranges the parts on 220 mm beds
│   ├── espiar.py              quick images, without Blender
│   ├── cenas.py, render.py    realistic render in Blender (optional)
│   ├── imagens_guia.py        guide images
│   ├── exporta_h.py           carries the dimensions over to the program
│   └── conferir_firmware.py   checks the program against the design
├── mecanica/                  STL, 3MF, images, manual, test results
├── eletronica/                manual, schematic, power consumption
├── firmware/
│   ├── robo_pernas_rodas/     ESP32 program
│   └── teste/                 tests that run on the computer
├── guia/                      project page
└── LISTA-DE-COMPRAS.md, ANALISE-DO-VIDEO.md, FALHAS.md
```

## 4. Steps

### Step 1 · Set up the environment ⚙️

```bash
git clone https://github.com/inematds/robo-pernas-rodas.git && cd robo-pernas-rodas
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

The ESP32 tool is only used in step 5. To install it on a clean computer, follow [Flashing the program](eletronica/README.en.md#flashing-the-program), items 1 and 2.

Check: `.venv/bin/python -c "import manifold3d, trimesh; print('ok')"` → `ok`

### Step 2 · Measure and record the dimensions 🧠

Measure the servo, the horn, and the motor you bought and adjust [`cad/parametros.py`](cad/parametros.py). What varies the most from one brand to another:

```python
SV_ABA_Z, SV_ABA_E, SV_ABA_C = 27.7, 2.5, 54.5   # height, thickness and length of the servo flange
SV_TOPO = 40.4                                   # case height
HORN_Z = 45.5                                    # from the bottom of the servo to the outer face of the disc
HORN_R, HORN_PCD, HORN_E = 10.0, 14.0, 4.5       # disc: radius, hole circle, height
MOT_D, MOT_L = 25.0, 66.5                        # motor: diameter and length with encoder
```

Prompt for the AI:

```text
Read cad/parametros.py and cad/modelo.py. My servo is <MODEL>, with these measurements: <MEASUREMENTS>. Change only parametros.py,
run cad/gerar.py and cad/verificar.py, and show me the entire output. If any test fails, explain which part and why
before touching modelo.py. Do not loosen the limit of any test.
```

### Step 3 · Generate and check the mechanics ⚙️

```bash
.venv/bin/python cad/gerar.py
.venv/bin/python cad/verificar.py
.venv/bin/python cad/mesas.py
```
Check: the last line from the checker → `TUDO PASSOU · massa 1897 g`. It takes about 5 seconds.

The tests worth copying to any robot:

- **Part collision:** intersects every pair of parts, with servos, motors, and battery in place, in 154 positions.
- **Negative control:** puts the knee at an impossible angle and requires the test to flag it. A test that never fails proves nothing.
- **Balance:** finds the center of mass with one tip in the air and measures the distance to the edge of the support triangle.
- **Effort:** calculates how much each servo holds at the worst moment and requires no more than 25% of what it can withstand when stalled.

**Look at the parts too.** The wheel came out solid inside and all the tests passed:

```bash
.venv/bin/python cad/espiar.py /tmp/ver.png stl:roda stl:chassi robo-passo explodido
```

### Step 4 · Check the program without a robot ⚙️

```bash
.venv/bin/python cad/exporta_h.py
bash firmware/teste/rodar.sh
.venv/bin/python cad/conferir_firmware.py
```
Check: the last two end with `TUDO PASSOU`.

How this works: all the logic lives in [`nucleo.h`](firmware/robo_pernas_rodas/nucleo.h), with nothing from Arduino. The same file runs on the ESP32 and on the computer. The test records every position the program would command, and `conferir_firmware.py` puts that trajectory into the 3D design.

Prompt for the AI, if you want to change the gait:

```text
Read firmware/robo_pernas_rodas/nucleo.h and firmware/teste/teste.cpp. I want <WHAT TO CHANGE>. First write the test that
fails today, then change the core. At the end, run firmware/teste/rodar.sh and cad/conferir_firmware.py and show me the outputs.
```

### Step 5 · Compile and flash ⚙️

Change `WIFI_SENHA` in `firmware/robo_pernas_rodas/config.h` and run:

```bash
arduino-cli compile --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
```
Check: `Sketch uses 1002000 bytes (76%)`, or close to that.

With the ESP32 on the USB cable, and nothing else connected to it, find the port and flash:

```bash
arduino-cli board list
PORTA=/dev/ttyACM0   # replace with what showed up in the list
arduino-cli upload -p $PORTA --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
arduino-cli monitor -p $PORTA -c baudrate=115200
```
Check: the monitor shows `PCA9685 AUSENTE. Rede robo-pernas-rodas…`. Here `AUSENTE` is correct, because the servo board is not connected yet. **Compilation was tested; flashing to a board was not.**

### Step 6 · Test coupon, then the parts 🧠 (not done yet)

Print `mecanica/mesas/01-cupom.3mf` and follow [What to check on the test coupon](mecanica/README.en.md#what-to-check-on-the-test-coupon). If the fit is wrong, go back to step 2. If it is right, print build plates 2 through 8.

Check: the servo goes in without forcing, the 4 holes line up with the horn, and the bearing goes in with finger pressure.

### Step 7 · Bench 🧠 (not done yet)

Assemble the electrical part **outside the robot** and run tests 1 through 4 of [Powering on for the first time](eletronica/README.en.md#powering-on-for-the-first-time-in-this-order).

Check: 6.0 V and 5.0 V on the multimeter; `PCA9685 ok` on the monitor, with ESP32 and PCA9685 connected; each motor turning forward.

### Step 8 · Assemble 🧠 (not done yet)

With the servos centered (`c`), follow [Build, step by step](mecanica/README.en.md#build-step-by-step).

Check: with no power, each joint turns by hand from end to end and does not scrape.

### Step 9 · Walk 🧠 (not done yet)

On the stand: `a`, `p 20 0`, `d`. Then on the floor, using your phone.

Check: the `?` command shows `"modo":"PASSO"` and `"ik":0`.

## 5. Scheduling and monitoring

Nothing is scheduled: the program runs inside the robot. To monitor it, use the `?` command in the serial monitor or the phone page. To stop: DESARMAR button, `d` command, or the switch. If the phone loses the signal, the robot stops walking within 0.6 seconds.

## 6. When things go wrong

| Sign | What to do |
|---|---|
| `FALHOU 5 sem interferência` | the output names the two parts and the position. View them with `cad/espiar.py` |
| `FALHOU 1 malha fechada` | two shapes touch only along an edge: overlap them by 1 mm |
| `PCA9685 AUSENTE` | SDA and SCL are swapped, or 3.3 V is missing on `VCC` |
| `motor …: parei, sem contagem` | stuck wheel, unpowered encoder, or swapped voltage divider |
| `encoder invertido` | swap `SINAL_ENC` in `config.h` |
| `bateria em … V: ligue ou carregue antes` | below 10.5 V it will not arm or move anything |
| `DESARMADO: roda travada ou encoder sem sinal` | free the wheel; if it spins freely, check the encoder and the voltage divider |
| ESP32 resets when the servos move | the 6 V converter can't keep up, or the 1000 µF capacitor is missing |

The history of what has already broken is in [FALHAS.md](FALHAS.md).

## 7. Next steps

- Measure current and temperature on the bench and correct `eletronica/consumo.py`.
- Tilt sensor (IMU) for walking on uneven floors.
- Distance sensor on the nose.
- Another size: change `FEMUR`, `CANELA`, and `L_TRAS` and let the checker tell you whether it stands up.
