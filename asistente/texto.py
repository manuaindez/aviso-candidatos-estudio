"""Utilidades de texto. `plano` conserva el largo, así los índices sirven para citar el original."""
import re
from datetime import date, timedelta

_TILDES = str.maketrans("áéíóúüÁÉÍÓÚÜñÑ", "aeiouuAEIOUUnN")
MASCARA = re.compile(r"\[(?:NOMBRE|TELEFONO|CORREO|RUT|DIRECCION)\]")
_ABREVIATURAS = {"dg", "dx", "sr", "sra", "srta", "dr", "dra", "a", "tto", "aprox", "ant", "dig", "nac",
                 "f", "pcte", "pte", "pac", "fono", "tel", "cel", "ult", "creat", "ex", "hosp", "vs", "ej", "diag", "trat"}
_ABREVIATURAS |= {"ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "sept", "oct", "nov", "dic"}


def plano(texto):
    return texto.translate(_TILDES).lower()


def oraciones(texto):
    """Devuelve (inicio, fin) de cada oración, sin cortar en decimales ni abreviaturas."""
    p, partes, ini = plano(texto), [], 0
    for m in re.finditer(r"[.;\n](?=\s|$)", p):
        previa = re.search(r"([a-z]+)$", p[ini:m.start()])
        if m.group() == "." and previa and previa[1] in _ABREVIATURAS and m.end() < len(p):
            continue
        partes.append((ini, m.end()))
        ini = m.end()
    partes.append((ini, len(p)))
    salida = []
    for a, b in partes:
        while a < b and texto[a].isspace():
            a += 1
        while b > a and texto[b - 1].isspace():
            b -= 1
        if a < b:
            salida.append((a, b))
    return salida


def citar(texto, ini, fin):
    """Frase textual que contiene [ini, fin), recortada para no incluir ninguna máscara."""
    for a, b in oraciones(texto):
        if a <= ini < b:
            b = max(b, fin)
            for m in MASCARA.finditer(texto, a, b):
                if m.end() <= ini:
                    a = m.end()
                elif m.start() >= fin:
                    b = m.start()
                    break
            return texto[a:b].strip(" ,;:()")
    return texto[ini:fin]


# --- Fechas: cada expresión se guarda como intervalo (primer día posible, último día posible) ---
_MES = {m: i for i, m in enumerate("ene feb mar abr may jun jul ago sep oct nov dic".split(), 1)}
_RE_MES = (r"(enero|febrero|marzo|abril|mayo|junio|julio|agosto|sep?tiembre|octubre|noviembre|diciembre"
           r"|ene|feb|mar|abr|may|jun|jul|ago|sept?|oct|nov|dic)\b\.?")
_NUM = {"un": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8,
        "nueve": 9, "diez": 10, "once": 11, "doce": 12, "quince": 15, "veinte": 20}
_CANT = r"(\d{1,2}|" + "|".join(sorted(_NUM, key=len, reverse=True)) + r")"


def _fin_mes(a, m):
    return date(a + (m == 12), m % 12 + 1, 1) - timedelta(days=1)


def _anio(s):
    n = int(s)
    return n if n > 99 else (2000 + n if n <= 26 else 1900 + n)


def _restar(d, meses):
    total = d.year * 12 + d.month - 1 - meses
    a, m = divmod(total, 12)
    return date(a, m + 1, min(d.day, _fin_mes(a, m + 1).day))


def fechas(p, base, dia_mes=False):
    """Lista de (inicio, fin, desde, hasta, con_anio) encontradas en el texto plano `p`.

    Con `dia_mes` (exámenes), «30/11» es 30 de noviembre; sin él (diagnósticos), «03/15» es marzo de 2015."""
    hechas, usado = [], [False] * len(p)

    def agregar(m, desde, hasta, con_anio=True):
        if not any(usado[m.start():m.end()]):
            for i in range(m.start(), m.end()):
                usado[i] = True
            hechas.append((m.start(), m.end(), desde, hasta, con_anio))

    for m in re.finditer(r"\b(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4}|\d{2})\b", p):
        try:
            d = date(_anio(m[3]), int(m[2]), int(m[1]))
            agregar(m, d, d)
        except ValueError:
            pass
    for m in re.finditer(r"\b(\d{1,2}) de " + _RE_MES + r",? (?:de |del )?(\d{4})\b", p):
        try:
            d = date(int(m[3]), _MES[m[2][:3]], int(m[1]))
            agregar(m, d, d)
        except ValueError:
            pass
    for m in re.finditer(r"\b(\d{1,2})(?:º|°)? (?:de )?" + _RE_MES + r"(?!\s*(?:de |del |/|-)?\s*\d{4})", p):
        _dia_mes(m, int(m[1]), _MES[m[2][:3]], base, agregar)
    if dia_mes:
        for m in re.finditer(r"(?<![\d/\-.,])(\d{1,2})[/\-](\d{1,2})(?![\d/\-.,]\d|\d)", p):
            _dia_mes(m, int(m[1]), int(m[2]), base, agregar)
    for m in re.finditer(r"\b\d{1,2} de (?:este|el presente) mes\b|\beste mes\b", p):
        agregar(m, base.replace(day=1), base, False)
    for m in re.finditer(r"\b" + _RE_MES + r"[\s/\-]*(?:de |del )?((?:19|20)\d{2}|\d{2}(?![\d.,%]))\b", p):
        a, me = _anio(m[2]), _MES[m[1][:3]]
        agregar(m, date(a, me, 1), _fin_mes(a, me))
    for m in re.finditer(r"\b(0?[1-9]|1[0-2])[/\-]((?:19|20)\d{2}|\d{2})\b(?![/\-%])", p):
        if len(m[2]) == 2 and "/" not in m.group():
            continue
        a, me = _anio(m[2]), int(m[1])
        agregar(m, date(a, me, 1), _fin_mes(a, me))
    for m in re.finditer(r"\b(?:hace|desde hace|lleva)\s+(casi |menos de |cerca de |aprox\w*\.? |unos |unas |mas de |poco mas de |ya )?"
                         + _CANT + r"\s+(anos?|mes(?:es)?|semanas?|dias?)\b", p):
        _relativa(m, m[2], m[3], m[1] or "", base, agregar)
    for m in re.finditer(r"\b" + _CANT + r"\s+(anos?|mes(?:es)?)\s+(?:de\s+)?(?:evolucion|diagnostico|diagnosticad|desde el diagnostico|con (?:la )?(?:dm|diabetes))", p):
        _relativa(m, m[1], m[2], "", base, agregar)
    for m in re.finditer(r"(?<=dm2 x )" + _CANT + r" (anos?)\b|(?<=tipo 2 x )" + _CANT + r" (anos?)\b", p):
        _relativa(m, m[1] or m[3], "anos", "", base, agregar)
    for m in re.finditer(r"\b(?:hace (?:varios |muchos )?anos|hace decadas)\b", p):
        agregar(m, date(1900, 1, 1), _restar(base, 24))
    for m in re.finditer(r"\b(?:hace (?:poco|unos meses|pocos meses|algunos meses|unas semanas|un par de meses)|recien(?:temente)?|de reciente|diagnostico reciente|debut reciente)\b", p):
        agregar(m, _restar(base, 5), base)
    for m in re.finditer(r"\b(?:(?:del|desde el|el|en el) (?:ano )?|ano |')(\d{2})\b(?![/%:]|[.,]\d|\s*(?:%|mg|de|anos|meses|dias|ui|y\b|-))", p):
        a = _anio(m[1])
        if 1950 <= a <= base.year:
            agregar(m, date(a, 1, 1), date(a, 12, 31))
    for m in re.finditer(r"\b(?:desde )?(?:los|la decada (?:de los|del?)) (?:anos )?(sesenta|setenta|ochenta|noventa|(?:19)?[6-9]0|2000)\b(?! anos)", p):
        a = {"sesenta": 1960, "setenta": 1970, "ochenta": 1980, "noventa": 1990}.get(m[1]) or (int(m[1]) if len(m[1]) == 4 else 1900 + int(m[1]))
        agregar(m, date(a, 1, 1), date(a + 9, 12, 31))
    for m in re.finditer(r"(?<![\d.,/+\-])((?:19[4-9]|20[0-2])\d)\b(?!\s*(?:mg|ui|kcal|cal|ml|g\b)|[.,/]\d)", p):
        a = int(m[1])
        agregar(m, date(a, 1, 1), date(a, 12, 31))
    for m in re.finditer(r"\b" + _RE_MES, p):
        me = _MES[m[1][:3]]
        if m[1] in ("mar", "may", "sep", "ago") and not m.group().endswith(".") and not re.search(r"[(/]\s*$", p[:m.start()]):
            continue
        a = base.year if me <= base.month else base.year - 1
        agregar(m, date(a, me, 1), _fin_mes(a, me), False)
    return sorted(hechas)


def _dia_mes(m, dia, mes, base, agregar):
    try:
        d = date(base.year, mes, dia)
        d = d if d <= base + timedelta(days=15) else date(base.year - 1, mes, dia)
    except ValueError:
        return
    agregar(m, d, d, False)


def _relativa(m, cant, unidad, matiz, base, agregar):
    n = _NUM.get(cant) or int(cant)
    if unidad.startswith(("ano", "mes")):
        paso = 12 if unidad.startswith("ano") else 1
        d = _restar(base, n * paso)
        margen = timedelta(days=364 if paso == 12 else 29)
        if matiz.startswith("casi"):
            agregar(m, d + timedelta(days=1), d + timedelta(days=90 if paso == 12 else 15))
            return
    else:
        d = base - timedelta(days=n * (7 if unidad.startswith("sem") else 1))
        margen = timedelta(days=6)
    if matiz.startswith("menos"):
        agregar(m, d + timedelta(days=1), base)
    elif "mas de" in matiz:
        agregar(m, date(1900, 1, 1), d)
    else:
        agregar(m, d - margen, d)


def fecha_nota(p, referencia):
    m = re.search(r"(?:control|atencion|consulta|fecha|evaluacion)[^.;]{0,30}", p)
    if m:
        for _, _, a, b, con in fechas(m.group() + p[m.end():m.end() + 25], referencia):
            if a == b and con and a <= referencia and (referencia - a).days < 400:
                return a
    return referencia
