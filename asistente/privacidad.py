"""Oculta datos personales ANTES de extraer, mostrar o enviar cualquier texto."""
import re
from .texto import plano

_CORREO = re.compile(r"[\w.+\-]+\s?(?:@|[\[(]\s?(?:at|arroba)\s?[\])]|\barroba\b)\s?[\w\-]+(?:\.[\w\-]+|\s?(?:\.|\bpunto\b)\s?(?:com|cl|net|org|es|example)\b)*", re.I)
_RUT = re.compile(r"\b\d{1,2} \d{3} \d{3} [\dkK]\b|\b\d{1,2}[ .]\d{3}[ .]\d{3}\s?[-‐–]\s?[\dkK]\b|\b\d{1,2}\.\d{3}\.\d{3}\s?[-‐–]?\s?[\dkK]\b|\b\d{7,8}\s?[-‐–]\s?[\dkK]\b"
                  r"|(?<=\bRU[TN][ :])\s?[\d.]{7,10}\s?[-‐–]?\s?[\dkK]?\b", re.I)
_TELEFONO = re.compile(r"(?<![\d.,])(?:\(?\+?\(?56\)?[\s\-.]*)?\(?(?:9|2|[3-7]\d)\)?[\s\-.]*\d{4}[\s\-.]*\d{4}\b"
                       r"|(?<![\d.,/\-])(?!(?:19|20)\d\d[\s\-](?:19|20)\d\d)[2-9]\d{3}[ \-]\d{4}\b"
                       r"|(?<![\d.,])9[\s\-.]?\d{3}[\s\-.]?\d{2}[\s\-.]?\d{3}\b"
                       r"|(?<![\d.,/\-])[2-7]\d[ \-]\d{7}\b"
                       r"|(?:(?<=fono )|(?<=fono: )|(?<=cel )|(?<=cel: )|(?<=tel )|(?<=tel: )|(?<=tel. )|(?<=cel. ))\+?[\d(][\d\s()\-.]{5,}\d", re.I)

_MAY = r"(?:[A-ZÁÉÍÓÚÑ][a-záéíóúüñ]+)"
_DIRECCION = re.compile(r"\b(?i:Av(?:da)?\.?|Avenida|Calle|Pasaje|Pje\.?|Psje\.?|Camino|Villa|Población)\s+" + _MAY + r"(?:\s+(?:(?:de|del|la|las|los)\s+)?" + _MAY + r")*"
                        r"(?:,?\s*(?:(?:n[°º]|#)?\s*\d{1,5}|s/n|km \d+))?(?:,?\s*(?:depto|dpto|casa|block)\.?\s*[\w\-]+)*(?:,\s*(?:" + _MAY + r"\s?){1,3}(?=[,.;)]|$))?")

# Con una palabra que lo anuncia basta cualquier grupo largo de dígitos, con el separador que sea.
_ANUNCIADO = re.compile(r"\b(?:rut|run|r\.u\.t\.?|c\.?i\.?|c[ée]dula|carn[ée]t?|fonos?|tel[ée]?f?(?:onos?)?|cel(?:ular(?:es)?)?|fijo|m[óo]vil|whats ?app|wsp|wasap|contacto|llamar|avisar|ubicable)\b"
                        r"[^\d\n]{0,25}?(\+?\(?\d(?:(?:\.|[\s\-()‐–]{0,3})\d){6,11}(?:\s?[\-‐–]\s?[\dkK]\b|[kK]\b)?)", re.I)
