# Fase 1 · Mecánica

> **Nada de esto se ha impreso ni armado.** Las medidas, las holguras y los cálculos se verificaron en la computadora. Imprime primero el cupón de prueba.

Medidas principales: 1,9 kg armado (estimado), 33 cm de largo, 23 cm de ancho y 18 cm de altura de pie. 8 servos, 2 motores.

## Cómo es el robot por dentro

![Vista explosionada](imagens/explodido.jpg)

Hay **un módulo que se repite en las 8 articulaciones**. Si aprendes a armar uno, sabes armarlos todos:

- **Cuna:** la caja que sostiene el servo.
- **Horquilla:** el brazo en U que abraza el servo. De un lado va atornillada al disco del servo (el *horn*, la pieza de metal que gira). Del otro, se apoya en un rodamiento. Así el eje del servo no carga el peso solo.

| Articulación | Cuántas | Qué hace | Recorrido |
|---|---|---|---|
| Giro | 2 | gira la pierna delantera hacia afuera | 5° a 60° |
| Muslo | 2 | sube y baja la pierna | −20° a 75° |
| Rodilla | 2 | dobla la espinilla | 20° a 118° |
| Cadera | 2 | sube y baja la pierna de la rueda | 5° a 75° |

## Imprimir

Cama de 220 × 220 mm. Las piezas ya vienen acostadas del lado correcto en los archivos.

| Cama | Archivo | Material | Peso estimado |
|---|---|---|---|
| 1 | [`01-cupom`](mesas/01-cupom.3mf) **imprímelo antes que todo** | PETG | 16 g |
| 2 | [`02-chassi`](mesas/02-chassi.3mf) (chasis y poste de la esfera) | PETG | 188 g |
| 3 | [`03-pernas-da-frente`](mesas/03-pernas-da-frente.3mf) (2 muslos, 2 fémures) | PETG | 162 g |
| 4 | [`04-canelas`](mesas/04-canelas.3mf) (2 espinillas y 2 tapas) | PETG | 124 g |
| 5 | [`05-pernas-de-tras-e-rodas`](mesas/05-pernas-de-tras-e-rodas.3mf) | PETG | 177 g |
| 6 | [`06-prateleira`](mesas/06-prateleira.3mf) | PETG | 21 g |
| 7 | [`07-capa`](mesas/07-capa.3mf) (boca abajo) | PETG | 72 g |
| 8 | [`08-borracha-TPU`](mesas/08-borracha-TPU.3mf) (2 neumáticos, 2 punteras) | TPU 95A | 39 g |

El peso se calcula a partir del volumen de las piezas, sin laminador. El valor correcto, y el tiempo, aparecen en tu laminador.

| Ajuste | PETG | TPU |
|---|---|---|
| Boquilla y capa | 0,4 mm · 0,2 mm | 0,4 mm · 0,2 mm |
| Paredes | 4 (1,6 mm) | 3 |
| Relleno | 30% giroide; **100%** en los dos fémures, en las muslos y en las piernas de la rueda | 20% |
| Soporte | no | no |
| Borde de adherencia (*brim*) | 5 mm en el chasis, en la cubierta y en las espinillas | no |

Hay tramos cortos que la impresora cruza en el aire: el mayor, en el paso de los cables del chasis, mide 23 mm. El verificador mide esto en todas las piezas.

### Qué verificar en el cupón

El cupón reproduce los encajes que dependen de la pieza que compraste:

1. La punta corta del servo entra en la cuna sin forzar, y el cable sale por la ranura.
2. El rodamiento entra ajustado empujándolo con el dedo. La tuerca M3 no gira en su alojamiento.
3. Los 4 agujeros coinciden con los de tu disco de aluminio. **Este es el encaje menos seguro:** hay discos con perforaciones diferentes.
4. Los 2 agujeros del motor y el resalte del eje encajan. El agujero en D entra en el eje del motor.

¿No encajó? Mide, cambia el número en [`cad/parametros.py`](../cad/parametros.py) y genera todo de nuevo.

### Medidas que hay que verificar en tu pieza

