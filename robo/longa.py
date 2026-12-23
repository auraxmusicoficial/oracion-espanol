"""ORACIÓN LARGA DIARIA do Abrazo del Padre (10–15 min, horizontal 16:9, em espanhol).
Visual: vídeos e imagens do Pixabay (grátis, uso comercial) com filtro de tema + conferência da Groq (Qwen), sem repetir
(estado/pixabay_usados.json); imagens ganham o efeito 3D. Voz Kokoro Alex em partes, música original, legendas embaixo,
capa 1280x720 e capítulos na descrição. Uso: python3 longa.py [teste]"""
import base64, json, os, random, re, subprocess, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from comum import BRT, EST, FONTES, RAIZ, dur, ler, run, salvar
from ia import gerar

W, H, FPS = 1920, 1080, 30
HORA = "22:00"   # Brasília (= 19h no México)
PROIBIDO = re.compile(r"christmas|xmas|nativity|santa|ornament|halloween|easter egg|bunny|blood|zombie|skull|horror|statue of "
                      r"liberty|toy|figurine|lego|cartoon|anime|money|bitcoin|politic|flag|text|quote|typography|card|banner", re.I)
# (as imagens escuras/assustadoras e as com cidade/prédios saem pela conferência do Gemini)
BUSCAS_VID = ["family praying", "mother praying", "people praying church", "praying hands", "grandmother hands", "sunrise city",
              "worker morning", "father child", "family hug", "candle prayer", "bible reading", "sunrise clouds", "church light"]
BUSCAS_IMG = ["family praying", "woman praying", "man praying", "praying hands", "church prayer", "grandmother", "family together",
              "bible", "candle church", "sunrise city"]
SECOES = [("Palabra para comenzar", "leer con tus palabras un salmo corto y conectarlo con la vida diaria; pedir el nombre en los comentarios"),
          ("Por los que amas", "familia, hijos, padres y los que están lejos"),
          ("Por tu trabajo y tu pan", "trabajo, cansancio, cuentas y provisión"),
          ("Por tu salud", "sanidad del cuerpo, descanso y fuerzas"),
          ("Por tu casa", "paz en el hogar, reconciliación y protección"),
          ("Por tus sueños", "caminos abiertos, casa propia, nuevas oportunidades"),
          ("Bendición final", "gratitud, Amén, pedir compartir y suscribirse")]


def pixabay(tipo, q, pagina=1):
    k = os.environ["PIXABAY_KEY"]
    base = "https://pixabay.com/api/videos/" if tipo == "video" else "https://pixabay.com/api/"
    extra = "" if tipo == "video" else "&orientation=horizontal&min_width=1920&image_type=photo"
    url = f"{base}?key={k}&q={urllib.parse.quote(q)}&per_page=60&page={pagina}&safesearch=true{extra}"
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60)).get("hits", [])


def baixar(url, saida):
    subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0", "--max-time", "180", "-o", str(saida), url], check=True)
    return saida


def candidatos(rnd, n_vid, n_img):
    usados = set(ler(EST / "pixabay_usados.json", []))
    vids, imgs = [], []
    for q in rnd.sample(BUSCAS_VID, len(BUSCAS_VID)):
        for h in pixabay("video", q, rnd.randint(1, 3)):
            v = h["videos"].get("large") or {}
            if h["id"] in usados or PROIBIDO.search(h.get("tags", "")) or v.get("width", 0) < 1920 or h.get("duration", 0) < 6:
                continue
            if all(h["id"] != x["id"] for x in vids):
                vids.append({"id": h["id"], "url": v["url"], "thumb": h["videos"]["medium"].get("thumbnail") or v.get("thumbnail"),
                             "tags": h.get("tags", ""), "dur": h["duration"]})
        if len(vids) >= n_vid * 2:
            break
    for q in rnd.sample(BUSCAS_IMG, len(BUSCAS_IMG)):
        for h in pixabay("imagem", q, rnd.randint(1, 4)):
            if h["id"] in usados or PROIBIDO.search(h.get("tags", "")) or any(h["id"] == x["id"] for x in imgs):
                continue
            imgs.append({"id": h["id"], "url": h["largeImageURL"], "thumb": h["webformatURL"], "tags": h.get("tags", "")})
        if len(imgs) >= n_img * 2:
            break
    rnd.shuffle(vids); rnd.shuffle(imgs)
    return vids[: n_vid * 2], imgs[: n_img * 2]


