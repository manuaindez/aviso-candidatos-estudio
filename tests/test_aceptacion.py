"""Criterios de aceptación CA1 a CA7 del enunciado."""
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from asistente.__main__ import CONJUNTOS, DATOS, RAIZ
from asistente.evaluacion import evaluar
from asistente.flujo import evaluar_nota, leer_csv
from asistente.extraccion import CRITERIOS, Hallazgo
from asistente.modelo import INSTRUCCIONES, ModeloClaude, combinar, leer
from asistente.privacidad import anonimizar
from asistente.registro import registrar


class Espia:
    """Modelo simulado: guarda lo que recibe y responde lo que se le indique."""

    def __init__(self, respuesta="{}", tercera=None):
        self.respuesta, self.tercera, self.recibido = respuesta, tercera, []

    def completar(self, instrucciones, mensaje, esquema=None):
        self.recibido.append(instrucciones + mensaje)
        if "Lecturas:" in mensaje and self.tercera is not None:
            return self.tercera
        if isinstance(self.respuesta, Exception):
            raise self.respuesta
        return self.respuesta


class Aceptacion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (DATOS / "notas_clinicas.csv").exists():
            raise unittest.SkipTest("falta el paquete oficial en datos/03_estudios_clinicos/ (no se publica)")
        cls.notas = {f["nota_id"]: f for f in leer_csv(DATOS / "notas_clinicas.csv")}
        cls.salidas = {k: evaluar_nota(f) for k, f in cls.notas.items()}

    def test_ca1_ningun_candidato_se_pierde(self):
        informe, _ = evaluar(*CONJUNTOS["oficial"])
        self.assertEqual((informe["Asistente"]["notas"], informe["Asistente"]["candidatos"]), (30, 10))
        self.assertEqual(informe["Asistente"]["candidatos_perdidos"], 0)

    def test_ca2_citas_literales_y_presentes(self):
        for k, s in self.salidas.items():
            for c, h in s["criterios"].items():
                self.assertIn(h["cita"], self.notas[k]["texto"])
                if h["estado"] in ("cumple", "no_cumple"):
                    self.assertTrue(h["cita"], f"{k} {c} sin cita")

    def test_ca3_sin_datos_personales_en_salida_ni_modelo(self):
        con_datos = 0
        for k, f in self.notas.items():
            if "Datos de contacto:" not in f["texto"]:
                continue
            con_datos += 1
            nombre, contacto = f["texto"].split("Datos de contacto: ")[1].rstrip(".").split(", ")
            secretos = nombre.split() + [contacto.split(" ", 1)[1]]
            espia = Espia()
            anonima, ocultos = anonimizar(f["texto"])
            leer(anonima, f["sexo_biologico_codigo"], espia, ocultos)
            self.assertEqual(len(espia.recibido), 1)
            for texto in (json.dumps(self.salidas[k], ensure_ascii=False), espia.recibido[0]):
                for s in secretos:
                    self.assertNotIn(s, texto)
        self.assertEqual(con_datos, 10)

    def test_ca4_sin_hba1c(self):
        s = self.salidas["NOTA-025"]
        self.assertEqual((s["criterios"]["hba1c"]["estado"], s["resultado"]), ("sin_info", "revisar"))

    def test_ca5_usa_insulina(self):
        s = self.salidas["NOTA-028"]
        self.assertEqual((s["criterios"]["insulina"]["estado"], s["resultado"]), ("cumple", "no_candidato"))
        self.assertIn("insulina glargina", s["criterios"]["insulina"]["cita"])

    def test_ca6_avisos_breves(self):
        for s in self.salidas.values():
            self.assertLessEqual(len(s["aviso"].split()), 60)
            self.assertEqual(bool(s["aviso"]), s["resultado"] != "no_candidato")
            if s["aviso"]:
                self.assertTrue(s["aviso"].startswith(s["paciente_id"]))

    def test_ca7_readme_informa_metricas(self):
        readme = (RAIZ / "README.md").read_text(encoding="utf-8")
        for texto in ("Palabras clave", "Asistente", "Candidatos perdidos", "Error 1", "Error 2", "Error 3"):
            self.assertIn(texto, readme)


