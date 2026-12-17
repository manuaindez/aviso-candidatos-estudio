"""Extrae cada criterio con reglas. Regla general: si hay duda o contradicción, `sin_info`."""
import re
from dataclasses import dataclass
from datetime import date
from .texto import plano, oraciones, citar, fechas, fecha_nota, _restar

CUMPLE, NO_CUMPLE, SIN_INFO, NO_APLICA = "cumple", "no_cumple", "sin_info", "no_aplica"
INCLUSION = ("edad", "diagnostico", "hba1c")
EXCLUSION = ("embarazo", "renal", "insulina", "otro_estudio")
CRITERIOS = INCLUSION + EXCLUSION
REFERENCIA = date(2026, 12, 16)

FAMILIAR = r"\b(?:madre|padres?|mama|papa|papas|sobrin[oa]s?|cunad[oa]s?|vecin[oa]s?|yerno|nuera|amig[oa]s?|herman[oa]s?|abuel[oa]s?|hij[oa]s?|espos[oa]|marido|conyuge|pareja|ti[oa]s?|prim[oa]s?|familiar(?:es)?|suegr[oa]|niet[oa]s?|ant(?:ecedentes)?\.? fam(?:iliares)?\.?)\b"
ORALES = (r"\b(?:metformina|mtf|glibenclamida|glimepirida|gliclazida|sitagliptina|linagliptina|vildagliptina|saxagliptina|empagliflozina|"
          r"dapagliflozina|canagliflozina|pioglitazona|semaglutida|liraglutida|dulaglutida|tirzepatida|glifage|jardiance|forxiga|ozempic|janumet|xigduo)\b")


@dataclass
class Hallazgo:
    estado: str
    cita: str = ""
    motivo: str = ""
    origen: str = "reglas"


class Nota:
    def __init__(self, texto, sexo="", referencia=REFERENCIA):
        self.texto, self.sexo, self.referencia = texto, str(sexo), referencia
        self.p = plano(texto)
        self.oraciones = oraciones(texto)
        self.fecha = fecha_nota(self.p, referencia)

    def cita(self, a, b):
        return citar(self.texto, a, b)

    def oracion(self, i):
        return next(((a, b) for a, b in self.oraciones if a <= i < b), (0, len(self.p)))

    def clausula(self, i, corte=r"[,:]\s|\s(?:pero|aunque)\s"):
        """Tramo de la oración, entre comas o «pero», que contiene la posición i."""
        ini, fin = self.oracion(i)
        a = ini
        for m in re.finditer(corte, self.p[ini:fin]):
            if ini + m.end() <= i:
                a = ini + m.end()
            elif ini + m.start() >= i:
                return a, ini + m.start()
        return a, fin


def _unir(hallazgos, motivo_vacio):
    """Un solo estado si todos coinciden; `sin_info` si se contradicen."""
    estados = {h.estado for h in hallazgos}
    if not hallazgos:
        return Hallazgo(SIN_INFO, "", motivo_vacio)
    if len(estados) > 1:
        return Hallazgo(SIN_INFO, hallazgos[0].cita, "la nota se contradice")
    return hallazgos[0]


# --- Edad ---
_DEC = {"treinta": 30, "cuarenta": 40, "cincuenta": 50, "sesenta": 60, "setenta": 70, "ochenta": 80, "noventa": 90, "veinte": 20}
_UNI = {"un": 1, "uno": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9}


def edad_anios(n):
    """(edad o None, cita, motivo)"""
    p, vistas = n.p, []
    for m in re.finditer(r"\b(?:naci\w*|fn|f\.? ?(?:de )?nac\w*\.?|fecha (?:de )?nac\w*)\b[:.]?\s*(?:el )?", p):
        for a, b, d, h, _ in fechas(p[m.end():m.end() + 30], n.referencia):
            if a < 4 and d == h and d.year < 2015:
                r = n.referencia
                vistas.append((r.year - d.year - ((r.month, r.day) < (d.month, d.day)), m.start(), m.end() + b))
    patron = (r"\b(\d{1,3}|(?:" + "|".join(_DEC) + r")(?: y (?:" + "|".join(_UNI) + r"))?)\s*(?:anos\b(?: de edad)?|a\b\.?(?!\s*\d)(?=[.,;)\s]|$))")
    for m in re.finditer(patron, p):
        a, _ = n.oracion(m.start())
        antes, despues = p[max(a, m.start() - 28):m.start()], p[m.end():m.end() + 24]
        if re.search(r"(?:hace|desde|durante|por|a los|hasta los|desde los|ultimos|mas de|menos de|lleva|cada|menarquia|menopausia|\d\s*-|\bde \d+ a)\s*(?:unos |casi |aprox\w*\.? )?$", antes):
            continue
        if re.match(r"\s*(?:de (?:evolucion|diagnostic|dm|diabetes|tratamiento|seguimiento|antiguedad)|atras|con (?:la )?diabetes desde|despues)", despues):
            continue
        if re.search(FAMILIAR, antes):
            continue
        s = m[1]
        v = int(s) if s.isdigit() else sum(_DEC.get(w, _UNI.get(w, 0)) for w in s.split())
        if 14 <= v <= 110:
            vistas.append((v, m.start(), m.end()))
    for m in re.finditer(r"\b(?:tiene|cumplio|de|con) (\d{2})(?= el \w+ pasado| y (?:es|tiene|esta|usa)\b|,? (?:diabetic|dm2|hipertens))", p):
        if not re.search(FAMILIAR, p[n.oracion(m.start())[0]:m.start()]):
            vistas.append((int(m[1]), m.start(), m.end()))
    for m in re.finditer(r"\bedad[:\s]+(\d{2,3})\b", p):
        vistas.append((int(m[1]), m.start(), m.end()))
    if not vistas:
        return None, "", "no aparece la edad"
    if max(v[0] for v in vistas) - min(v[0] for v in vistas) > 1:
        return None, n.cita(*vistas[0][1:]), "la nota da edades distintas"
    return vistas[0][0], n.cita(*vistas[0][1:]), ""