def aprovar(itens, pasta):
    """Gemini olha as miniaturas e diz quais servem para um vídeo de oração cristã (bonitas, sem texto, no tema)."""
    k = os.environ.get("GEMINI_KEY")
    if not itens:
        return itens
    if not k:   # sem Gemini: a Groq (Qwen) olha as miniaturas
        import visao
        arqs = []
        for i, it in enumerate(itens):
            f = Path(pasta) / f"mini_{i}.jpg"
            try:
                baixar(it["thumb"], f); arqs.append(f)
            except Exception:
                arqs.append(f)
        ok = visao.escolher(arqs, "These thumbnails are candidates for a calm Christian prayer video. Approve only beautiful, reverent "
                            "images that fit (Jesus, prayer, light, cross, heaven, peaceful nature, Bible, candles). Reject: dark or sad/scary "
                            "faces, crown of thorns close-ups, city buildings, drawings, paintings, cartoons or 3D renders, double exposures, written text or watermarks, Christmas or "
                            "nativity toys, scary or bloody, low quality, unrelated.", modo="ok")
        return [itens[i] for i in ok]
    partes = []
    for i, it in enumerate(itens):
        f = Path(pasta) / f"mini_{i}.jpg"
        try:
            baixar(it["thumb"], f); partes.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(f.read_bytes()).decode()}})
        except Exception:
            partes.append({"text": f"[{i}: sem miniatura]"})
    partes.append({"text": f"These {len(itens)} thumbnails (index 0..{len(itens) - 1}, in order) are candidates for a calm Christian prayer "
                           "video. Approve only beautiful, reverent images that fit (Jesus, prayer, light, cross, heaven, peaceful nature, Bible, "
                           "candles). Reject: dark or sad/scary faces, crown of thorns close-ups, city buildings, drawings, paintings, cartoons or 3D renders, double exposures, written text/watermarks, Christmas/nativity toys, scary or bloody, low quality, unrelated. "
                           'Return JSON only: {"ok": [indexes]}'})
    corpo = {"contents": [{"role": "user", "parts": partes}],
             "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json", "mediaResolution": "MEDIA_RESOLUTION_LOW"}}
    for m in ("gemini-flash-latest", "gemini-3-flash-preview", "gemini-flash-lite-latest"):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}",
                json.dumps(corpo).encode(), {"Content-Type": "application/json"}), timeout=180))
            ok = json.loads("".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])).get("ok", [])
            return [itens[i] for i in ok if 0 <= int(i) < len(itens)]
        except Exception as e:
            print("conferência", m, "falhou:", str(e)[:120])
    return itens


