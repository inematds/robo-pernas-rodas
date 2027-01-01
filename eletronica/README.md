# Fase 2 · Eletrônica e programa

> **Nada foi ligado numa bancada.** O programa compila para o ESP32 e a lógica foi testada no computador. A primeira energia é sua: siga a ordem dos testes abaixo.

![Esquema](ligacao.pt.svg)

## O que faz o quê

| Peça | Para que serve |
|---|---|
| ESP32 DevKit | O cérebro. Cria uma rede Wi-Fi própria com uma página de botões para o celular |
| PCA9685 | Placa que manda o sinal dos 8 servos usando só 2 fios do ESP32 |
| TB6612FNG | Ponte H: liga, inverte e dosa a força dos 2 motores. Aguenta 1,2 A por motor ([ficha da Toshiba](https://cdn.sparkfun.com/datasheets/Robotics/TB6612FNG.pdf)) |
| Conversor de 6 V | Baixa a tensão da bateria para os servos. É o que mais trabalha |
| Conversor de 5 V | Alimenta o ESP32 e os encoders |
| Encoder | Sensor atrás do motor que conta as voltas. Permite andar devagar e igual dos dois lados |

Referências do cálculo: servo **DSSERVO DS3235 de 180°** (32 kgf·cm e 2,1 A travado a 6 V) e motor **25 mm, 47:1, 12 V de baixa potência com encoder** (120 rpm, 0,9 A travado, Pololu nº 4885). Motor "de alta potência" puxa até 5 A travado e **queima esta ponte H**.

## Ligação fio a fio

| De | Para | Fio |
|---|---|---|
| Bateria + | fusível de 10 A → interruptor → barra "11,1 V" | 1,5 mm² (16 AWG) |
| Barra 11,1 V | entrada do conversor 6 V, entrada do conversor 5 V, `VM` do TB6612 | 1,5 mm² até o de 6 V; 0,5 mm² nos outros |
| Saída 6 V | borne `V+` do PCA9685, com capacitor de 1000 µF 16 V entre `V+` e `GND` | 1,5 mm² |
| Saída 5 V | `5V` (ou `VIN`) do ESP32 e `+` dos 2 encoders | 0,3 mm² |
| ESP32 `3V3` | `VCC` do PCA9685 e `VCC` do TB6612 | fino |
| ESP32 21 · 22 · 4 | `SDA` · `SCL` · `OE` do PCA9685 | fino |
| ESP32 25 · 26 · 27 | `PWMA` · `AIN1` · `AIN2` do TB6612 (motor **esquerdo**) | fino |
| ESP32 33 · 32 · 14 | `PWMB` · `BIN1` · `BIN2` do TB6612 (motor **direito**) | fino |
| ESP32 13 | `STBY` do TB6612 | fino |
| `AO1` `AO2` · `BO1` `BO2` | os 2 fios de força do motor esquerdo · direito | 0,3 mm² |
| Encoder esquerdo A · B | ESP32 34 · 35, **cada um por um divisor** | fino |
| Encoder direito A · B | ESP32 18 · 19, **cada um por um divisor** | fino |
| Barra 11,1 V | ESP32 36 (`VP`) por um divisor de 100 kΩ / 22 kΩ | fino |
| Todos os `GND` | juntos | |

**Divisor do encoder:** o sinal sai do encoder em 5 V e o ESP32 só aguenta 3,3 V. Resistor de 10 kΩ em série, e 20 kΩ do lado do ESP32 para o GND.
**Divisor da bateria:** 100 kΩ em série, e 22 kΩ do lado do ESP32 para o GND. Com a bateria cheia chegam 2,3 V.

### Servos no PCA9685

| | Giro | Coxa | Joelho | Quadril |
|---|---|---|---|---|
| Esquerda | 0 | 1 | 2 | 3 |
| Direita | 4 | 5 | 6 | 7 |

O cabo do servo tem 30 cm. Use extensão de 30 cm nas 2 coxas e nos 2 joelhos.

## Consumo calculado

| Situação | Servos (em 6 V) | Motores | Bateria | Dura, com 2200 mAh |
|---|---|---|---|---|
| Parado em pé | 1,0 A | 0 | 0,8 A | cerca de 2 h |
| Modo PASSO | 2,0 A | 0,2 A | 1,7 A | cerca de 1 h |
| Modo RODA | 0,3 A | 0,4 A | 0,8 A | cerca de 2 h |
| Esforço: 2 servos e 2 motores travados | 6,2 A | 1,8 A | 5,9 A | (segundos) |
| Tudo travado ao mesmo tempo | 16,8 A | 1,8 A | 12,6 A | **desarme na hora**: o conversor desliga ou esquenta, e o fusível pode demorar |

É uma estimativa: a corrente cresce com o esforço que saiu do cálculo mecânico, mais 0,15 A por servo em movimento (valor suposto). A conta está em [`consumo.py`](consumo.py). **Meça na bancada.**

Por que conversor de 10 A: o pior uso previsto pede 6,2 A. Com 10 A sobra margem. Um de 3 A, comum em aeromodelo, desliga no primeiro esforço.

## Cuidados com a bateria

- LiPo não perdoa: carregue em carregador próprio, com balanceador, numa superfície que não pega fogo, com você por perto.
- O fusível fica **a menos de 10 cm** da bateria. Ele existe para o **curto-circuito**, quando passam dezenas de amperes e ele abre rápido.
- **O fusível não protege os servos travados.** Um fusível de 10 A pode aguentar 12 A por minutos. Robô preso, servo zumbindo ou cheiro de quente: aperte DESARMAR ou o interruptor. O programa não sabe quando um servo trava.
- **Roda presa, com o robô armado:** o programa desarma tudo em até 3 segundos, desde que a velocidade pedida passe de 12 mm/s. Abaixo disso ele não percebe. Não conte só com ele: viu a roda presa, desarme.
- **No teste de motor (`z`)**, cada pulso dura no máximo 0,7 segundo. Ele para antes se a bateria cair ou se a roda não girar.
- Abaixo de 10,5 V ele não arma, não centra os servos e não testa motor. Já ligado, solta tudo se ficar 2 segundos abaixo de 9,9 V (3,3 V por célula). Ponha também um alarme de célula, daqueles que apitam.
- Solde e mexa em fios com a bateria desconectada.

## Gravar o programa

**Prefere janela a comando?** Instale o [Arduino IDE](https://www.arduino.cc/en/software), siga a [instalação do suporte ao ESP32](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) (versão 3.3.12, a testada), abra `firmware/robo_pernas_rodas/robo_pernas_rodas.ino`, escolha a placa "ESP32 Dev Module", a porta que aparece ao ligar o cabo, e aperte Carregar. O Monitor Serial fica em 115200.

Pelo terminal (Linux ou Mac), num computador limpo:

```bash
# 1. a ferramenta
mkdir -p ~/.local/bin
curl -fsSL https://raw.githubusercontent.com/arduino/arduino-cli/master/install.sh | BINDIR=~/.local/bin sh
export PATH="$HOME/.local/bin:$PATH"
# 2. o suporte ao ESP32 (baixa centenas de MB)
URL=https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core update-index --additional-urls $URL
arduino-cli core install esp32:esp32@3.3.12 --additional-urls $URL   # a versão testada
# 3. a senha: troque WIFI_SENHA em firmware/robo_pernas_rodas/config.h
arduino-cli compile --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
# 4. a porta: ligue o cabo USB e veja o nome (ttyUSB0, ttyACM0, cu.usbserial…)
arduino-cli board list
PORTA=<a porta que apareceu na lista>      # por exemplo /dev/ttyACM0
arduino-cli upload -p $PORTA --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
arduino-cli monitor -p $PORTA -c baudrate=115200
```

A porta não aparece? O cabo pode ser só de carga: troque. Apareceu "permission denied" no Linux: `sudo usermod -aG dialout $USER`, saia da sessão e entre de novo.

Não precisa instalar biblioteca. Conferido com o núcleo esp32 3.3.12: ocupa 76% do programa e 15% da memória.

## Ligar pela primeira vez, nesta ordem

**Regra do cabo USB:** o ESP32 recebe energia por um lugar só. **Enquanto o cabo USB estiver ligado, deixe solto o fio de 5 V que vai ao ESP32.** O GND continua ligado, e a bateria alimenta o resto. Para usar o robô sem cabo: desligue tudo, tire o USB e só então ligue o fio de 5 V.

Com o robô montado, deixe-o num suporte, com **pés e rodas no ar**, até o teste 7.

1. **Sem placas:** ligue a bateria e meça a saída dos conversores. Ajuste um em 6,0 V e o outro em 5,0 V. Desligue.
2. **ESP32 e PCA9685, sem bateria e sem servo:** ligue entre as duas placas só `3V3`, `GND`, `SDA`, `SCL` e `OE`. Ponha o cabo USB. O monitor mostra `PCA9685 ok`. Se mostrar `AUSENTE`, confira esses 5 fios.
3. **Um servo por vez, fora do robô:** com tudo desligado, ligue o conversor de 6 V ao `V+` e o divisor da bateria ao pino 36. Fio de 5 V do ESP32 solto, cabo USB no lugar, bateria ligada. Comando `c`: o servo vai para o centro e para. Respondeu `bateria em 0.0 V`? O divisor não está ligado.
4. **Motores:** ligue o TB6612, os motores e os encoders. Comando `z`. Cada um gira por menos de 1 segundo. Tem de ser **para a frente**. Girou ao contrário, troque `SINAL_MOTOR`; encoder invertido, troque `SINAL_ENC`, em `config.h`.
5. **Juntas:** com o robô montado, `c` de novo. Acerte cada junta com `j <lado> <junta> <graus>` (lado 0 esquerda, 1 direita; junta 0 giro, 1 coxa, 2 joelho, 3 quadril) e grave com `g`.
6. **Bateria:** comando `?`. O valor tem de bater com o multímetro.
7. **Armar no suporte, ainda pelo cabo:** comando `a`, depois `p 20 0`. As pernas andam no ar. Uma junta foi para o lado errado? Desarme com `d` e troque o sinal dela em `SINAL`, no `nucleo.h`.
8. **No chão**, sem o cabo (veja a regra do USB), pelo celular e com a mão perto do interruptor.

## Comandos

| Serial | O que faz |
|---|---|
| `a` · `d` | arma · desarma |
| `p 30 0` | anda a 30 mm/s. O segundo número gira: `p 0 0.1`. Sem repetir, para em 0,6 s |
| `r` · `e` | vai para o modo RODA · volta para o modo PASSO (só parado) |
| `c` · `j` · `g` | centro dos servos · ajuste · grava |
| `z` · `?` | testa motores · mostra o estado |

No celular: entre na rede `robo-pernas-rodas` e abra `http://192.168.4.1`. Segure o botão para andar; soltou, parou.

## Como ele anda

- **Modo PASSO (até 40 mm/s):** as rodas empurram o tempo todo. As pontas se revezam, e nunca as duas saem do chão. Um passo tem 40 mm e dura 1,6 s.
- **Troca de modo:** o corpo desce com as pontas paradas no chão, a esfera encosta, e só então as pernas da frente sobem. Nessa descida as rodas giram para trás, na medida exata, para não arrastar.
- **Modo RODA (até 220 mm/s):** anda sobre as duas rodas e a esfera.

## Testado sem hardware

```bash
bash firmware/teste/rodar.sh                 # 24 testes da lógica, no PC
.venv/bin/python cad/conferir_firmware.py    # passa a trajetória do programa pelo desenho 3D
```

A segunda linha é a mais útil: ela pega cada posição que o programa manda e confere no desenho se alguma peça bate, se o robô fica em pé e se as pontas estão mesmo no chão. Passou nas 6 etapas. A menor folga de equilíbrio foi de 12 mm.

O que isso **não** prova: aderência do piso, folga das engrenagens, tranco, aquecimento e flexão do plástico.
