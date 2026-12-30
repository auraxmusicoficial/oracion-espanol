"""Guion de la oración (IA gratis: Groq). Español latinoamericano.
Formato que fazia o canal crescer: oração direcionada a quem assiste, gentil, pedindo o nome de alguém nos comentários."""
import json, random, re
from comum import EST, ler, salvar
from ia import gerar

# (nombre de la oración — es el título y lo que la gente busca, tema para la IA)
ORACIONES = [("Oración por la Familia que Está Lejos", "familia separada por la distancia o la migración"),
             ("Oración por el Trabajo de Cada Día", "trabajo duro, cansancio y provisión"), ("Oración por la Salud de Mis Padres", "salud de los padres mayores"),
             ("Oración por Mis Hijos", "protección y camino de los hijos"), ("Oración para la Madre Cansada", "madres agotadas que cargan todo"),
             ("Oración por las Deudas", "deudas, cuentas y provisión"), ("Oración por un Hogar en Paz", "peleas en casa y paz en el hogar"),
             ("Oración de Protección en el Camino", "protección en la calle, el transporte y los viajes"), ("Oración por un Milagro", "un milagro urgente"),
             ("Oración de Sanidad", "enfermedad y sanidad"), ("Oración por el Matrimonio", "matrimonio en crisis"),
             ("Oración por los Abuelos", "abuelos y personas mayores"), ("Oración para Abrir Caminos", "puertas cerradas y nuevas oportunidades"),
             ("Oración de Gratitud", "gratitud por lo sencillo"), ("Oración contra la Ansiedad", "ansiedad y preocupación"),
             ("Oración por el Hijo que se Alejó", "un hijo alejado de casa o de Dios"), ("Oración por la Casa Propia", "el sueño de la casa propia"),
             ("Oración por los Que Están Solos", "soledad y tristeza"), ("Oración Contra el Miedo", "miedo al futuro"),
             ("Oración por un Nuevo Empleo", "desempleo y búsqueda de trabajo")]
ORACOES = ORACIONES
NOITE = [("Oración para Dormir en Paz", "sueño tranquilo y descanso"), ("Oración de la Noche", "entregar el día a Dios y descansar"),
         ("Oración para Calmar la Mente", "paz en la mente antes de dormir"), ("Oración de Protección Nocturna", "protección durante la noche")]
PERIODO = {"manha": ("esta mañana", "buenos días"), "tarde": ("esta tarde", "buenas tardes"), "noite": ("esta noche", "buenas noches")}

SISTEMA = """Escribes oraciones cortas (Shorts de 40 a 50 segundos) para el canal cristiano "Abrazo del Padre", en ESPAÑOL LATINOAMERICANO natural (México).
Quien habla es un NARRADOR que ora por quien mira (NUNCA hables como si fueras Jesús o Dios en primera persona).
Tono: tierno, cálido, real, como un amigo que ora por ti; nunca agresivo, nunca promesas de sanidad o dinero, sin miedo, sin culpa,
sin presión ("escribe amén o...", "si pasas de largo...", "comparte o...") — esa manipulación está prohibida.
Cada video debe sentirse hecho a mano y distinto del anterior: detalles concretos de la vida real, no frases genéricas de iglesia.
Reglas:
- La PRIMERA frase es el gancho: máximo 10 palabras, habla directo a la situación exacta de quien mira (ej.: "Mañana te llaman en esa sala de espera.").
  Nunca empieces con "¿Alguna vez", "¿Te sientes", "Buenos días/tardes/noches", "Si tú".
- Cita con tus palabras UN versículo de la Biblia, con la referencia EN PALABRAS (ej.: "como dice el Salmo veintitrés").
- Frases habladas cortas, con pausas (usa puntos suspensivos ... ). Sin emojis. Números en palabras.
- Termina con "Amén" y después UNA frase corta de cierre con UNA sola invitación, la que se pide. Nunca "adiós", "gracias por ver".
"""