def edad(n):
    v, cita, motivo = edad_anios(n)
    if v is None:
        return Hallazgo(SIN_INFO, cita, motivo)
    return Hallazgo(CUMPLE if 40 <= v <= 75 else NO_CUMPLE, cita, f"{v} años")


# --- Diagnóstico ---
_T2 = r"\b(?:dm ?-?(?:tipo ?)?(?:2|ii)\b|dm ?t2\b|t2dm\b|(?:diabetes|diabetic[oa])(?: mellitus| mielitus)?,? ?(?:\(?dm\)? )?(?:tipo )?(?:2|ii|dos)\b)"
_OTRA = (r"\b(?:dm ?-?(?:tipo ?)?(?:1|i)\b|dm ?t1\b|(?:diabetes|diabetic[oa])(?: mellitus)?,? ?(?:tipo )?(?:1|i|uno)\b|lada\b|mody\b|diabetes autoinmune|"
         r"diabetes pancreatopriva|diabetes secundaria|diabetes (?:mellitus )?(?:gestacional)|dmg\b)")
_NEG_DG = r"(?:\bno (?:tiene |es |presenta |corresponde a )?|\bsin |descarta(?:d[oa]|ndo)?\s*|\bniega |\bno se confirma )(?:diagnostico de |antecedentes? de )?$"
_OTRO_CUADRO = r"\b(?:hta|hipertens\w*|dislipid\w*|dlp|hipotiroid\w*|erc|iam|infarto|acv|asma|epoc|cancer|obesidad|insuficiencia|nefropatia|retinopatia|neuropatia|cirugia|operad[oa]|colecist\w*|insulina|histerectom\w*|menopausia|prediabetes|estudio)\b"


def _menciones(n, patron):
    for m in re.finditer(patron, n.p):
        a, _ = n.oracion(m.start())
        antes = n.p[a:m.start()]
        if re.search(_NEG_DG, antes) or re.search(FAMILIAR + r"[^.;]{0,30}$", antes):
            continue
        yield m


def _estado_dg(d, h, ref):
    umbral = _restar(ref, 12)
    return CUMPLE if h <= umbral else NO_CUMPLE if d > umbral else SIN_INFO


def _por_edad_de_inicio(n, m):
    """«Diabética tipo 2 desde los 39», con 46 años hoy: al menos 6 años completos."""
    actual = edad_anios(n)[0]
    a, b = n.oracion(m.start())
    for x in re.finditer(r"\b(?:desde|a) los (\d{2})\b(?! (?:mg|ui))", n.p[a:b]):
        cerca = n.p[min(m.start(), max(a, a + x.start() - 25)):max(m.end(), a + x.end())]
        if actual and 10 <= int(x[1]) <= actual and not re.search(_OTRO_CUADRO, cerca):
            anios = actual - int(x[1])
            estado = CUMPLE if anios >= 2 else SIN_INFO
            return Hallazgo(estado, n.cita(min(m.start(), a + x.start()), max(m.end(), a + x.end())), "fecha de diagnóstico" if estado == CUMPLE else "no dice desde cuándo")
    return None


