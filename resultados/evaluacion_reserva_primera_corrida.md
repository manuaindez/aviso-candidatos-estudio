# Evaluación: reserva

| Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |
|---|---|---|---|---|---|
| Palabras clave | 11/30 | 9 | 0/10 | 0 | 2 |
| Palabras clave con negación | 11/30 | 9 | 0/10 | 0 | 4 |
| Asistente | 18/30 | 1 | 5/10 | 0 | 15 |

Aciertos por criterio:

| Sistema | edad | diagnostico | hba1c | embarazo | renal | insulina | otro_estudio |
|---|---|---|---|---|---|---|---|
| Palabras clave | 19 | 2 | 12 | 23 | 26 | 1 | 2 |
| Palabras clave con negación | 19 | 2 | 12 | 23 | 26 | 7 | 12 |
| Asistente | 30 | 28 | 29 | 29 | 27 | 24 | 23 |

Errores del asistente: 20

- NOTA-901 · hba1c: esperado no_cumple, obtenido sin_info (la nota se contradice). Cita: «En junio tenía HbA1c 8,2 %, la de la semana pasada llegó en 10,4 %.». Resultado: no_candidato → revisar
- NOTA-902 · otro_estudio: esperado no_cumple, obtenido sin_info (mención de un estudio sin detalle). Cita: «Consultada por ensayos clínicos: nunca ha participado.». Resultado: candidato → revisar
- NOTA-904 · insulina: esperado cumple, obtenido sin_info (la nota se contradice sobre la insulina). Cita: «Trae caja con: Tresiba 22 U al acostarse, metformina 850 x 2, levotiroxina 75, enalapril 10 x 2.». Resultado: no_candidato → revisar
- NOTA-905 · embarazo: esperado no_cumple, obtenido sin_info (no se informa embarazo). Cita: «». Resultado: candidato → no_candidato
- NOTA-905 · insulina: esperado no_cumple, obtenido cumple (usa insulina). Cita: «Insulina no.». Resultado: candidato → no_candidato
- NOTA-905 · otro_estudio: esperado no_cumple, obtenido sin_info (mención de un estudio sin detalle). Cita: «Estudios clínicos: no.». Resultado: candidato → no_candidato
- NOTA-907 · otro_estudio: esperado no_cumple, obtenido sin_info (no informa otros estudios). Cita: «». Resultado: no_candidato → no_candidato
- NOTA-909 · diagnostico: esperado no_cumple, obtenido sin_info (menciona dos tipos de diabetes). Cita: «Lo mandan rotulado como DM2 el 2021, pero anti-GAD fuertemente positivo y péptido C bajo: se corrige el diagnóstico, corresponde a LADA.». Resultado: no_candidato → revisar
- NOTA-910 · renal: esperado no_cumple, obtenido sin_info (no hay VFG ni etapa renal). Cita: «». Resultado: revisar → revisar
- NOTA-910 · otro_estudio: esperado no_cumple, obtenido sin_info (participación sin confirmar). Cita: «Sobre estudios clínicos, dice que nunca lo han invitado a alguno.». Resultado: revisar → revisar
- NOTA-911 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «66 a. DM2 + HTA de más de 20 años de evolución.». Resultado: no_candidato → no_candidato
- NOTA-912 · insulina: esperado no_cumple, obtenido sin_info (no queda claro quién usa insulina). Cita: «Cuida a su mamá, que es diabética y está con insulina NPH dos veces al día, por lo que conoce bien la técnica de HGT.». Resultado: candidato → revisar
- NOTA-913 · otro_estudio: esperado cumple, obtenido sin_info (participó, sin fecha). Cita: «Comenta que estuvo en un ensayo clínico de un inhalador para EPOC en otro hospital». Resultado: no_candidato → revisar
- NOTA-914 · insulina: esperado no_cumple, obtenido cumple (usa insulina). Cita: «Con metformina 1000 x 2 como único fármaco, jamás insulina.». Resultado: revisar → no_candidato
- NOTA-916 · otro_estudio: esperado no_cumple, obtenido sin_info (participación sin confirmar). Cita: «No ingresó a ningún estudio clínico.». Resultado: no_candidato → no_candidato
- NOTA-920 · otro_estudio: esperado no_cumple, obtenido sin_info (mención de un estudio sin detalle). Cita: «Estudios clínicos: niega.». Resultado: no_candidato → no_candidato
- NOTA-921 · insulina: esperado no_cumple, obtenido cumple (usa insulina). Cita: «Insulina no usa.». Resultado: revisar → no_candidato
- NOTA-922 · renal: esperado no_cumple, obtenido sin_info (la nota se contradice). Cita: «En abril de 2026 hospitalizado por diarrea y deshidratación con falla renal aguda, VFGe llegó a 27». Resultado: candidato → revisar
- NOTA-924 · insulina: esperado no_cumple, obtenido sin_info (la nota se contradice sobre la insulina). Cita: «Insulina propiamente tal, nunca.». Resultado: candidato → revisar
- NOTA-929 · renal: esperado cumple, obtenido sin_info (la nota se contradice). Cita: «La función renal sigue cayendo: VFGe 41 en mayo/2026, 28 en el examen del 1/12/2026, RAC 1.900.». Resultado: no_candidato → revisar
