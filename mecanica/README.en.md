# Phase 1 · Mechanics

> **Nothing here has been printed or assembled.** The dimensions, clearances and calculations were checked on the computer. Print the test coupon first.

Main dimensions: 1.9 kg assembled (estimated), 33 cm long, 23 cm wide and 18 cm tall when standing. 8 servos, 2 motors.

## What the robot looks like inside

![Exploded view](imagens/explodido.jpg)

There is **one module that repeats across all 8 joints**. Once you learn to assemble one, you can assemble them all:

- **Cradle:** the box that holds the servo.
- **Fork:** the U-shaped arm that wraps around the servo. On one side it is screwed to the servo disc (the *horn*, the metal part that rotates). On the other, it rests on a bearing. This way the servo shaft does not carry the weight alone.

| Joint | How many | What it does | Range |
|---|---|---|---|
| Swivel | 2 | turns the front leg outward | 5° to 60° |
| Hip lift | 2 | raises and lowers the leg | −20° to 75° |
| Knee | 2 | bends the shin | 20° to 118° |
| Hip | 2 | raises and lowers the wheel leg | 5° to 75° |

## Printing

220 × 220 mm bed. The parts are already laid out on the correct side in the files.

| Plate | File | Material | Estimated weight |
|---|---|---|---|
| 1 | [`01-cupom`](mesas/01-cupom.3mf) **print this before anything else** | PETG | 16 g |
| 2 | [`02-chassi`](mesas/02-chassi.3mf) (chassis and ball post) | PETG | 188 g |
| 3 | [`03-pernas-da-frente`](mesas/03-pernas-da-frente.3mf) (2 thigh brackets, 2 femurs) | PETG | 162 g |
| 4 | [`04-canelas`](mesas/04-canelas.3mf) (2 shins and 2 lids) | PETG | 124 g |
| 5 | [`05-pernas-de-tras-e-rodas`](mesas/05-pernas-de-tras-e-rodas.3mf) | PETG | 177 g |
| 6 | [`06-prateleira`](mesas/06-prateleira.3mf) | PETG | 21 g |
| 7 | [`07-capa`](mesas/07-capa.3mf) (upside down) | PETG | 72 g |
| 8 | [`08-borracha-TPU`](mesas/08-borracha-TPU.3mf) (2 tires, 2 foot tips) | TPU 95A | 39 g |

The weight is based on part volume, without a slicer. Your slicer will show the correct value, as well as the print time.

| Setting | PETG | TPU |
|---|---|---|
| Nozzle and layer | 0.4 mm · 0.2 mm | 0.4 mm · 0.2 mm |
| Walls | 4 (1.6 mm) | 3 |
| Infill | 30% gyroid; **100%** on both femurs, the thigh brackets and the wheel legs | 20% |
| Supports | no | no |
| Brim | 5 mm on the chassis, cover and shins | no |

There are short spans that the printer bridges in midair: the longest one, at the chassis cable passage, is 23 mm. The checker measures this on every part.

### What to check on the test coupon

The test coupon reproduces the fits that depend on the part you bought:

1. The short end of the servo goes into the cradle without forcing, and the cable comes out through the slot.
2. The bearing presses in snugly with your finger. The M3 nut does not spin in its pocket.
3. The 4 holes line up with those on your aluminum disc. **This is the least certain fit:** there are discs with different hole patterns.
4. The motor's 2 holes and the shaft boss fit. The D-shaped hole fits onto the motor shaft.

Didn't fit? Measure, change the number in [`cad/parametros.py`](../cad/parametros.py) and generate everything again.

### Dimensions you need to check on your part