_NUMERO_LARGO = re.compile(r"(?<![\d.,/\-])\+?\d{7,12}(?:\s?[\-‐–]\s?[\dkK])?\b(?![.,/]\d)|(?<![\d.,/\-])9(?:[ .\-]\d{2}){4}\b|\(0?\d{2}\)\s?\d{3,4}[\s.\-]?\d{3,4}\b")
_OTRO_TELEFONO = re.compile(r"(?<![\d/.,\-])(?:9/\d{4}/\d{4}|\d{2}[ \-]\d{3}[ \-]\d{4})\b(?![/\d])")
# Calle con número, en cualquier combinación de mayúsculas, y lo que la sigue (depto, sector, comuna).
_COLA = r"(?:,?\s*(?:depto|dpto|departamento|block|blk|casa|sector|villa|poblaci[óo]n|pobl?\.|km|camino a|torre|piso)\b\.?[^,.;\n]{0,30})*(?:,\s*[a-záéíóúñ]+(?:\s[a-záéíóúñ]+){0,2}(?=\s*(?:[.;)]|$)))?"
_CALLE = re.compile(r"\b(?:(?:av(?:da)?|avenida|calle|pasaje|pje|psje|camino|parcela|fundo|ruta)\b\.?\s+(?:[a-záéíóúñ]+\s+){0,4}?(?:n[°º.]?\s*|#\s*|km\s*)?\d{1,5}" + _COLA +
                    r"|(?:los|las|el|la)\s[a-záéíóúñ]{4,}(?:\s[a-záéíóúñ]{3,})?\s(?:n[°º.]?\s*|#\s*)?\d{2,5}(?=,?\s*(?:depto|dpto|block|casa|sector|villa|pobl))" + _COLA + r")", re.I)
# «Vive en…», «domicilio:…»: se oculta hasta el final de la frase o hasta que empiece otra idea.
_VIVE_EN = re.compile(r"\b(?:domicilio|direcci[óo]n|dir\.|domiciliad[oa]|vive|reside|residente)\s*(?:particular|actual)?\s*(?::|en|:\s*en)\s+"
                      r"((?!(?:con|sol[oa]|(?:primer|segundo|tercer|cuarto|quinto)o? piso|acompañad[oa]|la casa|casa|un|una|su|el hogar|hogar)\b)[^.;\n()]{3,}?(?:\.(?=\s?\d)[^.;\n()]*?)?)(?=\s*(?:[;)(\n]|\.(?:\s|$)|$|,\s+(?:[a-záéíóúñ]{4,}|[A-Z]{2,}\d?|HbA1c)\b|\s(?:y|con|desde|junto|donde|quien|acude|refiere|trae)\s))", re.I)

