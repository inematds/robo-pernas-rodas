# Phase 2 · Electronics and software

> **Nothing has been powered up on a bench.** The program compiles for the ESP32 and the logic was tested on a computer. The first power-up is yours: follow the order of the tests below.

![Schematic](ligacao.en.svg)

## What does what

| Part | What it is for |
|---|---|
| ESP32 DevKit | The brain. Creates its own Wi-Fi network with a page of buttons for your phone |
| PCA9685 | Board that sends the signal to the 8 servos using only 2 ESP32 wires |
| TB6612FNG | H-bridge: switches on, reverses and meters the power of the 2 motors. Handles 1.2 A per motor ([Toshiba datasheet](https://cdn.sparkfun.com/datasheets/Robotics/TB6612FNG.pdf)) |
| 6 V converter | Steps the battery voltage down for the servos. It works the hardest |
| 5 V converter | Powers the ESP32 and the encoders |
| Encoder | Sensor behind the motor that counts the turns. Lets the robot drive slowly and evenly on both sides |

Calculation references: **DSSERVO DS3235 180°** servo (32 kgf·cm and 2.1 A stalled at 6 V) and **25 mm, 47:1, 12 V low-power motor with encoder** (120 rpm, 0.9 A stalled, Pololu no. 4885). A "high-power" motor draws up to 5 A stalled and **burns out this H-bridge**.

## Wire-by-wire connections

| From | To | Wire |
|---|---|---|
| Battery + | 10 A fuse → switch → "11.1 V" bus | 1.5 mm² (16 AWG) |
| 11.1 V bus | 6 V converter input, 5 V converter input, TB6612 `VM` | 1.5 mm² to the 6 V one; 0.5 mm² for the others |
| 6 V output | PCA9685 `V+` terminal, with a 1000 µF 16 V capacitor between `V+` and `GND` | 1.5 mm² |
| 5 V output | ESP32 `5V` (or `VIN`) and `+` of the 2 encoders | 0.3 mm² |
| ESP32 `3V3` | PCA9685 `VCC` and TB6612 `VCC` | thin |
| ESP32 21 · 22 · 4 | PCA9685 `SDA` · `SCL` · `OE` | thin |
| ESP32 25 · 26 · 27 | TB6612 `PWMA` · `AIN1` · `AIN2` (**left** motor) | thin |
| ESP32 33 · 32 · 14 | TB6612 `PWMB` · `BIN1` · `BIN2` (**right** motor) | thin |
| ESP32 13 | TB6612 `STBY` | thin |
| `AO1` `AO2` · `BO1` `BO2` | the 2 power wires of the left · right motor | 0.3 mm² |
| Left encoder A · B | ESP32 34 · 35, **each through a divider** | thin |
| Right encoder A · B | ESP32 18 · 19, **each through a divider** | thin |
| 11.1 V bus | ESP32 36 (`VP`) through a 100 kΩ / 22 kΩ divider | thin |
| All `GND` | tied together | |

**Encoder divider:** the signal leaves the encoder at 5 V and the ESP32 can only take 3.3 V. 10 kΩ resistor in series, and 20 kΩ on the ESP32 side to GND.
**Battery divider:** 100 kΩ in series, and 22 kΩ on the ESP32 side to GND. With a full battery, 2.3 V reaches the pin.

### Servos on the PCA9685

| | Swivel | Hip lift | Knee | Hip |
|---|---|---|---|---|
| Left | 0 | 1 | 2 | 3 |
| Right | 4 | 5 | 6 | 7 |

The servo cable is 30 cm long. Use a 30 cm extension on the 2 hip lift joints and the 2 knees.

## Calculated power consumption

| Situation | Servos (at 6 V) | Motors | Battery | Runtime, with 2200 mAh |
|---|---|---|---|---|
| Standing still | 1.0 A | 0 | 0.8 A | about 2 h |
| STEP mode | 2.0 A | 0.2 A | 1.7 A | about 1 h |
| WHEEL mode | 0.3 A | 0.4 A | 0.8 A | about 2 h |
| Strain: 2 servos and 2 motors stalled | 6.2 A | 1.8 A | 5.9 A | (seconds) |
| Everything stalled at once | 16.8 A | 1.8 A | 12.6 A | **disarm immediately**: the converter shuts down or overheats, and the fuse may be slow to blow |

This is an estimate: current grows with the load that came out of the mechanical calculation, plus 0.15 A per moving servo (assumed value). The math is in [`consumo.py`](consumo.py). **Measure it on the bench.**

Why a 10 A converter: the worst expected use calls for 6.2 A. With 10 A there is margin to spare. A 3 A one, common in model aircraft, shuts down at the first strain.

## Battery precautions

- LiPo is unforgiving: charge it with a dedicated balance charger, on a surface that won't catch fire, with you nearby.
- The fuse goes **less than 10 cm** from the battery. It is there for a **short circuit**, when tens of amperes flow and it blows quickly.
- **The fuse does not protect stalled servos.** A 10 A fuse can withstand 12 A for minutes. Robot stuck, servo buzzing or a hot smell: press DESARMAR or flip the switch. The program does not know when a servo stalls.
- **Stuck wheel, with the robot armed:** the program disarms everything within 3 seconds, as long as the requested speed is above 12 mm/s. Below that it does not notice. Don't rely on it alone: if you see a stuck wheel, disarm.
- **In the motor test (`z`)**, each pulse lasts at most 0.7 seconds. It stops earlier if the battery drops or if the wheel does not turn.
- Below 10.5 V it does not arm, does not center the servos and does not test motors. Once running, it releases everything if the voltage stays below 9.9 V (3.3 V per cell) for 2 seconds. Also fit a cell alarm, the kind that beeps.
- Solder and handle wires with the battery disconnected.

## Flashing the program

**Prefer a window to a command line?** Install the [Arduino IDE](https://www.arduino.cc/en/software), follow the [ESP32 support installation](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) (version 3.3.12, the tested one), open `firmware/robo_pernas_rodas/robo_pernas_rodas.ino`, choose the "ESP32 Dev Module" board and the port that appears when you plug in the cable, and click Upload. The Serial Monitor runs at 115200.

From the terminal (Linux or Mac), on a clean computer:

```bash
# 1. the tool
mkdir -p ~/.local/bin
curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh | BINDIR=~/.local/bin sh
export PATH="$HOME/.local/bin:$PATH"
# 2. ESP32 support (downloads hundreds of MB)
URL=https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core update-index --additional-urls $URL
arduino-cli core install esp32:esp32@3.3.12 --additional-urls $URL   # the tested version
# 3. the password: change WIFI_SENHA in firmware/robo_pernas_rodas/config.h
arduino-cli compile --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
# 4. the port: plug in the USB cable and check the name (ttyUSB0, ttyACM0, cu.usbserial…)
arduino-cli board list
PORTA=/dev/ttyACM0   # replace with what showed up in the list
arduino-cli upload -p $PORTA --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
arduino-cli monitor -p $PORTA -c baudrate=115200
```

Port not showing up? The cable may be charge-only: swap it. Got "permission denied" on Linux: `sudo usermod -aG dialout $USER`, then log out and log back in.

No libraries need to be installed. Checked with esp32 core 3.3.12: it uses 76% of program space and 15% of memory.

## Powering on for the first time, in this order

**USB cable rule:** the ESP32 gets power from only one place. **While the USB cable is plugged in, leave the 5 V wire that goes to the ESP32 disconnected.** GND stays connected, and the battery powers everything else. To use the robot without the cable: turn everything off, unplug the USB, and only then connect the 5 V wire.

With the robot assembled, keep it on a stand, with **feet and wheels in the air**, until test 7.

1. **Without boards:** connect the battery and measure the converter outputs. Set one to 6.0 V and the other to 5.0 V. Turn off.
2. **ESP32 and PCA9685, no battery and no servos:** connect only `3V3`, `GND`, `SDA`, `SCL` and `OE` between the two boards. Plug in the USB cable. The monitor shows `PCA9685 ok`. If it shows `AUSENTE`, check those 5 wires.
3. **One servo at a time, off the robot:** with everything off, connect the 6 V converter to `V+` and the battery divider to pin 36. ESP32 5 V wire disconnected, USB cable in place, battery connected. Command `c`: the servo moves to center and stops. Did it answer `bateria em 0.0 V`? The divider is not connected.
4. **Motors:** connect the TB6612, the motors and the encoders. Command `z`. Each one spins for less than 1 second. It must be **forward**. If it spun backward, flip `SINAL_MOTOR`; if the encoder is reversed, flip `SINAL_ENC`, in `config.h`.
5. **Joints:** with the robot assembled, `c` again. Adjust each joint with `j <lado> <junta> <graus>` (side 0 left, 1 right; joint 0 yaw, 1 hip lift, 2 knee, 3 hip) and save with `g`.
6. **Battery:** command `?`. The value must match the multimeter.
7. **Arm on the stand, still over the cable:** command `a`, then `p 20 0`. The legs walk in the air. Did a joint go the wrong way? Disarm with `d` and flip its sign in `SINAL`, in `nucleo.h`.
8. **On the floor**, without the cable (see the USB rule), from your phone and with your hand near the switch.

## Commands

| Serial | What it does |
|---|---|
| `a` · `d` | arm · disarm |
| `p 30 0` | walks at 30 mm/s. The second number turns: `p 0 0.1`. If not repeated, it stops after 0.6 s |
| `r` · `e` | switches to WHEEL mode · returns to STEP mode (only when stopped) |
| `c` · `j` · `g` | servo center · adjust · save |
| `z` · `?` | tests motors · shows status |

On your phone: join the `robo-pernas-rodas` network and open `http://192.168.4.1`. Hold the button to walk; release it and it stops.

## How it walks

- **STEP mode (up to 40 mm/s):** the wheels push all the time. The tips take turns, and both are never off the ground at once. A step is 40 mm and takes 1.6 s.
- **Mode switching:** the body lowers with the tips planted on the ground, the ball touches down, and only then do the front legs lift. During this descent the wheels turn backward, by exactly the right amount, so as not to drag.
- **WHEEL mode (up to 220 mm/s):** it drives on the two wheels and the ball.

## Tested without hardware

```bash
bash firmware/teste/rodar.sh                 # 26 logic tests, on the PC
.venv/bin/python cad/conferir_firmware.py    # runs the program's trajectory through the 3D drawing
```

The second line is the most useful one: it takes every position the program sends and checks in the 3D design whether any part collides, whether the robot stays upright and whether the tips really are on the ground. It passed all 6 stages. The smallest balance margin was 12 mm.

What this does **not** prove: floor grip, gear backlash, jolts, heating and plastic flexing.
