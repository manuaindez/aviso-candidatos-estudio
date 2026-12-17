# Evaluación: reserva_2

| Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |
|---|---|---|---|---|---|
| Palabras clave | 12/30 | 9 | 0/10 | 0 | 1 |
| Palabras clave con negación | 15/30 | 9 | 0/10 | 0 | 4 |
| Asistente | 21/30 | 0 | 3/10 | 0 | 17 |

Aciertos por criterio:

| Sistema | edad | diagnostico | hba1c | embarazo | renal | insulina | otro_estudio |
|---|---|---|---|---|---|---|---|
| Palabras clave | 23 | 4 | 14 | 26 | 2 | 2 | 2 |
| Palabras clave con negación | 23 | 4 | 14 | 26 | 2 | 10 | 4 |
| Asistente | 29 | 25 | 29 | 29 | 26 | 29 | 21 |

Errores del asistente: 22

- NOTA-931 · hba1c: esperado cumple, obtenido sin_info (no hay resultado de HbA1c). Cita: «». Resultado: revisar → revisar
- NOTA-931 · insulina: esperado sin_info, obtenido no_cumple (no usa insulina). Cita: «Asegura que insulina no se pone.». Resultado: revisar → revisar
- NOTA-933 · otro_estudio: esperado cumple, obtenido sin_info (no informa otros estudios). Cita: «». Resultado: no_candidato → revisar
- NOTA-935 · otro_estudio: esperado no_cumple, obtenido sin_info (mención de un estudio sin detalle). Cita: «De ensayos clínicos, nada.». Resultado: candidato → revisar
- NOTA-936 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «Nefropatía diabética, DM2 del año 98.». Resultado: no_candidato → no_candidato
- NOTA-937 · otro_estudio: esperado no_cumple, obtenido sin_info (no informa otros estudios). Cita: «». Resultado: revisar → revisar
- NOTA-939 · embarazo: esperado no_cumple, obtenido sin_info (no se informa embarazo). Cita: «». Resultado: candidato → revisar
- NOTA-941 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «Es diabética tipo 2 desde los 39.». Resultado: revisar → revisar
- NOTA-942 · otro_estudio: esperado no_cumple, obtenido sin_info (no informa otros estudios). Cita: «». Resultado: candidato → revisar
- NOTA-944 · diagnostico: esperado no_cumple, obtenido cumple (fecha de diagnóstico). Cita: «Antecedente de prediabetes desde 2020, ambos padres con DM2.». Resultado: no_candidato → no_candidato
- NOTA-944 · otro_estudio: esperado no_cumple, obtenido sin_info (no informa otros estudios). Cita: «». Resultado: no_candidato → no_candidato
- NOTA-945 · renal: esperado no_cumple, obtenido sin_info (la nota se contradice). Cita: «Aprovecho de ver su DM2: dg 2014, A1c 8,1 % y TFG 95 en exámenes del 4 de este mes.». Resultado: revisar → revisar
- NOTA-946 · renal: esperado no_cumple, obtenido sin_info (no hay VFG ni etapa renal). Cita: «». Resultado: candidato → revisar
- NOTA-949 · renal: esperado no_cumple, obtenido sin_info (la nota se contradice). Cita: «TFG 51». Resultado: candidato → revisar
- NOTA-949 · otro_estudio: esperado no_cumple, obtenido sin_info (no informa otros estudios). Cita: «». Resultado: candidato → revisar
- NOTA-951 · otro_estudio: esperado no_cumple, obtenido sin_info (mención de un estudio sin detalle). Cita: «la metieron a un ensayo clínico por cáncer de mama y quiere saber si tiene que hacerse examen genético.». Resultado: candidato → revisar
- NOTA-955 · otro_estudio: esperado cumple, obtenido sin_info (no informa otros estudios). Cita: «». Resultado: no_candidato → revisar
- NOTA-958 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «Hombre, 72 años, DM2 e HTA desde los noventa.». Resultado: no_candidato → no_candidato
- NOTA-958 · otro_estudio: esperado no_cumple, obtenido sin_info (no informa otros estudios). Cita: «». Resultado: no_candidato → no_candidato
- NOTA-959 · edad: esperado cumple, obtenido sin_info (no aparece la edad). Cita: «». Resultado: candidato → revisar
- NOTA-959 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «Tiene 62 y es diabético tipo 2 desde los 51.». Resultado: candidato → revisar
- NOTA-959 · renal: esperado no_cumple, obtenido sin_info (la nota se contradice). Cita: «Le llegó HbA1c 9,0 % y TFG 91, tomadas el 12 de noviembre.». Resultado: candidato → revisar