| Medida | Valor usado | De dónde salió |
|---|---|---|
| Cuerpo del servo, pestaña y agujeros de la pestaña | 40 × 20 × 40,4 · pestaña a 27,7 y de 54,5 · agujeros 49,5 × 10 mm | plano del fabricante ([DSSERVO DS3235](https://hajim.rochester.edu/me/sites/kelley/me240/DS3235-270_datasheet.pdf)) |
| Distancia del eje a la punta del servo | 10 mm | **sin acotar** en la ficha; estándar del formato |
| Cara exterior del disco, desde el fondo del servo | 45,5 mm | **estimada** (caja de 40,4 + holgura + disco de 4,5). Mide la tuya; una diferencia de hasta 0,5 mm se corrige con una arandela |
| Disco de aluminio 25T | 20 mm, 4 agujeros M3 en un círculo de 14 mm, 4,5 mm de altura | [ficha de Handsontec](https://www.handsontec.com/dataspecs/accessory/25T%20Servo%20Disc.pdf); hay discos diferentes |
| Motor | 25 mm, 66,5 mm de largo, agujeros M3 a 17 mm, eje en D de 4 mm | plano del [Pololu 25D](https://www.pololu.com/file/0J1829/pololu-25d-metal-gearmotors-rev-2-0.pdf), 47:1 con encoder |

## Tornillos y piezas pequeñas

| Pieza | Cantidad | Dónde va |
|---|---|---|
| Tornillo M3 × 10 de cabeza cilíndrica | 49 | 30 en las pestañas de los servos, 8 en los rodamientos, 4 en la repisa, 3 en la cubierta, 4 en las tapas de las espinillas |
| Tornillo M3 × 8 | 32 | 4 por disco de servo |
| Tornillo M3 × 12 | 3 | poste de la esfera, por encima del chasis |
| Tornillo M3 × 6 | 4 | 2 en cada motor |
| Tornillo M3 × 8 sin cabeza (prisionero *Allen*) | 2 | fija la rueda al eje |
| Tuerca M3 común | 10 | 8 en los rodamientos, 2 en las ruedas |
| Arandela M3 (0,5 mm) | 46 | 2 entre cada rodamiento y la cuna; 1 debajo de cada tornillo de la pestaña |
| Rodamiento 623ZZ (3 × 10 × 4 mm) | 8 | 1 por articulación |
| Disco de aluminio 25T con 4 agujeros M3 | 8 | 1 por servo |
| Esfera de acero de 16 mm | 1 | poste de la esfera |
| Tornillo M2 × 25 con tuerca | 2 | fija la puntera de goma |
| Sujetacables de nylon de 2,5 mm | 12 | 2 por motor, las placas y los cables |
| Cinta de velcro de hasta 4 mm de ancho, o 2 sujetacables | 1 | batería |

Los tornillos de la pestaña, de la repisa, de la cubierta y de las tapas se enroscan directamente en el plástico (agujero de 2,6 mm). Aprieta despacio y detente cuando haga tope.

## Montar, paso a paso

Antes: la [fase 2](../eletronica/README.es.md) muestra cómo poner los servos en el centro con el comando `c`. **Hazlo en el banco de trabajo, con los servos sueltos, antes de montar.**

### El módulo de la junta (repítelo 8 veces)

1. Pon la tuerca M3 en el alojamiento del fondo de la cuna. Queda atrapada debajo del servo, así que no se puede olvidar.
2. Pasa el cable por la ranura, baja el servo y fija la aleta con 4 tornillos M3 × 10 con arandela. **En los 2 servos de atrás son 3:** la esquina de arriba, del lado del cable, queda libre a propósito, para que la pieza salga sin soporte.
3. Con el servo en el centro, encaja el disco en el eje y fíjalo con el tornillo central, que viene con el servo.
4. Pon el rodamiento en la horquilla, **por el lado de adentro**.
5. Encaja la horquilla por fuera del servo, con 2 arandelas entre el rodamiento y la cuna.
6. Fija el disco con 4 tornillos M3 × 8 y el rodamiento con 1 tornillo M3 × 10, los dos por fuera.

**Ángulo de cada junta con el servo en el centro:** giro 30° hacia afuera; muslo 30° por encima de la horizontal; rodilla 69° entre el fémur y la espinilla (0° sería estirada); cadera 40° por debajo de la horizontal. El eje tiene 25 dientes, así que el disco entra de 14,4° en 14,4°. Acércate lo más que puedas; el resto se ajusta en el programa.

### 1. Servos en el chasis
![Servos en el chasis](imagens/passo-01-servos-no-chassi.jpg)

Los dos de adelante quedan de pie, con el eje hacia arriba. Los dos de atrás quedan acostados, con el eje hacia afuera.

### 2. Poste de la esfera y batería
![Poste y batería](imagens/passo-02-rodizio-e-bateria.jpg)

Aprieta la esfera en el poste hasta que haga clic. Fija el poste por debajo de la lengüeta delantera, con 3 tornillos M3 × 12 por arriba. La batería entra por el lateral izquierdo. **Durante el montaje, solo prueba el encaje: deja la batería afuera hasta el final.**

### 3. Patas traseras
![Pata trasera](imagens/passo-03-perna-traseira.jpg)

Apoya la cara del motor contra la placa, fíjalo con 2 tornillos M3 × 6 y pasa 2 bridas alrededor. Coloca el neumático en la rueda. Encaja la rueda en el eje en D y aprieta el tornillo sin cabeza, por el agujero del aro, contra el lado plano del eje.

Monta la pata en el chasis como cualquier junta. El tornillo del rodamiento queda por dentro, entre las dos patas: el espacio es de 26 mm, así que usa el lado corto de la llave en L.

### 4. Patas delanteras
![Pata delantera](imagens/passo-04-perna-dianteira.jpg)

Monta fuera del cuerpo: muslo, fémur, espinilla. El fémur es igual en ambos lados. **La muslo y la espinilla tienen lado** (`esq` y `dir`). El disco de todos los servos de la pata queda orientado hacia afuera del robot.

Para cerrar la espinilla:

1. **Tapa:** pasa el cable de la rodilla por dentro de la espinilla, saliendo por la ranura de arriba. Encaja la tapa en el rebaje, con el lado ancho cerca del servo, y fíjala con 2 tornillos M3 × 10 en las dos torres. Los tornillos se enroscan en el plástico.
2. **Puntera de goma:** coloca la puntera de TPU en la espiga de la punta, con el lado ancho hacia arriba, hasta que toque la espinilla. Pasa el tornillo M2 × 25 de un lado al otro, por el agujero que atraviesa la goma y la espiga, y pon la tuerca. ¿El agujero quedó cerrado por la impresión? Ábrelo con una broca de 2 mm.

### 5. Patas en el cuerpo
![Patas en el cuerpo](imagens/passo-05-pernas-no-corpo.jpg)

Encaja la horquilla de la muslo en el servo de giro. Mueve cada junta con la mano, despacio y sin energía: nada puede rozar.

### 6. Estante de la electrónica
![Estante](imagens/passo-06-prateleira-da-eletronica.jpg)

Las placas se sujetan con bridas por las ranuras, con una cinta aislante gruesa por debajo. Así, la distribución de agujeros de la placa que compraste no importa.

### 7. Cubierta
![Cubierta](imagens/passo-07-capa.jpg)

Pasa el interruptor por el techo (recorte de 19 × 13 mm). Fija la cubierta con 1 tornillo a cada lado y 1 atrás.

## Lo que se verificó en la computadora

Salida completa en [`verificacao-saida.txt`](verificacao-saida.txt). Para repetirlo: `python cad/verificar.py`.

| Prueba | Resultado |
|---|---|
| Malla cerrada | 16 de 16 archivos |
| Cabe en 220 mm | sí; la pieza más grande mide 171 mm |
| Pieza chocando con pieza, con servos, motores, batería y placas en su lugar | ninguna, en 154 posiciones |
| Tramo impreso en el aire | 23 mm como máximo, en todas las piezas |
| Pared alrededor de los 8 pernos | completa |
| Holgura entre partes móviles en las posiciones de trabajo | 1,0 mm o más |
| ¿La prueba detecta defectos? | sí: con la rodilla a 150° señala el choque |
| Equilibrio con una punta en el aire | el centro de masa queda 13 mm dentro del triángulo de apoyo, a la altura de trabajo (cadera a 120 mm del suelo); con la cadera a 112 mm, 11 mm |
| Equilibrio en el modo RUEDA | 16,3 mm dentro |
| Cinemática (el cálculo que lleva la punta a su lugar) | ida y vuelta con error menor que 0,000001 mm |

### Esfuerzo en cada junta

Calculado con una punta en el aire y la otra sosteniendo el frente, en el peor momento del paso:

| Junta | Esfuerzo | De lo que el servo aguanta bloqueado (32 kgf·cm a 6 V) |
|---|---|---|
| Muslo | 6,0 kgf·cm | 19% |
| Rodilla | 2,6 kgf·cm | 8% |
| Cadera | 2,1 kgf·cm | 6% |

A la altura más baja probada, la muslo llega a 6,4 kgf·cm (20%). El cálculo es estático, sin el tirón del paso. Por eso el límite del proyecto es 25%.

**¿Sirve un servo más débil?** Uno de 20 kgf·cm quedaría en 32%: el cálculo cierra, pero se calienta más. Uno de 10 kgf·cm superaría el 60% y no se recomienda. **Atención con el DS3218, el de 20 kgf·cm más común:** su aleta queda a 24,5 mm del fondo, y no a 27,7 ([ficha](https://m.media-amazon.com/images/I/81p5zAoqJ0L.pdf)). Para usarlo, cambia `SV_ABA_Z`, `SV_TOPO` y `HORN_Z` en `cad/parametros.py`, genera todo y ejecuta el verificador.

## Cambiar el diseño

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python cad/gerar.py        # STL en mecanica/stl
.venv/bin/python cad/verificar.py    # tiene que terminar en TUDO PASSOU
.venv/bin/python cad/mesas.py        # 3MF en mecanica/mesas
.venv/bin/python cad/espiar.py --todas   # imágenes de esta página
.venv/bin/python cad/exporta_h.py    # lleva las medidas al programa del robot
```