def roteiro(rnd):
    """Escribe sección por sección (pedir todo de una vez sale demasiado corto)."""
    import roteiro as rt
    nome, tema = rnd.choice(rt.ORACIONES)
    base = (f'Oración larga del canal cristiano "Abrazo del Padre" (YouTube, ~12 minutos), en español latinoamericano neutro. '
            f'Nombre de la oración: "{nome}" (enfoque principal: {tema}). Quien habla es un NARRADOR que ora por la persona '
            "(NUNCA en primera persona como Jesús o Dios). Tono manso, acogedor, reverente; sin promesas absolutas; frases cortas "
            "con pausas (usa puntos suspensivos ...). Sin emojis. Escribe los números con letras.")
    recentes = [x.get("titulo", "") for x in ler(EST / "longas.json", [])[-20:]]
    meta = json.loads(gerar(base + "\n" + "TÍTULO: emocional y directo, que conecte con quien sufre, Y con las palabras que la gente busca en YouTube (ej.: 'oración para dormir', 'oración de la madrugada', 'oración por la familia'); hasta 12 palabras; sin promesas que no se cumplen. Ejemplos del estilo (no copies): 'Oración Para Dormir en Paz | Entrega Todo a Dios Esta Noche', 'Oración Para Quien Está Pasando la Peor Etapa de Su Vida', 'Oración de la Madrugada Para Quien No Puede Dormir', 'Oración Para Cuando la Ansiedad No Te Deja Respirar'. No uses el modelo '| Abrazo del Padre' ni '| Ora Conmigo Hoy'. "
                            + f"Do not repeat these recent titles: {json.dumps(recentes, ensure_ascii=False)}\n"
                            + 'Responde solo en JSON: {"titulo": "...", "descricao": "3 líneas", "hashtags": ["#oración", "... 6 en total"]}', json_saida=True))
    if isinstance(meta, list):
        meta = meta[0] if meta and isinstance(meta[0], dict) else {}
    secoes, anterior = [], ""
    for i, (sec, foco) in enumerate(SECOES):
        extra = ""
        if i == 0:
            extra = "Di el nombre de la oración al comienzo y pide escribir en los comentarios el nombre de la persona y de quien quiere bendecir. "
        if i == len(SECOES) - 1:
            extra = ("Termina con Amén y pide compartir y suscribirse al canal. La ÚLTIMA frase debe invitar a la persona a seguir orando "
                     "ahora con la próxima oración del canal, que aparece en la pantalla (ej.: 'y no te vayas todavía... la próxima oración ya "
                     "está aquí en la pantalla, para seguir orando juntos'). NUNCA termines con 'adiós', 'hasta la próxima', 'hasta mañana' "
                     "ni 'gracias por ver'. ")
        pedido = (base + f"\nEscribe AHORA solo la parte \"{sec}\" ({foco}). {extra}Continúa naturalmente desde donde quedó "
                  f"(final de la parte anterior: \"{anterior[-300:]}\"). Cita UN versículo con palabras propias y la referencia EN PALABRAS "
                  "(ej.: 'como dice el Salmo noventa y uno'), diferente de las partes anteriores. ESCRIBE ENTRE 230 Y 270 PALABRAS. "
                  "Responde solo el texto hablado, sin título.")
        texto = ""
        for t in range(3):
            texto = gerar(pedido, max_tokens=2500).strip().strip('"')
            if len(texto.split()) >= 200:
                break
            pedido += " ATENCIÓN: quedó corto, escribe al menos 230 palabras."
        secoes.append({"nome": sec, "texto": texto}); anterior = texto
    return {"titulo": meta.get("titulo") or f"{nome} Poderosa", "descricao": meta.get("descricao") or nome,
            "hashtags": meta.get("hashtags") or ["#oración", "#dios", "#jesús"], "secoes": secoes, "nome_oracao": nome, "tema": tema}


def legendas(secoes_t, saida):
    """Legenda embaixo, frase por frase (horizontal)."""
    def ts(s):
        return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
    linhas = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "", "[V4+ Styles]",
              "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV",
              "Style: L,Montserrat ExtraBold,62,&H00FFFFFF,&H00301808,&H64000000,0,0,1,3,1,2,160,160,70", "", "[Events]",
              "Format: Layer, Start, End, Style, Text"]
    for ini, d, texto in secoes_t:
        fs = [f.strip() for f in re.split(r"(?<=[.!?…])\s+", texto.replace("...", "…")) if f.strip()]
        pesos = [len(f) + 8 for f in fs]; soma = sum(pesos) or 1; t = ini
        for f, p in zip(fs, pesos):
            dd = d * p / soma
            partes, atual = [], ""   # quebra por palavras, no máx. ~70 letras por legenda
            for pal in f.split():
                if len(atual) + len(pal) > 70 and atual:
                    partes.append(atual); atual = pal
                else:
                    atual = (atual + " " + pal).strip()
            partes.append(atual)
            for k, pt in enumerate(partes):
                a = t + dd * k / len(partes); b = t + dd * (k + 1) / len(partes)
                linhas.append(f"Dialogue: 0,{ts(a)},{ts(b)},L,{{\\fad(200,200)}}{pt.replace(chr(10), ' ')}")
            t += dd
    Path(saida).write_text("\n".join(linhas), encoding="utf-8")


def fundo_capa(saida):
    """Fundo da capa criado pela IA (Cloudflare): foto realista no estilo do canal, com espaço livre para o texto."""
    import base64
    if not (os.environ.get("CF_ACCOUNT_ID") and os.environ.get("CF_API_TOKEN")):
        return None
    prompt = ("photorealistic documentary photograph, ultra realistic: Jesus Christ (gentle face with Middle Eastern features, olive skin, "
              "dark wavy hair to the shoulders, short dark beard, light cream tunic with a brown sash) sitting at a simple wooden family "
              "table in a sunny Latin American home, praying with a mother and her husband, soft bright natural daylight, warm and hopeful, "
              "real skin texture, shallow depth of field, people on the upper half, calm space at the bottom, no text, no letters, not a "
              "painting, no halo ring. Jesus is always dignified, reverent and fully clothed in modest robes, gentle expression, no blood, no wounds, no crown of thorns")
    url = f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID']}/ai/run/@cf/black-forest-labs/flux-2-klein-4b"
    for tent in range(2):
        out = subprocess.run(["curl", "-sS", "--max-time", "150", url, "-H", f"Authorization: Bearer {os.environ['CF_API_TOKEN']}",
                              "-F", f"prompt={prompt}", "-F", "width=1344", "-F", "height=768", "-F", f"seed={random.randint(1, 99999)}"],
                             capture_output=True, text=True).stdout
        try:
            img = (json.loads(out).get("result") or {}).get("image")
            if img:
                Path(saida).write_bytes(base64.b64decode(img)); return saida
        except Exception:
            pass
    return None