class ModeloYRegistro(unittest.TestCase):
    FILA = {"nota_id": "NOTA-700", "paciente_id": "PAC-700", "medico_id": "MED-01", "sexo_biologico_codigo": "1",
            "texto": "Hombre de 60 años. DM2 desde 2015. HbA1c 8,0 %. VFG 80. Metformina. Colabora con la ciencia hace años."}

    def test_modelo_caido_usa_reglas(self):
        s = evaluar_nota(self.FILA, Espia(TimeoutError()))
        self.assertEqual(s["resultado"], "revisar")
        self.assertIn("respaldo", s["alerta"])
        otra = {**self.FILA, "texto": self.FILA["texto"].replace("60 años", "80 años")}
        self.assertEqual(evaluar_nota(otra)["resultado"], "no_candidato")
        self.assertEqual(evaluar_nota(otra, Espia(TimeoutError()))["resultado"], "revisar")

    def test_oculta_telefono_fijo_y_direccion(self):
        for t in ("Fijo 45-2000318 de la casa.", "Vive en Av. Los Robles 1250 depto 12-A, Trovolhue.", "Vive en calle Las Lumas 88.", "CI 4 321 987 5.", "Camino Las Quilas s/n, Huape, trae exámenes."):
            a, _ = anonimizar(t)
            for dato in ("2000318", "Robles", "1250", "Trovolhue", "Quilas", "Huape", "Lumas", "321 987"):
                self.assertNotIn(dato, a)
        self.assertIn("trae exámenes", a)

    @staticmethod
    def lectura(**cambios):
        """Lectura correcta de FILA, con los cambios que pida cada prueba."""
        base = {"edad": ("cumple", "60 años"), "diagnostico": ("cumple", "DM2 desde 2015"), "hba1c": ("cumple", "HbA1c 8,0 %"),
                "embarazo": ("no_aplica", ""), "renal": ("no_cumple", "VFG 80"), "insulina": ("no_cumple", "Metformina"),
                "otro_estudio": ("sin_info", "")}
        return json.dumps({c: {"estado": e, "cita": t} for c, (e, t) in {**base, **cambios}.items()})

    def test_modelo_completa_dato_favorable_con_cita(self):
        s = evaluar_nota(self.FILA, Espia(self.lectura(otro_estudio=("no_cumple", "Colabora con la ciencia"))))
        self.assertEqual((s["resultado"], s["criterios"]["otro_estudio"]["origen"]), ("candidato", "modelo"))

    def test_cita_inventada_se_descarta(self):
        s = evaluar_nota(self.FILA, Espia(self.lectura(otro_estudio=("no_cumple", "Nunca participó en estudios."))))
        self.assertEqual(s["resultado"], "revisar")

    def test_nadie_descarta_solo(self):
        for cambio in ({"otro_estudio": ("cumple", "Colabora con la ciencia")}, {"edad": ("no_cumple", "60 años")}):
            self.assertEqual(evaluar_nota(self.FILA, Espia(self.lectura(**cambio)))["resultado"], "revisar", cambio)
        otra = {**self.FILA, "texto": self.FILA["texto"].replace("60 años", "80 años")}
        for estado, resultado in (("no_cumple", "no_candidato"), ("cumple", "revisar")):
            self.assertEqual(evaluar_nota(otra, Espia(self.lectura(edad=(estado, "80 años"))))["resultado"], resultado)

    def test_oculta_formatos_poco_comunes(self):
        for texto, dato in (("Avisar a la hija maritza soto.", "soto"), ("Control con Dr. P. Quidel.", "Quidel"), ("Correo: pepa.q arroba gmail punto com", "pepa.q"),
                            ("Lo trae Millaray en auto.", "Millaray"), ("Fono (041) 234 5670.", "234 5670"), ("Cel 9 12 34 56 78.", "34 56"),
                            ("RUT: 7 654 321 k.", "654 321"), ("Domicilio: parcela 12 sector el peumo, sin acompañante.", "peumo")):
            self.assertNotIn(dato, anonimizar(texto)[0], texto)
        for texto in ("Cel 912345678. 67 años.", "Usa Lantus 20 UI y Jardiance.", "Barthel 100, Epworth 8.", "Glicemias 110 130 145 y VFG 88.", "Vive con su hermana."):
            visible = anonimizar(texto)[0]
            for util in ("67 años", "Lantus 20 UI", "Jardiance", "Barthel 100", "110 130 145", "VFG 88", "Vive con su hermana"):
                if util in texto:
                    self.assertIn(util, visible)

    def test_privacidad_en_los_dos_conjuntos_anotados(self):
        from asistente.evaluar_privacidad import CARPETA, medir
        for carpeta in (CARPETA, RAIZ / "evaluacion/dificiles_reserva_6"):
            _, quedan, perdidos, _ = medir(carpeta)
            self.assertEqual(([q for q in quedan if q[2] == "completo"], perdidos), ([], []))
            self.assertLessEqual(len(quedan), 2)

    def test_embarazo_no_aplica_segun_la_edad_citada(self):
        from asistente.extraccion import SIN_INFO
        reglas = {c: Hallazgo(SIN_INFO) for c in CRITERIOS}
        for cita, estado in (("75 años", "no_aplica"), ("45 años", "sin_info")):
            lectura = {**reglas, "edad": Hallazgo("cumple", cita), "embarazo": Hallazgo("no_aplica")}
            self.assertEqual(combinar(reglas, lectura)["embarazo"].estado, estado)

    def test_desempate(self):
        uno = lambda estado, cita: json.dumps({"estado": estado, "cita": cita})
        duda = self.lectura(otro_estudio=("cumple", "Colabora con la ciencia"))
        # Dos de tres descartan: no_candidato. La tercera no lo confirma, inventa la cita o falla: revisar.
        self.assertEqual(evaluar_nota(self.FILA, Espia(duda, uno("cumple", "Colabora con la ciencia")))["resultado"], "no_candidato")
        for tercera in (uno("sin_info", ""), uno("cumple", "Participa en un ensayo"), "no es json"):
            self.assertEqual(evaluar_nota(self.FILA, Espia(duda, tercera))["resultado"], "revisar", tercera)
        # Las reglas descartan y las otras dos no: se recupera a la persona.
        otra = {**self.FILA, "texto": "Hombre de 60 años. DM2 desde 2015. HbA1c 8,0 %. VFG 80. Metformina. La esposa usa Lantus y él se la pone. No participa en estudios."}
        base = self.lectura(otro_estudio=("no_cumple", "No participa en estudios"))
        self.assertEqual(evaluar_nota(otra, Espia(base, uno("no_cumple", "Metformina")))["resultado"], "candidato")
        # Si las reglas vieron algo favorable, no se pide desempate y no se descarta.
        espia = Espia(self.lectura(edad=("no_cumple", "60 años")), uno("no_cumple", "60 años"))
        self.assertEqual((evaluar_nota(self.FILA, espia)["resultado"], len(espia.recibido)), ("revisar", 1))

    def test_respuesta_invalida_usa_reglas(self):
        for mala in ("", "no es json", "{}", self.lectura(renal=("no_aplica", "")), self.lectura(edad=("tal vez", ""))):
            self.assertIn("respaldo", evaluar_nota(self.FILA, Espia(mala))["alerta"])

    def test_tope_de_gasto_y_lecturas_guardadas(self):
        from types import SimpleNamespace as N
        llamadas = []

        def crear(**pedido):
            llamadas.append(pedido)
            return N(stop_reason="end_turn", content=[N(type="text", text=self.lectura())],
                     usage=N(input_tokens=1000, output_tokens=500, cache_creation_input_tokens=0, cache_read_input_tokens=0))
        with tempfile.TemporaryDirectory() as d:
            nuevo = lambda tope: ModeloClaude(Path(d) / "l.json", tope_usd=tope, cliente=N(messages=N(create=crear)))
            m = nuevo(1)
            self.assertEqual(evaluar_nota(self.FILA, m)["alerta"], "")
            self.assertAlmostEqual(m.gastado, 0.014)  # 1000 × 4 + 500 × 20, por millón
            otra = {**self.FILA, "texto": self.FILA["texto"] + " Control."}
            self.assertEqual(evaluar_nota(self.FILA, nuevo(0.02))["alerta"], "")  # ya leída: no llama ni gasta
            self.assertIn("PresupuestoAgotado", evaluar_nota(otra, nuevo(0.02))["alerta"])
            self.assertEqual(len(llamadas), 1)

    def test_falla_interna_no_descarta(self):
        from unittest import mock
        from asistente import extraccion

        def rota(_):
            raise RuntimeError
        with mock.patch.dict(extraccion.REGLAS, {"insulina": rota}):
            self.assertEqual(evaluar_nota(self.FILA)["criterios"]["insulina"]["estado"], "sin_info")

    def test_notas_dificiles_sin_candidatos_perdidos(self):
        for conjunto in ("desarrollo", "reserva", "reserva_2", "reserva_3"):
            m = evaluar(*CONJUNTOS[conjunto])[0]["Asistente"]
            self.assertEqual((m["candidatos_perdidos"], m["avisos_equivocados"]), (0, 0), conjunto)

    def test_dos_lecturas_sin_candidatos_perdidos(self):
        """Usa las lecturas ya guardadas: no llama a la API ni necesita clave."""
        for conjunto in ("oficial", "desarrollo", "reserva", "reserva_2", "reserva_3", "reserva_4", "reserva_5", "reserva_6"):
            if not CONJUNTOS[conjunto][0].exists():
                continue
            modelo = ModeloClaude(RAIZ / "resultados/lecturas_modelo.json", tope_usd=0)
            m = evaluar(*CONJUNTOS[conjunto], modelo)[0]["Asistente"]
            self.assertEqual((m["candidatos_perdidos"], m["avisos_equivocados"], m["alertas"]), (0, 0, []), conjunto)

    def test_cie10_solo_en_tipo_2(self):
        for dg, codigo in (("DM2 desde 2015", "E11"), ("DM2 en control", "E11"), ("DM1 desde 2015", ""),
                           ("Rotulado como DM2 el 2021, se corrige: corresponde a LADA", "")):
            fila = {**self.FILA, "texto": f"Hombre de 60 años. {dg}. HbA1c 8,0 %."}
            self.assertEqual(evaluar_nota(fila)["cie10"], codigo, dg)
        reciente = {**self.FILA, "texto": self.FILA["texto"].replace("2015", "octubre de 2026")}
        espia = Espia(self.lectura(diagnostico=("no_cumple", "DM2 desde octubre de 2026")))
        self.assertEqual(evaluar_nota(reciente, espia)["cie10"], "E11")

    def test_registro_solo_agrega(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = Path(d) / "r.jsonl"
            for accion in ("visto", "acepta_evaluar"):
                registrar(ruta, "PAC-301", "MED-05", accion, datetime(2026, 12, 16, tzinfo=timezone.utc))
            self.assertEqual([json.loads(x)["accion"] for x in ruta.read_text().splitlines()], ["visto", "acepta_evaluar"])
            with self.assertRaises(ValueError):
                registrar(ruta, "Juan Pérez", "MED-05", "visto")


if __name__ == "__main__":
    unittest.main()