def diagnostico(n):
    t2, otra = list(_menciones(n, _T2)), list(_menciones(n, _OTRA))
    if t2:
        otra = [m for m in otra if "gestacional" not in m.group() and m.group() != "dmg"]
    corregido = [m for m in otra if re.search(r"\b(?:se corrige|correg\w*|corresponde a|reclasific\w*|en realidad|finalmente|se concluye)\b[^.;]{0,40}$", n.p[n.oracion(m.start())[0]:m.start()])]
    if corregido:
        return Hallazgo(NO_CUMPLE, n.cita(corregido[0].start(), corregido[0].end()), "el diagnóstico se corrigió a otro tipo")
    if otra and t2:
        return Hallazgo(SIN_INFO, n.cita(otra[0].start(), otra[0].end()), "menciona dos tipos de diabetes")
    if otra:
        return Hallazgo(NO_CUMPLE, n.cita(otra[0].start(), otra[0].end()), "otro tipo de diabetes")
    if not t2:
        m = re.search(r"\b(?:diabet\w*|dm)\b", n.p)
        pre = re.search(r"\b(?:prediabetes|pre-diabetes|intolerancia a la glucosa|no (?:es )?diabetic[oa]|sin diabetes)\b", n.p)
        if pre and (not m or pre.start() <= m.start() <= pre.end()):
            return Hallazgo(NO_CUMPLE, n.cita(pre.start(), pre.end()), "no tiene diabetes tipo 2")
        if m:
            return Hallazgo(SIN_INFO, n.cita(m.start(), m.end()), "no dice el tipo de diabetes")
        return Hallazgo(SIN_INFO, "", "no menciona diabetes")
    vistos = []
    for m in t2:
        a, b = n.oracion(m.start())
        fs = fechas(n.p[a:b], n.fecha)
        delante = [f for f in fs if f[4] and a + f[0] >= m.end() - 1 and not re.search(_OTRO_CUADRO, re.sub(r"^ ?(?:\+|y|e) ?(?:hta|dislipidemia|dlp)\b", "", n.p[m.end():a + f[0]]))]
        detras = [f for f in fs if f[4] and a + f[1] <= m.start() and not re.search(_OTRO_CUADRO + r"|control|hba1c|nacid|naci", n.p[a + f[0]:m.start()])
                  and re.search(r"diagnos|\bdg\b|\bdx\b|debut|desde|hace|confirm", n.p[a:m.start()])]
        f = delante[0] if delante else detras[-1] if detras else None
        if f:
            x, y = min(m.start(), a + f[0]), max(m.end(), a + f[1])
            vistos.append(Hallazgo(_estado_dg(f[2], f[3], n.referencia), n.cita(x, y), "fecha de diagnóstico"))
        elif _por_edad_de_inicio(n, m):
            vistos.append(_por_edad_de_inicio(n, m))
    if not vistos:
        for m in re.finditer(r"\b(?:diagnostic\w*|dg|dx|debut\w*)\b", n.p):
            a, b = n.oracion(m.start())
            if re.search(_OTRO_CUADRO, n.p[a:b]) or re.search(FAMILIAR, n.p[a:b]):
                continue
            for f in fechas(n.p[a:b], n.fecha):
                if f[4] and a + f[0] >= m.start():
                    vistos.append(Hallazgo(_estado_dg(f[2], f[3], n.referencia), n.cita(m.start(), a + f[1]), "fecha de diagnóstico"))
                    break
    if not vistos:
        return Hallazgo(SIN_INFO, n.cita(t2[0].start(), t2[0].end()), "no dice desde cuándo")
    return _unir(vistos, "")


# --- Valores de laboratorio ---
_HBA1C = r"(?:\b(?:hb ?a ?1c|hg ?a1c|a1c|hemoglobina (?:glicosilada|glicada|glucosilada|a1c)|hb (?:glicosilada|glicada)|glicosilada|glicada|hbglic\w*|glico|hgb ?a1c|hba1)\b(?:\s*\((?:hb ?a1c|a1c)\))?)"
_VFG = r"\b(?:vfg ?e?|tfg ?e?|fge|egfr|velocidad de filtracion(?: glomerular)?|(?:tasa de )?filtra(?:cion|do)(?: glomerular)?|funcion renal estimada|ckd-?epi|clearance(?: de creatinina)?|clcr)\b(?:\s*\((?:vfg|tfg)e?\))?"
_OTRO_LAB = r"\b(?:colesterol|ldl|hdl|tg|triglic\w*|glicemia|glucosa|hgt|glucemia|creat\w*|vfg ?e?|tfg ?e?|hb ?a1c|a1c|pa|p/a|imc|peso|orina|rac|albuminuria|hb|tsh|potasio|k|urea|bun|metformina|filtrado|filtracion|glicosilada|glicada|glico|b12|ferritina|bicarbonato|sodio|na|albumina|got|gpt|rx|hto|ck|acido urico)\b"
_VIEJO = r"\b(?:llego a|cayo a|hospitalizad[oa]|previ[oa]s?|anterior(?:es)?|antes|antigu[oa]|basal|al diagnostico|al debut|inicial|venia de|era|estaba en|habia (?:sido|estado)|hace un ano)\b"
_NUEVO = r"\b(?:actual|hoy|ultim[oa]|reciente|ahora|de control|control|nuev[oa])\b"


_MESES = r"(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic)"


