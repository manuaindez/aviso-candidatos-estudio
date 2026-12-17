"""Frases sueltas por criterio. «+» cumple, «-» no cumple, «?» sin información."""
import unittest
from asistente.extraccion import REGLAS, Nota
from asistente.privacidad import anonimizar, fugas

SIGNO = {"+": "cumple", "-": "no_cumple", "?": "sin_info", "x": "no_aplica"}
FRASES = {
    "edad": [
        ('+', 'Cumplió 40 el miércoles pasado.'),
        ('+', 'Tiene 62 y es diabético tipo 2.'), ('?', 'Sobrino de 45 años la trae.'),
        ("+", "Paciente de 40 años."), ("+", "Mujer, 75 años."), ("-", "Hombre de 76 años."), ("+", "Varón de cincuenta y ocho años con DM2."),
        ("+", "Pcte. masc. 63a, DM2."), ("?", "DM2 hace 12 años, HTA."), ("+", "Su madre de 82 años la acompaña. Paciente de 55 años."),
        ("-", "FN 03/05/1990. DM2."), ("+", "Edad: 61. DM2."), ("?", "Mujer de 58 años. Hombre de 72 años según ficha."),
        ("+", "DM2 diagnosticada a los 35 años. Hoy tiene 52 años."), ("+", "59 años, DM2 de 10 años de evolución."),
    ],
    "diagnostico": [
        ("+", "DM2 x 8 años."), ("+", "Madre DM2. Paciente con DM2 desde 2016."),
        ('+', 'Mujer de 46 años, diabética tipo 2 desde los 39.'), ('+', 'DM2 del año 98.'), ('+', 'DM2 e HTA desde los noventa.'), ('?', 'Ambos padres con DM2 desde 2001.'), ('+', 'Paciente de 60 años. DM2 diagnosticada a los 45.'), ('?', 'Paciente de 60 años. HTA a los 45, DM2.'), ('+', 'DM2 desde el 2016.'), ('?', 'Hombre 46 años, DM2 desde los 45.'),
        ("+", "DM 2 dg 2015."), ("+", "DM2 hace 8 años."), ("-", "DM2 diagnosticada hace 5 meses."), ("?", "DM2 en control."), ("-", "DM1 desde 2001."),
        ("-", "Diabetes tipo LADA desde 2016."), ("+", "Diabetes gestacional en 2008. DM2 desde 2012."), ("?", "DM2 diagnosticada en 2025."),
        ("+", "Hace 3 años se diagnostica DM tipo 2."), ("?", "DM2, HTA desde 2010."), ("+", "DM2 (2014), HTA (2019)."), ("-", "Debut de DM2 en julio 2026."),
        ("?", "Diabetes desde 2012."), ("+", "Se descarta diabetes tipo 1. DM2 desde 2017."), ("-", "Prediabetes desde 2018."), ("+", "DM2 dg. nov/2025."),
        ("-", "DM2 dg 02/2026."), ("+", "Diabetes mellitus tipo II de 15 años de evolución."), ("?", "DM2 dg diciembre 2025."), ("-", "DM2 hace menos de un año."),
        ("+", "Diabetes mellitus tipo 2. Diagnóstico en 2013."), ("+", "Diabético tipo 2 desde hace más de 10 años."),
    ],
    "hba1c": [
        ('+', 'Glicosilada 8,7 %, había estado en 7,1 el año pasado.'),
        ("+", "En julio llegó con HbA1c 10,8; hoy 9,1."), ("-", "HbA1c 8,0 en mayo; ahora 11,2."),
        ('+', 'Glico 8,7 (2/12), LDL 90.'), ('+', 'HbA1c 9,0 % y TFG 91, tomadas el 12 de noviembre.'), ('+', 'HbA1c 8,0 % (30/11), TFG 111.'), ('-', 'HbA1c 8,8 (10/08) y 7,0 (20/11).'), ('+', 'HbA1c 8,6 el 4 de este mes.'),
        ("+", "HbA1c 10.0%."), ("-", "HbA1c 10,1%."), ("-", "A1c 7.4 %."), ("+", "Hemoglobina glicosilada (HbA1c) de 8%."), ("?", "Meta HbA1c < 7%."),
        ("+", "HbA1c bajó de 11,2% a 8,3%."), ("-", "HbA1c 8,9% en marzo, 7,1% en noviembre."), ("+", "HbA1c (10/11/2026): 8,6 %."), ("?", "HbA1c solicitada."),
        ("?", "Glicemia 180 mg/dL."), ("-", "HbA1c previa 8,0%. HbA1c actual 10,6%."), ("+", "HbA1c 7,9%, meta 7%."), ("?", "HbA1c 8,1%. HbA1c 11,4%."),
        ("+", "HbA1c 06/2026: 10,8%; 11/2026: 9,1%."), ("?", "HbA1c de 2023: 8,2%, la actual está pendiente."), ("+", "HbA1c: 9,9 -> 8,8."),
    ],
    "renal": [
        ('-', 'ERC etapa 3b, VFG 38; en la misma muestra la hemoglobina glicosilada fue 8,0%.'),
        ("+", "ERC terminal."), ("+", "VFG bajó de 35 a 28."),
        ('-', 'TFG 51; B12 baja, 170.'), ('-', 'TFG 95 en exámenes del 4 de este mes.'), ('-', 'ERC 3a estable.'), ('+', 'ERC 4 en control.'), ('-', 'HbA1c 9,0 % y TFG 91, tomadas el 12 de noviembre.'), ('+', 'VFG 28 el 12 de noviembre.'),
        ("+", "VFG 29 mL/min."), ("-", "VFGe 30 ml/min/1,73 m2."), ("-", "VFG > 60."), ("?", "Creatinina 1,1 mg/dL."), ("+", "ERC etapa 4."), ("-", "ERC etapa 3b."),
        ("+", "ERC G5 en hemodiálisis."), ("-", "Sin ERC. VFG 95."), ("-", "Filtrado glomerular 71."), ("+", "VFG 27 (antes 38)."), ("-", "No requiere diálisis. VFG 41."),
        ("?", "ERC etapa 2. VFG 22."), ("-", "Creatinina 1,0, VFG (CKD-EPI) 84."), ("+", "TFG <15 ml/min."), ("?", "Padre en diálisis."),
    ],
    "insulina": [
        ('?', 'Se le habló de insulina pero no quiere y no se inicia.'), ('-', 'Tuvo insulina glargina un par de meses en 2022 por una cirugía de vesícula, se suspendió y no la ha vuelto a usar.'), ('?', 'Dice que dejó la NPH "hace tiempo". En receta vigente de farmacia figura NPH 12 UI noche, con retiro en noviembre.'), ('+', 'Metformina 850 / NPH 14-0-8.'), ('-', 'Antes se inyectaba NPH, que se suspendió al entrar a diálisis.'),
        ("-", "Tiene insulina en la casa pero no la usa."), ("+", "No ha dejado la insulina."), ("+", "Su esposo le coloca la insulina NPH 14 U. Metformina."),
        ("+", "No se ha retirado la insulina, metformina igual."), ("-", "Hija insulinodependiente. Metformina."),
        ('+', 'Glargina 14 U/noche, retirada en farmacia el mes pasado.'), ('?', 'Asegura que insulina no se pone. En receta figura glargina 14 U, retirada en farmacia.'), ('-', 'Sobrina usa insulina. Paciente con metformina.'),
        ("-", "No usa insulina."), ("-", "Niega uso de insulina."), ("+", "Usuario de insulina."), ("+", "Insulina NPH 12 UI am y 8 UI pm."), ("+", "Metformina + Tresiba 18 U."),
        ("-", "Se suspendió insulina en 2021. Metformina."), ("-", "Metformina, sitagliptina."), ("?", "Se evaluará iniciar insulina."), ("-", "Metformina. Se evaluará iniciar insulina."),
        ("-", "Resistencia a la insulina. Metformina."), ("-", "Madre usa insulina. Paciente con metformina."), ("+", "Insulinorrequirente desde 2020."),
        ("+", "Suspende NPH y queda con glargina 20 UI."), ("?", "Niega insulina. En receta figura Lantus 14 UI."), ("?", "Control sin cambios."), ("-", "Insulina: no."),
        ("+", "Se inicia insulina basal hoy."), ("-", "Rechaza insulina. Sigue con metformina."), ("+", "Mantiene insulina, no suspender."), ("-", "Nunca ha usado insulina."),
        ("-", "Usó insulina durante hospitalización en 2023; hoy solo metformina."), ("-", "Metformina, semaglutida, sin insulina."),
        ("-", "Insulina no. Metformina."), ("-", "Insulina no usa."), ("-", "Metformina, jamás insulina."), ("+", "Usa Tresiba 22 U. No usa insulina rápida."), ("?", "Insulina según esquema previo de ficha."),
    ],
    "otro_estudio": [
        ('?', 'Estuvo en un estudio de inhaladores, no recuerda cuándo terminó.'), ('-', 'Otros estudios clínicos (-).'), ('-', 'Le ofrecieron entrar a un estudio y lo rechazó, no ha participado en ninguno.'), ('?', 'Amenorrea en estudio.'), ('-', 'No en estudios clínicos.'),
        ("+", "No ha terminado su participación en un ensayo clínico."), ("-", "Sin estudios en curso."),
        ("?", "Prueba la comida todo el día. Se solicita estudio de anemia."), ("+", "Está en un estudio de un fármaco para el asma."),
        ('-', 'De ensayos clínicos, nada.'), ('-', 'No ha sido parte de estudios con medicamentos.'), ('-', 'El 2023 completó un estudio de una crema.'), ('-', 'No ha estado en ensayos.'), ('-', 'Ensayos: nunca.'), ('+', 'Se retiró en septiembre de 2026 del protocolo de un anticuerpo.'), ('-', 'No ha participado en pruebas de medicamentos.'), ('?', 'Su hermana está en un ensayo clínico.'), ('+', 'Recibe las cápsulas del ensayo, partió en septiembre y le quedan dos visitas.'), ('?', 'En estudio por apnea del sueño.'), ('?', 'Estudios universitarios completos.'), ('?', 'Sin estudios de imagen.'), ('-', 'Investigación: nunca reclutado.'), ('?', 'Le interesa entrar a un estudio clínico.'), ('?', 'No se han completado los estudios de anemia.'),
        ("-", "Niega participación en otros estudios."), ("+", "Participa en ensayo clínico de hipertensión."), ("+", "Enrolado en protocolo ABC desde agosto de 2026."),
        ("-", "Terminó un estudio clínico en marzo de 2024."), ("+", "Finalizó estudio clínico hace 2 meses."), ("-", "Finalizó estudio clínico hace 9 meses."),
        ("?", "Participó en un estudio clínico."), ("?", "Se realiza estudio de función renal."), ("?", "Se le ofrece participar en un estudio clínico."),
        ("+", "No participa actualmente en estudios; terminó uno en octubre de 2026."), ("-", "No está en otros estudios clínicos."), ("?", "Paciente estable."),
        ("-", "Sin participación en protocolos de investigación."), ("-", "Participó en un ensayo clínico en 2021."), ("?", "Terminó estudio clínico en junio de 2026."),
        ("-", "Estudios clínicos: no."), ("-", "Ensayos clínicos: nunca ha participado."),
    ],
}
EMBARAZO = [
    ("+", "2", "Mujer de 41 años, cursa 11+3 sem por eco precoz."),
    ("-", "2", "Mujer de 43 años. Subunidad beta cuantitativa: < 1 mUI/mL, se descarta gestación."),  # (signo, sexo, frase)
    ("x", "1", "Hombre de 45 años."), ("x", "2", "Mujer de 51 años."), ("?", "2", "Mujer de 50 años."), ("-", "2", "Mujer de 44 años. BHCG negativa."),
    ("+", "2", "Mujer de 41 años, embarazada de 10 semanas."), ("-", "2", "Mujer de 48 años, menopausia a los 46."), ("?", "2", "Mujer de 42 años usa ACO."),
    ("?", "2", "Mujer de 42 años, atraso menstrual, posible embarazo."), ("-", "2", "Mujer de 43 años, no está embarazada."), ("?", "2", "Mujer de 45 años, dos embarazos previos."),
    ("-", "2", "Mujer de 49 años. Test de embarazo (-)."), ("?", "2", "Mujer de 47 años, perimenopausia."), ("+", "2", "Mujer 40 años, gestación de 8 semanas."),
]
PRIVADOS = [
    ("cédula 5 731 208-9, viuda", ["731", "208-9"]),  # (texto, lo que no puede quedar)
    ("Juan Pérez Soto, 60 años, DM2.", ["Juan", "Pérez", "Soto"]), ("RUT 9.876.543-1. DM2.", ["9.876.543"]), ("Rut: 12345678-0", ["12345678"]), ("RUN 123456780", ["123456780"]),
    ("lo llamo al 5550 8129 (anexo)", ["5550", "8129"]), ("Fono: 955501234.", ["955501234"]), ("Llamar al (56) 9 5550-1234", ["5550-1234"]), ("tel 2 5550 1234", ["5550"]), ("+569 5550 1234", ["5550"]),
    ("mail a.b_c@correo-ficticio.cl", ["a.b_c", "ficticio"]), ("Viene con su hija Carolina.", ["Carolina"]), ("Sra. Elsa del Carmen Rojas M. acude a control.", ["Elsa", "Carmen", "Rojas"]),
    ("Paciente MARIO SOTO VERA, 55 años.", ["MARIO", "SOTO", "VERA"]), ("Dr. Hugo Lagos indica metformina.", ["Hugo", "Lagos"]), ("Don Ernesto refiere mareos. Ernesto no usa insulina.", ["Ernesto"]),
    ("Datos: Nibaldo Arriagada S., nibaldo.arriagada@correo-ficticio.cl.", ["Nibaldo", "Arriagada", "nibaldo"]), ("Atiendo a Eudomilia Quilaqueo por DM2.", ["Eudomilia", "Quilaqueo"]),
    ("Nombre: Yasna Huenchumilla Catrileo. DM2.", ["Yasna", "Huenchumilla", "Catrileo"]),
]
INTACTOS = ["Viene con su hija. Diabética tipo 2. Tiene ERC etapa 3b. Solicito VFG y RAC. Evitar AINE.", "Control ambulatorio. Presión arterial controlada.", "Usa Lantus 20 UI. Metformina 850.", "Diabetes Mellitus Tipo 2 desde Marzo 2019.", "Hospital de Día. Función renal: VFG 55.",
            "HbA1c 8,4 % el 12-11-2026, LDL 100.", "Paciente Hombre de 60 años.", "Tratado entre 2019-2020 con metformina."]


class Frases(unittest.TestCase):
    def test_criterios(self):
        for criterio, casos in FRASES.items():
            for signo, frase in casos:
                with self.subTest(criterio=criterio, frase=frase):
                    self.assertEqual(REGLAS[criterio](Nota(frase)).estado, SIGNO[signo])

    def test_embarazo(self):
        for signo, sexo, frase in EMBARAZO:
            with self.subTest(frase=frase):
                self.assertEqual(REGLAS["embarazo"](Nota(frase, sexo)).estado, SIGNO[signo])

    def test_privacidad(self):
        for texto, secretos in PRIVADOS:
            with self.subTest(texto=texto):
                anonima, ocultos = anonimizar(texto)
                for s in secretos:
                    self.assertNotIn(s, anonima)
                self.assertEqual(fugas(anonima, ocultos), [])

    def test_no_oculta_de_mas(self):
        for t in INTACTOS:
            with self.subTest(texto=t):
                self.assertEqual(anonimizar(t)[0], t)


if __name__ == "__main__":
    unittest.main()
