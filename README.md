# Aviso de posibles candidatos al estudio ficticio EST-01

Problema 3. Lee notas clínicas ficticias, las compara con los 7 criterios del estudio y avisa al médico cuando una persona podría ser candidata, con la frase exacta que respalda cada criterio. **La decisión siempre es de las personas.**

## Resultado en breve

- En las 30 notas oficiales acierta 30 y no pierde candidatos. Ese número dice poco: las notas siguen casi una plantilla, y unas palabras clave con negación también aciertan 30.
- Por eso se midió con 180 notas más difíciles, escritas sin ver el código. **Con texto nuevo, las reglas solas fallan:** en las tres últimas mediciones acertaron 16, 21 y 25 de 30, y perdieron 3, 1 y 0 de 10 candidatos.
- Con un **modelo de lenguaje** que relee la nota anonimizada, en las dos últimas mediciones: 58 de 60 aciertos, **0 de 20 candidatos perdidos**, 19 encontrados y 0 avisos equivocados.
- **Privacidad**, con notas nuevas: 61 de 63 datos personales ocultos (97 %) y 2 direcciones con un resto visible.
- El modo recomendado es con el modelo. Cuesta menos de USD 0,01 por nota. El modo gratuito funciona sin claves ni servicios, pero no debe usarse para descartar personas sin revisión.
- Son solo 10 candidatos por conjunto y notas escritas por IA: sirve como apoyo con revisión humana, no para filtrar pacientes por sí solo.

## Demo

**https://manuaindez.github.io/aviso-candidatos-estudio/demo/**: el mismo código Python corre en el navegador (Pyodide), sin servidor ni claves. Se elige una nota de ejemplo de `reserva_6` o se escribe una propia, y se recalcula al momento. Con las notas de ejemplo usa las lecturas guardadas del modelo; con una nota editada o nueva no hay lectura guardada y sigue solo con reglas, sin descartar a nadie por su cuenta.

El paquete oficial del desafío (`datos/`) y los resultados que citan sus notas no se publican en este repositorio. Con el paquete copiado en `datos/03_estudios_clinicos/` se reproducen todas las cifras; sin él, las pruebas de CA1 a CA7 se omiten y el resto corre igual.

## Cómo ejecutar

Python 3.10 o superior. El modo gratuito no necesita instalar nada. El paquete de datos va en `datos/03_estudios_clinicos/`.

```bash
python3 -m asistente procesar                      # 60 notas → resultados/resumen.csv y detalle.jsonl
python3 -m asistente evaluar                       # 30 notas oficiales
python3 -m asistente evaluar --conjunto reserva_6  # también: desarrollo, reserva, reserva_2 a reserva_5
python3 -m asistente registrar PAC-301 MED-05 visto  # o acepta_evaluar, descarta
python3 -m asistente.evaluar_privacidad             # datos personales que quedan visibles
python3 -m unittest discover tests                 # CA1 a CA7 y frases por criterio
```

Con las dos lecturas:

```bash
python3 -m asistente --modelo claude evaluar --conjunto reserva_6
python3 -m asistente --modelo claude procesar --salida resultados/con_modelo
```

Las lecturas del modelo están guardadas en `resultados/lecturas_modelo.json`, así que **estos comandos se reproducen sin clave y sin gasto**. Para notas nuevas: `pip install -r requirements-opcional.txt` y una credencial propia de la API (`ANTHROPIC_API_KEY`). `--tope` limita el gasto acumulado (USD 5 por defecto). También acepta el nombre de un modelo local de Ollama; ese conector no se probó con un modelo real. La única biblioteca de terceros es `anthropic` (licencia según sus metadatos: Apache-2.0), y solo para esta opción.

## Cómo funciona

1. **Ocultar** nombres, teléfonos, correos, RUT y direcciones, antes de cualquier otro paso (`privacidad.py`).
2. **Extraer** cada criterio con reglas: `cumple`, `no_cumple`, `sin_info` o `no_aplica`, con su cita (`extraccion.py`).
3. **Segunda lectura, opcional** (`--modelo claude`, Claude Opus 5.5): recibe solo la nota anonimizada y el sexo registrado, sin saber qué dijeron las reglas. Entrega un estado y una cita por criterio (`modelo.py`). Las dos lecturas se combinan así:
   - si se contradicen, `sin_info`;
   - si las reglas no encontraron un dato, el modelo puede completarlo cuando favorece a la persona;
   - si una lectura descarta y la otra no, se pide una **tercera lectura** solo de ese criterio, con las dos opiniones a la vista y sin decir de quién es cada una;
   - **para descartar nunca basta una sola lectura**, y si las reglas vieron algo favorable no se descarta;
   - si el modelo falla o se acaba el presupuesto, siguen las reglas, pero lo que iban a descartar va a «revisar».