FORMATOS = {
    "momento": "Una oración para UN momento muy específico: {x}. Nombra el momento en la primera frase, descríbelo con 1 o 2 detalles concretos "
               "(lo que la persona ve, tiene en la mano o siente) y ora exactamente por eso.",
    "versiculo": "Toma UN versículo de la Biblia que hable de {x}. Explica qué significa en palabras sencillas con una imagen de la vida diaria y luego una oración corta basada en él.",
    "pergunta": "Hazle a quien mira UNA pregunta honesta sobre {x} que la gente de verdad quiera responder en los comentarios (no de sí/no), comparte una frase de esperanza "
                "y ora brevemente por todos los que respondan.",
    "bencao": "Declara una bendición sobre quien mira para {x} (\"Que tú...\", \"Pido que...\"), concreta y cálida, como alguien que pone la mano en su hombro.",
}
MOMENTOS = ["la noche antes de una entrevista de trabajo", "esperando resultados médicos", "camino a un trabajo que te pesa", "despierto a las tres de la mañana",
            "justo antes de una conversación difícil", "sentado en la sala de espera de un hospital", "después de pelear con alguien que amas",
            "la noche antes de una operación", "cuando llega la renta y la cuenta está casi vacía", "el primer día en un trabajo nuevo",
            "extrañando a alguien que ya partió", "estudiando la noche antes de un examen", "cuando tu hijo adolescente deja de hablarte",
            "la hora de la comida en un día pesado", "un lunes que ya se siente pesado", "cuidando a tu mamá o a tu papá ya mayor",
            "al terminar un turno de noche", "la primera semana lejos de tu tierra", "doblando ropa con el corazón cansado", "esperando una llamada importante",
            "acostando a los niños después de un día difícil", "sentado en el carro antes de entrar a la casa", "un cumpleaños que se siente solo",
            "mirando las cuentas sobre la mesa de la cocina", "regresando a casa después de una mala noticia", "la primera Navidad sin alguien",
            "los días de prisa antes de Navidad", "una noche tranquila de diciembre", "los últimos días del año", "empezando el año nuevo con miedo",
            "trabajando lejos de tu familia", "la posada con la familia dividida"]
TEMAS_CURTOS = ["la ansiedad", "la soledad", "una mamá cansada", "las deudas", "un matrimonio en crisis", "tus hijos", "la sanidad", "volver a empezar",
                "pensar demasiado", "el cansancio en el trabajo", "un corazón roto", "la protección de tu casa", "una decisión importante", "la gratitud",
                "un hijo que se alejó", "el descanso", "el miedo al futuro", "encontrar trabajo", "el perdón", "la esperanza en tiempos oscuros",
                "la paz de la Navidad", "un año nuevo"]
CTAS = {"momento": ["invítalos a escribir en los comentarios el momento que están viviendo, para que otros oren también",
                    "invítalos a enviar esto a la persona que está viviendo esto ahora mismo"],
        "versiculo": ["invítalos a guardar este versículo para el día que lo necesiten", "invítalos a escribir el versículo en los comentarios para hacerlo suyo"],
        "pergunta": ["recuérdales responder la pregunta en los comentarios; oraremos por cada respuesta"],
        "bencao": ["invítalos a seguir el canal para recibir la bendición de mañana", "invítalos a escribir su nombre en los comentarios para recibir esta bendición"]}
PROIBIDO_TIT = re.compile(r"encuentra (paz|calma|descanso|consuelo|fuerza)|esta oraci[oó]n es para ti|con esta oraci[oó]n|ora conmigo|en sus brazos|una oraci[oó]n (para|por)|oraci[oó]n poderosa", re.I)
GANCHOS = ["una frase corta y directa sobre la situación exacta (ej.: 'Mañana dicen tu nombre en esa sala de espera.')",
           "una escena pequeña y concreta con un objeto (ej.: 'Tu celular está boca abajo en la mesa... y lo revisas otra vez.')",
           "una pregunta corta que NO sea '¿alguna vez' ni '¿te sientes' (ej.: '¿Quién te enseñó que tienes que cargar esto solo?')",
           "una verdad sorprendente del versículo dicha en palabras sencillas (ej.: 'Dios nunca te pidió tenerlo todo resuelto.')",
           "hablando como un amigo sentado a su lado (ej.: 'Oye... ya sé que hoy fue mucho.')"]


