# Playbook: da pasta vazia ao robô andando

## 1. O que você vai construir

Um robô de bancada com duas pernas na frente e duas pernas com rodas atrás. No fim você tem as peças impressas, a eletrônica ligada e um robô que anda pelo celular.

```
parametros.py ──► gerar.py ──► STL ──► mesas.py ──► 3MF ──► impressora ──► montagem ─┐
      │              └──► verificar.py (bate? cai? aguenta?)                          ├─► robô
      └──► exporta_h.py ──► geometria.h ──► nucleo.h ──► ESP32 ───────────────────────┘
                                               └──► teste no PC ──► conferir_firmware.py
```

O ponto central: **as medidas moram num arquivo só.** As peças, os testes e o programa leem do mesmo lugar.

**Até onde isto foi rodado:** os passos 1 a 5 foram rodados em 01/01/2027, menos a gravação na placa. Os passos 6 a 9 são o plano da bancada e **ninguém os fez ainda**.

## 2. Antes de começar

| Precisa | Detalhe |
|---|---|
| Computador | testado em Linux (Ubuntu, ARM64) com Python 3.12, g++ e `arduino-cli` |
| Impressora 3D | mesa de 220 × 220 mm, PETG e TPU |
| Peças | [LISTA-DE-COMPRAS.md](LISTA-DE-COMPRAS.md), com os preços vistos e a data |
| Ferro de solda e multímetro | para a parte elétrica |
| IA | opcional. Os pedidos prontos abaixo servem para Claude Code ou Codex |

## 3. A árvore final

```
robo-pernas-rodas/
├── cad/
│   ├── parametros.py          todas as medidas, massas e limites de junta
│   ├── geo.py                 formas básicas (caixa, cilindro, prisma, casco)
│   ├── modelo.py              as peças, a montagem e a cinemática
│   ├── gerar.py               grava os STL na posição de impressão
│   ├── verificar.py           malha, mesa, choques, folga, equilíbrio, esforço
│   ├── mesas.py               arruma as peças em mesas de 220 mm
│   ├── espiar.py              imagens rápidas, sem Blender
│   ├── cenas.py, render.py    render realista no Blender (opcional)
│   ├── imagens_guia.py        imagens do guia
│   ├── exporta_h.py           leva as medidas para o programa
│   └── conferir_firmware.py   confronta o programa com o desenho
├── mecanica/                  STL, 3MF, imagens, manual, resultado dos testes
├── eletronica/                manual, esquema, consumo
├── firmware/
│   ├── robo_pernas_rodas/     programa do ESP32
│   └── teste/                 testes que rodam no computador
├── guia/                      página do projeto
└── LISTA-DE-COMPRAS.md, ANALISE-DO-VIDEO.md, FALHAS.md
```

## 4. Passos

### Passo 1 · Preparar o ambiente ⚙️