# Nombres frecuentes: solo se usan con mayúscula o junto a una palabra gatillo.
_NOMBRES = set(plano("""Agustín Alberto Alejandra Alejandro Alfredo Alicia Álvaro Amanda Ana Andrea Andrés Ángela Antonia Antonio
Arturo Bárbara Beatriz Benjamín Bernarda Camila Carla Carlos Carmen Carolina Catalina Cecilia Claudia Claudio Constanza Cristián Cristina
Daniel Daniela David Diego Eduardo Elena Elsa Emilia Enrique Ernesto Esteban Eugenia Felipe Fernanda Fernando Francisca Francisco Gabriel
Gabriela Gladys Gloria Gonzalo Graciela Guillermo Gustavo Héctor Hernán Hilda Hugo Ignacio Inés Irma Isabel Isidora Jaime Javier Javiera
Joaquín Jorge José Josefa Juan Juana Julia Julio Karen Laura Leonardo Lorena Lucía Luis Luisa Magdalena Manuel Marcela Marcelo Marco Marcos
Margarita María Mario Marta Martín Martina Matías Mauricio Miguel Mónica Nancy Natalia Nelson Nicolás Norma Olga Orlando Óscar Osvaldo Pablo
Pamela Paola Patricia Patricio Paula Paulina Pedro Raquel Raúl René Ricardo Roberto Rodrigo Rolando Rosa Rosario Rubén Sandra Sebastián
Sergio Silvia Sofía Soledad Sonia Susana Teresa Tomás Valentina Valeria Verónica Vicente Víctor Victoria Violeta Viviana Ximena Yolanda""").split())
_APELLIDOS = set(plano("""Aguilera Aguirre Álvarez Araya Arancibia Aravena Bravo Bustos Cáceres Campos Cárdenas Carrasco Castillo Castro
Contreras Cortés Díaz Donoso Espinoza Farías Fernández Figueroa Flores Fuentes Gallardo Garrido Godoy Gómez González Guerrero Gutiérrez
Guzmán Henríquez Hernández Herrera Jara Jiménez Lagos Leiva López Maldonado Martínez Medina Mella Méndez Molina Morales Moreno Moya Muñoz
Navarrete Navarro Núñez Olivares Orellana Ortiz Parra Paredes Peña Pérez Pino Pizarro Ramírez Ramos Reyes Riquelme Ríos Rivera Rodríguez
Rojas Romero Ruiz Saavedra Salazar Salinas Sanhueza San Sánchez Sandoval Sepúlveda Silva Soto Suárez Tapia Toledo Torres Valdés Valenzuela
Vargas Vásquez Vega Venegas Vera Vergara Vidal Villalobos Zamora Zúñiga""").split())
_NOMBRES |= set(plano("""Adela Adriana Aída Alexis Alfonso Aliro Amalia Amelia Anaís Aníbal Ariel Armando Aurora Berta Braulio Brenda Bruno Byron Carmela Celia César Clara
Cristóbal Damián Danilo Delia Denisse Domingo Edgardo Edith Edmundo Eliana Elías Elizabeth Elvira Emma Erika Erna Ernestina Esther Eva Evelyn Fabián Fabiola Fidel Flor Franco Freddy
Genoveva Georgina Gerardo Germán Gilberto Ginés Giovanni Gregorio Guadalupe Héctor Herminia Hortensia Humberto Ingrid Iris Iván Jacqueline Jéssica Jimena Johanna Jonathan Karina Katherine Kevin
Leandro Leonor Leticia Lidia Liliana Lilian Lorenzo Lucas Luciano Luz Macarena Maite Marcia Margot Mariana Maritza Marlene Marisol Maximiliano Melissa Mercedes Mirta Moisés Nadia Nicole Nora Noelia
Octavio Ofelia Omar Oriana Otilia Pascual Pilar Priscila Rafael Ramiro Ramón Rebeca Regina Renata Rigoberto Rocío Rodolfo Romina Rosalía Rosamel Roxana Ruth Samuel Sara Saúl Segundo Selma Simón Stefany
Tamara Tania Trinidad Úrsula Vanessa Waldo Walter Wilson Yasna Lucho Pancho Pepe Nena Tito Lalo Nano Chela Charo Pato Jocelyn Jocelyne Yessica Yesenia Yolanda Zulema Zunilda""").split()) - {"segundo", "domingo", "flor", "luz", "clara", "pilar", "eva"}
_APELLIDOS |= set(plano("""Abarca Acevedo Acosta Acuña Aedo Ahumada Alarcón Alfaro Allende Alvarado Andrade Ávila Ayala Barra Barrera Barría Bastías Becerra Bello Benavides Bermúdez Bernal Burgos Cabrera Calderón Candia
Carvajal Cerda Cid Cifuentes Concha Correa Cruces Cuevas Delgado Duarte Escobar Faúndez Fierro Fuentealba Gajardo Gálvez Garcés García Guajardo Hidalgo Ibáñez Inostroza Jofré Lara Leal Lillo Loyola Luna
Manríquez Mansilla Marín Mardones Meza Miranda Montecinos Monsalve Montoya Mora Neira Ojeda Opazo Osorio Oyarzún Pacheco Palma Pinto Ponce Poblete Quezada Quintana Quiroz Rebolledo Retamal Rivas Robles Roa
Rubio Sáez Santander Segura Serrano Solís Toro Troncoso Urrutia Valdivia Velásquez Vera Villagra Villarroel Yáñez Yévenes Zurita""").split())
# Palabras con mayúscula que no son nombres de personas.
_CLINICAS = set(plano("""Paciente Pcte Hombre Mujer Varón Señor Señora Sr Sra Srta Don Doña Dr Dra Control Antecedentes Diabetes Mellitus Tipo
Exámenes Examen Función Medicamentos Medicamento Sin Con No Niega Nunca Usa Participa Participó Presión Peso Pies Test Datos Contacto Teléfono
Fono Correo Tratamiento Tto Insulina Lantus Tresiba Toujeo Levemir Novorapid Humalog Apidra Basaglar Glargina Degludec Detemir Aspart Lispro
Metformina Losartán Hemoglobina Glicosilada Glicada Creatinina Creat Solo Hija Hijo Esposo Esposa Madre Padre Acompaña Acompañante Vive Refiere
Enero Febrero Marzo Abril Mayo Junio Julio Agosto Septiembre Octubre Noviembre Diciembre Acude Consulta Nombre Rut Run Edad Ingresa Mantiene
Actual Actualmente Se Su La El Los Las Al En Por Para Trae Viene Histerectomía Hemodiálisis Indicaciones Plan Nació Cursa Recibe Última Último
Hospital Clínica Centro Cesfam Servicio Unidad Día Mellitus Solostar Flexpen Norma Técnica Examen Físico Datos Motivo Atención Ficha Evaluación Teleconsulta
Laboratorio Toma Diagnóstico Derivado Derivada Embarazo Enfermedad Renal Crónica Velocidad Filtración Glomerular Hipertensión Arterial Dislipidemia Diabético Diabética Hipertenso Hipertensa""").split())

