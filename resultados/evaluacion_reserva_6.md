# Evaluación: reserva_6

| Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |
|---|---|---|---|---|---|
| Palabras clave | 12/30 | 10 | 0/10 | 0 | 0 |
| Palabras clave con negación | 10/30 | 9 | 0/10 | 0 | 7 |
| Asistente | 25/30 | 0 | 7/10 | 0 | 11 |

Aciertos por criterio:

| Sistema | edad | diagnostico | hba1c | embarazo | renal | insulina | otro_estudio |
|---|---|---|---|---|---|---|---|
| Palabras clave | 22 | 3 | 26 | 24 | 28 | 1 | 2 |
| Palabras clave con negación | 22 | 3 | 26 | 24 | 28 | 22 | 10 |
| Asistente | 30 | 27 | 29 | 28 | 30 | 28 | 28 |

Errores del asistente: 10

- NOTA-761 · otro_estudio: esperado no_cumple, obtenido sin_info (mención de un estudio sin detalle). Cita: «tras estudio se corrige: diabetes secundaria a pancreatitis crónica.». Resultado: no_candidato → no_candidato
- NOTA-762 · insulina: esperado sin_info, obtenido cumple (usa insulina). Cita: «La paciente dice 'no me inyecto nada', pero la receta vigente emitida por el Cesfam en octubre incluye insulina NPH 12 UI en la mañana.». Resultado: revisar → no_candidato
- NOTA-764 · embarazo: esperado no_cumple, obtenido sin_info (no se informa embarazo). Cita: «». Resultado: candidato → revisar
- NOTA-767 · diagnostico: esperado cumple, obtenido sin_info (la nota se contradice). Cita: «Control DM2, 18 de noviembre 2026.». Resultado: candidato → revisar
- NOTA-773 · otro_estudio: esperado sin_info, obtenido no_cumple (niega participar). Cita: «No se interrogó sobre participación en estudios.». Resultado: no_candidato → no_candidato
- NOTA-780 · hba1c: esperado cumple, obtenido sin_info (no hay resultado de HbA1c). Cita: «». Resultado: candidato → revisar
- NOTA-783 · embarazo: esperado cumple, obtenido sin_info (no se informa embarazo). Cita: «». Resultado: no_candidato → no_candidato
- NOTA-783 · insulina: esperado no_cumple, obtenido cumple (usa insulina). Cita: «Mtf 850 c/12h, s/ insulina.». Resultado: no_candidato → no_candidato
- NOTA-786 · diagnostico: esperado no_cumple, obtenido sin_info (menciona dos tipos de diabetes). Cita: «Diagnóstico actual: diabetes autoinmune del adulto (LADA, anti-GAD positivo) desde 2021». Resultado: no_candidato → revisar
- NOTA-787 · diagnostico: esperado cumple, obtenido sin_info (la nota se contradice). Cita: «Control DM2 12/11/26 Cesfam.». Resultado: revisar → revisar
