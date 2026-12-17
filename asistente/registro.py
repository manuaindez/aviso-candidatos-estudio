"""Registro de lo que hizo el médico con cada aviso. Solo agrega líneas; nunca modifica las anteriores."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ACCIONES = ("visto", "acepta_evaluar", "descarta")


def registrar(archivo, paciente, medico, accion, ahora=None):
    if accion not in ACCIONES:
        raise ValueError(f"acción no válida: {accion}")
    if not re.fullmatch(r"PAC-\d{3}", paciente) or not re.fullmatch(r"MED-\d{2}", medico):
        raise ValueError("use los códigos PAC-### y MED-##, sin datos personales")
    fila = {"fecha": (ahora or datetime.now(timezone.utc)).isoformat(timespec="seconds"), "paciente_id": paciente, "medico_id": medico, "accion": accion}
    Path(archivo).parent.mkdir(parents=True, exist_ok=True)
    with open(archivo, "a", encoding="utf-8") as f:
        f.write(json.dumps(fila, ensure_ascii=False) + "\n")
    return fila