_COMUNAS = """Algarrobo|Alto Hospicio|Ancud|Andacollo|Angol|Antofagasta|Arauco|Arica|Buin|Bulnes|Cabildo|Cabrero|Calama|Calbuco|Caldera|Cañete|Carahue|Cartagena|Casablanca|Castro|Catemu|Cauquenes|Cerrillos|Cerro Navia
Chaitén|Chanco|Chañaral|Chiguayante|Chillán Viejo|Chillán|Chimbarongo|Chonchi|Cobquecura|Codegua|Coelemu|Coihueco|Colbún|Colina|Collipulli|Coltauco|Combarbalá|Concepción|Conchalí|Concón|Constitución|Copiapó|Coquimbo|Coronel|Coyhaique|Cunco|Curacautín|Curacaví|Curanilahue|Curepto|Curicó
Dalcahue|El Bosque|El Carmen|El Monte|El Quisco|El Tabo|Estación Central|Freire|Freirina|Frutillar|Futrono|Galvarino|Gorbea|Graneros|Hualpén|Hualqui|Huechuraba|Illapel|Iquique|Isla de Maipo|La Calera|La Cisterna|La Cruz|La Florida|La Granja|La Ligua|La Pintana|La Reina|La Serena|Lampa|Lanco|Las Cabras|Las Condes|Lautaro|Lebu|Licantén|Limache|Linares|Litueche|Llanquihue|Llay ?Llay
Lo Barnechea|Lo Espejo|Lo Prado|Loncoche|Longaví|Lonquimay|Los Álamos|Los Andes|Los Ángeles|Los Lagos|Los Muermos|Los Vilos|Lota|Lumaco|Machalí|Macul|Maipú|Malloa|Marchigüe|María Pinto|Mariquina|Maule|Maullín|Melipilla|Molina|Monte Patria|Mulchén|Nacimiento|Nancagua|Navidad|Nogales|Nueva Imperial|Ñiquén|Ñuñoa|Olivar|Olmué|Osorno|Ovalle
Padre Hurtado|Padre Las Casas|Paillaco|Paine|Panguipulli|Panquehue|Papudo|Parral|Pedro Aguirre Cerda|Pelarco|Pelluhue|Pemuco|Pencahue|Penco|Peñaflor|Peñalolén|Petorca|Peumo|Pichidegua|Pichilemu|Pirque|Pitrufquén|Placilla|Porvenir|Pozo Almonte|Providencia|Puchuncaví|Pucón|Pudahuel|Puente Alto|Puerto Montt|Puerto Varas|Puerto Natales|Puerto Aysén|Punta Arenas|Purén|Purranque|Putaendo|Puyehue
Queilén|Quellón|Quilicura|Quillón|Quillota|Quilpué|Quinchao|Quinta Normal|Quinta de Tilcoco|Quintero|Quirihue|Rancagua|Rauco|Recoleta|Renaico|Renca|Rengo|Requínoa|Retiro|Rinconada|Río Bueno|Río Negro|Romeral|Saavedra|Salamanca|San Antonio|San Bernardo|San Carlos|San Clemente|San Esteban|San Felipe|San Fernando|San Javier|San Joaquín|San José de Maipo|San Miguel|San Nicolás|San Pedro de la Paz|San Pedro|San Rafael|San Ramón|San Rosendo|San Vicente
Santa Bárbara|Santa Cruz|Santa Juana|Santa María|Santiago|Santo Domingo|Talagante|Talca|Talcahuano|Taltal|Temuco|Teno|Teodoro Schmidt|Tierra Amarilla|Tiltil|Tocopilla|Toltén|Tomé|Traiguén|Tucapel|Valdivia|Vallenar|Valparaíso|Vicuña|Victoria|Vilcún|Villa Alegre|Villa Alemana|Villarrica|Viña del Mar|Vitacura|Yerbas Buenas|Yumbel|Yungay"""
_COMUNA = re.compile(r"(?:(?<=, )|(?<=,)|(?<=\] )|(?<= de )|(?<= en )|(?<=comuna ))(?:" + "|".join(
    sorted({v for c in _COMUNAS.replace("\n", "|").split("|") if c not in ("Retiro", "Nacimiento", "Placilla", "Caldera", "Maule") for v in (c, plano(c))}, key=len, reverse=True)) + r")\b", re.I)
