# Evaluación: reserva

| Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |
|---|---|---|---|---|---|
| Palabras clave | 11/30 | 9 | 0/10 | 0 | 2 |
| Palabras clave con negación | 11/30 | 9 | 0/10 | 0 | 4 |
| Asistente | 28/30 | 0 | 10/10 | 0 | 10 |

Aciertos por criterio:

| Sistema | edad | diagnostico | hba1c | embarazo | renal | insulina | otro_estudio |
|---|---|---|---|---|---|---|---|
| Palabras clave | 19 | 2 | 12 | 23 | 26 | 1 | 2 |
| Palabras clave con negación | 19 | 2 | 12 | 23 | 26 | 7 | 12 |
| Asistente | 30 | 30 | 29 | 30 | 30 | 30 | 29 |

Errores del asistente: 2

- NOTA-901 · hba1c: esperado no_cumple, obtenido sin_info (la nota se contradice). Cita: «En junio tenía HbA1c 8,2 %, la de la semana pasada llegó en 10,4 %.». Resultado: no_candidato → revisar
- NOTA-913 · otro_estudio: esperado cumple, obtenido sin_info (participó, sin fecha). Cita: «Comenta que estuvo en un ensayo clínico de un inhalador para EPOC en otro hospital». Resultado: no_candidato → revisar
