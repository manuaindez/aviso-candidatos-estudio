# Guía de etiquetado de las notas difíciles

Fecha de referencia: 16-12-2026. Complementa `criterios_EST-01.md`; solo aclara lo que ese documento no define.
Se escribió antes que el código del asistente.

Valores: `cumple`, `no_cumple`, `sin_info`, `no_aplica` (solo embarazo). En las exclusiones, `cumple` significa que la exclusión se da.

| Criterio | Aclaración |
|---|---|
| Todos | Si la nota se contradice y no dice cuál dato vale, `sin_info`. Los datos de familiares no cuentan. |
| edad | Vale la edad escrita en cifras o palabras, o la calculada desde la fecha de nacimiento completa. |
| diagnostico | Otro tipo de diabetes (tipo 1, gestacional, LADA) o prediabetes: `no_cumple`. Diabetes sin tipo, o tipo 2 sin fecha: `sin_info`. «Hace N años/meses» se cuenta desde la fecha de la nota. Si la fecha solo trae el año 2025, o es diciembre de 2025, no se sabe si ya pasó un año: `sin_info`. |
| hba1c | Vale el resultado más reciente. Límites 7,5 y 10,0 incluidos. Una meta («meta < 7 %») o un examen pendiente no es un resultado. La glicemia no reemplaza a la HbA1c. |
| embarazo | Hombre (código 1) o más de 50 años: `no_aplica`. Test negativo, menopausia o histerectomía: `no_cumple`. Solo anticonceptivos, o posible embarazo sin confirmar: `sin_info`. |
| renal | VFG < 30, diálisis o enfermedad renal crónica etapa 4 o 5: `cumple`. VFG ≥ 30 o etapa 1 a 3: `no_cumple`. Solo creatinina: `sin_info`. |
| insulina | Cualquier insulina en uso, también por marca (Lantus, Tresiba, NovoRapid…) o tipo (NPH, glargina…): `cumple`. Suspendida, negada, o lista de medicamentos actuales sin insulina: `no_cumple`. Solo «se evaluará iniciar insulina», sin lista: `sin_info`. |
| otro_estudio | Participa ahora, o terminó hace menos de 6 meses: `cumple`. Niega participar, o terminó hace más de 6 meses: `no_cumple`. Participó sin fecha: `sin_info`. |

Resultado: `no_candidato` si alguna inclusión es `no_cumple` o alguna exclusión es `cumple`; si no, `revisar` si hay algún `sin_info`; si no, `candidato`.

## Aclaraciones posteriores

Se agregaron después de la evaluación, al revisar casos discutibles. No cambiaron ninguna etiqueta.

- **Retirarse** de otro estudio equivale a haber terminado: cuenta la fecha de retiro (NOTA-955).
- La antigüedad del diagnóstico se puede **deducir de la edad** a la que se hizo, si supera con claridad un año (NOTA-959).
- Si el paciente y la **receta vigente** se contradicen y el médico no lo resuelve, `sin_info` (NOTA-931).
- Un **anticonceptivo**, incluido el implante, no descarta embarazo: `sin_info` (NOTA-941).
- Un diagnóstico de tipo 2 **corregido a otro tipo** vale como el corregido (NOTA-909).