# «APELLIDO, NOMBRE. RUN 1-9» y «Contacto de emergencia: Nombre (hermana)»: la posición delata el nombre.
_ANTES_DEL_RUT = re.compile(r"(?:^|[.;:|]\s+)((?:[A-ZÁÉÍÓÚÑ][\wáéíóúüñ\-]+,?\s+){1,4}[A-ZÁÉÍÓÚÑ][\wáéíóúüñ\-]+)\s*[.,;(\-]*\s*(?=(?:RUT|RUN|R\.U\.|C\.?I\.?)\b)")
_CONTACTO = re.compile(r"\b(?:contacto|avisar a|emergencias?|responsable|tutor[a]?|apoderad[oa]|acompañante|cuidador[a]?)\b[^:.;\n]{0,25}:\s*((?:[a-záéíóúüñ\-]+\s+){0,3}[a-záéíóúüñ\-]+)(?=\s*[(,\d\[+])", re.I)

# Marcas, escalas y epónimos: se escriben con mayúscula y no identifican a nadie.
_CLINICAS |= set(plano("""Glafornil Glucophage Glifage Forxiga Jardiance Duo Januvia Janumet Galvus Galvusmet Trayenta Xigduo Victoza Ozempic Trulicity Rybelsus Saxenda Wegovy
Mounjaro Invokana Onglyza Amaryl Diamicron Soliqua Xultophy Novo Novomix Rapid Humulin Insulatard Actrapid Ryzodeg Fiasp Cristalina Nph Semaglutida Liraglutida
Sitagliptina Linagliptina Vildagliptina Empagliflozina Dapagliflozina Glibenclamida Glimepirida Gliclazida Pioglitazona Atorvastatina Enalapril Amlodipino Aspirina
Levotiroxina Eutirox Barthel Zarit Epworth Glasgow Wagner Charcot Dupuytren Graves Hashimoto Cushing Addison Parkinson Alzheimer Crohn Sjogren Raynaud Baker Colles Aquiles Tinel Phalen
Lasegue Babinski Romberg Murphy Holter Doppler Papanicolaou Timed Katz Lawton Yesavage Pfeiffer Framingham Homa Hipo Isapre Fonasa Ges Auge Cesfam Cecosf Samu Posta Urgencia Poli Box
Whatsapp Whats Cambio Subo Bajo Evolución Hb Col Trab Trabaja Ahora Hoy Ayer Luego Además Pero También Estudio Estudios Protocolo Ensayo Investigación Nada Ninguno Ninguna Nac Dice Caída Refiere Niega Ant Antec Dg Fecha
Lunes Martes Miércoles Jueves Viernes Sábado Domingo Navidad Covid Pfizer Glicemia Glucosa Perfil Orina Ecografía Radiografía Fondo Ojo Pie""").split())
_DOSIS = re.compile(r"\s*(?:\w+\s)?\d+(?:[.,/]\d+)*\s?(?:mg|g|gr|ui|u|mcg|ug|ml|comp|c/|x|/|puntos|pts)", re.I)

