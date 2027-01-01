# FALHAS

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 2027-01-01 | Altura do disco do servo chutada em 6 mm; a ficha diz 4,5 mm e o garfo ficaria 1,5 mm largo | medida da ficha em `HORN_E`/`HORN_Z` e cadeia inteira refeita por uma fonte só (`parametros.py` → STL, testes, `geometria.h`) | prompt |
| 2027-01-01 | Firmware: classe `PI` não compilou, porque o Arduino define `PI` como macro | renomear para `ControlePI` | prompt |
| 2027-01-01 | Girando no lugar, o giro da perna ia a 4,9° com limite de 5° e o alvo era recusado | giro máximo de 0,16 para 0,14 rad/s; o teste exige zero alvo recusado | prompt |
| 2027-01-01 | Roda saiu maciça por dentro: o anel do pneu era um disco cheio. Os testes passavam | furar o anel; visto só olhando a peça na tela | prompt |
| 2027-01-01 | Teto dos berços de trás pedia uma ponte de 40 mm no ar | tirar o teto: o servo apoia no chão, nas pontas e na aba | prompt |
| 2027-01-01 | Com as pontas a 86 mm do centro, a folga de equilíbrio era de 1,7 a 6,6 mm | varredura de posturas por script: pontas a 72 mm e quadril a 120 mm | prompt |
| 2027-01-01 | STL do chassi abria: duas caixas se tocavam só numa aresta | sobrepor 1 mm | prompt |
