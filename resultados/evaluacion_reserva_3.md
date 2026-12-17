# Evaluación: reserva_3

| Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |
|---|---|---|---|---|---|
| Palabras clave | 13/30 | 10 | 0/10 | 0 | 1 |
| Palabras clave con negación | 12/30 | 10 | 0/10 | 0 | 2 |
| Asistente | 28/30 | 0 | 10/10 | 0 | 10 |

Aciertos por criterio:

| Sistema | edad | diagnostico | hba1c | embarazo | renal | insulina | otro_estudio |
|---|---|---|---|---|---|---|---|
| Palabras clave | 20 | 3 | 16 | 22 | 27 | 1 | 2 |
| Palabras clave con negación | 20 | 3 | 16 | 22 | 27 | 7 | 11 |
| Asistente | 30 | 29 | 29 | 30 | 30 | 30 | 29 |

Errores del asistente: 3

- NOTA-965 · hba1c: esperado no_cumple, obtenido sin_info (solo hay un resultado anterior). Cita: «Glicosilada de mayo había sido 8,9%». Resultado: no_candidato → revisar
- NOTA-971 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «DM2 ~12 años.». Resultado: no_candidato → no_candidato
- NOTA-988 · otro_estudio: esperado cumple, obtenido sin_info (la nota se contradice sobre otro estudio). Cita: «Última densitometría la tiene el equipo del estudio.». Resultado: no_candidato → revisar