_P = r"[A-ZÁÉÍÓÚÑ][a-záéíóúüñ]+(?:-[A-ZÁÉÍÓÚÑ][a-záéíóúüñ]+)?"
_PM = r"(?:" + _P + r"|[A-ZÁÉÍÓÚÑ]{3,})"
_SECUENCIA = re.compile(r"\b" + _PM + r"(?:\s+(?:(?:de|del|la|las|los|y)\s+){0,2}" + _PM + r"|\s+[A-ZÁÉÍÓÚÑ]\.)+")
_GATILLO = re.compile(r"\b(?:sr|sra|srta|dr|dra|don|doña|señora?|señorita|nombre|paciente|pcte|llamad[oa]|esposo|esposa|marido|pareja|cónyuge|"
                      r"hij[oa]|herman[oa]|madre|padre|mamá|papá|niet[oa]|sobrin[oa]|niet[oa]|cuidador[a]?|acompañante|contacto|vecin[oa]|tutor[a]?)\b"
                      r"[.:,]?\s*(?:\(\s*)?(" + _PM + r"(?:\s+(?:(?:de|del|la|las|los)\s+){0,2}" + _PM + r")*)", re.I)


_SUELTA = re.compile(r"(?<=[a-záéíóúñ0-9,)%\]] )[A-ZÁÉÍÓÚÑ][a-záéíóúüñ]{2,}\b")
_INICIAL = re.compile(r"(?<!vit )(?<!vitamina )\b(?:[A-ZÁÉÍÓÚÑ]\.\s?){1,3}" + _PM + r"(?:\s" + _P + r")*")
_PALABRAS = re.compile(r"[\wÁÉÍÓÚÑáéíóúüñ]+")


def _cadena(palabras, texto):
    """Cuatro palabras seguidas que empiezan con nombre conocido (en las dos primeras) y terminan en apellido conocido."""
    for grupo in zip(palabras, palabras[1:], palabras[2:], palabras[3:]):
        if grupo[3][2] in _APELLIDOS and (grupo[0][2] in _NOMBRES or grupo[1][2] in _NOMBRES) and all(len(w) >= 4 and w not in _CLINICAS for _, _, w in grupo) \
                and not texto[grupo[0][0]:grupo[3][1]].translate(_SIN_LETRAS).strip():
            yield grupo[0][0], grupo[3][1]


_SIN_LETRAS = {ord(c): None for c in "abcdefghijklmnñopqrstuvwxyzáéíóúüABCDEFGHIJKLMNÑOPQRSTUVWXYZÁÉÍÓÚÜ"}


def _en_minuscula(texto):
    """«la hija maritza soto»: nombre y apellido conocidos seguidos, o un nombre conocido tras una palabra gatillo."""
    palabras = [(m.start(), m.end(), plano(m.group())) for m in _PALABRAS.finditer(texto)]
    yield from _cadena(palabras, texto)
    for (_, _, anterior), (a, b, w), (c, d, x) in zip([(0, 0, "")] + palabras, palabras, palabras[1:]):
        if texto[b:c].strip():
            continue
        if w in _NOMBRES and x in _NOMBRES | _APELLIDOS:
            yield a, d
        elif x in _APELLIDOS and _GATILLO_SOLO.fullmatch(anterior):
            yield a, d
        elif _GATILLO_SOLO.fullmatch(w) and x in _NOMBRES:
            yield c, d


