# Evaluación: reserva_5

| Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |
|---|---|---|---|---|---|
| Palabras clave | 12/30 | 8 | 0/10 | 0 | 2 |
| Palabras clave con negación | 11/30 | 8 | 0/10 | 0 | 7 |
| Asistente | 28/30 | 0 | 9/10 | 0 | 10 |

Aciertos por criterio:

| Sistema | edad | diagnostico | hba1c | embarazo | renal | insulina | otro_estudio |
|---|---|---|---|---|---|---|---|
| Palabras clave | 14 | 3 | 14 | 19 | 26 | 1 | 5 |
| Palabras clave con negación | 14 | 3 | 14 | 19 | 26 | 12 | 14 |
| Asistente | 30 | 30 | 30 | 29 | 29 | 30 | 30 |

Errores del asistente: 2

- NOTA-746 · renal: esperado cumple, obtenido sin_info (las lecturas no coinciden). Cita: «En papeles antiguos: VFG 34 (2023).». Resultado: no_candidato → revisar
- NOTA-755 · embarazo: esperado no_aplica, obtenido sin_info (las lecturas no coinciden). Cita: «». Resultado: candidato → revisar
