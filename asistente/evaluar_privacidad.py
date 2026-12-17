"""Uso: python3 -m asistente.evaluar_privacidad [carpeta]. Mide qué datos personales quedan visibles y qué texto útil se pierde."""
from collections import Counter
from pathlib import Path
import re
import sys
from .flujo import leer_csv
from .privacidad import anonimizar
from .texto import plano

CARPETA = Path(__file__).resolve().parent.parent / "evaluacion/privacidad_reserva"


def visible(valor, tipo, anonima):
    """«no», «parte» o «completo». En nombres y direcciones mira cada palabra; en números, grupos de 4 o más dígitos."""
    if valor in anonima:
        return "completo"
    if tipo in ("rut", "telefono"):
        trozos = re.findall(r"\d{4,}|\d{3}", valor)
        quedan = [t for t in trozos if re.search(r"(?<!\d)" + t + r"(?!\d)", anonima)]
    else:
        trozos = [w for w in re.findall(r"\w{3,}", plano(valor)) if w not in ("del", "las", "los", "calle", "pasaje", "sector", "depto", "com", "correo", "org", "example")]
        quedan = [t for t in trozos if re.search(r"\b" + re.escape(t) + r"\b", plano(anonima))]
    return "parte" if quedan else "no"


def medir(carpeta=CARPETA, ocultar=anonimizar):
    """La carpeta trae textos.csv, datos.csv y utiles.csv, o notas.csv y datos_personales.csv (sin fragmentos útiles)."""
    notas = (carpeta / "notas.csv").exists()
    clave = "nota_id" if notas else "texto_id"
    textos = {f[clave]: ocultar(f["texto"])[0] for f in leer_csv(carpeta / ("notas.csv" if notas else "textos.csv"))}
    cuenta, quedan = Counter(), []
    for d in leer_csv(carpeta / ("datos_personales.csv" if notas else "datos.csv")):
        v = visible(d["valor"], d["tipo"], textos[d[clave]])
        cuenta[d["tipo"], v] += 1
        if v != "no":
            quedan.append((d[clave], d["tipo"], v, d["valor"]))
    utiles = [] if notas else leer_csv(carpeta / "utiles.csv")
    perdidos = [(u["texto_id"], u["valor"]) for u in utiles if u["valor"] not in textos[u["texto_id"]]]
    return cuenta, quedan, perdidos, len(utiles)


def informe(resultado):
    cuenta, quedan, perdidos, utiles = resultado
    lineas = ["| Tipo | Datos | Ocultos | Visible una parte | Visible completo |", "|---|---|---|---|---|"]
    tipos = sorted({t for t, _ in cuenta})
    for t in tipos + ["Total"]:
        n = [sum(v for (a, b), v in cuenta.items() if b == e and t in (a, "Total")) for e in ("no", "parte", "completo")]
        lineas.append(f"| {t} | {sum(n)} | {n[0]} | {n[1]} | {n[2]} |")
    return "\n".join(lineas) + (f"\n\nFragmentos clínicos útiles conservados: {utiles - len(perdidos)} de {utiles}." if utiles else "")


if __name__ == "__main__":
    print(informe(medir(Path(sys.argv[1]) if len(sys.argv) > 1 else CARPETA)))
