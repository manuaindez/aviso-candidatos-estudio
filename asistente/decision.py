"""Decide con reglas explícitas. El modelo de lenguaje nunca decide."""
from .extraccion import INCLUSION, EXCLUSION, CUMPLE, NO_CUMPLE, SIN_INFO, Hallazgo
from .texto import MASCARA


def verificar_citas(hallazgos, original):
    """Toda cita debe estar literalmente en la nota original. Si no está, el criterio pierde su respaldo."""
    salida = {}
    for c, h in hallazgos.items():
        valida = not h.cita or (h.cita in original and not MASCARA.search(h.cita))
        sin_respaldo = h.estado in (CUMPLE, NO_CUMPLE) and not h.cita
        salida[c] = h if valida and not sin_respaldo else Hallazgo(SIN_INFO, "", "sin cita verificable", h.origen)
    return salida


def decidir(hallazgos):
    e = {c: h.estado for c, h in hallazgos.items()}
    if any(e[c] == NO_CUMPLE for c in INCLUSION) or any(e[c] == CUMPLE for c in EXCLUSION):
        return "no_candidato"
    return "revisar" if SIN_INFO in e.values() else "candidato"
