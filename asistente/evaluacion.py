"""Mide el asistente contra notas etiquetadas y lo compara con las reglas simples."""
from concurrent.futures import ThreadPoolExecutor
from .comparacion import palabras_clave
from .decision import decidir
from .extraccion import CRITERIOS
from .flujo import evaluar_nota, leer_csv


def medir(pares):
    """pares: [(esperado, obtenido)]. Métrica principal: candidatos perdidos (debe ser 0)."""
    n = lambda e, o: sum(1 for a, b in pares if a == e and b == o)
    total = lambda e: sum(1 for a, _ in pares if a == e)
    return {
        "notas": len(pares),
        "aciertos": sum(a == b for a, b in pares),
        "candidatos": total("candidato"),
        "candidatos_perdidos": n("candidato", "no_candidato"),
        "candidatos_encontrados": n("candidato", "candidato"),
        "avisos_equivocados": n("no_candidato", "candidato") + n("revisar", "candidato"),
        "enviados_a_revisar": sum(b == "revisar" for _, b in pares),
    }


def evaluar_notas(filas, modelo=None):
    """Evalúa en orden. Con modelo, la primera va sola (deja lista la caché) y el resto de a cuatro."""
    if modelo is None:
        return [evaluar_nota(f) for f in filas]
    with ThreadPoolExecutor(4) as grupo:
        return [evaluar_nota(f, modelo) for f in filas[:1]] + list(grupo.map(lambda f: evaluar_nota(f, modelo), filas[1:]))


def evaluar(notas, etiquetas, modelo=None):
    esperado = {r["nota_id"]: r for r in leer_csv(etiquetas)}
    filas = [f for f in leer_csv(notas) if f["nota_id"] in esperado]
    sistemas = ("Palabras clave", "Palabras clave con negación", "Asistente")
    informe, errores = {}, []
    salidas = {s["nota_id"]: s for s in evaluar_notas(filas, modelo)}
    for nombre in sistemas:
        simple = nombre != "Asistente"
        pares, por_criterio = [], {c: 0 for c in CRITERIOS}
        for f in filas:
            e = esperado[f["nota_id"]]
            if simple:
                h = palabras_clave(f["texto"], f["sexo_biologico_codigo"], "negación" in nombre)
                estados, resultado = {c: x.estado for c, x in h.items()}, decidir(h)
            else:
                s = salidas[f["nota_id"]]
                estados, resultado = {c: x["estado"] for c, x in s["criterios"].items()}, s["resultado"]
            pares.append((e["resultado"], resultado))
            for c in CRITERIOS:
                por_criterio[c] += estados[c] == e[c]
                if not simple and estados[c] != e[c]:
                    errores.append({"nota_id": f["nota_id"], "criterio": c, "esperado": e[c], "obtenido": estados[c],
                                    "cita": s["criterios"][c]["cita"], "motivo": s["criterios"][c]["motivo"],
                                    "resultado_esperado": e["resultado"], "resultado_obtenido": resultado})
        informe[nombre] = {**medir(pares), "aciertos_por_criterio": por_criterio}
    informe["Asistente"]["alertas"] = [f"{k}: {s['alerta']}" for k, s in salidas.items() if s["alerta"]]
    return informe, errores


def tabla(informe):
    lineas = ["| Sistema | Aciertos | Candidatos perdidos | Candidatos encontrados | Avisos equivocados | A «revisar» |", "|---|---|---|---|---|---|"]
    for s, m in informe.items():
        lineas.append(f"| {s} | {m['aciertos']}/{m['notas']} | {m['candidatos_perdidos']} | {m['candidatos_encontrados']}/{m['candidatos']} | {m['avisos_equivocados']} | {m['enviados_a_revisar']} |")
    return "\n".join(lineas)


def tabla_criterios(informe):
    lineas = ["| Sistema | " + " | ".join(CRITERIOS) + " |", "|---" * (len(CRITERIOS) + 1) + "|"]
    return "\n".join(lineas + [f"| {s} | " + " | ".join(str(m["aciertos_por_criterio"][c]) for c in CRITERIOS) + " |" for s, m in informe.items()])