```bash
git clone https://github.com/inematds/robo-pernas-rodas.git && cd robo-pernas-rodas
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

A ferramenta do ESP32 só é usada no passo 5. Para instalar num computador limpo, siga [Gravar o programa](eletronica/README.md#gravar-o-programa), itens 1 e 2.

Conferência: `.venv/bin/python -c "import manifold3d, trimesh; print('ok')"` → `ok`

### Passo 2 · Medir e escrever as medidas 🧠

Meça o servo, o disco e o motor que você comprou e acerte [`cad/parametros.py`](cad/parametros.py). O que mais muda de uma marca para outra:

```python
SV_ABA_Z, SV_ABA_E, SV_ABA_C = 27.7, 2.5, 54.5   # altura, espessura e comprimento da aba do servo
SV_TOPO = 40.4                                   # altura da caixa
HORN_Z = 45.5                                    # do fundo do servo até a face de fora do disco
HORN_R, HORN_PCD, HORN_E = 10.0, 14.0, 4.5       # disco: raio, círculo dos furos, altura
MOT_D, MOT_L = 25.0, 66.5                        # motor: diâmetro e comprimento com encoder
```

Pedido para a IA:

```text
Leia cad/parametros.py e cad/modelo.py. Meu servo é <MODELO>, com estas medidas: <MEDIDAS>. Mude só parametros.py,
rode cad/gerar.py e cad/verificar.py e me mostre a saída inteira. Se algum teste falhar, explique qual peça e por quê
antes de mexer em modelo.py. Não afrouxe o limite de nenhum teste.
```

### Passo 3 · Gerar e conferir a mecânica ⚙️

```bash
.venv/bin/python cad/gerar.py
.venv/bin/python cad/verificar.py
.venv/bin/python cad/mesas.py
```
Conferência: a última linha do verificador → `TUDO PASSOU · massa 1897 g`. Leva cerca de 5 segundos.

Os testes que valem copiar para qualquer robô:

- **Choque entre peças:** cruza cada par de peças, com servos, motores e bateria no lugar, em 154 posições.
- **Controle negativo:** põe o joelho num ângulo impossível e exige que o teste acuse. Teste que nunca falha não prova nada.
- **Equilíbrio:** acha o centro de massa com uma ponta no ar e mede a distância até a borda do triângulo de apoio.
- **Esforço:** calcula quanto cada servo segura no pior momento e exige no máximo 25% do que ele aguenta travado.

**Olhe as peças também.** A roda saiu maciça por dentro e todos os testes passavam:

```bash
.venv/bin/python cad/espiar.py /tmp/ver.png stl:roda stl:chassi robo-passo explodido
```

### Passo 4 · Conferir o programa sem robô ⚙️

```bash
.venv/bin/python cad/exporta_h.py
bash firmware/teste/rodar.sh
.venv/bin/python cad/conferir_firmware.py
```
Conferência: as duas últimas terminam em `TUDO PASSOU`.

Como isso funciona: toda a lógica mora em [`nucleo.h`](firmware/robo_pernas_rodas/nucleo.h), sem nada do Arduino. O mesmo arquivo roda no ESP32 e no computador. O teste grava cada posição que o programa mandaria, e o `conferir_firmware.py` põe essa trajetória no desenho 3D.

Pedido para a IA, se quiser mudar o andar:

```text
Leia firmware/robo_pernas_rodas/nucleo.h e firmware/teste/teste.cpp. Quero <O QUE MUDAR>. Escreva primeiro o teste que
falha hoje, depois mude o núcleo. No fim rode firmware/teste/rodar.sh e cad/conferir_firmware.py e me mostre as saídas.
```

### Passo 5 · Compilar e gravar ⚙️

Troque `WIFI_SENHA` em `firmware/robo_pernas_rodas/config.h` e rode:

```bash
arduino-cli compile --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
```
Conferência: `Sketch uses 1002000 bytes (76%)`, ou perto disso.

Com o ESP32 no cabo USB, e mais nada ligado a ele, descubra a porta e grave:

```bash
arduino-cli board list
PORTA=/dev/ttyACM0   # troque pelo que apareceu na lista
arduino-cli upload -p $PORTA --fqbn esp32:esp32:esp32 firmware/robo_pernas_rodas
arduino-cli monitor -p $PORTA -c baudrate=115200
```
Conferência: o monitor mostra `PCA9685 AUSENTE. Rede robo-pernas-rodas…`. Aqui `AUSENTE` é o certo, porque a placa dos servos ainda não está ligada. **A compilação foi testada; a gravação numa placa, não.**

### Passo 6 · Cupom, depois as peças 🧠 (não feito ainda)

Imprima `mecanica/mesas/01-cupom.3mf` e siga [O que conferir no cupom](mecanica/README.md#o-que-conferir-no-cupom). Errou o encaixe, volte ao passo 2. Acertou, imprima as mesas 2 a 8.

Conferência: o servo entra sem forçar, os 4 furos batem com o disco e o rolamento entra com o dedo.

### Passo 7 · Bancada 🧠 (não feito ainda)

Monte a parte elétrica **fora do robô** e faça os testes 1 a 4 de [Ligar pela primeira vez](eletronica/README.md#ligar-pela-primeira-vez-nesta-ordem).

Conferência: 6,0 V e 5,0 V no multímetro; `PCA9685 ok` no monitor, com ESP32 e PCA9685 ligados; cada motor para a frente.

### Passo 8 · Montar 🧠 (não feito ainda)

Com os servos no centro (`c`), siga [Montar, passo a passo](mecanica/README.md#montar-passo-a-passo).

Conferência: sem energia, cada junta gira com a mão de ponta a ponta e não raspa.

### Passo 9 · Andar 🧠 (não feito ainda)

No suporte: `a`, `p 20 0`, `d`. Depois no chão, pelo celular.

Conferência: o comando `?` mostra `"modo":"PASSO"` e `"ik":0`.

## 5. Agendamento e monitoramento

Não há nada agendado: o programa roda dentro do robô. Para acompanhar, use o comando `?` no monitor serial ou a página do celular. Para parar: botão DESARMAR, comando `d` ou o interruptor. Se o celular perder o sinal, ele para de andar em 0,6 segundo.

## 6. Quando der errado

| Sinal | O que fazer |
|---|---|
| `FALHOU 5 sem interferência` | a saída diz as duas peças e a posição. Veja-as com `cad/espiar.py` |
| `FALHOU 1 malha fechada` | duas formas se tocam só numa aresta: sobreponha 1 mm |
| `PCA9685 AUSENTE` | SDA e SCL trocados, ou falta 3,3 V no `VCC` |
| `motor …: parei, sem contagem` | roda presa, encoder sem energia ou divisor trocado |
| `encoder invertido` | troque `SINAL_ENC` em `config.h` |
| `bateria em … V: ligue ou carregue antes` | abaixo de 10,5 V ele não arma nem move nada |
| `DESARMADO: roda travada ou encoder sem sinal` | solte a roda; se ela gira livre, confira o encoder e o divisor |
| ESP32 reinicia quando os servos mexem | o conversor de 6 V não dá conta, ou falta o capacitor de 1000 µF |

O histórico do que já quebrou está em [FALHAS.md](FALHAS.md).

## 7. Próximos passos

- Medir corrente e temperatura na bancada e corrigir `eletronica/consumo.py`.
- Sensor de inclinação (IMU) para andar em piso torto.
- Sensor de distância no nariz.
- Outro tamanho: mude `FEMUR`, `CANELA` e `L_TRAS` e deixe o verificador dizer se fica em pé.