_TRATO_MAYUS = re.compile(r"\b(?:(?i:sra?|srta|don|doña|dra?|señora?)\b\.?\s+)([A-ZÁÉÍÓÚÑ]{3,}(?:[ \-][A-ZÁÉÍÓÚÑ]{3,})*)")
_APELLIDO_COMA = re.compile(r"\b[A-ZÁÉÍÓÚÑ]{4,}(?: [A-ZÁÉÍÓÚÑ]{4,}){1,2}, [A-ZÁÉÍÓÚÑ]{3,}(?: [A-ZÁÉÍÓÚÑ]{3,})?\b")


def _por_posicion(texto):
    for patron in (_ANTES_DEL_RUT, _CONTACTO):
        for m in patron.finditer(texto):
            palabras = [w for w in _PALABRAS.finditer(texto, m.start(1), m.end(1)) if plano(w.group()) not in _CLINICAS and len(w.group()) > 2
                        and not re.fullmatch(r"fono|celular|telefono|correo|mail|email|con|del|por|sin|para", plano(w.group()))]
            if palabras:
                yield palabras[0].start(), palabras[-1].end()


def _en_mayusculas(texto):
    """«SRA. NOMBRE APELLIDO» y, si el resto de la nota no va en mayúsculas, «APELLIDO APELLIDO, NOMBRE»."""
    for m in _TRATO_MAYUS.finditer(texto):
        fin = m.start(1)
        for w in list(_PALABRAS.finditer(texto, m.start(1), m.end(1)))[:4]:
            if plano(w.group()) in _CLINICAS:
                break
            fin = w.end()
        if fin > m.start(1):
            yield m.start(1), fin
    if sum(c.islower() for c in texto) > sum(c.isupper() for c in texto):
        for m in _APELLIDO_COMA.finditer(texto):
            if not any(plano(w) in _CLINICAS for w in _PALABRAS.findall(m.group())):
                yield m.start(), m.end()


_GATILLO_SOLO = re.compile(r"sra?|srta|dra?|don|dona|senora?|senorita|hij[oa]|herman[oa]|espos[oa]|marido|madre|padre|niet[oa]|sobrin[oa]|vecin[oa]|cuidadora?|pareja|nombre")


def _es_nombre_propio(palabra):
    return palabra[:1].isupper() and plano(palabra) not in _CLINICAS


def _rangos_nombres(texto):
    yield from _en_minuscula(texto)
    yield from _en_mayusculas(texto)
    yield from _por_posicion(texto)
    for m in _INICIAL.finditer(texto):
        if plano(m.group().split(".")[-1].strip().split(" ")[0]) not in _CLINICAS and not m.group().split(".")[-1].strip().isupper():
            yield m.start(), m.end()
    # Una palabra suelta con mayúscula en medio de la frase, si no es clínica ni lleva dosis, se trata como nombre o lugar.
    for m in _SUELTA.finditer(texto):
        if plano(m.group()) not in _CLINICAS and not _DOSIS.match(texto, m.end()):
            yield m.start(), m.end()
    # En _GATILLO el IGNORECASE también relaja las mayúsculas: se revisan palabra por palabra.
    for m in _GATILLO.finditer(texto):
        fin, ini = m.start(1), None
        for w in re.finditer(r"\S+", texto[m.start(1):m.end(1)]):
            t, limpio = w.group(), w.group().strip(".,;:()")
            if _es_nombre_propio(limpio) and not limpio.isupper() or (limpio.isupper() and plano(limpio) in _NOMBRES | _APELLIDOS):
                ini = m.start(1) + w.start() if ini is None else ini
                fin = m.start(1) + w.start() + len(limpio)
            elif ini is not None and t in ("de", "del", "la", "las", "los"):
                continue
            else:
                break
        if ini is not None:
            yield ini, fin
    for m in _SECUENCIA.finditer(texto):
        palabras = [(m.start() + w.start(), m.start() + w.end(), w.group()) for w in re.finditer(r"[\wÁÉÍÓÚÑáéíóúüñ]+", m.group())]
        while palabras and (plano(palabras[0][2]) in _CLINICAS or palabras[0][2].islower()):
            palabras.pop(0)
        utiles = [w for w in palabras if w[2][0].isupper() and plano(w[2]) not in _CLINICAS]
        if not all(w[2].isupper() for w in utiles):  # «Tiene ERC»: una sigla no es parte de un nombre
            utiles = [w for w in utiles if not w[2].isupper()]
        if not utiles:
            continue
        # Dos o más palabras con mayúscula que no son clínicas se tratan como nombre, aunque no estén en las listas:
        # es preferible ocultar de más («Fiestas Patrias») que dejar pasar un apellido poco frecuente.
        mayusculas = all(w[2].isupper() for w in utiles)
        conocidas = [w for w in utiles if plano(w[2]) in _NOMBRES | _APELLIDOS]
        if len(utiles) >= 2 and (conocidas or not mayusculas):
            yield utiles[0][0], utiles[-1][1]


