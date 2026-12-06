"""Guion de la oración (IA gratis: Groq). Español latinoamericano.
Formato que fazia o canal crescer: oração direcionada a quem assiste, gentil, pedindo o nome de alguém nos comentários."""
import json, random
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

SISTEMA = """Escribes oraciones para el canal cristiano "Abrazo del Padre" (Shorts de ~1min45), en ESPAÑOL latinoamericano neutro.
Quien habla es un NARRADOR que ora por la persona (NUNCA hables como si fueras Jesús o Dios en primera persona).
Tono: manso, acogedor, reverente; nunca agresivo, nunca promesas absolutas de sanidad o dinero, nada de miedo o culpa.
Estructura:
1) EMPIEZA con UN versículo corto dicho con tus palabras y con la referencia en palabras (máx. 20 palabras, ej.: "Isaías cuarenta y uno,
   versículo diez dice: no temas, porque yo estoy contigo..."), y enseguida conéctalo con una SITUACIÓN REAL de la vida diaria de quien mira
   (la madre cansada, el trabajador que sale de madrugada, la familia que está lejos...). Cambia el versículo y la situación en cada video.
   Di el NOMBRE DE LA ORACIÓN en la segunda o tercera frase. NO empieces con "Buenos días/Buenas tardes/Buenas noches";
   un saludo del horario puede aparecer en medio, natural, y solo el del horario correcto ({saudacao}).
2) invitación corta a escribir en los comentarios SU NOMBRE y el de quien quiere bendecir;
3) la oración, hablando con Dios ("Señor...", "Padre..."), personal y realista (cansancio, preocupaciones, familia, trabajo),
   citando con palabras propias UN versículo (referencia EN PALABRAS, ej.: "como dice el Salmo veintitrés");
4) "Amén";
5) justo después del Amén: "Si esta oración tocó tu corazón, escribe en los comentarios: '<FRASE>'" (la FRASE es corta, de 3 a 6 palabras,
   ligada al tema, exactamente igual al campo frase_comentario); luego pide compartir con quien lo necesita y SUSCRIBIRSE al canal
   para recibir una oración cada día; la ÚLTIMA frase es de consuelo (ej.: "y recuerda: no estás caminando solo").
   NUNCA termines con "adiós", "hasta la próxima" ni "gracias por ver".
Frases cortas, con pausas (usa puntos suspensivos ... ). Sin emojis en el texto hablado. Escribe los números con letras."""


def escolher_tema(periodo):
    usados = ler(EST / "temas_usados.json", [])
    base = NOITE + [o for o in ORACIONES if "Miedo" in o[0] or "Ansiedad" in o[0] or "Solos" in o[0]] if periodo == "noite" else ORACIONES
    livres = [o for o in base if o[0] not in usados[-14:]] or base
    nome, tema = random.choice(livres)
    salvar(EST / "temas_usados.json", (usados + [nome])[-60:])
    return nome, tema


def criar(periodo="manha", tema=None, palavras=(240, 280)):
    nome, tema = (tema, tema) if isinstance(tema, str) else (tema or escolher_tema(periodo))
    quando, saudacao = PERIODO[periodo]
    aberturas = ler(EST / "aberturas.json", [])
    pedido = f"""Nombre de la oración: {nome}. Tema: {tema}. Horario: {quando}.
Escribe el texto HABLADO con {palavras[0]} a {palavras[1]} palabras (el video dura ~1min45 con voz pausada).
NO repitas ninguna de estas aperturas recientes: {json.dumps(aberturas[-10:], ensure_ascii=False)}
Responde solo en JSON (todo en español):
{{"titulo": "título emocional dirigido a una persona real, de 5 a 10 palabras, que contenga el tipo de oración, al estilo: 'Para la Madre Cansada: Esta Oración es Para Ti', 'Si Tu Familia Está Lejos, Haz Esta Oración Hoy', 'Para Quien Sale a Trabajar de Madrugada: Oración de Protección'",
 "frase_comentario": "frase corta de 3 a 6 palabras que la persona escribirá en los comentarios, ligada al tema, ej.: 'Señor, guía mis pasos', 'Recibo tu sanidad, amén'",
 "versiculo_ref": "SOLO con números, ej.: Salmos 23:1 o Filipenses 4:7 (aparece escrito en la pantalla)",
 "frase_tela": "la idea del versículo en hasta 12 palabras, con tus palabras",
 "texto": "texto hablado",
 "descricao": "2 líneas para la descripción, con el nombre de la oración",
 "hashtags": ["#oración", "#dios", "#jesús", "... 5 a 7 en total, incluyendo una con el tipo de oración"]}}"""
    sistema = SISTEMA.replace("{saudacao}", saudacao)
    errado = [x for p, (q, sd) in PERIODO.items() if p != periodo for x in (q, sd)]
    usadas = {" ".join(a.lower().split()[:5]) for a in aberturas[-10:]}
    primeiras = {a.lower().split()[0] for a in aberturas[-2:] if a.split()}
    for tentativa in range(4):
        r = json.loads(gerar(pedido, sistema=sistema, json_saida=True))
        txt = r.get("texto", "").lower()
        inicio = " ".join(txt.split()[:5])
        problemas = []
        if len(txt.split()) < palavras[0] - 15:
            problemas.append(f"escribe AL MENOS {palavras[0]} palabras")
        if any(e in txt for e in errado):
            problemas.append("no uses el saludo de otro horario")
        if txt.startswith(("buenos días", "buenas tardes", "buenas noches")) or inicio in usadas:
            problemas.append("empieza de una forma NUEVA, ligada al tema, sin 'buenos días'")
        if "nombre" not in txt:
            problemas.append("pide el nombre de la persona y el de quien quiere bendecir")
        if "suscr" not in txt[-400:]:
            problemas.append("al final pide suscribirse al canal")
        fc = (r.get("frase_comentario") or "").lower().strip(" '\"“”.")
        if not fc or fc[:12] not in txt[-600:]:
            problemas.append("falta: después del Amén, 'Si esta oración tocó tu corazón, escribe en los comentarios:' con la frase_comentario")
        if not problemas:
            break
        pedido += "\nATENCIÓN, rehazlo: " + "; ".join(problemas) + "."
    salvar(EST / "aberturas.json", (aberturas + [" ".join(r.get("texto", "").split()[:12])])[-30:])
    r.update({"tema": tema, "nome_oracao": nome, "periodo": periodo})
    if r.get("frase_comentario"):
        r["fim_tela"] = "Escribe en los comentarios:\\N“{}”".format(r["frase_comentario"].strip(" '\"“”."))
    return r


if __name__ == "__main__":
    import sys
    print(json.dumps(criar(sys.argv[1] if len(sys.argv) > 1 else "manha"), ensure_ascii=False, indent=1))