4. **Verificar** que cada cita esté literalmente en la nota. Sin cita válida, el criterio vuelve a `sin_info` (`decision.py`).
5. **Decidir** con las reglas del enunciado, en código.
6. **Avisar** en 60 palabras o menos, solo con el código del paciente (`aviso.py`), y **registrar** la respuesta del médico en un archivo al que solo se agregan líneas (`registro.py`).

## Decisiones

| Decisión | Motivo | Alternativa descartada |
|---|---|---|
| Dos lecturas independientes, y decide el código | Se equivocan en cosas distintas; el desacuerdo señala qué revisar | Que un modelo lea y decida todo |
| Para descartar se necesitan dos lecturas | Un aviso de más lo corrige el médico; un descarte equivocado no lo ve nadie | Creerle al modelo siempre: encuentra más, pero un error suyo bastaría para perder a alguien |
| Guardar cada lectura del modelo | La evaluación se repite sin clave, sin costo y con el mismo resultado | Llamar a la API en cada corrida |
| Descartar exige evidencia limpia: con negación, duda o receta en la misma frase, `sin_info` | Los candidatos perdidos vinieron de frases sobre insulina mal entendidas | Descartar con la sola mención |
| Duda o contradicción → `sin_info` | R5: es mejor revisar de más que perder a un candidato | Elegir el dato más probable |
| El aviso también sale en «revisar» | Dice qué dato falta pedir | Avisar solo con todo completo |
| Ocultar de más | «Fiestas Patrias» se oculta como si fuera un nombre; perder esa frase no daña | Ocultar solo nombres de una lista |
| Si la salida contiene un dato personal detectado, no se entrega | Última barrera antes del médico | Confiar solo en el primer paso |

Supuestos que el enunciado no define (contradicciones, límites de fecha, etapas renales): `docs/guia_etiquetado.md`.

## Dónde se comprueba cada criterio de aceptación

| Criterio | Resultado | Dónde verlo |
|---|---|---|
| CA1 Ningún candidato oficial se pierde | 0 de 10 perdidos, con y sin modelo | `resultados/evaluacion_oficial.md` |
| CA2 Citas literales | 386 citas, 386 literales | `resultados/detalle.jsonl`, `decision.py` |
| CA3 Sin datos personales en la salida ni hacia el modelo | 10 notas, 0 datos | `privacidad.py`, `test_ca3…` |
| CA4 Sin HbA1c → «revisar» | NOTA-025 | `resultados/resumen.csv` |
| CA5 Con insulina → «no candidato» | NOTA-028, con su frase | `resultados/resumen.csv` |
| CA6 Aviso de 60 palabras o menos | 32 avisos, máximo 33 palabras | columna `aviso` de `resumen.csv` |
| CA7 Métrica, comparación y 3 errores | — | secciones siguientes |

## Métrica

La principal es **candidatos perdidos**: candidatos que terminan como «no candidato». Debe ser 0, porque nadie volvería a mirar a esas personas. Como enviar todo a «revisar» también daría 0, se informa junto con **candidatos encontrados**, **avisos equivocados** y **cantidad a revisar**.

## Resultados

Cada reserva se usó una sola vez como medida independiente. Después sirvió para corregir, y su nueva cifra ya no lo es.

| Conjunto | Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |
|---|---|---|---|---|---|---|
| Oficial (30) | Palabras clave | 14 | 10 | 0/10 | 0 | 0 |
| Oficial (30) | Palabras clave con negación | 30 | 0 | 10/10 | 0 | 6 |
| Oficial (30) | **Asistente** | 30 | 0 | 10/10 | 0 | 6 |
| Reserva 1, primera corrida | Asistente, versión 1 | 18 | 1 | 5/10 | 0 | 15 |
| Reserva 2, primera corrida | Asistente, versión 2 | 21 | 0 | 3/10 | 0 | 17 |
| Reserva 3, primera corrida | Palabras clave con negación | 12 | 10 | 0/10 | 0 | 2 |
| Reserva 3, primera corrida | Asistente, versión 2 | 21 | 2 | 3/10 | 1 | 13 |
| Reserva 3, primera corrida | Asistente, versión 3 | 19 | 2 | 4/10 | 2 | 13 |
| Reserva 4, primera corrida | Palabras clave con negación | 9 | 9 | 0/10 | 0 | 8 |
| Reserva 4, primera corrida | Solo reglas (versión 4) | 16 | 3 | 0/10 | 0 | 15 |
| Reserva 4, primera corrida | Dos lecturas, sin desempate | 25 | 0 | 7/10 | 0 | 13 |
| Reserva 5, primera corrida | Palabras clave con negación | 11 | 8 | 0/10 | 0 | 7 |
| Reserva 5, primera corrida | Solo reglas (versión 4) | 21 | 1 | 5/10 | 0 | 14 |
| Reserva 5, mismas lecturas | Dos lecturas, sin desempate | 25 | 0 | 8/10 | 0 | 13 |
| **Reserva 5, primera corrida** | **Con desempate** | **28** | **0** | **9/10** | **0** | **10** |
| Reserva 6, primera corrida | Palabras clave con negación | 10 | 9 | 0/10 | 0 | 7 |
| Reserva 6, primera corrida | Solo reglas (versión 4) | 25 | 0 | 7/10 | 0 | 11 |
| **Reserva 6, primera corrida** | **Con desempate (actual)** | **30** | **0** | **10/10** | **0** | **8** |