def _valores(n, nombre, minimo, maximo, decimal):
    """(valor, comparador, inicio, fin, 'viejo'|'nuevo'|'', fecha) de cada resultado con ese nombre."""
    salida, vistos = [], set()
    for m in re.finditer(nombre, n.p):
        a, b = n.oracion(m.start())
        if re.search(FAMILIAR + r"[^.;,]{0,20}$", n.p[a:m.start()]):
            continue
        while b < len(n.p) and n.p[b - 1] == ";" and re.match(r"\s*(?:\d|(?:hoy|ahora|actual|ultima|en|y|la de)\b|" + _MESES + r")", n.p[b:]):  # «06/2026: 10,8 %; 11/2026: 9,1 %» es una sola serie
            b = n.oracion(b + 1)[1]
        if re.search(r"\b(?:meta|objetivo)\b[^.;,]{0,8}$", n.p[a:m.start()]):
            continue
        otro = next((o for o in re.finditer(_OTRO_LAB, n.p[m.end():b]) if not re.fullmatch(nombre, o.group())), None)
        fin = m.end() + otro.start() if otro else b
        ventana = n.p[m.end():fin]
        fs = fechas(ventana, n.fecha, dia_mes=True)
        limpia = list(ventana)
        for f in fs:
            limpia[f[0]:f[1]] = "~" * (f[1] - f[0])
        limpia = re.sub(r"1[.,]73", "~~~~", "".join(limpia)).replace("->", " →").replace("=>", " →")
        pendiente = re.search(r"\b(?:actual|nuev[oa]|ultim[oa]|hoy)\b[^.;\d]{0,20}\b(?:pendiente|solicit\w*)", limpia)
        numero = r"(?<![\d.,/])(<|>|≥|≤|menor (?:a|de|que) |mayor (?:a|de|que) |sobre |bajo )?\s*(\d{1,3}(?:[.,]\d{1,2})?)(?![\d/]|[.,]\d)\s*(%|ml)?"
        previo_fin = 0
        for k, v in enumerate(re.finditer(numero, limpia)):
            valor, ctx = float(v[2].replace(",", ".")), limpia[previo_fin:v.start()]
            if decimal and not (v[3] == "%" or re.search(r"[.,]", v[2]) or k == 0 and len(ctx) < 6):
                continue
            resto = limpia[v.end():]
            previo_fin = v.end()
            if not decimal and v[3] == "%":
                continue
            if not minimo <= valor <= maximo or re.match(r"\s*(?:mg|ui|anos|meses|semanas|kg|mmhg)", resto):
                continue
            despues = re.match(r"[^,;.\d]{0,22}", resto).group()
            if resto[len(despues):len(despues) + 1].isdigit():  # «27 (antes 38)»: «antes» califica al 38
                despues = ""
            if re.search(r"\b(?:meta|objetivo|ideal|esperad[oa]|lograr|llegar a|bajar a|target)\b", ctx):
                continue
            pos = m.end() + v.start(2)
            if pos in vistos:
                continue
            vistos.add(pos)
            previo_nombre = n.p[max(a, m.start() - 14):m.start()] if k == 0 else ""
            marca = "viejo" if pendiente or re.search(_VIEJO, ctx + " " + previo_nombre) or re.search(_VIEJO, despues) else \
                "nuevo" if re.search(_NUEVO, ctx + " " + previo_nombre) or re.search(_NUEVO, despues) else ""
            if re.search(r"(?:\ba|→)\s*$", ctx) and salida and k:
                salida[-1][4], marca = "viejo", "nuevo"
            cerca = [f for f in fs if 0 <= f[0] - v.end() <= 20 or 0 <= v.start() - f[1] <= 8]
            def lejania(f, v=v):
                tramo = limpia[v.end():f[0]] if f[0] >= v.end() else limpia[f[1]:v.start()]
                return len(tramo) + 20 * bool(re.search(r"[,;]", tramo))
            cerca.sort(key=lejania)
            if salida and k and not (cerca or marca or v[3]):  # otro número de la frase, sin nada que lo presente como resultado
                continue
            salida.append([valor, (v[1] or "").strip(), m.start(), m.end() + v.end(), marca, cerca[0] if cerca else None])
    return salida


def _vigente(vals):
    """Elige el resultado vigente. Devuelve lista: más de uno significa que no se sabe cuál vale."""
    if len(vals) > 1 and any(v[4] == "nuevo" for v in vals):
        return [v for v in vals if v[4] == "nuevo"]
    if len(vals) > 1 and all(v[5] for v in vals):
        ultimo = max(v[5][3] for v in vals)
        return [v for v in vals if v[5][3] == ultimo]
    actuales = [v for v in vals if v[4] != "viejo"]
    if len(actuales) > 1 and any(v[5] for v in actuales):  # fechado contra sin fecha: vale el más nuevo si es claro
        con = [v for v in actuales if v[5]]
        if len(con) == len(actuales):
            ultimo = max(v[5][3] for v in con)
            return [v for v in con if v[5][3] == ultimo]
    return actuales


def _laboratorio(n, nombre, minimo, maximo, decimal, estado, falta):
    vals = _valores(n, nombre, minimo, maximo, decimal)
    vig = _vigente(vals)
    if vals and not vig:
        return Hallazgo(SIN_INFO, n.cita(vals[0][2], vals[0][3]), "solo hay un resultado anterior")
    return _unir([Hallazgo(estado(v[0], v[1]), n.cita(v[2], v[3]), f"{v[1]}{v[0]:g}") for v in vig], falta)


def hba1c(n):
    def estado(v, comp):
        if comp:
            menor = comp in ("<", "≤", "bajo") or comp.startswith("menor")
            return NO_CUMPLE if menor and v <= 7.5 or not menor and v >= 10 else SIN_INFO
        return CUMPLE if 7.5 <= v <= 10 else NO_CUMPLE
    return _laboratorio(n, _HBA1C, 4, 19, True, estado, "no hay resultado de HbA1c")