| Dimension | Value used | Where it came from |
|---|---|---|
| Servo body, flange and flange holes | 40 × 20 × 40.4 · flange at 27.7 and 54.5 across · holes 49.5 × 10 mm | manufacturer's drawing ([DSSERVO DS3235](https://hajim.rochester.edu/me/sites/kelley/me240/DS3235-270_datasheet.pdf)) |
| Distance from the shaft to the end of the servo | 10 mm | **not dimensioned** in the datasheet; standard for this form factor |
| Outer face of the disc, measured from the bottom of the servo | 45.5 mm | **estimated** (40.4 case + clearance + 4.5 disc). Measure yours; a difference of up to 0.5 mm can be fixed with a washer |
| 25T aluminum disc | 20 mm, 4 M3 holes on a 14 mm circle, 4.5 mm tall | [Handsontec datasheet](https://www.handsontec.com/dataspecs/accessory/25T%20Servo%20Disc.pdf); there are different discs |
| Motor | 25 mm, 66.5 mm long, M3 holes 17 mm apart, 4 mm D shaft | [Pololu 25D](https://www.pololu.com/file/0J1829/pololu-25d-metal-gearmotors-rev-2-0.pdf) drawing, 47:1 with encoder |

## Screws and small parts

| Part | Quantity | Where it goes |
|---|---|---|
| M3 × 10 socket head cap screw | 49 | 30 on the servo flanges, 8 on the bearings, 4 on the shelf, 3 on the cover, 4 on the shin lids |
| M3 × 8 screw | 32 | 4 per servo disc |
| M3 × 12 screw | 3 | ball post, from the top of the chassis |
| M3 × 6 screw | 4 | 2 on each motor |
| M3 × 8 headless screw (Allen set screw) | 2 | locks the wheel onto the shaft |
| Standard M3 nut | 10 | 8 on the bearings, 2 on the wheels |
| M3 washer (0.5 mm) | 46 | 2 between each bearing and the cradle; 1 under each flange screw |
| 623ZZ bearing (3 × 10 × 4 mm) | 8 | 1 per joint |
| 25T aluminum disc with 4 M3 holes | 8 | 1 per servo |
| 16 mm steel ball | 1 | ball post |
| M2 × 25 screw with nut | 2 | locks the rubber foot tip |
| 2.5 mm nylon zip tie | 12 | 2 per motor, the boards and the cables |
| Velcro strap up to 4 mm wide, or 2 zip ties | 1 | battery |

The flange, shelf, cover and lid screws thread directly into the plastic (2.6 mm hole). Tighten slowly and stop when the screw seats.

## Build, step by step

Before you start: [phase 2](../eletronica/README.en.md) shows how to center the servos with the `c` command. **Do this on the bench, with the servos loose, before assembling.**

### The joint module (repeat 8 times)

1. Put the M3 nut in the pocket at the bottom of the cradle. It ends up trapped under the servo, so it must not be forgotten.
2. Pass the cable through the slot, lower the servo in, and fasten the flange with 4 M3 × 10 screws with washers. **The 2 rear servos take 3:** the top corner on the cable side is left open on purpose, so the part prints without supports.
3. With the servo centered, fit the disc onto the shaft and secure it with the center screw, which comes with the servo.
4. Put the bearing in the fork, **from the inside**.
5. Fit the fork around the outside of the servo, with 2 washers between the bearing and the cradle.
6. Fasten the disc with 4 M3 × 8 screws and the bearing with 1 M3 × 10 screw, both from the outside.

**Angle of each joint with the servo centered:** yaw 30° outward; hip lift joint 30° above horizontal; knee 69° between the femur and the shin (0° would be fully extended); hip 40° below horizontal. The shaft has 25 teeth, so the disc goes on in 14.4° steps. Get as close as you can; the rest is adjusted in the program.

### 1. Servos on the chassis
![Servos on the chassis](imagens/passo-01-servos-no-chassi.jpg)

The two front ones stand upright, with the shaft pointing up. The two rear ones lie flat, with the shaft pointing outward.

### 2. Ball post and battery
![Post and battery](imagens/passo-02-rodizio-e-bateria.jpg)

Press the ball into the post until it snaps in. Fasten the post under the front tongue, with 3 M3 × 12 screws from the top. The battery goes in from the left side. **During assembly, only test the fit: leave the battery out until the end.**

### 3. Rear legs
![Rear leg](imagens/passo-03-perna-traseira.jpg)

Place the motor face against the plate, fasten it with 2 M3 × 6 screws, and wrap 2 zip ties around it. Put the tire on the wheel. Fit the wheel onto the D-shaft and tighten the set screw, through the hole in the rim, against the flat side of the shaft.

Mount the leg on the chassis like any other joint. The bearing screw is on the inside, between the two legs: the gap is 26 mm, so use the short side of the L-shaped hex key.

### 4. Front legs
![Front leg](imagens/passo-04-perna-dianteira.jpg)

Assemble it off the body: thigh bracket, femur, shin. The femur is the same on both sides. **The thigh bracket and shin are sided** (`esq` and `dir`). The disc of every servo on the leg faces the outside of the robot.

To close up the shin:

1. **Lid:** run the knee cable through the inside of the shin, coming out through the top slot. Fit the lid into the recess, with the wide side near the servo, and fasten it with 2 M3 × 10 screws into the two bosses. The screws thread into the plastic.
2. **Rubber tip:** slip the TPU tip onto the spigot at the end, with the wide side up, until it touches the shin. Pass the M2 × 25 screw from one side to the other, through the hole that crosses the rubber and spigot, and put the nut on. Hole closed up by the printing? Open it with a 2 mm drill bit.

### 5. Legs on the body
![Legs on the body](imagens/passo-05-pernas-no-corpo.jpg)

Fit the fork on the thigh bracket onto the yaw servo. Move each joint by hand, slowly and with the power off: nothing should rub.

### 6. Electronics shelf
![Shelf](imagens/passo-06-prateleira-da-eletronica.jpg)

The boards are held by zip ties through the slots, with thick electrical tape underneath. That way, the hole pattern of the board you bought doesn't matter.

### 7. Cover
![Cover](imagens/passo-07-capa.jpg)

Pass the switch through the roof (19 × 13 mm cutout). Fasten with 1 screw on each side and 1 at the back.

## What was checked on the computer

Full output in [`verificacao-saida.txt`](verificacao-saida.txt). To repeat: `python cad/verificar.py`.

| Test | Result |
|---|---|
| Watertight mesh | 16 of 16 files |
| Fits in 220 mm | yes; the largest part is 171 mm |
| Part colliding with part, with servos, motors, battery, and boards in place | none, in 154 positions |
| Longest span printed in midair | 23 mm at most, on every part |
| Wall around the 8 pins | complete |
| Clearance between moving parts in working positions | 1.0 mm or more |
| Does the test detect defects? | yes: with the knee at 150° it reports the collision |
| Balance with one tip in the air | the center of mass is 13 mm inside the support triangle, at working height (hip 120 mm off the ground); with the hip at 112 mm, 11 mm |
| Balance in WHEEL mode | 16.3 mm inside |
| Kinematics (the math that takes the tip to its place) | round trip with an error smaller than 0.000001 mm |

### Load on each joint

Calculated with one tip in the air and the other supporting the front, at the worst moment of the step:

| Joint | Load | Share of the servo's stall torque (32 kgf·cm at 6 V) |
|---|---|---|
| Hip lift joint | 6.0 kgf·cm | 19% |
| Knee | 2.6 kgf·cm | 8% |
| Hip | 2.1 kgf·cm | 6% |

At the lowest height tested, the hip lift joint reaches 6.4 kgf·cm (20%). The calculation is static, without the jolt of the step. That is why the design limit is 25%.

**Will a weaker servo work?** A 20 kgf·cm one would be at 32%: the numbers work out, but it heats up more. A 10 kgf·cm one would exceed 60% and is not recommended. **Watch out for the DS3218, the most common 20 kgf·cm servo:** its flange is 24.5 mm from the bottom, not 27.7 ([datasheet](https://m.media-amazon.com/images/I/81p5zAoqJ0L.pdf)). To use it, change `SV_ABA_Z`, `SV_TOPO`, and `HORN_Z` in `cad/parametros.py`, generate everything, and run the checker.

## Changing the design

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python cad/gerar.py        # STL in mecanica/stl
.venv/bin/python cad/verificar.py    # must end with TUDO PASSOU
.venv/bin/python cad/mesas.py        # 3MF in mecanica/mesas
.venv/bin/python cad/espiar.py --todas   # images on this page
.venv/bin/python cad/exporta_h.py    # carries the measurements over to the robot's program
```