En las notas ya conocidas (oficiales, desarrollo y reservas 1 a 5), la versión actual solo falla NOTA-746. **No es una medida independiente:** las reglas se ajustaron con parte de ellas, y el desempate y la regla de embarazo se agregaron después de ver errores de las reservas 4 y 5.

**Estabilidad.** Las 30 notas de la reserva 5 se leyeron tres veces. De 210 estados, ninguno cambió, ni tampoco los resultados; en unos 15 casos por vuelta la cita fue otra frase válida. Datos en `resultados/estabilidad_vuelta_*.json`.

**El modelo solo acertó las 90 notas de las reservas 4, 5 y 6.** No se toma como prueba de que no falla: esas notas y etiquetas las escribió IA de la misma familia (la reserva 6, otro modelo: Claude Sonnet), con la misma guía que recibe el modelo, así que pueden compartir puntos ciegos. Por lo mismo, el desempate no es una opinión del todo independiente. Se conserva el control de las reglas, aunque cueste algunos aciertos, porque un error del modelo no debe bastar para descartar a una persona.

**Aciertos por criterio**, reserva 5, primera corrida (de 30). Se muestra esta porque en la reserva 6 acertó todos:

| Sistema | Edad | Diagnóstico | HbA1c | Embarazo | Renal | Insulina | Otro estudio |
|---|---|---|---|---|---|---|---|
| Palabras clave con negación | 14 | 3 | 14 | 19 | 26 | 12 | 14 |
| Solo reglas | 29 | 25 | 28 | 27 | 29 | 30 | 28 |
| **Con desempate (actual)** | 30 | 30 | 30 | 29 | 29 | 30 | 30 |

Los 2 errores terminan en «revisar». En NOTA-746 hay que deducir la diálisis (ver Error 3). En NOTA-755 las reglas no leyeron la edad, por eso no supieron que el embarazo no aplica a los 75 años; el modelo sí, pero al no coincidir quedó la duda. Esto último ya se corrigió: el código calcula la edad desde la frase que citó el modelo.

**Qué se aprendió.** La versión 2 tuvo 0 candidatos perdidos en la reserva 2 y 2 en la reserva 3: con 10 candidatos por conjunto, un 0 puede ser suerte. Ampliar las reglas (versión 3) subió la reserva 2 de 21 a 30 aciertos, pero no mejoró con texto nuevo. La versión 4, más estricta, tampoco: perdió 3 en la reserva 4. Las reglas aprenden las frases que ya vieron; cada médico escribe otras. Por eso se agregó un lector de otro tipo, en vez de más reglas.

**Cómo se midió.** La guía de etiquetado y las notas de desarrollo se escribieron antes que el código. Las reservas las escribieron cinco agentes de IA sin acceso al código (uno las dos primeras y uno distinto cada una de las otras) y se sellaron con SHA-256. Cada una se corrió con el código congelado. En la reserva 2 el programa se cortó por una expresión regular mal escrita: se reparó solo eso y se volvió a ejecutar. Después de medir la reserva 4 se corrigieron dos fugas de privacidad y se impidió que las reglas descarten solas si el modelo falla; se repitió la corrida y las cifras no cambiaron. Lo mismo tras la reserva 5, con otras dos fugas. El detalle de cada primera corrida está en `resultados/`.

## Tres errores explicados

Las notas oficiales no producen errores. Estos vienen de las primeras corridas de las reservas 3 y 4.

**Error 1 · NOTA-707, candidato perdido por las reglas.** «La señora usa Lantus y él se la administra a ella»: la insulina es de la esposa, pero la regla vio la marca junto a «usa» y lo descartó. Es el error más grave: nadie habría vuelto a mirar el caso. El modelo entendió de quién era la insulina. En la primera corrida quedó en «revisar»; con el desempate sale como candidato.

**Error 2 · NOTA-980, aviso equivocado.** La persona dice que dejó la NPH, pero la receta vigente la incluye y fue retirada en noviembre. Se leyó «retiro» como suspensión y salió como candidata. La cita era textual y la interpretación, falsa. Ahora una receta que contradice al paciente queda como `sin_info`, y el modelo también lo marca así.

