# Evaluación: reserva_4

| Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |
|---|---|---|---|---|---|
| Palabras clave | 12/30 | 9 | 0/10 | 0 | 3 |
| Palabras clave con negación | 9/30 | 9 | 0/10 | 0 | 8 |
| Asistente | 25/30 | 0 | 7/10 | 0 | 13 |

Aciertos por criterio:

| Sistema | edad | diagnostico | hba1c | embarazo | renal | insulina | otro_estudio |
|---|---|---|---|---|---|---|---|
| Palabras clave | 18 | 4 | 16 | 23 | 24 | 1 | 3 |
| Palabras clave con negación | 18 | 4 | 16 | 23 | 24 | 7 | 13 |
| Asistente | 30 | 29 | 30 | 29 | 30 | 27 | 30 |

Errores del asistente: 5

- NOTA-704 · insulina: esperado cumple, obtenido sin_info (solo el modelo ve un motivo para descartar). Cita: «Toujeo 28 U al acostarse, la usa todos los dias desde 2024». Resultado: no_candidato → revisar
- NOTA-705 · embarazo: esperado no_cumple, obtenido sin_info (las dos lecturas no coinciden). Cita: «Tuvo diabetes gestacional en el embarazo de 2016, tratada con insulina NPH que se suspendió al parto y no volvió a usar». Resultado: candidato → revisar
- NOTA-707 · insulina: esperado no_cumple, obtenido sin_info (las dos lecturas no coinciden). Cita: «La señora usa Lantus y él se la administra a ella». Resultado: candidato → revisar
- NOTA-718 · diagnostico: esperado no_cumple, obtenido sin_info (solo el modelo ve un motivo para descartar). Cita: «Se reetiqueta como LADA». Resultado: no_candidato → revisar
- NOTA-723 · insulina: esperado no_cumple, obtenido sin_info (las dos lecturas no coinciden). Cita: «se suspendió toda insulina al alta y no la ha retomado.». Resultado: candidato → revisar
