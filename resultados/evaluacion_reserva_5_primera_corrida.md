# Evaluación: reserva_5

| Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |
|---|---|---|---|---|---|
| Palabras clave | 12/30 | 8 | 0/10 | 0 | 2 |
| Palabras clave con negación | 11/30 | 8 | 0/10 | 0 | 7 |
| Asistente | 21/30 | 1 | 5/10 | 0 | 14 |

Aciertos por criterio:

| Sistema | edad | diagnostico | hba1c | embarazo | renal | insulina | otro_estudio |
|---|---|---|---|---|---|---|---|
| Palabras clave | 14 | 3 | 14 | 19 | 26 | 1 | 5 |
| Palabras clave con negación | 14 | 3 | 14 | 19 | 26 | 12 | 14 |
| Asistente | 29 | 25 | 28 | 27 | 29 | 30 | 28 |

Errores del asistente: 14

- NOTA-734 · diagnostico: esperado cumple, obtenido sin_info (menciona dos tipos de diabetes). Cita: «Mujer de 57 años derivada desde APS por sospecha de LADA, dado que es delgada (IMC 22,8) y ha respondido mal a dos hipoglicemiantes orales.». Resultado: candidato → revisar
- NOTA-734 · otro_estudio: esperado no_cumple, obtenido sin_info (mención de un estudio sin detalle). Cita: «Estudio: anticuerpos anti-GAD e IA-2 negativos, péptido C 2,9 ng/mL.». Resultado: candidato → revisar
- NOTA-735 · embarazo: esperado cumple, obtenido sin_info (no se informa embarazo). Cita: «». Resultado: no_candidato → revisar
- NOTA-737 · hba1c: esperado sin_info, obtenido no_cumple (<7.5). Cita: «Meta acordada HbA1c < 7,5 %.». Resultado: revisar → no_candidato
- NOTA-740 · embarazo: esperado no_cumple, obtenido cumple (). Cita: «Muy asustada pq en su embarazo de 2019 tuvo que pincharse NPH (se suspendio en el puerperio, no ha vuelto a usar).». Resultado: candidato → no_candidato
- NOTA-743 · hba1c: esperado cumple, obtenido sin_info (la nota se contradice). Cita: «Exámenes 01/12: HbA1c 6,9 %, VFG 64, Hb 13,1.». Resultado: candidato → revisar
- NOTA-746 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «DM2 de más de 20 años.». Resultado: no_candidato → revisar
- NOTA-746 · renal: esperado cumple, obtenido no_cumple (34). Cita: «En papeles antiguos: VFG 34 (2023).». Resultado: no_candidato → revisar
- NOTA-749 · diagnostico: esperado no_cumple, obtenido sin_info (menciona dos tipos de diabetes). Cita: «Dg actualizado: LADA, se elimina el diagnóstico previo de DM2 del listado de problemas.». Resultado: no_candidato → revisar
- NOTA-750 · otro_estudio: esperado no_cumple, obtenido sin_info (participación sin confirmar). Cita: «En agosto la invitaron a un estudio clínico del hospital». Resultado: candidato → revisar
- NOTA-754 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «Control 9 diciembre 2026 / fem 54 a / DM2 hace 8 a, HTA, artrosis rodillas.». Resultado: no_candidato → no_candidato
- NOTA-755 · edad: esperado cumple, obtenido sin_info (la nota da edades distintas). Cita: «f. nac. 03-12-1951, RUT [RUT, ocultado después].». Resultado: candidato → revisar
- NOTA-755 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «DM2 > 20 a de evol, ERC etapa 3a (VFG 47), osteoporosis.». Resultado: candidato → revisar
- NOTA-755 · embarazo: esperado no_aplica, obtenido sin_info (no se informa embarazo). Cita: «». Resultado: candidato → revisar