def anonimizar(texto):
    """Devuelve (texto con máscaras, lista de valores ocultados)."""
    valores, rangos = [], []
    for patron, marca in ((_CORREO, "CORREO"), (_RUT, "RUT"), (_TELEFONO, "TELEFONO"), (_DIRECCION, "DIRECCION")):
        for m in patron.finditer(texto):
            rangos.append((m.start(), m.end(), marca))
    for patron, marca in ((_ANUNCIADO, "TELEFONO"), (_VIVE_EN, "DIRECCION")):
        rangos += [(m.start(1), m.end(1), marca) for m in patron.finditer(texto)]
    rangos += [(m.start(), m.end(), marca) for patron, marca in ((_NUMERO_LARGO, "TELEFONO"), (_OTRO_TELEFONO, "TELEFONO"), (_CALLE, "DIRECCION"), (_COMUNA, "DIRECCION")) for m in patron.finditer(texto)]
    for a, b in _rangos_nombres(texto):
        rangos.append((a, b, "NOMBRE"))
    # Las partes de un correo («nombre.apellido@») suelen repetirse como nombre en el texto.
    for correo in _CORREO.findall(texto):
        for parte in re.findall(r"[a-zñ]{4,}", plano(correo.split("@")[0])):
            rangos += [(m.start(), m.end(), "NOMBRE") for m in re.finditer(r"\b" + parte + r"\b", plano(texto))
                       if texto[m.start()].isupper() and parte not in _CLINICAS]
    # Cada palabra de un nombre ya detectado se oculta en todo el texto.
    partes = {w for a, b, k in rangos if k == "NOMBRE" for w in re.findall(r"[\wÁÉÍÓÚÑáéíóúüñ]{3,}", texto[a:b]) if w[0].isupper()}
    for w in partes:
        rangos += [(m.start(), m.end(), "NOMBRE") for m in re.finditer(r"\b" + re.escape(w) + r"\b", texto)]
    salida, pos = [], 0
    unidos = []
    for a, b, marca in sorted(rangos, key=lambda r: (r[0], -r[1])):
        if unidos and a < unidos[-1][1]:  # se superponen: se oculta todo el tramo, sin dejar la cola a la vista
            unidos[-1][1] = max(b, unidos[-1][1])
        else:
            unidos.append([a, b, marca])
    for a, b, marca in unidos:
        salida += [texto[pos:a], f"[{marca}]"]
        valores.append(texto[a:b])
        pos = b
    return "".join(salida) + texto[pos:], valores


def fugas(salida, valores=()):
    """Datos personales que siguen visibles en `salida`: valores conocidos más patrones de RUT, correo y teléfono."""
    halladas = [v for v in valores if v and v in salida]
    for patron in (_CORREO, _RUT, _TELEFONO):
        halladas += patron.findall(salida)
    return halladas
