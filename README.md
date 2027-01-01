# robo-pernas-rodas — o robô que pisa com as pernas e empurra com as rodas

[![robo-pernas-rodas](guia/assets/banner.jpg)](https://inematds.github.io/robo-pernas-rodas/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

O robo-pernas-rodas é o projeto completo de um robô de bancada, de 33 cm e 1,9 kg, para você imprimir em 3D e montar em casa. Ele tem duas pernas na frente, que dão passos, e duas pernas atrás com rodas motorizadas, que empurram. Também sabe abaixar o corpo e andar como um carrinho. Vem com as peças prontas para imprimir, a lista de parafusos, a montagem com figuras, a ligação fio a fio e o programa. Serve para quem quer aprender robótica construindo. Um aviso honesto: **é um projeto digital, conferido no computador. Ninguém imprimiu nem ligou este robô ainda.**

![O robô em pé](mecanica/imagens/robo-passo.jpg)

## 📖 Guia de uso

Guia completo, em linguagem simples: **https://inematds.github.io/robo-pernas-rodas/guia/**

Construir do zero, da pasta vazia ao robô: **[PLAYBOOK.md](PLAYBOOK.md)**

## De onde veio a ideia

De um vídeo curto com um robô enorme andando num túnel. Tudo indica que aquele robô é imagem feita com IA: não há ficha técnica, e as letras da lataria mudam de um lado para o outro. O que foi visto e o que é suposição está em [ANALISE-DO-VIDEO.md](ANALISE-DO-VIDEO.md). Daqui saiu só o conceito; o desenho é próprio.

## Peça para a sua IA

Cole no Claude Code ou no Codex:

```text
Leia o repositório https://github.com/inematds/robo-pernas-rodas (README, LISTA-DE-COMPRAS, mecanica/README e eletronica/README).
Me explique em linguagem simples o que eu vou montar e o que ainda não foi testado. Pergunte que impressora, que servo e que
motor eu tenho ou quero comprar e confira, medida por medida, se servem. Não mude nem compre nada antes do meu sim.
Depois me acompanhe na ordem: cupom de teste, peças, montagem, ligação e primeiros testes com o robô no suporte.
```

## Quanto custa

O projeto, os arquivos e o programa são grátis, sem cobrança por uso. Você paga as peças e precisa de acesso a uma impressora 3D com mesa de 220 mm. Alguns preços vistos em 01/01/2027: ESP32 R$ 62,00, placa dos servos R$ 43,90, ponte H R$ 22,01, bateria R$ 265,05, disco do servo R$ 8,50 e rolamento R$ 4,99 cada. **Não há total**, porque o que mais pesa (8 servos, 2 motores com encoder e o conversor de 6 V) não teve preço confirmado. Fontes em [LISTA-DE-COMPRAS.md](LISTA-DE-COMPRAS.md).

O robô não usa IA nem serviço de internet.

## O que vem no kit

Este kit serve para você construir um robô que anda e roda, sabendo antes o que comprar, o que imprimir e onde vai cada fio. Para isso, você recebe:

- **[15 modelos de peça e 1 cupom de teste](mecanica/)**: dão as 20 peças de um robô, cada modelo num arquivo STL, já deitada do lado certo.
- **[8 mesas prontas](mecanica/mesas/)**: as peças já arrumadas para mesa de 220 mm, em 3MF.
- **[Manual da mecânica](mecanica/README.md)**: impressão, parafusos, montagem com 7 figuras e o esforço de cada junta.
- **[Manual da eletrônica](eletronica/README.md)**: esquema, tabela fio a fio, consumo e a ordem segura da primeira ligação.
- **[Programa do robô](firmware/robo_pernas_rodas/)**: anda, vira, troca de modo e cria uma página de controle no celular.
- **[Lista de compras](LISTA-DE-COMPRAS.md)**: o que comprar, o que conferir e os preços achados, com data.
- **[Desenho em código](cad/)**: mude uma medida e gere todas as peças de novo.
- **[Testes](firmware/teste/)**: conferem o desenho e o programa sem precisar do robô.
- **[Playbook](PLAYBOOK.md)**: o caminho inteiro, da pasta vazia ao robô.

---

## Instalação técnica

Para só imprimir e montar, baixe as mesas e siga os manuais. Para mudar o desenho ou gravar o programa:

- **Desenho:** Python 3.12 e as bibliotecas de [`requirements.txt`](requirements.txt). A geometria usa `manifold3d`, que entrega malha fechada por construção. O Blender é opcional, só para render realista (`cad/cenas.py`) (esse caminho ainda não foi testado).
- **Programa:** `arduino-cli` ou Arduino IDE, com o núcleo `esp32:esp32` (testado no 3.3.12). Nenhuma biblioteca extra. A instalação do zero está em [Gravar o programa](eletronica/README.md#gravar-o-programa).
- **Testes:** `g++` com C++17.

| Pasta | Conteúdo |
|---|---|
| `cad/parametros.py` | todas as medidas, num arquivo só |
| `cad/modelo.py` | as peças, a montagem e a cinemática |
| `cad/verificar.py` | os testes da mecânica |
| `cad/conferir_firmware.py` | passa a trajetória do programa pelo desenho 3D |
| `mecanica/` | STL, 3MF, imagens, manual e resultado dos testes |
| `eletronica/` | esquema, consumo e manual |
| `firmware/robo_pernas_rodas/` | programa do ESP32; `nucleo.h` é a lógica, `config.h` são os pinos |

## O processo, do início ao fim

🧠 você · ⚙️ comando ou programa. Nenhum passo usa `claude -p`.

| # | Passo | Comando ou lugar | Quem |
|---|---|---|---|
| 1 | Comprar 1 servo, 1 disco, 1 motor e 1 rolamento | [LISTA-DE-COMPRAS.md](LISTA-DE-COMPRAS.md) | 🧠 |
| 2 | Imprimir o cupom e testar os encaixes | `mecanica/mesas/01-cupom.3mf` | 🧠 |
| 3 | Não encaixou: mudar a medida | `cad/parametros.py` | 🧠 |
| 4 | Gerar, conferir e arrumar as mesas | `.venv/bin/python cad/gerar.py && .venv/bin/python cad/verificar.py && .venv/bin/python cad/mesas.py` | ⚙️ |
| 5 | Levar as medidas para o programa e testar | `.venv/bin/python cad/exporta_h.py && bash firmware/teste/rodar.sh && .venv/bin/python cad/conferir_firmware.py` | ⚙️ |
| 6 | Comprar o resto e imprimir as mesas 2 a 8 | `mecanica/mesas/` | 🧠 |
| 7 | Trocar a senha do Wi-Fi e gravar o ESP32 | [eletronica/README.md](eletronica/README.md#gravar-o-programa) | ⚙️ |
| 8 | Pôr os servos no centro, ainda soltos | comando `c` no monitor serial | 🧠 |
| 9 | Montar | [mecanica/README.md](mecanica/README.md#montar-passo-a-passo) | 🧠 |
| 10 | Ligar na ordem segura, com o robô no suporte | [eletronica/README.md](eletronica/README.md#ligar-pela-primeira-vez-nesta-ordem) | 🧠 |
| 11 | Ajustar as juntas e gravar | comandos `j` e `g` | 🧠 |
| 12 | Andar no chão | celular em `http://192.168.4.1` | 🧠 |
| 13 | Publicar mudança | `git push` (GitHub Pages por Actions) | 🧠 |

## Estado

| | |
|---|---|
| Desenho 3D | passou em todos os testes do [verificador](mecanica/verificacao-saida.txt) em 01/01/2027 |
| Programa | compila para o ESP32; 26 testes passam no computador |
| Impressão, montagem, fiação, robô andando | **não feitos** |

O que só a bancada vai dizer: folga real dos encaixes, aderência da borracha, aquecimento dos servos, flexão do plástico e tranco do passo.

Falhas já corrigidas: [FALHAS.md](FALHAS.md). Licença: [MIT](LICENSE).

---

Feito por [INEMA.CLUB](https://inema.club).