def _recentes():
    return [p.get("titulo", "") for p in ler(EST / "publicacoes.json", [])[-20:]]


def escolher_tema(periodo):
    if especial():
        return "bencao", especial()[1]
    usados = ler(EST / "temas_usados.json", [])
    fmts = [f for f in FORMATOS if f not in usados[-2:]] or list(FORMATOS)
    fmt = random.choice(fmts)
    base = MOMENTOS if fmt == "momento" else TEMAS_CURTOS
    livres = [x for x in base if x not in usados[-30:]] or base
    fortes = [t for t in livres if re.search(r"paz|famil|mam|madre|hij|noche|dormir|descanso|ansiedad|navidad", t, re.I)]
    x = random.choice(fortes) if fortes and random.random() < 0.6 else random.choice(livres)   # 27/12/2026: paz, família, mãe e noite funcionam mais
    salvar(EST / "temas_usados.json", (usados + [fmt, x])[-80:])
    return fmt, x


TIT_BUSCA = ("con las palabras que la gente BUSCA en YouTube al inicio (ej.: 'Oración para dormir en paz esta noche', "
             "'Oración por mis hijos hoy'), de 4 a 9 palabras")
TIT_SENTIMENTO = ("una frase corta que habla al SENTIMIENTO de quien mira, SIN empezar con 'Oración' (ej.: 'Para quien está sin fuerzas hoy', "
                  "'Escucha esto antes de dormir', 'Dios vio cada lágrima tuya'), de 4 a 8 palabras")