def renal(n):
    def estado(v, comp):
        menor = comp in ("<", "≤", "bajo") or comp.startswith("menor")
        if comp and menor:
            return CUMPLE if v <= 30 else SIN_INFO
        if comp and v < 30:
            return SIN_INFO
        return CUMPLE if v < 30 else NO_CUMPLE
    lab = _laboratorio(n, _VFG, 3, 200, False, estado, "no hay VFG ni etapa renal")
    vistos = [lab] if lab.cita else []
    for m in re.finditer(r"\b(?:erc|enfermedad renal(?: cronica)?|insuficiencia renal(?: cronica)?|irc|nefropatia(?: diabetica)?)\b(?:[^.;,]{0,25}?\b(?:etapa|estad[ii]o|grado|g|e)\s?|\s\(?)(1|2|3a|3b|3|4|5|iii ?a|iii ?b|iii|ii|iv|i|v)\b(?![.,]?\d)", n.p):
        if re.search(FAMILIAR + r"[^.;]{0,25}$|\bsin\s$|\bno\s$|descarta\s$", n.p[n.oracion(m.start())[0]:m.start()]):
            continue
        vistos.append(Hallazgo(CUMPLE if m[1] in ("4", "5", "iv", "v") else NO_CUMPLE, n.cita(m.start(), m.end()), "etapa " + m[1]))
    for m in re.finditer(r"\b(?:hemodialisis|peritoneodialisis|dialisis|\bhd trisemanal|(?:insuficiencia renal|erc|enfermedad renal(?: cronica)?)(?: en)?(?: etapa)? (?:grave|severa|terminal))\b", n.p):
        a, b = n.oracion(m.start())
        antes = n.p[a:m.start()]
        if re.search(FAMILIAR + r"[^.;]{0,30}$", antes) or re.search(r"\b(?:sin|no|niega|nunca|ni|evitar|descarta|riesgo de|preparacion para|eventual|futura)\b[^,;.]{0,25}$", antes):
            continue
        vistos.append(Hallazgo(CUMPLE, n.cita(m.start(), m.end()), m.group()))
    return _unir(vistos, lab.motivo)


# --- Embarazo ---
def embarazo(n):
    v, cita, _ = edad_anios(n)
    if n.sexo == "1":
        return Hallazgo(NO_APLICA, "", "hombre")
    if v is not None and v > 50:
        return Hallazgo(NO_APLICA, cita, "más de 50 años")
    si = (r"\bcursa(?:ndo)? \d{1,2}(?:\+\d)? ?sem|\b\d{1,2}\+\d ?sem|\bcursa(?:ndo)? (?:un )?(?:embarazo|gestacion)|(?<!no )(?<!no esta )\bembarazada\b(?! (?:en|hace))|\bgestante\b|\b(?:embarazo|gestacion) (?:actual|en curso|de \d+)|\b\d+ ?(?:semanas|sem) (?:de )?(?:embarazo|gestacion)"
          r"|\b(?:test|prueba)(?: de)? embarazo (?:positiv\w|\(?\+\)?)|\b(?:b|beta)?[- ]?hcg\s*:?\s*(?:positiv\w|\(?\+\)?)|\bembarazo confirmado")
    no = (r"\bno (?:esta |se encuentra )?(?:embarazada|gestante|cursa embarazo)|\b(?:niega|sin|descarta(?:do|ndo)?|no hay) (?:posibilidad de |un )?embarazo\b|\b(?:descarta\w*|sin|niega|no hay) (?:la |una )?gestacion\b|\bembarazo (?:descartado|negativo)|\b(?:subunidad beta|hcg|beta)\b[^.;]{0,20}<\s?\d"
          r"|\b(?:test|prueba)(?: de)? embarazo\b[^.;,\d]{0,25}?(?:\(?neg\w*|\(?-\)?)|\b(?:b|beta)?[- ]?hcg\s*:?\s*(?:cualitativa |en sangre )?(?:\(?neg\w*|\(?-\)?)|(?<!pre)(?<!peri)(?<!no )(?<!sin )\b(?:post)?menopau?s\w+|\bhisterectom\w+")
    dudoso = r"\b(?:posible|probable|sospecha de|planifica|desea|busca|eventual) (?:un )?embarazo|\bpremenopau|\bperimenopau"
    hs = []
    for patron, estado in ((si, CUMPLE), (no, NO_CUMPLE)):
        for m in re.finditer(patron, n.p):
            if re.search(FAMILIAR + r"[^.;,]{0,25}$", n.p[n.oracion(m.start())[0]:m.start()]):
                continue
            hs.append(Hallazgo(estado, n.cita(m.start(), m.end()), ""))
    d = re.search(dudoso, n.p)
    if d and not hs:
        return Hallazgo(SIN_INFO, n.cita(d.start(), d.end()), "embarazo sin confirmar")
    return _unir(hs, "no se informa embarazo")