def capa(r, imagem, saida):
    """Capa 1280x720 do Abrazo del Padre: foto realista do dia a dia, faixa escura embaixo, título centralizado e selo turquesa."""
    from PIL import Image, ImageDraw, ImageFont
    CW, CH = 1280, 720
    fundo = fundo_capa(Path(saida).with_name("fundo_capa.jpg")) or imagem
    im = Image.open(fundo).convert("RGB")
    esc = max(CW / im.width, CH / im.height); im = im.resize((int(im.width * esc) + 1, int(im.height * esc) + 1))
    im = im.crop(((im.width - CW) // 2, (im.height - CH) // 2, (im.width - CW) // 2 + CW, (im.height - CH) // 2 + CH)).convert("RGBA")
    sombra = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); ds = ImageDraw.Draw(sombra)
    for y in range(CH):
        a = int(215 * max(0.0, (y - CH * 0.38) / (CH * 0.62)) ** 1.1)
        ds.line([(0, y), (CW, y)], fill=(5, 10, 12, a))
    im = Image.alpha_composite(im, sombra).convert("RGB")
    d = ImageDraw.Draw(im); fonte = str(Path(FONTES) / "Montserrat-ExtraBold.ttf")
    turq, branco, escuro = (30, 224, 215), (255, 255, 255), (5, 10, 12)
    nome = r["nome_oracao"].upper(); tam = 78; f1 = ImageFont.truetype(fonte, tam)
    while True:
        linhas, atual = [], ""
        for w in nome.split():
            if d.textlength((atual + " " + w).strip(), font=f1) > CW - 140 and atual:
                linhas.append(atual); atual = w
            else:
                atual = (atual + " " + w).strip()
        linhas.append(atual)
        if len(linhas) <= 2 or tam <= 54:
            break
        tam -= 6; f1 = ImageFont.truetype(fonte, tam)
    mins = round(r.get("_minutos") or 12); selo = f"{mins} MINUTOS CON DIOS"
    f2 = ImageFont.truetype(fonte, 34); ws = d.textlength(selo, font=f2)
    y = CH - 100 - len(linhas) * (tam + 8)
    d.rounded_rectangle(((CW - ws) / 2 - 22, y - 70, (CW + ws) / 2 + 22, y - 18), radius=26, fill=turq)
    d.text(((CW - ws) / 2, y - 64), selo, font=f2, fill=escuro)
    for l in linhas:
        d.text(((CW - d.textlength(l, font=f1)) / 2, y), l, font=f1, fill=branco, stroke_width=3, stroke_fill=escuro); y += tam + 8
    from render import data_extenso
    f3 = ImageFont.truetype(fonte, 24); rod = data_extenso(r.get("data")).upper() + "  •  ABRAZO DEL PADRE"
    d.text(((CW - d.textlength(rod, font=f3)) / 2, CH - 52), rod, font=f3, fill=turq)
    im.save(saida, quality=92)


def segmento_video(v, saida, seg):
    bruto = Path(saida).with_suffix(".src.mp4"); baixar(v["url"], bruto)
    ini = max(0.0, min(v["dur"] - seg - 0.5, 1.0))
    run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-ss", f"{ini:.2f}", "-i", bruto, "-t", f"{seg:.2f}", "-an",
         "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,eq=saturation=0.95:gamma=1.04",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", saida])
    bruto.unlink(missing_ok=True)


def main():
    teste = "teste" in sys.argv
    data = datetime.now(BRT).strftime("%Y-%m-%d")
    reg = ler(EST / "longas.json", [])
    if not teste and any(x["data"] == data for x in reg):
        print("oração longa de hoje já feita"); return
    if not teste and datetime.now(BRT).weekday() not in (0, 2, 4):
        print("23/12/2026: oração longa só segunda, quarta e sexta"); return
    if not teste:   # trava 2: confere direto no YouTube se a longa de hoje já está agendada (outra rodada pode não ter salvo)
        try:
            from youtube import ja_agendado
            hh, mm = map(int, HORA.split(":"))
            alvo = datetime.strptime(data, "%Y-%m-%d").replace(hour=hh, minute=mm, tzinfo=BRT).astimezone(timezone.utc)
            existe = ja_agendado(alvo.strftime("%Y-%m-%dT%H:%M:%SZ"))
            if existe:
                print("oração longa de hoje já está no YouTube:", existe)
                salvar(EST / "longas.json", reg + [{"data": data, "titulo": existe, "obs": "achada no YouTube"}]); return
        except Exception as e:
            print("AVISO não consegui conferir o YouTube:", e)
    rnd = random.Random(f"{data}-abrazo-es-longa")   # sorteio próprio de cada canal (tema e vídeos diferentes dos outros canais)
    pasta = RAIZ / "saida" / f"longa_{data}"; tmp = pasta / "tmp"; tmp.mkdir(parents=True, exist_ok=True)
    r = roteiro(rnd); r["data"] = data; print("roteiro:", r["titulo"], sum(len(s["texto"].split()) for s in r["secoes"]), "palavras")
    import voz, trilha, profundidade
    partes, secoes_t, t = [], [], 0.0
    for i, s in enumerate(r["secoes"]):
        a = tmp / f"voz{i}.wav"; voz.falar(s["texto"], a)
        d = dur(a); secoes_t.append((t + 0.6, d, s["texto"])); t += d + 1.6; partes.append(a)
    total = t + 4
    # junta as partes da voz com 1,6 s de silêncio entre elas
    lista = tmp / "voz.txt"; sil = tmp / "sil.wav"
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "1.6", sil])
    lista.write_text("".join(f"file '{p}'\nfile '{sil}'\n" for p in partes))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-ar", "44100", "-ac", "1", tmp / "voz.wav"])
    trilha.gerar(tmp / "trilha.wav", total + 2, semente=rnd.randint(0, 10 ** 6))
    # visual: ~60% vídeos, ~40% imagens 3D, 9–12 s cada, sem repetir
    nseg = int(total // 10) + 1; n_vid = int(nseg * 0.6) + 2; n_img = nseg - n_vid + 4
    vids, imgs = candidatos(rnd, n_vid, n_img)
    vids = aprovar(vids[:30], tmp); imgs = aprovar(imgs[:18], tmp)
    print(f"aprovados: {len(vids)} vídeos, {len(imgs)} imagens (precisa de ~{nseg})")
    fila = []
    for k in range(nseg):
        if (k % 5 in (1, 3) and imgs) or not vids:
            fila.append(("img", imgs.pop(0))) if imgs else None
        else:
            fila.append(("vid", vids.pop(0)))
    fila = [f for f in fila if f]
    if len(fila) < 12:
        raise RuntimeError("poucas imagens/vídeos aprovados para a oração longa")
    seg = total / len(fila); xf = 1.0; clipes, usados, capa_img = [], [], None
    for i, (tipo, it) in enumerate(fila):
        c = tmp / f"c{i:03d}.mp4"
        try:
            if tipo == "vid":
                segmento_video(it, c, seg + xf)
            else:
                f = tmp / f"img{i}.jpg"; baixar(it["url"], f)
                capa_img = capa_img or f
                profundidade.clipe(f, c, seg + xf, "noite" if i % 4 == 0 else "manha", semente=i, W=W, H=H)
            if dur(c) < seg + xf - 0.15:   # trecho curto desalinha as emendas: completa congelando o último quadro
                c2 = c.with_suffix(".pad.mp4")
                run(["ffmpeg", "-y", "-v", "error", "-i", c, "-vf", f"tpad=stop_mode=clone:stop_duration={seg + xf:.2f}",
                     "-t", f"{seg + xf:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", c2])
                c2.replace(c)
            clipes.append(c); usados.append(it["id"])
        except Exception as e:
            print("trecho falhou, repito o anterior:", e)
            if clipes:
                import shutil; shutil.copy(clipes[-1], c); clipes.append(c)
    if len(clipes) < len(fila) * 0.8:
        raise RuntimeError("muitos trechos falharam na oração longa")
    # emenda com fade em lotes de 8 trechos (um ffmpeg com 70 entradas estoura a memória), depois junta os lotes
    lotes, LOTE = [], 8
    for b in range(0, len(clipes), LOTE):
        grupo = clipes[b:b + LOTE]; ent, fc, ant = [], "", "0:v"
        for c in grupo:
            ent += ["-i", str(c)]
        for i in range(1, len(grupo)):
            fc += f"[{ant}][{i}:v]xfade=transition=fade:duration={xf}:offset={seg * i:.2f}[x{i}];"; ant = f"x{i}"
        saida_lote = tmp / f"lote{b // LOTE:02d}.mp4"
        dur_lote = seg * len(grupo)
        fc += f"[{ant}]trim=0:{dur_lote:.2f},setpts=PTS-STARTPTS[v]"
        run(["ffmpeg", "-y", "-v", "error", *ent, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), saida_lote])
        lotes.append(saida_lote)
    lista_v = tmp / "lotes.txt"; lista_v.write_text("".join(f"file '{l}'\n" for l in lotes))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista_v, "-c", "copy", tmp / "visual.mp4"])
    ass = tmp / "leg.ass"; legendas(secoes_t, ass)
    ent = ["-i", str(tmp / "visual.mp4"), "-i", str(tmp / "voz.wav"), "-i", str(tmp / "trilha.wav")]
    fc = (f"[0:v]trim=0:{total:.2f},ass='{ass}':fontsdir={FONTES}[v];[1:a]adelay=600|600,apad[vz];"
          f"[2:a]volume=0.18,afade=t=out:st={total - 4:.2f}:d=4[mu];[vz][mu]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.2f}[a]")
    video = pasta / "longa.mp4"
    run(["ffmpeg", "-y", "-v", "error", *ent, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", f"{total:.2f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-g", "60", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", video])
    r["_minutos"] = dur(video) / 60
    capa(r, capa_img or (tmp / "img1.jpg"), pasta / "capa.jpg")
    print(f"ok longa: {r['titulo']} ({dur(video) / 60:.1f} min)")
    if teste:
        return
    salvar(EST / "pixabay_usados.json", (ler(EST / "pixabay_usados.json", []) + usados)[-3000:])
    capitulos = "\n".join(f"{int(a // 60)}:{int(a % 60):02d} {s['nome']}" for (a, _, _), s in zip([(0, 0, 0)] + secoes_t[1:], r["secoes"]))
    tags_hash = " ".join(h if h.startswith("#") else "#" + h for h in r.get("hashtags", []))
    desc = (f"{r.get('descricao', '')}\n\n🙏 Escribe en los comentarios tu nombre y el nombre de quien quieres bendecir.\n"
            f"👍 Comparte con quien lo necesita.\n🔔 Suscríbete para recibir una oración cada día.\n\n{capitulos}\n\n"
            f"Imágenes y videos: Pixabay (licencia libre) e ilustraciones creadas con ayuda de inteligencia artificial.\n\n{tags_hash}")
    hh, mm = map(int, HORA.split(":"))
    quando = datetime.strptime(data, "%Y-%m-%d").replace(hour=hh, minute=mm, tzinfo=BRT)
    if quando < datetime.now(BRT) + timedelta(minutes=30):
        quando = datetime.now(BRT) + timedelta(minutes=40)
    from youtube import enviar, capa as enviar_capa
    vid = enviar(video, r["titulo"][:100], desc, ["oración", "oración poderosa", r["nome_oracao"].lower(), "oración larga", "dios", "jesús", "fe", "abrazo del padre"],
                 quando.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    try:
        enviar_capa(vid, pasta / "capa.jpg")
    except Exception as e:
        print("AVISO capa:", e)
    reg.append({"data": data, "video_id": vid, "titulo": r["titulo"], "min": round(dur(video) / 60, 1)})
    salvar(EST / "longas.json", reg)
    subprocess.run("git add estado && git -c user.name=robo -c user.email=robo@users.noreply.github.com commit -qm 'abrazo: longa' "
                   "&& for i in 1 2 3; do git -c user.name=robo -c user.email=robo@users.noreply.github.com pull -q --rebase -X theirs && git push -q && break; sleep 5; done", shell=True, cwd=RAIZ)
    try:
        from main import avisar
        avisar(f"Abrazo del Padre — oração longa agendada para {HORA}: {r['titulo']} ({dur(video) / 60:.0f} min)")
    except Exception:
        pass


if __name__ == "__main__":
    main()
