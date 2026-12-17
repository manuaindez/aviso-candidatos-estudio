"""Une los pasos: anonimizar → extraer → (segunda lectura opcional) → verificar citas → decidir → avisar → revisar fugas."""
import csv
import json
from dataclasses import asdict
from .aviso import redactar
from .decision import decidir, verificar_citas
from .extraccion import CRITERIOS, extraer
from .modelo import combinar, desempatar, leer, sin_segunda_lectura
from .privacidad import anonimizar, fugas


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def evaluar_nota(fila, modelo=None):
    anonima, ocultos = anonimizar(fila["texto"])
    hallazgos = extraer(anonima, fila["sexo_biologico_codigo"])
    lectura, alerta = leer(anonima, fila["sexo_biologico_codigo"], modelo, ocultos) if modelo else (None, "")
    tipo_2 = hallazgos["diagnostico"].motivo in ("fecha de diagnóstico", "no dice desde cuándo")
    if lectura:
        # «no_cumple» puede ser otro tipo de diabetes o un diagnóstico reciente: solo se codifica si las reglas leyeron lo mismo.
        leido = lectura["diagnostico"].estado
        tipo_2 = leido == "cumple" or (tipo_2 and leido in ("sin_info", hallazgos["diagnostico"].estado))
        hallazgos = combinar(hallazgos, lectura, lambda c, r, m: desempatar(c, r, m, anonima, fila["sexo_biologico_codigo"], modelo))
    elif modelo:
        hallazgos = sin_segunda_lectura(hallazgos)
    hallazgos = verificar_citas(hallazgos, fila["texto"])
    resultado = decidir(hallazgos)
    salida = {
        "nota_id": fila["nota_id"], "paciente_id": fila["paciente_id"], "medico_id": fila["medico_id"],
        "resultado": resultado,
        "cie10": "E11" if tipo_2 else "",
        "criterios": {c: asdict(hallazgos[c]) for c in CRITERIOS},
        "falta": [c for c in CRITERIOS if hallazgos[c].estado == "sin_info"],
        "aviso": redactar(fila["paciente_id"], resultado, hallazgos),
        "datos_ocultados": len(ocultos), "alerta": alerta,
    }
    if fugas(json.dumps(salida, ensure_ascii=False), ocultos):
        raise RuntimeError(f"{fila['nota_id']}: la salida contiene datos personales; no se entrega")
    return salida
