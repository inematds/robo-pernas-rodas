# Fase 2 · Electrónica y programa

> **No se ha conectado nada en un banco de trabajo.** El programa compila para el ESP32 y la lógica se probó en la computadora. La primera energización te toca a ti: sigue el orden de las pruebas a continuación.

![Esquema](ligacao.es.svg)

## Qué hace cada cosa

| Pieza | Para qué sirve |
|---|---|
| ESP32 DevKit | El cerebro. Crea su propia red Wi-Fi con una página de botones para el celular |
| PCA9685 | Placa que envía la señal de los 8 servos usando solo 2 cables del ESP32 |
| TB6612FNG | Puente H: enciende, invierte y dosifica la fuerza de los 2 motores. Soporta 1,2 A por motor ([ficha de Toshiba](https://cdn.sparkfun.com/datasheets/Robotics/TB6612FNG.pdf)) |
| Convertidor de 6 V | Reduce el voltaje de la batería para los servos. Es el que más trabaja |
| Convertidor de 5 V | Alimenta el ESP32 y los encoders |
| Encoder | Sensor detrás del motor que cuenta las vueltas. Permite avanzar despacio e igual de ambos lados |

Referencias del cálculo: servo **DSSERVO DS3235 de 180°** (32 kgf·cm y 2,1 A bloqueado a 6 V) y motor **de 25 mm, 47:1, 12 V de baja potencia con encoder** (120 rpm, 0,9 A bloqueado, Pololu n.º 4885). Un motor "de alta potencia" consume hasta 5 A bloqueado y **quema este puente H**.

## Conexión cable por cable

| De | A | Cable |
|---|---|---|
| Batería + | fusible de 10 A → interruptor → barra "11,1 V" | 1,5 mm² (16 AWG) |
| Barra 11,1 V | entrada del convertidor de 6 V, entrada del convertidor de 5 V, `VM` del TB6612 | 1,5 mm² hasta el de 6 V; 0,5 mm² en los demás |
| Salida 6 V | bornera `V+` del PCA9685, con capacitor de 1000 µF 16 V entre `V+` y `GND` | 1,5 mm² |
| Salida 5 V | `5V` (o `VIN`) del ESP32 y `+` de los 2 encoders | 0,3 mm² |
| ESP32 `3V3` | `VCC` del PCA9685 y `VCC` del TB6612 | delgado |
| ESP32 21 · 22 · 4 | `SDA` · `SCL` · `OE` del PCA9685 | delgado |
| ESP32 25 · 26 · 27 | `PWMA` · `AIN1` · `AIN2` del TB6612 (motor **izquierdo**) | delgado |
| ESP32 33 · 32 · 14 | `PWMB` · `BIN1` · `BIN2` del TB6612 (motor **derecho**) | delgado |
| ESP32 13 | `STBY` del TB6612 | delgado |
| `AO1` `AO2` · `BO1` `BO2` | los 2 cables de potencia del motor izquierdo · derecho | 0,3 mm² |
| Encoder izquierdo A · B | ESP32 34 · 35, **cada uno a través de un divisor** | delgado |
| Encoder derecho A · B | ESP32 18 · 19, **cada uno a través de un divisor** | delgado |
| Barra 11,1 V | ESP32 36 (`VP`) a través de un divisor de 100 kΩ / 22 kΩ | delgado |
| Todos los `GND` | unidos | |

**Divisor del encoder:** la señal sale del encoder a 5 V y el ESP32 solo soporta 3,3 V. Resistencia de 10 kΩ en serie, y 20 kΩ del lado del ESP32 a GND.
**Divisor de la batería:** 100 kΩ en serie, y 22 kΩ del lado del ESP32 a GND. Con la batería llena llegan 2,3 V.

### Servos en el PCA9685

| | Giro | Muslo | Rodilla | Cadera |
|---|---|---|---|---|
| Izquierda | 0 | 1 | 2 | 3 |
| Derecha | 4 | 5 | 6 | 7 |

El cable del servo mide 30 cm. Usa una extensión de 30 cm en las 2 muslos y en las 2 rodillas.

## Consumo calculado

| Situación | Servos (a 6 V) | Motores | Batería | Duración, con 2200 mAh |
|---|---|---|---|---|
| Detenido de pie | 1,0 A | 0 | 0,8 A | cerca de 2 h |
| Modo PASO | 2,0 A | 0,2 A | 1,7 A | cerca de 1 h |
| Modo RUEDA | 0,3 A | 0,4 A | 0,8 A | cerca de 2 h |
| Esfuerzo: 2 servos y 2 motores bloqueados | 6,2 A | 1,8 A | 5,9 A | (segundos) |
| Todo bloqueado al mismo tiempo | 16,8 A | 1,8 A | 12,6 A | **desarma de inmediato**: el convertidor se apaga o se calienta, y el fusible puede tardar |

Es una estimación: la corriente crece con el esfuerzo que resultó del cálculo mecánico, más 0,15 A por servo en movimiento (valor supuesto). La cuenta está en [`consumo.py`](consumo.py). **Mide en el banco de trabajo.**

Por qué un convertidor de 10 A: el peor uso previsto pide 6,2 A. Con 10 A queda margen. Uno de 3 A, común en aeromodelismo, se apaga al primer esfuerzo.

## Cuidados con la batería

- La LiPo no perdona: cárgala en su propio cargador, con balanceador, sobre una superficie que no se incendie, y contigo cerca.
- El fusible va **a menos de 10 cm** de la batería. Existe para el **cortocircuito**, cuando pasan decenas de amperes y se abre rápido.
- **El fusible no protege los servos bloqueados.** Un fusible de 10 A puede soportar 12 A durante minutos. Robot atascado, servo zumbando u olor a sobrecalentamiento: presiona DESARMAR o el interruptor. El programa no sabe cuándo se bloquea un servo.
- **Rueda atascada, con el robot armado:** el programa desarma todo en hasta 3 segundos, siempre que la velocidad pedida supere los 12 mm/s. Por debajo de eso no lo detecta. No cuentes solo con él: si ves la rueda atascada, desarma.
- **En la prueba de motor (`z`)**, cada pulso dura como máximo 0,7 segundos. Se detiene antes si la batería cae o si la rueda no gira.
- Por debajo de 10,5 V no arma, no centra los servos y no prueba motores. Si ya está encendido, suelta todo si permanece 2 segundos por debajo de 9,9 V (3,3 V por celda). Pon también una alarma de celda, de esas que pitan.
- Suelda y manipula cables con la batería desconectada.

## Grabar el programa

**¿Prefiere una ventana en lugar de comandos?** Instale [Arduino IDE](https://www.arduino.cc/en/software), siga la [instalación del soporte para ESP32](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) (versión 3.3.12, la probada), abra `firmware/robo_pernas_rodas/robo_pernas_rodas.ino`, elija la placa "ESP32 Dev Module", el puerto que aparece al conectar el cable, y presione Subir. El Monitor Serie queda en 115200.

Por la terminal (Linux o Mac), en una computadora limpia:

```bash
# 1. la herramienta
mkdir -p ~/.local/bin
curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh | BINDIR=~/.local/bin sh
export PATH="$HOME/.local/bin:$PATH"
# 2. el soporte para ESP32 (descarga cientos de MB)
URL=https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core update-index --additional-urls $URL
arduino-cli core install esp32:esp32@3.3.12 --additional-urls $URL   # la versión probada
# 3. la contraseña: cambia WIFI_SENHA en firmware/robo_pernas_rodas/config.h
arduino-cli compile --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
# 4. el puerto: conecta el cable USB y mira el nombre (ttyUSB0, ttyACM0, cu.usbserial…)
arduino-cli board list
PORTA=/dev/ttyACM0   # cámbialo por el que apareció en la lista
arduino-cli upload -p $PORTA --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
arduino-cli monitor -p $PORTA -c baudrate=115200
```

¿El puerto no aparece? El cable puede ser solo de carga: cámbielo. Apareció "permission denied" en Linux: `sudo usermod -aG dialout $USER`, cierre la sesión y vuelva a entrar.

No hace falta instalar ninguna biblioteca. Verificado con el núcleo esp32 3.3.12: ocupa el 76% del programa y el 15% de la memoria.

## Encender por primera vez, en este orden

**Regla del cable USB:** el ESP32 recibe energía por un solo lugar. **Mientras el cable USB esté conectado, deje suelto el cable de 5 V que va al ESP32.** El GND sigue conectado, y la batería alimenta el resto. Para usar el robot sin cable: apague todo, quite el USB y solo entonces conecte el cable de 5 V.

Con el robot armado, déjelo sobre un soporte, con **pies y ruedas en el aire**, hasta la prueba 7.

1. **Sin placas:** conecte la batería y mida la salida de los convertidores. Ajuste uno en 6,0 V y el otro en 5,0 V. Apague.
2. **ESP32 y PCA9685, sin batería y sin servo:** conecte entre las dos placas solo `3V3`, `GND`, `SDA`, `SCL` y `OE`. Conecte el cable USB. El monitor muestra `PCA9685 ok`. Si muestra `AUSENTE`, revise esos 5 cables.
3. **Un servo a la vez, fuera del robot:** con todo apagado, conecte el convertidor de 6 V al `V+` y el divisor de la batería al pin 36. Cable de 5 V del ESP32 suelto, cable USB en su lugar, batería conectada. Comando `c`: el servo va al centro y se detiene. ¿Respondió `bateria em 0.0 V`? El divisor no está conectado.
4. **Motores:** conecte el TB6612, los motores y los encoders. Comando `z`. Cada uno gira por menos de 1 segundo. Tiene que ser **hacia adelante**. Si giró al revés, cambie `SINAL_MOTOR`; si el encoder está invertido, cambie `SINAL_ENC`, en `config.h`.
5. **Articulaciones:** con el robot armado, `c` de nuevo. Ajuste cada articulación con `j <lado> <junta> <graus>` (lado 0 izquierda, 1 derecha; articulación 0 giro, 1 muslo, 2 rodilla, 3 cadera) y guarde con `g`.
6. **Batería:** comando `?`. El valor tiene que coincidir con el del multímetro.
7. **Armar en el soporte, todavía con el cable:** comando `a`, después `p 20 0`. Las piernas caminan en el aire. ¿Una articulación se fue hacia el lado equivocado? Desarme con `d` y cambie su signo en `SINAL`, en `nucleo.h`.
8. **En el suelo**, sin el cable (vea la regla del USB), desde el celular y con la mano cerca del interruptor.

## Comandos

| Serial | Qué hace |
|---|---|
| `a` · `d` | arma · desarma |
| `p 30 0` | camina a 30 mm/s. El segundo número gira: `p 0 0.1`. Si no se repite, se detiene en 0,6 s |
| `r` · `e` | va al modo RUEDA · vuelve al modo PASO (solo detenido) |
| `c` · `j` · `g` | centro de los servos · ajuste · guarda |
| `z` · `?` | prueba los motores · muestra el estado |

En el celular: conéctese a la red `robo-pernas-rodas` y abra `http://192.168.4.1`. Mantenga presionado el botón para caminar; al soltarlo, se detiene.

## Cómo camina

- **Modo PASO (hasta 40 mm/s):** las ruedas empujan todo el tiempo. Las puntas se turnan, y nunca se levantan las dos del suelo. Un paso mide 40 mm y dura 1,6 s.
- **Cambio de modo:** el cuerpo baja con las puntas quietas en el suelo, la esfera se apoya, y solo entonces suben las piernas delanteras. En esa bajada las ruedas giran hacia atrás, en la medida exacta, para no arrastrar.
- **Modo RUEDA (hasta 220 mm/s):** anda sobre las dos ruedas y la esfera.

## Probado sin hardware

```bash
bash firmware/teste/rodar.sh                 # 26 pruebas de la lógica, en la PC
.venv/bin/python cad/conferir_firmware.py    # pasa la trayectoria del programa por el diseño 3D
```

La segunda línea es la más útil: toma cada posición que envía el programa y verifica en el diseño si alguna pieza choca, si el robot se mantiene en pie y si las puntas están realmente en el suelo. Pasó las 6 etapas. El menor margen de equilibrio fue de 12 mm.

Lo que esto **no** demuestra: la adherencia del piso, el juego de los engranajes, las sacudidas, el calentamiento y la flexión del plástico.
