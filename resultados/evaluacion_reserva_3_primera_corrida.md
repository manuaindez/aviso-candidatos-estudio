# Evaluación: reserva_3

| Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |
|---|---|---|---|---|---|
| Palabras clave | 13/30 | 10 | 0/10 | 0 | 1 |
| Palabras clave con negación | 12/30 | 10 | 0/10 | 0 | 2 |
| Asistente | 19/30 | 2 | 4/10 | 2 | 13 |

Aciertos por criterio:

| Sistema | edad | diagnostico | hba1c | embarazo | renal | insulina | otro_estudio |
|---|---|---|---|---|---|---|---|
| Palabras clave | 20 | 3 | 16 | 22 | 27 | 1 | 2 |
| Palabras clave con negación | 20 | 3 | 16 | 22 | 27 | 7 | 11 |
| Asistente | 29 | 28 | 29 | 29 | 29 | 27 | 25 |

Errores del asistente: 14

- NOTA-962 · diagnostico: esperado cumple, obtenido sin_info (no menciona diabetes). Cita: «». Resultado: no_candidato → no_candidato
- NOTA-963 · otro_estudio: esperado no_cumple, obtenido sin_info (la nota se contradice sobre otro estudio). Cita: «Amenorrea en estudio.». Resultado: revisar → revisar
- NOTA-965 · hba1c: esperado no_cumple, obtenido sin_info (solo hay un resultado anterior). Cita: «Glicosilada de mayo había sido 8,9%». Resultado: no_candidato → revisar
- NOTA-967 · insulina: esperado no_cumple, obtenido cumple (usa insulina). Cita: «Se le habló de insulina pero por ahora no quiere y no se inicia.». Resultado: candidato → no_candidato
- NOTA-970 · renal: esperado no_cumple, obtenido sin_info (la nota se contradice). Cita: «etapa 3b, estable, VFG 38 en los exámenes del 20 de noviembre». Resultado: candidato → revisar
- NOTA-971 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «DM2 ~12 años.». Resultado: no_candidato → no_candidato
- NOTA-974 · insulina: esperado no_cumple, obtenido cumple (usa insulina). Cita: «Tuvo insulina glargina un par de meses en 2022 por una cirugía de vesícula, se suspendió y no la ha vuelto a usar.». Resultado: candidato → no_candidato
- NOTA-976 · otro_estudio: esperado sin_info, obtenido no_cumple (niega participar). Cita: «Cuenta que "estuvo en un estudio de unos inhaladores" en el hospital, no recuerda cuándo partió ni cuándo terminó y no trae papeles.». Resultado: revisar → candidato
- NOTA-977 · embarazo: esperado cumple, obtenido sin_info (no se informa embarazo). Cita: «». Resultado: no_candidato → revisar
- NOTA-980 · insulina: esperado sin_info, obtenido no_cumple (insulina suspendida). Cita: «Dice que dejó la NPH "hace tiempo" porque le bajaba mucho el azúcar.». Resultado: revisar → candidato
- NOTA-982 · otro_estudio: esperado no_cumple, obtenido sin_info (participación sin confirmar). Cita: «En 2024 le ofrecieron entrar a un estudio de nefroprotección y lo rechazó, no ha participado en ninguno.». Resultado: candidato → revisar
- NOTA-986 · edad: esperado cumple, obtenido sin_info (no aparece la edad). Cita: «». Resultado: candidato → revisar
- NOTA-988 · otro_estudio: esperado cumple, obtenido sin_info (la nota se contradice sobre otro estudio). Cita: «Última densitometría la tiene el equipo del estudio.». Resultado: no_candidato → revisar
- NOTA-989 · otro_estudio: esperado no_cumple, obtenido sin_info (mención de un estudio sin detalle). Cita: «Otros estudios clínicos (-).». Resultado: candidato → revisar
