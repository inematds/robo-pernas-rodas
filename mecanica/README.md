# Fase 1 · Mecânica

> **Nada aqui foi impresso nem montado.** As medidas, as folgas e as contas foram conferidas no computador. Imprima o cupom de teste primeiro.

Medidas principais: 1,9 kg montado (estimado), 33 cm de comprimento, 23 cm de largura e 18 cm de altura em pé. 8 servos, 2 motores.

## Como o robô é por dentro

![Vista explodida](imagens/explodido.jpg)

Há **um módulo que se repete nas 8 juntas**. Aprendeu a montar um, sabe montar todos:

- **Berço:** a caixa que segura o servo.
- **Garfo:** o braço em U que abraça o servo. De um lado ele é parafusado no disco do servo (o *horn*, a peça de metal que gira). Do outro, apoia num rolamento. Assim o eixo do servo não carrega o peso sozinho.

| Junta | Quantas | O que faz | Curso |
|---|---|---|---|
| Giro | 2 | vira a perna da frente para fora | 5° a 60° |
| Coxa | 2 | sobe e desce a perna | −20° a 75° |
| Joelho | 2 | dobra a canela | 20° a 118° |
| Quadril | 2 | sobe e abaixa a perna da roda | 5° a 75° |

## Imprimir

Mesa de 220 × 220 mm. As peças já estão deitadas do lado certo nos arquivos.

| Mesa | Arquivo | Material | Peso estimado |
|---|---|---|---|
| 1 | [`01-cupom`](mesas/01-cupom.3mf) **imprima antes de tudo** | PETG | 16 g |
| 2 | [`02-chassi`](mesas/02-chassi.3mf) (chassi e poste da esfera) | PETG | 188 g |
| 3 | [`03-pernas-da-frente`](mesas/03-pernas-da-frente.3mf) (2 coxas, 2 fêmures) | PETG | 162 g |
| 4 | [`04-canelas`](mesas/04-canelas.3mf) (2 canelas e 2 tampas) | PETG | 124 g |
| 5 | [`05-pernas-de-tras-e-rodas`](mesas/05-pernas-de-tras-e-rodas.3mf) | PETG | 177 g |
| 6 | [`06-prateleira`](mesas/06-prateleira.3mf) | PETG | 21 g |
| 7 | [`07-capa`](mesas/07-capa.3mf) (de cabeça para baixo) | PETG | 72 g |
| 8 | [`08-borracha-TPU`](mesas/08-borracha-TPU.3mf) (2 pneus, 2 ponteiras) | TPU 95A | 39 g |

O peso vem do volume das peças, sem fatiador. O valor certo, e o tempo, aparecem no seu fatiador.

| Ajuste | PETG | TPU |
|---|---|---|
| Bico e camada | 0,4 mm · 0,2 mm | 0,4 mm · 0,2 mm |
| Paredes | 4 (1,6 mm) | 3 |
| Preenchimento | 30% giroide; **100%** nos dois fêmures, nas coxas e nas pernas da roda | 20% |
| Suporte | não | não |
| Aba de aderência (*brim*) | 5 mm no chassi, na capa e nas canelas | não |

Há vãos curtos que a impressora atravessa no ar: o maior, na passagem dos cabos do chassi, tem 23 mm. O verificador mede isso em todas as peças.

### O que conferir no cupom

O cupom reproduz os encaixes que dependem da peça que você comprou:

1. A ponta curta do servo entra no berço sem forçar, e o cabo sai pelo rasgo.
2. O rolamento entra apertado com o dedo. A porca M3 não gira no bolso.
3. Os 4 furos batem com os do seu disco de alumínio. **Este é o encaixe menos certo:** há discos com furação diferente.
4. Os 2 furos do motor e o ressalto do eixo encaixam. O furo em D entra no eixo do motor.

Não encaixou? Meça, mude o número em [`cad/parametros.py`](../cad/parametros.py) e gere tudo de novo.

### Medidas que precisam ser conferidas na sua peça