# --- Insulina ---
_INS = (r"\b(?:insulin(?:a|as|oterapia)|insulino ?-?r?(?:requir\w*|dependient\w*|usuari\w*)|nph|lantus|glargina|toujeo|basaglar|tresiba|degludec|levemir|detemir|novo ?rapid|novomix|"
        r"aspart\w*|humalog|lispro|apidra|glulisina|humulin|insulatard|actrapid|ryzodeg|xultophy|soliqua|fiasp|cristalina)\b")
_INS_NO_USO = r"resistencia (?:a (?:la )?)?$|peptido|nivel(?:es)? de $|insulinemia"


def insulina(n):
    si, no, suspendida, dudas, familiar = [], [], [], [], []
    for m in re.finditer(_INS, n.p):
        a, b = n.oracion(m.start())
        ca, cb = n.clausula(m.start())
        antes_or, antes, despues = n.p[a:m.start()], n.p[ca:m.start()], n.p[m.end():cb]
        h = lambda e, t: Hallazgo(e, n.cita(m.start(), m.end()), t)
        if re.search(_INS_NO_USO, antes):
            continue
        ayuda = re.search(r"\ble (?:coloc\w*|administr\w*|inyect\w*|pon\w*|aplic\w*|ayud\w*|pinch\w*)\b", antes_or)  # la pone un familiar, la usa el paciente
        if re.search(FAMILIAR, antes) and not ayuda:
            continue
        if re.search(FAMILIAR, antes_or) and not ayuda:
            if not re.search(r"\b(?:paciente|ella misma|el mismo)\b", antes_or):
                familiar.append(h(SIN_INFO, "no queda claro quién usa insulina"))
                continue
        contexto = antes[-45:] + " # " + n.p[m.end():b]
        frase = n.p[a:b]
        dosis = re.search(r"\d+ ?(?:ui|u|unidades)\b|\b\d+-\d+-\d+\b", contexto)
        reinicio = re.search(r"\b(?:reinici\w*|retom\w*|no (?:se |ha |debe ){0,2}(?:suspend\w*|dej\w*|abandon\w*|retir\w*))\b", contexto)
        no_la_usa = re.match(r"[^.;]{0,40}\bno (?:la|se la) (?:usa|utiliza|pone|coloca|inyecta|aplica|administra)\b", n.p[m.end():b])
        vigente = re.search(r"\b(?:qued\w*|cambi\w*|reemplaz\w*|pas[ao]|sigue|continua|mantiene|actual\w*|ahora|hoy)\s*(?:con |a |por )?(?:insulina )?$", antes)
        if no_la_usa:
            no.append(h(NO_CUMPLE, "no usa insulina"))
        elif vigente or reinicio:
            si.append(h(CUMPLE, "usa insulina"))
        elif re.search(r"\bretir\w*", frase) and re.search(r"\b(?:farmacia|consultorio|cesfam|botica|receta)\b", frase):
            si.append(h(CUMPLE, "receta de insulina retirada"))
        elif not reinicio and re.search(r"\b(?:suspend\w*|suspension|descontinu\w*|discontinu\w*|retir(?:o|ad[oa]|aron)|dejo|dejad[oa]|abandon\w*|hasta (?:\w+ (?:de )?)?(?:19|20)\d\d|antes usaba|usaba|uso previo|previamente|uso transitorio|tuvo|estuvo con|recibio|uso)\b", contexto) \
                and not re.search(r"\b(?:niega|sin|no)\b[^#]{0,12}\buso\b", contexto):
            suspendida.append(h(NO_CUMPLE, "insulina suspendida"))
        elif re.search(r"\b(?:no|sin|niega|nunca|jamas|ni|tampoco|ningun[ao]?|negativ[oa])\b(?![^#]*\b(?:pero|salvo)\b)[^#]{0,32}#", contexto) or re.match(r"\s*(?:propiamente tal|basal|rapida)?[\s:,]*(?:\(-\)|\(?(?:no|nunca|jamas|niega|negativo|tampoco|ninguna|sin uso)\b(?! (?:suspend|olvid|ajust)))", n.p[m.end():m.end() + 34]):
            no.append(h(NO_CUMPLE, "no usa insulina"))
        elif re.search(r"\b(?:evalu\w*|consider\w*|plante\w*|propon\w*|propuso|iniciar|se le (?:hablo|explico|planteo)|comenzar|agregar|eventual\w*|posib\w*|rechaz\w*|reticen\w*|si no (?:mejora|baja|cumple)|convers\w*|futur\w*|indicar|necesidad de|miedo|temor|ofrec\w*|educa\w*)\b", contexto) and not re.search(r"\d+ ?(?:ui|u)\b", contexto):
            dudas.append(h(SIN_INFO, "insulina solo como posibilidad"))
        elif not m.group().startswith("insulin") or m.group().startswith("insulino") or re.search(
                r"\d+ ?(?:ui|u|unidades)\b|\b(?:usa|usuari\w*|utiliza|recibe|aplica|inyecta|coloca|administra|pincha|con|en|mantiene|continua|sigue|inici[ao]|reinici\w*|agreg[ao]|ajust\w*|aument\w*|requiere|tratamiento)\b|\+", contexto) \
                or re.match(r"\s*" + _INS, n.p[m.end():]) or re.search(ORALES, n.p[a:b]):
            limpia = dosis or not re.search(r"\b(?:no|nunca|sin|jamas|tampoco|hace tiempo|antes|tuvo)\b", frase)
            (si if limpia else dudas).append(h(CUMPLE if limpia else SIN_INFO, "usa insulina" if limpia else "uso de insulina poco claro"))
        else:  # mención que no se entiende: nunca descarta al paciente por sí sola
            dudas.append(h(SIN_INFO, "mención de insulina que no se entiende"))
    # «No usa insulina rápida» no contradice el uso de una basal.
    no = [x for x in no if not (si and re.search(r"insulina (?:rapida|prandial|cristalina|ultrarrapida)", plano(x.cita)))] 
    if si and suspendida and (si[0].motivo.startswith("receta") or re.search(r"\b(?:receta|figura|aparece)\b", plano(si[0].cita))):
        return Hallazgo(SIN_INFO, si[0].cita, "la receta contradice la suspensión")
    if si and no:
        return Hallazgo(SIN_INFO, si[0].cita, "la nota se contradice sobre la insulina")
    if si:
        return si[0]
    if no or suspendida:
        return (no + suspendida)[0]
    for m in re.finditer(ORALES, n.p):
        a, _ = n.oracion(m.start())
        if not re.search(r"\b(?:suspend\w*|no toler\w*|intoleran\w*|alerg\w*|dejo|sin|no|abandon\w*)\b[^,.;]{0,25}$|" + FAMILIAR, n.p[a:m.start()]) \
                and not re.match(r"[^,.;]{0,15}\bsuspend", n.p[m.end():m.end() + 30]):
            return Hallazgo(NO_CUMPLE, n.cita(m.start(), m.end()), "lista de medicamentos sin insulina")
    return (dudas + familiar)[0] if dudas or familiar else Hallazgo(SIN_INFO, "", "no informa medicamentos ni insulina")


