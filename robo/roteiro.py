"""Guion de la oración (IA gratis: Groq). Español latinoamericano.
Formato que fazia o canal crescer: oração direcionada a quem assiste, gentil, pedindo o nome de alguém nos comentários."""
import json, random
from comum import EST, ler, salvar
from ia import gerar

# (nombre de la oración — es el título y lo que la gente busca, tema para la IA)
ORACIONES = [("Oración de Sanidad", "sanidad y salud del cuerpo"), ("Oración de Liberación", "liberación de todo lo que oprime"),
             ("Oración para Abrir Caminos", "puertas y caminos abiertos"), ("Oración por la Familia", "protección y unión de la familia"),
             ("Oración de Protección", "protección de Dios en el día y en el camino"), ("Oración contra la Ansiedad", "ansiedad y paz en el corazón"),
             ("Oración por la Economía", "provisión, deudas y milagro financiero"), ("Oración de Gratitud", "gratitud a Dios"),
             ("Oración por los Hijos", "hijos y nietos"), ("Oración por el Matrimonio", "matrimonio y hogar"),
             ("Oración del Perdón", "perdón y nuevo comienzo"), ("Oración de Consuelo", "duelo, dolor y consuelo"),
             ("Oración de Fe", "fe que mueve montañas"), ("Oración por el Trabajo", "trabajo y empleo"),
             ("Oración de Fortaleza", "fuerza para no rendirse"), ("Oración de Sabiduría", "sabiduría en las decisiones"),
             ("Oración de Esperanza", "esperanza en días difíciles"), ("Oración contra el Miedo", "liberación del miedo"),
             ("Oración del Amor de Dios", "el amor de Dios que abraza"), ("Oración por un Milagro", "un milagro en la vida")]
ORACOES = ORACIONES
NOITE = [("Oración para Dormir en Paz", "sueño tranquilo y descanso"), ("Oración de la Noche", "entregar el día a Dios y descansar"),
         ("Oración para Calmar la Mente", "paz en la mente antes de dormir"), ("Oración de Protección Nocturna", "protección durante la noche")]
PERIODO = {"manha": ("esta mañana", "buenos días"), "tarde": ("esta tarde", "buenas tardes"), "noite": ("esta noche", "buenas noches")}

SISTEMA = """Escribes oraciones para el canal cristiano "Abrazo del Padre" (Shorts de ~1min45), en ESPAÑOL latinoamericano neutro.
Quien habla es un NARRADOR que ora por la persona (NUNCA hables como si fueras Jesús o Dios en primera persona).
Tono: manso, acogedor, reverente; nunca agresivo, nunca promesas absolutas de sanidad o dinero, nada de miedo o culpa.
Estructura:
1) GANCHO en los primeros 3 segundos ligado a un MOMENTO DE LA RUTINA o a un DOLOR real de quien mira, cambiando en cada video
   (ej.: "Antes de comenzar tu día, haz una pausa y ora conmigo...", "Antes de dormir esta noche, entrégale todo a Dios...",
   "Si hoy despertaste con el corazón apretado, esta oración es para ti...", "Antes de salir de casa, cubre a tu familia con esta oración...").
   Di el NOMBRE DE LA ORACIÓN en la primera o segunda frase. NO empieces con "Buenos días/Buenas tardes/Buenas noches";
   un saludo del horario puede aparecer en medio, natural, y solo el del horario correcto ({saudacao}).
2) invitación corta a escribir en los comentarios SU NOMBRE y el de quien quiere bendecir;
3) la oración, hablando con Dios ("Señor...", "Padre..."), personal y realista (cansancio, preocupaciones, familia, trabajo),
   citando con palabras propias UN versículo (referencia EN PALABRAS, ej.: "como dice el Salmo veintitrés");
4) "Amén";
5) justo después del Amén: "Si recibes esta oración, escribe en los comentarios: '<FRASE>'" (la FRASE es corta, de 3 a 6 palabras,
   ligada al tema, exactamente igual al campo frase_comentario); luego pide compartir con quien lo necesita y SUSCRIBIRSE al canal
   para recibir una oración cada día; la ÚLTIMA frase es de consuelo (ej.: "y recuerda: no estás caminando solo").
   NUNCA termines con "adiós", "hasta la próxima" ni "gracias por ver".
Frases cortas, con pausas (usa puntos suspensivos ... ). Sin emojis en el texto hablado. Escribe los números con letras."""


def escolher_tema(periodo):
    usados = ler(EST / "temas_usados.json", [])
    base = NOITE + [o for o in ORACIONES if "Miedo" in o[0] or "Ansiedad" in o[0] or "Consuelo" in o[0]] if periodo == "noite" else ORACIONES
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
{{"titulo": "título con promesa y emoción, de 5 a 9 palabras, que contenga el tipo de oración, al estilo: 'Antes de Dormir, Haz Esta Oración de Protección', 'Esta Oración es Para Quien Necesita Sanidad Hoy', 'Antes de Salir de Casa, Ora por tu Familia'",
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
            problemas.append("falta: después del Amén, 'Si recibes esta oración, escribe en los comentarios:' con la frase_comentario")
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
