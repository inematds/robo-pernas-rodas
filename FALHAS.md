# FALHAS

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 2027-01-01 | "Sem suporte" era falso: a parede de trás da capa nascia no ar (ponte de 115 mm) e um canto dos berços traseiros ficava em balanço | parede até o teto, canto retirado, e o verificador passa a medir o vão de todas as peças, camada a camada | prompt |
| 2027-01-01 | O conserto acima comeu metade da parede que segura o pino do quadril, e nenhum teste acusou | corte restrito e teste novo: parede inteira em volta dos 8 pinos | prompt |
| 2027-01-01 | 2ª conferência reprovou (7/10): `z` ligava o 2º motor entre 9,9 e 10,5 V, e `PORTA=<…>` dava erro ao colar | 10,5 V exigidos antes de cada motor, pulso de 0,68 s com teste, porta de exemplo válida | prompt |
| 2027-01-01 | Conferência reprovou (7/10): o teste `z` não relia a bateria, e o aviso de roda presa valia menos do que dizia | pulso de teste que se interrompe (`PulsoTeste`), segunda regra de roda presa e texto com o limite real | prompt |
| 2027-01-01 | Revisor reprovou (6/10): corte por bateria baixa não valia com o robô desarmado, e `c` e `z` moviam servo e motor | checagem da bateria antes de qualquer força, e corte antes da saída antecipada | prompt |
| 2027-01-01 | O manual prometia que o fusível de 10 A protegia servo travado a 12,6 A; fusível pode demorar minutos | texto corrigido e desarme automático para roda travada | prompt |
| 2027-01-01 | Teste de bancada mandava ligar só o ESP32 e esperar resposta da outra placa, e deixava USB e 5 V juntos | lista dos 5 fios e regra "uma fonte só no ESP32" | prompt |
| 2027-01-01 | Cupom fixava em 17 mm os furos do motor; mudar a medida não mudava o teste | usar `MOT_FUROS` | prompt |
| 2027-01-01 | Banner mostrava um robô inventado pelo gerador de imagem, parecido com foto de robô pronto | refazer com o render do projeto como referência obrigatória | prompt |
| 2027-01-01 | Altura do disco do servo chutada em 6 mm; a ficha diz 4,5 mm e o garfo ficaria 1,5 mm largo | medida da ficha em `HORN_E`/`HORN_Z` e cadeia inteira refeita por uma fonte só (`parametros.py` → STL, testes, `geometria.h`) | prompt |
| 2027-01-01 | Firmware: classe `PI` não compilou, porque o Arduino define `PI` como macro | renomear para `ControlePI` | prompt |
| 2027-01-01 | Girando no lugar, o giro da perna ia a 4,9° com limite de 5° e o alvo era recusado | giro máximo de 0,16 para 0,14 rad/s; o teste exige zero alvo recusado | prompt |
| 2027-01-01 | Roda saiu maciça por dentro: o anel do pneu era um disco cheio. Os testes passavam | furar o anel; visto só olhando a peça na tela | prompt |
| 2027-01-01 | Teto dos berços de trás pedia uma ponte de 40 mm no ar | tirar o teto: o servo apoia no chão, nas pontas e na aba | prompt |
| 2027-01-01 | Com as pontas a 86 mm do centro, a folga de equilíbrio era de 1,7 a 6,6 mm | varredura de posturas por script: pontas a 72 mm e quadril a 120 mm | prompt |
| 2027-01-01 | STL do chassi abria: duas caixas se tocavam só numa aresta | sobrepor 1 mm | prompt |
