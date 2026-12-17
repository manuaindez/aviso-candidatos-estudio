"""Reglas simples de palabras clave contra las que se compara el asistente (R8)."""
import re
from .texto import plano
from .extraccion import SIN_INFO, CUMPLE, NO_CUMPLE, NO_APLICA, Hallazgo


def _num(patron, p):
    m = re.search(patron, p)
    return float(m[1].replace(",", ".")) if m else None


def palabras_clave(texto, sexo="", con_negacion=False):
    """Busca palabras sueltas. Con `con_negacion` reconoce además «sin insulina», «no participa» y «embarazo negativo»."""
    p = plano(texto)
    e = {}
    v = _num(r"(\d+) anos", p)
    e["edad"] = SIN_INFO if v is None else CUMPLE if 40 <= v <= 75 else NO_CUMPLE
    anio = re.search(r"tipo 2[^.]*?((?:19|20)\d\d)", p)
    e["diagnostico"] = NO_CUMPLE if "tipo 1" in p else SIN_INFO if not anio else CUMPLE if int(anio[1]) < 2026 else NO_CUMPLE
    h = _num(r"hba1c\D{0,5}(\d+(?:[.,]\d+)?)", p)
    e["hba1c"] = SIN_INFO if h is None else CUMPLE if 7.5 <= h <= 10 else NO_CUMPLE
    f = _num(r"vfg\D{0,12}(\d+)", p)
    e["renal"] = SIN_INFO if f is None else CUMPLE if f < 30 else NO_CUMPLE
    if sexo == "1" or (v or 0) > 50:
        e["embarazo"] = NO_APLICA
    elif con_negacion and "embarazo negativo" in p:
        e["embarazo"] = NO_CUMPLE
    else:
        e["embarazo"] = CUMPLE if "embaraz" in p else SIN_INFO
    if con_negacion and re.search(r"(?:sin|no usa) insulina", p):
        e["insulina"] = NO_CUMPLE
    else:
        e["insulina"] = CUMPLE if "insulina" in p else NO_CUMPLE if "medicamentos" in p else SIN_INFO
    if con_negacion and re.search(r"no participa|termino en", p):
        e["otro_estudio"] = NO_CUMPLE
    else:
        e["otro_estudio"] = CUMPLE if "estudio" in p else SIN_INFO
    return {c: Hallazgo(x) for c, x in e.items()}