# --- Otro estudio clínico ---
_EST = (r"\b(?:(?:estudios?|ensayos?|protocolos?|pruebas?|investigacion(?:es)?|trials?)"
        r"(?: (?:clinic[oa]s?|farmacologic[oa]s?|cientific[oa]s?|de investigacion|(?:de|con) (?:medicamentos?|farmacos?|remedios?)))*)\b")
# «Estudio» también nombra exámenes, trámites y escolaridad: eso no es un ensayo clínico.
_NO_ENSAYO = (r"^(?:estudios?|protocolos?|investigacion|pruebas?) (?:de |del |por |para )?(?:la |el |una? )?(?:funcion|imagen|imagenes|anemia|apnea|sueno|atraso|renal|cardio\w*|holter|eco\w*|"
              r"tiroid\w*|hepatic\w*|probable|sospecha|basic\w*|medi[oa]s?\b|universit\w*|superior\w*|tecnic\w*|alta|caidas|laboratorio|embarazo|curacion\w*|etiolog\w*|preoperator\w*|complet\w*|genetic\w*|"
              r"orina|glicemia|tolerancia|esfuerzo|contacto|urodinam\w*|trombofilia|hta|secundari\w*|coagulacion|vision|marcha|dolor)")
_NEGACION = r"\b(?:no|niega|nunca|sin|ningun[oa]?|tampoco|jamas|nada|ni)\b"


def _es_ensayo(s, m):
    palabra, antes, despues = m.group(), s[:m.start()], s[m.end():]
    if palabra in ("prueba", "pruebas") or re.search(_NO_ENSAYO, s[m.start():m.end() + 30]):
        return False
    if palabra in ("estudio", "estudios"):  # «en estudio por anemia», «se solicita estudio de…»
        if re.search(r"\ben $", antes) and re.match(r" (?:por|para)\b|\s*[.;,]?$", despues) and not re.search(r"\bparticip|\bno\b|\besta\b", antes):
            return False
        if re.search(r"\b(?:completar|requiere|solicit\w*|pid[oe]|se realiza|realizar|iniciar|ampliar) (?:el |un )?$", antes) and re.match(r" (?:por|de|para)\b", despues):
            return False
    return not re.search(r"\b(?:tiene|con|curso|completo|termino) $", s[:m.start()]) or not re.match(r" (?:basic|medi|superior|univers|tecnic|complet)", s[m.end():])