def criar(periodo="manha", tema=None, palavras=(85, 112), estilo_titulo="busca"):
    """estilo_titulo alterna dia a dia entre 'busca' e 'sentimento' (27/12/2026)."""
    fmt, x = tema if isinstance(tema, tuple) else escolher_tema(periodo)
    quando, _ = PERIODO[periodo]
    cta = random.choice(CTAS[fmt]); gancho = random.choice(GANCHOS)
    recentes = _recentes()
    aberturas = ler(EST / "aberturas.json", [])
    pedido = f"""FORMATO: {FORMATOS[fmt].format(x=x)}
Se publica {quando}. Invitación al final: {cta}.
Estilo del gancho de la primera frase: {gancho}. NO empieces con "Si tú"/"Si estás" y nunca uses "haz una pausa"/"detente un momento".
Escribe el texto HABLADO con {palavras[0]} a {palavras[1]} palabras (unos 45 segundos).
NO repitas estas aperturas recientes: {json.dumps(aberturas[-10:], ensure_ascii=False)}
El título NO debe parecerse a estos títulos recientes (otra estructura, otras palabras): {json.dumps(recentes, ensure_ascii=False)}
Responde solo en JSON (todo en español):
{{"titulo": "{TIT_SENTIMENTO if estilo_titulo == "sentimento" else TIT_BUSCA}; específico de ESTE video, como lo diría una persona real (sin mayúsculas de clickbait)",
 "tela_final": "la misma invitación escrita para la pantalla, máximo 6 palabras (ej.: 'Escribe tu momento abajo', 'Guarda este versículo')",
 "versiculo_ref": "SOLO con números, ej.: Salmo 23:1",
 "frase_tela": "la idea principal en máximo 10 palabras, con tus palabras",
 "texto": "texto hablado",
 "descricao": "2 líneas para la descripción",
 "hashtags": ["de 4 a 6 hashtags ESPECÍFICOS de este tema y sentimiento, los más importantes primero (ej.: #ansiedad #paz #dormir #familia), variando; puede terminar con #oracion"]}}"""
    for tentativa in range(5):
        r = json.loads(gerar(pedido, sistema=SISTEMA, json_saida=True))
        txt = r.get("texto", "").strip(); low = txt.lower(); tit = r.get("titulo", "")
        n = len(txt.split()); problemas = []
        if n < palavras[0] - 8 or n > palavras[1] + 12:
            problemas.append(f"el texto hablado debe tener de {palavras[0]} a {palavras[1]} palabras (tiene {n})")
        primeira = re.split(r"(?<=[.!?…])\s", txt)[0]
        if len(primeira.split()) > 12 or low.lstrip("¿¡").startswith(("alguna vez", "te sientes", "buenos días", "buenas tardes", "buenas noches", "si tú", "si estás")):
            problemas.append("la primera frase debe ser un gancho de máximo 10 palabras, sin '¿alguna vez'/'¿te sientes'/'si tú'/saludos")
        if re.search(r"haz una pausa|detente (un|por un) momento", low):
            problemas.append("no uses 'haz una pausa'/'detente un momento'")
        if PROIBIDO_TIT.search(tit):
            problemas.append("el título usa una frase de plantilla gastada; escribe un título fresco y específico")
        rec = [t.lower() for t in recentes]
        if any(" ".join(tit.lower().split()[:2]) == " ".join(t.split()[:2]) for t in rec):
            problemas.append("el título empieza igual que un título reciente; cámbialo")
        if re.search(r"\d", txt):
            problemas.append("escribe todos los números y referencias bíblicas EN PALABRAS en el texto hablado")
        depois = low.rsplit("amén", 1)[-1] if "amén" in low else ""
        if "amén" not in low:
            problemas.append("incluye 'Amén' antes de la frase de cierre")
        elif len(depois.split()) < 4:
            problemas.append("después de 'Amén' agrega UNA frase corta de cierre con la invitación pedida")
        if re.search(r"escribe am[eé]n|pasas de largo|mala suerte|no ignores", low):
            problemas.append("quita cualquier presión o manipulación de la invitación")
        if not problemas:   # conferencia bíblica
            try:
                ck = json.loads(gerar(f"Bible check. Reference given: {r.get('versiculo_ref')}. Spanish text that paraphrases it: \"{txt}\". "
                                      "Does the paraphrase really match what that exact verse says (any common translation)? "
                                      'Answer JSON: {"ok": true/false, "correct_ref": "the right reference with numbers if you know it, else empty"}',
                                      sistema="You are a careful Bible scholar.", json_saida=True, max_tokens=200))
                if not ck.get("ok"):
                    problemas.append(f"el versículo citado no corresponde a {r.get('versiculo_ref')}"
                                     + (f" (es {ck['correct_ref']}: usa esa referencia, también en el texto)" if ck.get("correct_ref") else "; elige un versículo del que estés seguro"))
            except Exception as e:
                print("conferencia bíblica no disponible:", str(e)[:80])
        if not problemas:
            break
        pedido += "\nATENCIÓN, rehazlo: " + "; ".join(problemas) + "."
    salvar(EST / "aberturas.json", (aberturas + [" ".join(r.get("texto", "").split()[:10])])[-30:])
    r.update({"tema": x, "nome_oracao": x, "formato": fmt, "periodo": periodo})
    def _maiuscula(t):
        t = (t or "").strip(); i = next((k for k, c in enumerate(t) if c.isalpha()), None)
        return t if i is None else t[:i] + t[i].upper() + t[i + 1:]
    r["titulo"] = _maiuscula(r.get("titulo")); r["tela_final"] = _maiuscula(r.get("tela_final"))
    r["fim_tela"] = (r.get("tela_final") or "Sigue el canal para mañana").strip(" '\"“”")
    return r


if __name__ == "__main__":
    import sys
    print(json.dumps(criar(sys.argv[1] if len(sys.argv) > 1 else "manha"), ensure_ascii=False, indent=1))


# 30/12/2026: fechas especiales (solo esos días; después vuelve a lo normal solo)
ESPECIALES = {"12-31": ("Oración de Fin de Año", "agradecer a Dios por todo lo vivido este año, entregarle los dolores y las pérdidas, y despedir el año en paz"),
              "01-01": ("Oración para Empezar el Año Nuevo", "empezar el año nuevo con fe, paz, amor, alegría, salud, logros y la luz de Dios cada día")}


def especial():
    from datetime import datetime
    from comum import BRT
    return ESPECIALES.get(datetime.now(BRT).strftime("%m-%d"))
