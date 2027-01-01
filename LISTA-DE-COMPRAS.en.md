# Shopping list

Prices **as seen on 01/01/2027**, shipping not included. Where there is no price, it's because I didn't find a product page with a price I could confirm; I didn't guess any values. Stores change prices: check before you buy.

> **First buy 1 servo, 1 disc, 1 motor and 1 bearing.** Print the test coupon and test the fit. Only then buy the rest.

## The ones that decide whether the robot works

| Part | Qty. | What to check | Price |
|---|---|---|---|
| **DSSERVO DS3235 180°** servo (35 kg at 7.4 V; 32 kgf·cm at 6 V) | 8 | 180°, not 270° or continuous rotation. Mounting tab 27.7 mm from the bottom | not found |
| 25 mm 12 V motor with **47:1 gearbox and encoder**, **low power** (Pololu no. 4885 or equivalent JGA25-370/371, 100 to 150 rpm) | 2 | **Stall current of up to 1 A.** The high-power version burns out the H-bridge | not found in Brazil |
| **6 V, 10 A continuous** converter that accepts a 3S battery (RC model UBEC) | 1 | The datasheet has to say "continuous". The XL4016 modules advertised as "8 A" refer to maximum current | not found with a datasheet that confirms it |

These three parts account for most of the cost, which is why **I don't give a total**.

## Electronics

| Part | Qty. | Price seen |
|---|---|---|
| ESP32 DevKit (WROOM-32, 30 pins) | 1 | R$ 62.00 at [Curto Circuito](https://curtocircuito.com.br/placa-doit-esp32-esp32-wroom-32d-wifi-bluetooth.html) · R$ 64.99 at [Casa da Robótica](https://www.casadarobotica.com/placas-embarcadas/esp/placas/placa-esp32-com-wi-fi-bluetooth-esp32s-ide-dual-core-dev-kit-v1-cabo-micro-usb) |
| PCA9685, 16 channels | 1 | R$ 43.90 at [Saravati](https://www.saravati.com.br/modulo-i2c-para-servo-motor-pca9685-16-canais-12-bit.html) · R$ 44.01 at [Usinainfo](https://www.usinainfo.com.br/driver-para-motor/servo-driver-16-canais-pca9685-4484.html) |
| TB6612FNG | 1 | R$ 22.01 at [Usinainfo](https://www.usinainfo.com.br/driver-para-motor/driver-tb6612fng-duplo-ponte-h-de-motor-dc-ou-passo-4697.html) |
| LM2596 adjustable converter (for the 5 V) | 1 | R$ 10.90 at [Curto Circuito](https://curtocircuito.com.br/conversor-dc-dc-step-down-lm2596.html) |
| 3S 2200 mAh LiPo battery with XT60. Fits up to 106 × 35 × 25 mm | 1 | R$ 265.05 at [RoboCore](https://www.robocore.net/bateria/bateria-lipo-3s-2200mah-30c) (80 × 35 × 25 mm, 145 g) |
| LiPo balance charger | 1 | not researched |
| LiPo voltage alarm | 1 | not researched |
| Blade fuse holder and 10 A fuse | 1 | not researched |
| 19 × 13 mm panel switch, **10 A DC** | 1 | not researched |
| 30 cm servo extension cable | 4 | not researched |
| 1000 µF 16 V capacitor | 1 | not researched |
| Resistors: 4 of 10 kΩ, 4 of 20 kΩ, 1 of 100 kΩ, 1 of 22 kΩ | 10 | not researched |
| 1.5 mm², 0.5 mm² and thin wire; XT60 connector; heat-shrink tubing | | not researched |

## Mechanics

| Part | Qty. | Price seen |
|---|---|---|
| 25T aluminum disc, 20 mm, 4 M3 holes | 8 | R$ 8.50 each at [Tech Sul](https://techsuleletronicos.com.br/product/horn-disco-metalico-20mm-25t-para-servo-motor/) |
| 623ZZ bearing (3 × 10 × 4 mm) | 8 | R$ 4.99 each at [Saravati](https://www.saravati.com.br/rolamento-623zz-3x10x4mm-blindagem-de-aco.html) |
| 16 mm steel ball | 1 | R$ 29.90 for 10 at [Intebra](https://loja.intebra.com.br/produtos/esfera-de-aco-cromo-16mm-10-unidades-p0ycf/), out of stock on that date |
| M3 screws, nuts and washers, and 2 M2 × 25 screws with nuts | | quantities in the [mechanics table](mecanica/README.en.md#screws-and-small-parts) |
| PETG filament | about 760 g | buy 1 kg |
| TPU 95A filament | about 40 g | |

## Tools

3D printer with a 220 × 220 mm bed, 2 and 2.5 mm Allen keys, small Phillips screwdriver, soldering iron, multimeter, cutting pliers and a stand that keeps the robot's feet and wheels off the ground (a box will do).