def otro_estudio(n):
    umbral = _restar(n.referencia, 6)
    si, no, dudas = [], [], []
    hay_ensayo = any(_es_ensayo(n.p, m) for m in re.finditer(_EST, n.p))
    for a, b in n.oraciones:
        s = n.p[a:b]
        m = next((x for x in re.finditer(_EST, s) if _es_ensayo(s, x)), None)
        if not m and hay_ensayo:
            m = re.search(r"\bparticip\w*\b|\b(?:termino|finalizo|completo|concluyo) (?:uno|otro|el ultimo|ese)\b", s)
        if not m:
            continue
        negado = re.search(_NEGACION, s[max(0, m.start() - 60):m.end()]) or re.match(
            r"[^.;]{0,45}?\b(?:no|niega|nunca|ningun[oa]?|jamas|nada|tampoco)\b", s[m.end():])
        if negado and re.search(r"\bno (?:recuerda|sabe|se acuerda|trae|tiene claro|precisa|aclara)\b", s) and not re.search(r"\bno (?:ha )?particip|\bniega", s):
            negado = None
        negado = negado or re.match(r"\s*:?\s*\(-\)", s[m.end():])
        familiar = re.search(FAMILIAR, s[:m.start()])
        if familiar and not re.search(r"\b(?:paciente|ella misma|el mismo)\b", s[:m.start()]):
            continue
        h = lambda e, t: Hallazgo(e, n.cita(a + m.start(), a + m.end()), t)
        con_fecha = [f for f in fechas(s, n.fecha) if not re.search(_T2 + r"[^.;]*$", s[:f[0]])]
        termino = re.search(r"\b(?:termin\w*|finaliz\w*|conclu\w*|completo|completado|egres\w*|salio|se retiro|retirad[oa]|abandono|dejo|cerr\w*|cierre|hasta|ultim[oa] (?:dosis|visita|control))\b", s)
        pasado = re.search(r"\b(?:participo|estuvo|particip(?:acion|o) previa|fue parte|ingreso|previ[oa]|entro|recibio|tomo parte)\b", s)
        actual = re.search(r"\b(?:participa|participando|actualmente|en curso|activ[oa]|vigente|esta en|inscrit[oa]|enrolad[oa]|reclutad[oa]|incluid[oa]|randomizad[oa]|aleatorizad[oa]|en seguimiento por|sigue|le quedan?|placebo)\b", s)
        partio = re.search(r"\b(?:partio|comenzo|empezo|inicio|entro|ingreso|reclutad[oa]|enrolad[oa]|inscrit[oa]|desde)\b", s)
        reciente = [f for f in con_fecha if f[2] > umbral]
        invitado = re.search(r"\b(?:ofrec\w*|ofrezco|invit\w*|interesad[oa]|interes en|interesa\w*|quiere|gustaria|rechaz\w*|evaluad[oa] para|posible|candidat[oa]|podria|screening|tamizaje|no (?:fue |resulto |quedo )?(?:seleccion|elegi)\w*)\b", s)
        if invitado and not re.search(r"\bno ha participado\b|\bnunca ha participado\b", s) and not re.search(r"\b(?:nunca|jamas|no)\b[^.;]{0,15}\b(?:invit|ofrec)", s):
            dudas.append(h(SIN_INFO, "participación sin confirmar"))
        elif re.search(r"\bno (?:ha |se ha )?(?:termin|complet|finaliz|conclu|retir|abandon|dej)\w*", s):
            si.append(h(CUMPLE, "participa actualmente"))
        elif termino and con_fecha:
            f = min(con_fecha, key=lambda f: abs(f[0] - termino.end()))
            if f[3] <= umbral:
                no.append(h(NO_CUMPLE, "terminó hace más de 6 meses"))
            elif f[2] > umbral:
                si.append(h(CUMPLE, "terminó hace menos de 6 meses"))
            else:
                dudas.append(h(SIN_INFO, "no se sabe si terminó hace más de 6 meses"))
        elif negado:
            no.append(h(NO_CUMPLE, "niega participar"))
        elif actual and not pasado and not termino or partio and reciente and not termino:
            si.append(h(CUMPLE, "participa actualmente"))
        elif pasado and con_fecha and not termino:
            f = max(con_fecha, key=lambda f: f[3])
            if f[3] <= umbral and not actual:
                no.append(h(NO_CUMPLE, "participó hace más de 6 meses"))
            elif f[2] > umbral:
                si.append(h(CUMPLE, "participó hace menos de 6 meses"))
            else:
                dudas.append(h(SIN_INFO, "no se sabe si terminó hace más de 6 meses"))
        elif termino or pasado:
            dudas.append(h(SIN_INFO, "participó, sin fecha"))
        elif re.search(r"\b(?:en|del) (?:un |el )?$", s[:m.start()]):
            si.append(h(CUMPLE, "participa actualmente"))
        else:
            dudas.append(h(SIN_INFO, "mención de un estudio sin detalle"))
    if si:
        if si[0].motivo == "participa actualmente" and any(x.motivo == "niega participar" for x in no):
            return Hallazgo(SIN_INFO, si[0].cita, "la nota se contradice sobre otro estudio")
        return si[0]
    return dudas[0] if dudas else no[0] if no else Hallazgo(SIN_INFO, "", "no informa otros estudios")


REGLAS = {"edad": edad, "diagnostico": diagnostico, "hba1c": hba1c, "embarazo": embarazo,
          "renal": renal, "insulina": insulina, "otro_estudio": otro_estudio}


def extraer(texto, sexo="", referencia=REFERENCIA):
    n = Nota(texto, sexo, referencia)
    salida = {}
    for c in CRITERIOS:
        try:
            salida[c] = REGLAS[c](n)
        except Exception as error:  # una falla del programa tampoco puede descartar a nadie
            salida[c] = Hallazgo(SIN_INFO, "", f"falla al leer el criterio ({type(error).__name__})")
    return salida
