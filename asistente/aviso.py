"""Aviso al médico: máximo 60 palabras, solo con el código del paciente."""
from .extraccion import INCLUSION, EXCLUSION, CUMPLE, NO_CUMPLE, NO_APLICA, SIN_INFO

NOMBRES = {"edad": "edad", "diagnostico": "DM2 de 1 año o más", "hba1c": "HbA1c en rango", "embarazo": "embarazo",
           "renal": "falla renal grave", "insulina": "insulina", "otro_estudio": "otro estudio"}
MAXIMO = 60


def redactar(paciente, resultado, hallazgos):
    """Texto del aviso, o cadena vacía si no corresponde avisar (no_candidato)."""
    if resultado == "no_candidato":
        return ""
    lista = lambda cs: ", ".join(NOMBRES[c] for c in cs)
    cumple = [c for c in INCLUSION if hallazgos[c].estado == CUMPLE]
    descartadas = [c for c in EXCLUSION if hallazgos[c].estado in (NO_CUMPLE, NO_APLICA)]
    faltan = [c for c in INCLUSION + EXCLUSION if hallazgos[c].estado == SIN_INFO]
    titulo = "posible candidato" if resultado == "candidato" else "por revisar"
    partes = [f"{paciente}: {titulo} para EST-01."]
    if cumple:
        partes.append(f"Cumple: {lista(cumple)}.")
    if descartadas:
        partes.append(f"Sin exclusión por: {lista(descartadas)}.")
    partes.append(f"Falta verificar: {lista(faltan)}." if faltan else "No faltan criterios.")
    partes.append("Usted decide si evaluarlo.")
    texto = " ".join(partes)
    assert len(texto.split()) <= MAXIMO, "aviso demasiado largo"
    return texto
