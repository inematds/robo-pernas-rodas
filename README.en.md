# robo-pernas-rodas — the robot that steps with its legs and pushes with its wheels

[![robo-pernas-rodas](guia/assets/banner-en.jpg)](https://inematds.github.io/robo-pernas-rodas/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

robo-pernas-rodas is the complete design of a 33 cm, 1.9 kg desktop robot for you to 3D print and assemble at home. It has two legs in front, which take steps, and two legs in back with motorized wheels, which push. It can also lower its body and drive like a little cart. It comes with ready-to-print parts, the screw list, illustrated assembly instructions, wire-by-wire connections and the program. It is for anyone who wants to learn robotics by building. An honest warning: **this is a digital design, checked on the computer. Nobody has printed or powered up this robot yet.**

![The robot standing](mecanica/imagens/robo-passo.jpg)

## 📖 User guide

Complete guide, in plain language: **https://inematds.github.io/robo-pernas-rodas/guia/en/**

Building from scratch, from an empty folder to the robot: **[PLAYBOOK.md](PLAYBOOK.en.md)**

## Where the idea came from

From a short video of a huge robot walking through a tunnel. Everything indicates that robot is AI-generated imagery: there is no spec sheet, and the lettering on the bodywork changes from one side to the other. What was seen and what is assumption is laid out in [ANALISE-DO-VIDEO.md](ANALISE-DO-VIDEO.md). Only the concept came from there; the design is original.

## Ask your AI

Paste into Claude Code or Codex:

```text
Read the repository https://github.com/inematds/robo-pernas-rodas (README, LISTA-DE-COMPRAS, mecanica/README and eletronica/README).
Explain to me in plain language what I am going to assemble and what has not been tested yet. Ask which printer, which servo and which
motor I have or want to buy, and check, measurement by measurement, whether they fit. Do not change or buy anything before I say yes.
Then guide me in this order: test coupon, parts, assembly, wiring and first tests with the robot on the stand.
```

## How much it costs

The design, the files and the program are free, with no usage fees. You pay for the parts and need access to a 3D printer with a 220 mm bed. Some prices seen on 01/01/2027: ESP32 R$ 62.00, servo board R$ 43.90, H-bridge R$ 22.01, battery R$ 265.05, servo disc R$ 8.50 and bearing R$ 4.99 each. **There is no total**, because the most expensive items (8 servos, 2 motors with encoder and the 6 V converter) did not have a confirmed price. Sources in [LISTA-DE-COMPRAS.md](LISTA-DE-COMPRAS.en.md).

The robot does not use AI or any internet service.

## What's in the kit

This kit is for building a robot that walks and rolls, knowing beforehand what to buy, what to print and where each wire goes. For that, you get:

- **[15 part models and 1 test coupon](mecanica/)**: they make the 20 parts of one robot, each model in an STL file, already laid on the correct side.
- **[8 ready-made build plates](mecanica/mesas/)**: the parts already arranged for a 220 mm bed, in 3MF.
- **[Mechanics manual](mecanica/README.en.md)**: printing, screws, assembly with 7 figures and the load on each joint.
- **[Electronics manual](eletronica/README.en.md)**: schematic, wire-by-wire table, power consumption and the safe order for the first power-up.
- **[Robot program](firmware/robo_pernas_rodas/)**: walks, turns, switches modes and serves a control page you can open on your phone.
- **[Shopping list](LISTA-DE-COMPRAS.en.md)**: what to buy, what to check and the prices found, with dates.
- **[Design as code](cad/)**: change a measurement and generate all the parts again.
- **[Tests](firmware/teste/)**: check the design and the program without needing the robot.
- **[Playbook](PLAYBOOK.en.md)**: the whole path, from an empty folder to the robot.

---

## Technical setup

To just print and assemble, download the build plates and follow the manuals. To change the design or flash the program:

- **Design:** Python 3.12 and the libraries in [`requirements.txt`](requirements.txt). The geometry uses `manifold3d`, which delivers a closed mesh by construction. Blender is optional, only for realistic rendering (`cad/cenas.py`) (this path has not been tested yet).
- **Program:** `arduino-cli` or Arduino IDE, with the `esp32:esp32` core (tested on 3.3.12). No extra libraries. Installation from scratch is described in [Flashing the program](eletronica/README.en.md#flashing-the-program).
- **Tests:** `g++` with C++17.

| Folder | Contents |
|---|---|
| `cad/parametros.py` | all measurements, in a single file |
| `cad/modelo.py` | the parts, the assembly and the kinematics |
| `cad/verificar.py` | the mechanics tests |
| `cad/conferir_firmware.py` | runs the program's trajectory through the 3D design |
| `mecanica/` | STL, 3MF, images, manual and test results |
| `eletronica/` | schematic, power consumption and manual |
| `firmware/robo_pernas_rodas/` | ESP32 program; `nucleo.h` is the logic, `config.h` is the pins |

## The process, from start to finish

🧠 you · ⚙️ command or program. No step uses `claude -p`.

| # | Step | Command or place | Who |
|---|---|---|---|
| 1 | Buy 1 servo, 1 disc, 1 motor and 1 bearing | [LISTA-DE-COMPRAS.md](LISTA-DE-COMPRAS.en.md) | 🧠 |
| 2 | Print the test coupon and test the fits | `mecanica/mesas/01-cupom.3mf` | 🧠 |
| 3 | Didn't fit: change the dimension | `cad/parametros.py` | 🧠 |
| 4 | Generate, check and arrange the build plates | `.venv/bin/python cad/gerar.py && .venv/bin/python cad/verificar.py && .venv/bin/python cad/mesas.py` | ⚙️ |
| 5 | Carry the dimensions over to the program and test | `.venv/bin/python cad/exporta_h.py && bash firmware/teste/rodar.sh && .venv/bin/python cad/conferir_firmware.py` | ⚙️ |
| 6 | Buy the rest and print build plates 2 to 8 | `mecanica/mesas/` | 🧠 |
| 7 | Change the Wi-Fi password and flash the ESP32 | [eletronica/README.md](eletronica/README.en.md#flashing-the-program) | ⚙️ |
| 8 | Center the servos while they are still loose | `c` command in the serial monitor | 🧠 |
| 9 | Assemble | [mecanica/README.md](mecanica/README.en.md#build-step-by-step) | 🧠 |
| 10 | Power on in the safe order, with the robot on the stand | [eletronica/README.md](eletronica/README.en.md#powering-on-for-the-first-time-in-this-order) | 🧠 |
| 11 | Adjust the joints and save | `j` and `g` commands | 🧠 |
| 12 | Walk on the floor | phone at `http://192.168.4.1` | 🧠 |
| 13 | Publish a change | `git push` (GitHub Pages via Actions) | 🧠 |

## Status

| | |
|---|---|
| 3D design | passed all the [checker](mecanica/verificacao-saida.txt) tests on 01/01/2027 |
| Program | compiles for the ESP32; 26 tests pass on the computer |
| Printing, assembly, wiring, robot walking | **not done** |

What only the workbench will tell: actual clearance of the fits, rubber grip, servo heating, plastic flex and the jolt of each step.

Failures already fixed: [FALHAS.md](FALHAS.md). License: [MIT](LICENSE).

---

Made by [INEMA.CLUB](https://inema.club).