**Error 3 · NOTA-746, sin resolver.** «Se conecta L-M-V por FAV izquierda» significa que se hace diálisis tres veces por semana, aunque la nota nunca usa esa palabra. Las reglas solo vieron una VFG antigua de 34 y dieron el riñón por apto. El modelo entendió la situación y pidió descartarla, pero las reglas habían visto algo favorable, así que va a «revisar». Debía ser «no candidato». Es el precio de la política elegida: un caso más para el médico a cambio de no perder personas.

**Por qué la decisión final no debe ser del asistente:** puede entender mal una frase y aun así citarla textualmente. La cita permite comprobarlo; no garantiza que la interpretación sea correcta.

## Privacidad

- Las 10 notas oficiales con datos personales quedan limpias en la salida y en lo que recibiría un modelo (CA3).
- Cada reserva mostró formatos que se escapaban, así que la privacidad se midió aparte, con datos anotados por quien escribió los textos:

| Conjunto, primera corrida | Versión | Datos ocultos | Restos visibles | Visibles completos |
|---|---|---|---|---|
| 40 textos nuevos | Anterior | 47 de 73 | 5 | 21 |
| 40 textos nuevos | Mejorada | 61 de 73 | 4 | 8 |
| **Reserva 6** | **Actual** | **61 de 63** | **2** | **0** |

- En los 40 textos se conservaron los 130 fragmentos clínicos útiles: ocultar más no borró información. Después de corregir, quedan 0 y 1 restos en esos conjuntos, pero ya no es una medida independiente.
- En la reserva 6 la primera cuenta dio 58: tres eran la palabra «correo», que no es un dato. Se corrigió la medición, no el resultado del ocultador.
- Algunos datos de las reservas 4 y 5 (un teléfono fijo, una cédula escrita con espacios y partes de direcciones) y los dos restos de la 6 **llegaron al modelo externo** en la primera corrida. Son datos inventados; con pacientes reales habría sido un incidente. La cédula también apareció en una cita del informe de esa corrida; ahí se ocultó a mano después.
- Por eso, con notas reales no se debe usar una API externa sin un detector validado y un acuerdo de tratamiento de datos. La alternativa es un modelo dentro de la institución.
- Límite: un nombre poco común, solo y sin palabras como «señora» o «hija» cerca, puede no detectarse. Con datos reales haría falta un detector validado y una revisión humana.
- El `LEEME` del paquete menciona RUT, pero las 60 notas no traen ninguno. Se probó con RUT inventados de dígito inválido.

## Límites

- Las 192 notas adicionales, los 40 textos de privacidad y sus etiquetas las escribió IA. Son pocas por criterio y no reemplazan notas reales etiquetadas por profesionales.
- Con 10 candidatos por conjunto, 0 perdidos no garantiza 0 en el futuro.
- Un 97 % en privacidad no es 100 %: con miles de notas, algunos datos pasarían.
- La estabilidad se midió solo con 30 notas y en un mismo día; una versión nueva del modelo obligaría a medir otra vez.

**Costo por nota:** 0 en el modo gratuito. Con el modelo, entre USD 0,007 y 0,009, desempates incluidos: hasta unos USD 9 por cada 1.000 notas. Todo el desarrollo costó USD 2,63 (367 lecturas).

## Próximos pasos

1. Pedir a dos profesionales que escriban y etiqueten notas por separado, y medir de nuevo. Es lo que más falta.
2. Probar un modelo dentro de la institución, para no enviar notas afuera.
3. Mostrar al médico los `sin_info` ordenados por cuántos datos faltan.

## Uso de IA

- Un asistente de programación con IA propuso el diseño y escribió el código, las pruebas, las notas difíciles y este README.
- Una persona eligió el problema, aprobó el diseño y aprobó usar un modelo de pago con un tope de gasto.
- El asistente mismo usa Claude Opus 5.5 como segundo lector opcional. No decide ni redacta el aviso.
- Validación: pruebas CA1 a CA7, 218 frases sueltas, citas comprobadas en código y seis reservas escritas sin ver el código, más 40 textos de privacidad.
- Etiquetas: una persona decidió, a partir de un resumen de los casos, mantener cinco etiquetas discutibles (NOTA-909, 931, 941, 955 y 959). El criterio está en `docs/guia_etiquetado.md`.
- Revisión humana: una persona leyó tres notas (NOTA-712, 714 y 723) explicadas en lenguaje simple. Sus respuestas fueron distintas de las etiquetas en las tres, y revisó con la IA el motivo de cada una. No revisó el código línea por línea ni el resto de las notas.
