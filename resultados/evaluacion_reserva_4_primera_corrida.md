# Evaluación: reserva_4

| Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |
|---|---|---|---|---|---|
| Palabras clave | 12/30 | 9 | 0/10 | 0 | 3 |
| Palabras clave con negación | 9/30 | 9 | 0/10 | 0 | 8 |
| Asistente | 16/30 | 3 | 0/10 | 0 | 15 |

Aciertos por criterio:

| Sistema | edad | diagnostico | hba1c | embarazo | renal | insulina | otro_estudio |
|---|---|---|---|---|---|---|---|
| Palabras clave | 18 | 4 | 16 | 23 | 24 | 1 | 3 |
| Palabras clave con negación | 18 | 4 | 16 | 23 | 24 | 7 | 13 |
| Asistente | 27 | 23 | 26 | 28 | 29 | 24 | 28 |

Errores del asistente: 25

- NOTA-702 · insulina: esperado no_cumple, obtenido sin_info (no informa medicamentos ni insulina). Cita: «». Resultado: candidato → revisar
- NOTA-704 · edad: esperado cumple, obtenido sin_info (la nota da edades distintas). Cita: «pcte 58a dm2 x 16 años, obeso, sahos con cpap.». Resultado: no_candidato → revisar
- NOTA-704 · insulina: esperado cumple, obtenido sin_info (la nota se contradice sobre la insulina). Cita: «dice q 'no usa insulina, solo la lapicera de la noche' -> reviso la caja: Toujeo 28 U al acostarse, la usa todos los dias desde 2024.». Resultado: no_candidato → revisar
- NOTA-705 · embarazo: esperado no_cumple, obtenido cumple (). Cita: «Tuvo diabetes gestacional en el embarazo de 2016, tratada con insulina NPH que se suspendió al parto y no volvió a usar». Resultado: candidato → no_candidato
- NOTA-707 · insulina: esperado no_cumple, obtenido cumple (usa insulina). Cita: «La señora usa Lantus y él se la administra a ella». Resultado: candidato → no_candidato
- NOTA-707 · otro_estudio: esperado no_cumple, obtenido sin_info (participación sin confirmar). Cita: «Se le ofreció un ensayo de un fármaco renal en octubre y no aceptó, no está en ningún otro.». Resultado: candidato → no_candidato
- NOTA-710 · edad: esperado cumple, obtenido sin_info (no aparece la edad). Cita: «». Resultado: candidato → revisar
- NOTA-710 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «DM2: se la pesquisaron en el preoperatorio de esa cirugía.». Resultado: candidato → revisar
- NOTA-712 · insulina: esperado sin_info, obtenido cumple (usa insulina). Cita: «Receta vigente emitida 20/10/2026: metformina 850 c/12h, NPH 18 UI AM y 8 UI PM, enalapril 10.». Resultado: revisar → no_candidato
- NOTA-713 · hba1c: esperado cumple, obtenido sin_info (la nota se contradice). Cita: «La hemoglobina glicosilada de ella es 6,9 y la de él, tomada la misma semana de noviembre de 2026, 8,1.». Resultado: candidato → revisar
- NOTA-713 · insulina: esperado no_cumple, obtenido sin_info (la nota se contradice sobre la insulina). Cita: «ella también es diabética, usa Tresiba y está en un estudio de la universidad por su retinopatía.». Resultado: candidato → revisar
- NOTA-713 · otro_estudio: esperado no_cumple, obtenido sin_info (la nota se contradice sobre otro estudio). Cita: «ella también es diabética, usa Tresiba y está en un estudio de la universidad por su retinopatía.». Resultado: candidato → revisar
- NOTA-716 · diagnostico: esperado cumple, obtenido sin_info (no dice el tipo de diabetes). Cita: «Dg de diabetes a los 33, catalogada tipo 2 (péptido C alto, ac.». Resultado: candidato → revisar
- NOTA-718 · diagnostico: esperado no_cumple, obtenido sin_info (menciona dos tipos de diabetes). Cita: «Se reetiqueta como LADA y se corrige en la ficha y en GES.». Resultado: no_candidato → revisar
- NOTA-719 · hba1c: esperado sin_info, obtenido no_cumple (<7.5). Cita: «Meta que le fijo: HbA1c < 7,5 %.». Resultado: revisar → no_candidato
- NOTA-720 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «dictado por voz sin corregir: paciente de sesenta y ocho años coma diabética tipo dos conocida desde el dos mil once coma hipertensa coma operada de vesícula punto trae exámenes de la semana pasada hemoglobina glicosilada ocho coma dos por ciento coma creatinina cero coma nueve coma velocidad de filtración sesenta y seis punto toma metformina de mil dos veces al día y losartán de cincuenta punto no usa insulina punto preguntada por estudios clínicos dice que no a ninguno punto se queja de calambres nocturnos coma pido magnesio y be doce punto fecha dos de diciembre dos mil veintiséis». Resultado: candidato → revisar
- NOTA-720 · hba1c: esperado cumple, obtenido sin_info (no hay resultado de HbA1c). Cita: «». Resultado: candidato → revisar
- NOTA-720 · renal: esperado no_cumple, obtenido sin_info (no hay VFG ni etapa renal). Cita: «». Resultado: candidato → revisar
- NOTA-723 · diagnostico: esperado cumple, obtenido sin_info (menciona dos tipos de diabetes). Cita: «Debut hiperglicémico en 2022, se planteó DM1 vs LADA». Resultado: candidato → no_candidato
- NOTA-723 · insulina: esperado no_cumple, obtenido cumple (usa insulina). Cita: «se suspendió toda insulina al alta y no la ha retomado.». Resultado: candidato → no_candidato
- NOTA-726 · edad: esperado cumple, obtenido sin_info (la nota da edades distintas). Cita: «70 años.». Resultado: no_candidato → no_candidato
- NOTA-726 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «Diabetes tipo 2 >25 años, RDNP, amputación ortejo.». Resultado: no_candidato → no_candidato
- NOTA-727 · hba1c: esperado cumple, obtenido sin_info (la nota se contradice). Cita: «Labs: HbA1c 6,4 % / VFG 70 / Col T 180.». Resultado: candidato → revisar
- NOTA-727 · embarazo: esperado no_cumple, obtenido sin_info (no se informa embarazo). Cita: «». Resultado: candidato → revisar
- NOTA-729 · diagnostico: esperado cumple, obtenido sin_info (no dice desde cuándo). Cita: «Pcte de 59 a. con DM 2 desde hace 8 a. IRA prerrenal en abril por gastroenteritis (VFG llegó a 24, requirió 2 sesiones de HD), recuperada ad integrum: VFG 66 en julio y 69 ahora en dic. Hoy no está en diálisis ni tiene ERC avanzada.». Resultado: candidato → revisar
