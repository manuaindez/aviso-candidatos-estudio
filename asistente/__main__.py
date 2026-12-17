"""Uso: python3 -m asistente {procesar,evaluar,registrar} (ver README)."""
import argparse
import csv
import json
from pathlib import Path
from .evaluacion import evaluar, evaluar_notas, tabla, tabla_criterios
from .extraccion import CRITERIOS
from .flujo import leer_csv
from .modelo import ModeloClaude, ModeloOllama
from .registro import ACCIONES, registrar

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos" / "03_estudios_clinicos"
CONJUNTOS = {
    "oficial": (DATOS / "notas_clinicas.csv", DATOS / "etiquetas.csv"),
    "desarrollo": (RAIZ / "evaluacion/dificiles_desarrollo/notas.csv", RAIZ / "evaluacion/dificiles_desarrollo/etiquetas.csv"),
    "reserva": (RAIZ / "evaluacion/dificiles_reserva/notas.csv", RAIZ / "evaluacion/dificiles_reserva/etiquetas.csv"),
    "reserva_2": (RAIZ / "evaluacion/dificiles_reserva_2/notas.csv", RAIZ / "evaluacion/dificiles_reserva_2/etiquetas.csv"),
    "reserva_3": (RAIZ / "evaluacion/dificiles_reserva_3/notas.csv", RAIZ / "evaluacion/dificiles_reserva_3/etiquetas.csv"),
    "reserva_4": (RAIZ / "evaluacion/dificiles_reserva_4/notas.csv", RAIZ / "evaluacion/dificiles_reserva_4/etiquetas.csv"),
    "reserva_5": (RAIZ / "evaluacion/dificiles_reserva_5/notas.csv", RAIZ / "evaluacion/dificiles_reserva_5/etiquetas.csv"),
    "reserva_6": (RAIZ / "evaluacion/dificiles_reserva_6/notas.csv", RAIZ / "evaluacion/dificiles_reserva_6/etiquetas.csv"),
}


def main():
    p = argparse.ArgumentParser(prog="asistente", description="Aviso de posibles candidatos al estudio ficticio EST-01")
    p.add_argument("--modelo", help="segundo lector opcional: «claude» (de pago) o el nombre de un modelo local de Ollama")
    p.add_argument("--tope", type=float, default=5.0, help="gasto máximo acumulado en USD con «claude»")
    sub = p.add_subparsers(dest="orden", required=True)
    a = sub.add_parser("procesar", help="evalúa notas y escribe resultados y avisos")
    a.add_argument("--notas", default=CONJUNTOS["oficial"][0])
    a.add_argument("--salida", default=RAIZ / "resultados")
    b = sub.add_parser("evaluar", help="mide contra las etiquetas y compara con palabras clave")
    b.add_argument("--conjunto", choices=CONJUNTOS, default="oficial")
    c = sub.add_parser("registrar", help="registra lo que hizo el médico con un aviso")
    c.add_argument("paciente")
    c.add_argument("medico")
    c.add_argument("accion", choices=ACCIONES)
    c.add_argument("--archivo", default=RAIZ / "resultados/registro_medico.jsonl")
    o = p.parse_args()
    de_pago = o.modelo == "claude"
    modelo = ModeloClaude(RAIZ / "resultados/lecturas_modelo.json", tope_usd=o.tope) if de_pago else ModeloOllama(o.modelo) if o.modelo else None
    gasto_previo = modelo.gastado if de_pago else 0

    if o.orden == "registrar":
        print(json.dumps(registrar(o.archivo, o.paciente, o.medico, o.accion), ensure_ascii=False))
    elif o.orden == "procesar":
        salidas = evaluar_notas(leer_csv(o.notas), modelo)
        carpeta = Path(o.salida)
        carpeta.mkdir(parents=True, exist_ok=True)
        with open(carpeta / "detalle.jsonl", "w", encoding="utf-8") as f:
            f.writelines(json.dumps(s, ensure_ascii=False) + "\n" for s in salidas)
        with open(carpeta / "resumen.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["nota_id", "paciente_id", "medico_id", "resultado", *CRITERIOS, "falta", "aviso"])
            for s in salidas:
                w.writerow([s["nota_id"], s["paciente_id"], s["medico_id"], s["resultado"], *(s["criterios"][c]["estado"] for c in CRITERIOS), " ".join(s["falta"]), s["aviso"]])
        cuenta = {r: sum(s["resultado"] == r for s in salidas) for r in ("candidato", "revisar", "no_candidato")}
        print(f"{len(salidas)} notas: {cuenta}. Archivos en {carpeta}")
        for s in salidas:
            if s["alerta"]:
                print(f"ATENCIÓN {s['nota_id']}: {s['alerta']}")
    else:
        informe, errores = evaluar(*CONJUNTOS[o.conjunto], modelo)
        texto = f"# Evaluación: {o.conjunto}\n\n{tabla(informe)}\n\nAciertos por criterio:\n\n{tabla_criterios(informe)}\n\nErrores del asistente: {len(errores)}\n\n"
        texto += "\n".join(f"- {e['nota_id']} · {e['criterio']}: esperado {e['esperado']}, obtenido {e['obtenido']} ({e['motivo']}). Cita: «{e['cita']}». Resultado: {e['resultado_esperado']} → {e['resultado_obtenido']}" for e in errores)
        texto += "".join(f"\n- ATENCIÓN {a}" for a in informe["Asistente"]["alertas"])
        (RAIZ / "resultados").mkdir(exist_ok=True)
        (RAIZ / f"resultados/evaluacion_{o.conjunto}{'_con_modelo' if modelo else ''}.md").write_text(texto.rstrip() + "\n", encoding="utf-8")
        print(texto)
    if de_pago:
        n = len(modelo.lecturas)
        print(f"\nGasto: USD {modelo.gastado - gasto_previo:.4f} en esta corrida, {modelo.gastado:.4f} en total, {modelo.gastado / max(n, 1):.4f} por lectura ({n} lecturas).")


if __name__ == "__main__":
    main()