| Medida | Valor usado | De onde veio |
|---|---|---|
| Corpo do servo, aba e furos da aba | 40 × 20 × 40,4 · aba a 27,7 e com 54,5 · furos 49,5 × 10 mm | desenho do fabricante ([DSSERVO DS3235](https://hajim.rochester.edu/me/sites/kelley/me240/DS3235-270_datasheet.pdf)) |
| Distância do eixo à ponta do servo | 10 mm | **não cotada** na ficha; padrão do formato |
| Face de fora do disco, a partir do fundo do servo | 45,5 mm | **estimada** (caixa de 40,4 + folga + disco de 4,5). Meça a sua; diferença de até 0,5 mm se acerta com arruela |
| Disco de alumínio 25T | 20 mm, 4 furos M3 num círculo de 14 mm, 4,5 mm de altura | [ficha da Handsontec](https://www.handsontec.com/dataspecs/accessory/25T%20Servo%20Disc.pdf); há discos diferentes |
| Motor | 25 mm, 66,5 mm de comprimento, furos M3 a 17 mm, eixo D de 4 mm | desenho da [Pololu 25D](https://www.pololu.com/file/0J1829/pololu-25d-metal-gearmotors-rev-2-0.pdf), 47:1 com encoder |

## Parafusos e peças pequenas

| Peça | Quantidade | Onde vai |
|---|---|---|
| Parafuso M3 × 10 cabeça cilíndrica | 49 | 30 nas abas dos servos, 8 nos rolamentos, 4 na prateleira, 3 na capa, 4 nas tampas das canelas |
| Parafuso M3 × 8 | 32 | 4 por disco de servo |
| Parafuso M3 × 12 | 3 | poste da esfera, por cima do chassi |
| Parafuso M3 × 6 | 4 | 2 em cada motor |
| Parafuso M3 × 8 sem cabeça (*Allen* de trava) | 2 | trava a roda no eixo |
| Porca M3 comum | 10 | 8 nos rolamentos, 2 nas rodas |
| Arruela M3 (0,5 mm) | 46 | 2 entre cada rolamento e o berço; 1 sob cada parafuso da aba |
| Rolamento 623ZZ (3 × 10 × 4 mm) | 8 | 1 por junta |
| Disco de alumínio 25T com 4 furos M3 | 8 | 1 por servo |
| Esfera de aço de 16 mm | 1 | poste da esfera |
| Parafuso M2 × 25 com porca | 2 | trava a ponteira de borracha |
| Abraçadeira de nylon de 2,5 mm | 12 | 2 por motor, as placas e os cabos |
| Cinta de velcro de até 4 mm de largura, ou 2 abraçadeiras | 1 | bateria |

Os parafusos da aba, da prateleira, da capa e das tampas rosqueiam direto no plástico (furo de 2,6 mm). Aperte devagar e pare quando encostar.

## Montar, passo a passo

Antes: a [fase 2](../eletronica/README.md) mostra como pôr os servos no centro com o comando `c`. **Faça isso na bancada, com os servos soltos, antes de montar.**

### O módulo da junta (repita 8 vezes)

1. Ponha a porca M3 no bolso do fundo do berço. Ela fica presa debaixo do servo, então não pode ser esquecida.
2. Passe o cabo pelo rasgo, desça o servo e prenda a aba com 4 parafusos M3 × 10 com arruela. **Nos 2 servos de trás são 3:** o canto de cima, do lado do cabo, fica livre de propósito, para a peça sair sem suporte.
3. Com o servo no centro, encaixe o disco no eixo e prenda com o parafuso do centro, que vem com o servo.
4. Ponha o rolamento no garfo, **pelo lado de dentro**.
5. Encaixe o garfo por fora do servo, com 2 arruelas entre o rolamento e o berço.
6. Prenda o disco com 4 parafusos M3 × 8 e o rolamento com 1 parafuso M3 × 10, os dois por fora.

**Ângulo de cada junta com o servo no centro:** giro 30° para fora; coxa 30° acima da horizontal; joelho 69° entre o fêmur e a canela (0° seria esticado); quadril 40° abaixo da horizontal. O eixo tem 25 dentes, então o disco entra de 14,4° em 14,4°. Chegue o mais perto que der; o resto se acerta no programa.

### 1. Servos no chassi
![Servos no chassi](imagens/passo-01-servos-no-chassi.jpg)

Os dois da frente ficam em pé, com o eixo para cima. Os dois de trás ficam deitados, com o eixo para fora.

### 2. Poste da esfera e bateria
![Poste e bateria](imagens/passo-02-rodizio-e-bateria.jpg)

Aperte a esfera no poste até estalar. Prenda o poste por baixo da língua da frente, com 3 parafusos M3 × 12 por cima. A bateria entra pela lateral esquerda. **Na montagem, só teste o encaixe: deixe a bateria fora até o fim.**

### 3. Pernas de trás
![Perna de trás](imagens/passo-03-perna-traseira.jpg)

Encoste a face do motor na chapa, prenda com 2 parafusos M3 × 6 e passe 2 abraçadeiras em volta. Vista o pneu na roda. Encaixe a roda no eixo em D e aperte o parafuso sem cabeça, pelo furo do aro, contra o lado chato do eixo.

Monte a perna no chassi como qualquer junta. O parafuso do rolamento fica por dentro, entre as duas pernas: o vão é de 26 mm, então use o lado curto da chave em L.

### 4. Pernas da frente
![Perna da frente](imagens/passo-04-perna-dianteira.jpg)

Monte fora do corpo: coxa, fêmur, canela. O fêmur é igual dos dois lados. **Coxa e canela têm lado** (`esq` e `dir`). O disco de todos os servos da perna fica virado para fora do robô.

Para fechar a canela:

1. **Tampa:** passe o cabo do joelho por dentro da canela, saindo pelo rasgo de cima. Encaixe a tampa no rebaixo, com o lado largo perto do servo, e prenda com 2 parafusos M3 × 10 nas duas torres. Os parafusos rosqueiam no plástico.
2. **Ponteira de borracha:** vista a ponteira de TPU na espiga da ponta, com o lado largo para cima, até encostar na canela. Passe o parafuso M2 × 25 de um lado ao outro, pelo furo que atravessa borracha e espiga, e ponha a porca. Furo fechado pela impressão? Abra com uma broca de 2 mm.

### 5. Pernas no corpo
![Pernas no corpo](imagens/passo-05-pernas-no-corpo.jpg)

Encaixe o garfo da coxa no servo de giro. Mexa cada junta com a mão, devagar e sem energia: nada pode raspar.

### 6. Prateleira da eletrônica
![Prateleira](imagens/passo-06-prateleira-da-eletronica.jpg)

As placas são presas com abraçadeiras pelos rasgos, com uma fita isolante grossa por baixo. Assim a furação da placa que você comprou não importa.

### 7. Capa
![Capa](imagens/passo-07-capa.jpg)

Passe o interruptor pelo teto (recorte de 19 × 13 mm). Prenda com 1 parafuso de cada lado e 1 atrás.

## O que foi conferido no computador

Saída completa em [`verificacao-saida.txt`](verificacao-saida.txt). Para repetir: `python cad/verificar.py`.

| Teste | Resultado |
|---|---|
| Malha fechada | 16 de 16 arquivos |
| Cabe em 220 mm | sim; a maior peça tem 171 mm |
| Peça batendo em peça, com servos, motores, bateria e placas no lugar | nenhuma, em 154 posições |
| Trecho impresso no ar | 23 mm no máximo, em todas as peças |
| Parede em volta dos 8 pinos | inteira |
| Folga entre partes móveis nas posições de trabalho | 1,0 mm ou mais |
| O teste enxerga defeito? | sim: com o joelho a 150° ele acusa o choque |
| Equilíbrio com uma ponta no ar | o centro de massa fica 13 mm dentro do triângulo de apoio, na altura de trabalho (quadril a 120 mm do chão); com o quadril a 112 mm, 11 mm |
| Equilíbrio no modo RODA | 16,3 mm dentro |
| Cinemática (a conta que leva a ponta ao lugar) | ida e volta com erro menor que 0,000001 mm |

### Esforço em cada junta

Calculado com uma ponta no ar e a outra segurando a frente, no pior momento do passo:

| Junta | Esforço | Do que o servo aguenta travado (32 kgf·cm a 6 V) |
|---|---|---|
| Coxa | 6,0 kgf·cm | 19% |
| Joelho | 2,6 kgf·cm | 8% |
| Quadril | 2,1 kgf·cm | 6% |

Na altura mais baixa testada, a coxa chega a 6,4 kgf·cm (20%). A conta é parada, sem o tranco do passo. Por isso o limite do projeto é 25%.

**Servo mais fraco serve?** Um de 20 kgf·cm ficaria em 32%: a conta fecha, mas ele esquenta mais. Um de 10 kgf·cm passaria de 60% e não é recomendado. **Atenção ao DS3218, o de 20 kgf·cm mais comum:** a aba dele fica a 24,5 mm do fundo, e não a 27,7 ([ficha](https://m.media-amazon.com/images/I/81p5zAoqJ0L.pdf)). Para usá-lo, mude `SV_ABA_Z`, `SV_TOPO` e `HORN_Z` em `cad/parametros.py`, gere tudo e rode o verificador.

## Mudar o desenho

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python cad/gerar.py        # STL em mecanica/stl
.venv/bin/python cad/verificar.py    # tem de terminar em TUDO PASSOU
.venv/bin/python cad/mesas.py        # 3MF em mecanica/mesas
.venv/bin/python cad/espiar.py --todas   # imagens desta página
.venv/bin/python cad/exporta_h.py    # leva as medidas para o programa do robô
```
