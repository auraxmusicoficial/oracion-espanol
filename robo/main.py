"""Produção diária do Abrazo del Padre — 100% sem Claude (GitHub Actions + IA grátis). Só YouTube.
python3 robo/main.py            -> faz os 3 Shorts do dia (7h, 12h e 20h do México = 10h, 15h e 23h de Brasília) e agenda no YouTube
python3 robo/main.py teste      -> faz 1 Short e NÃO publica (fica em saida/)"""
import subprocess
import glob, json, os, random, sys, traceback, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from comum import BRT, EST, RAIZ, dur, ler, salvar
import render, roteiro, trilha, voz
from youtube import ja_agendado

HORARIOS = {"manha": "10:00", "tarde": "15:00", "noite": "23:00"}   # horário de Brasília (= 7h, 12h e 20h na Cidade do México)
FIXAS = "#oracion #fe #dios"


def avisar(msg):
    topico = os.environ.get("NTFY_TOPIC")
    if topico:
        try:
            urllib.request.urlopen(urllib.request.Request(f"https://ntfy.sh/{topico}", msg.encode(),
                                                          {"Title": "Abrazo del Padre"}), timeout=30)
        except Exception as e:
            print("ntfy falhou:", e)


CALMOS = {"manha": ["mother praying", "family breakfast", "worker morning", "sunrise city", "praying hands", "grandmother hands"],
          "tarde": ["family praying", "father child", "hands holding", "people praying church", "kitchen family", "sunlight street"],
          "noite": ["family dinner", "candle prayer", "grandmother praying", "night city lights", "mother child sleep", "praying hands"]}


def videos_banco(periodo, pasta, rnd, n=4):
    """2 vídeos curtos do Pixabay, sem gente (céu, vela, mãos orando...), que ainda não usamos."""
    import longa
    pasta.mkdir(parents=True, exist_ok=True)
    usados = set(ler(EST / "pixabay_usados.json", [])); cands = []
    for q in rnd.sample(CALMOS[periodo], len(CALMOS[periodo])):
        for h in longa.pixabay("video", q, rnd.randint(1, 2))[:6]:
            v = h["videos"].get("large") or h["videos"].get("medium") or {}
            if h["id"] in usados or longa.PROIBIDO.search(h.get("tags", "")) or v.get("height", 0) < 1080 or h.get("duration", 0) < 5:
                continue
            if all(c["id"] != h["id"] for c in cands):
                cands.append({"id": h["id"], "url": v["url"], "thumb": h["videos"]["medium"].get("thumbnail") or v.get("thumbnail")})
        if len(cands) >= 12:
            break
    bons = longa.aprovar(cands[:12], pasta)   # o Gemini olha as miniaturas (sem quarto escuro, texto, coisa fora do tema)
    achados = []
    for c in bons[:n]:
        arq = pasta / f"banco{len(achados)}.mp4"
        longa.baixar(c["url"], arq); achados.append(str(arq)); usados.add(c["id"])
    salvar(EST / "pixabay_usados.json", list(usados)[-3000:])
    print("vídeos do banco:", len(achados))
    return achados


def um_short(periodo, data, publicar=True):
    saida = RAIZ / "saida" / f"{data}_{periodo}"; saida.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(f"{data}{periodo}-abrazo-es")   # sorteio próprio de cada canal (nunca igual entre canais)
    estilo = "sentimento" if datetime.now(BRT).toordinal() % 2 else "busca"   # alterna dia a dia (27/12/2026)
    r = roteiro.criar(periodo, estilo_titulo=estilo)
    r["data"] = data
    salvar(saida / "roteiro.json", r)
    voz.falar(r["texto"], saida / "voz.wav")
    trilha.gerar(saida / "trilha.wav", dur(saida / "voz.wav") + 6, semente=rnd.randint(0, 10 ** 6))
    originais = []
    import imagens as gerador
    if gerador.disponivel():
        originais = gerador.criar(r, saida / "imagens")
    if not originais:
        raise RuntimeError("sem imagens hoje (Cloudflare) — o robô tenta de novo na próxima rodada")
    if os.environ.get("PIXABAY_KEY"):   # mistura: até 2 vídeos reais do banco no meio das imagens
        try:
            r["_videos_banco"] = videos_banco(periodo, saida / "banco", rnd)
        except Exception as e:
            print("AVISO vídeos do banco:", e)
    video = render.montar(r, originais, saida / "voz.wav", saida / "trilha.wav", saida / "short.mp4",
                          saida / "tmp", semente=rnd.randint(0, 10 ** 6), em_ordem=True)
    capa_img = render.capa(r, originais[0], saida / "capa.jpg")
    print(f"ok {periodo}: {r['titulo']} ({dur(video):.1f}s)")
    if not publicar:
        return r, None
    hh, mm = map(int, HORARIOS[periodo].split(":"))
    quando = datetime.strptime(data, "%Y-%m-%d").replace(hour=hh, minute=mm, tzinfo=BRT)
    if quando < datetime.now(BRT) + timedelta(minutes=20):
        quando = datetime.now(BRT) + timedelta(minutes=25)
    tags_hash = " ".join(h if h.startswith("#") else "#" + h for h in r.get("hashtags", []))
    temas_h = [h for h in tags_hash.split() if h.lower().strip("#") not in ("oracion", "oración", "fe", "dios", "jesus", "jesús")][:2]
    titulo = f"{r['titulo']} 🕊️ {' '.join(temas_h) or FIXAS}"[:100]   # hashtags do tema, não o bloco fixo (27/12/2026)
    desc = (f"{r.get('descricao', '')}\n\n🕊️ Déjanos tu petición de oración en los comentarios: oramos contigo.\n"
            f"❤️ Compártela con alguien que la necesite hoy.\n🔔 Suscríbete para orar con nosotros cada día.\n\n"
            f"📖 {r.get('versiculo_ref', '')}\n\nImágenes ilustrativas creadas con ayuda de inteligencia artificial.\n\n{tags_hash} {FIXAS}")
    tags = ["oración", "oración de hoy", "dios", "jesús", "fe", r["tema"], r.get("nome_oracao", "").lower(),
            {"manha": "oración de la mañana", "tarde": "oración de la tarde", "noite": "oración de la noche"}[periodo], "abrazo del padre"]
    from youtube import enviar, ja_agendado
    from datetime import timezone
    vid = enviar(video, titulo, desc, tags, quando.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    if capa_img:
        try:
            from youtube import capa
            capa(vid, capa_img)
        except Exception as e:
            print("AVISO capa não enviada:", e)
    redes_ids = {}
    reg = ler(EST / "publicacoes.json", [])
    reg.append({"data": data, "periodo": periodo, "quando": quando.isoformat(), "video_id": vid, "titulo": titulo, "buffer": redes_ids,
                "tema": r["tema"], "versiculo": r.get("versiculo_ref"), "duracao": round(dur(video), 1)})
    salvar(EST / "publicacoes.json", reg)
    # salva no GitHub na hora (não só no fim), para outra rodada do robô ver que este horário já foi feito
    subprocess.run("git add estado && git -c user.name=robo -c user.email=robo@users.noreply.github.com commit -qm 'abrazo: registro' "
                   "&& for i in 1 2 3; do git -c user.name=robo -c user.email=robo@users.noreply.github.com pull -q --rebase -X theirs && git push -q && break; sleep 5; done", shell=True, cwd=RAIZ)
    return r, vid


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "roteiro":   # só testa o texto (não gasta imagem, não publica)
        for per, est in (("noite", "busca"), ("noite", "sentimento")):
            r = roteiro.criar(per, estilo_titulo=est)
            print(f"\n=== {r['formato']} | {r['tema']}\nTÍTULO: {r['titulo']} | {r.get('hashtags')}\nTELA FINAL: {r['fim_tela']}\n"
                  f"PALAVRAS: {len(r['texto'].split())}\nTEXTO: {r['texto']}")
        return
    teste = len(sys.argv) > 1 and sys.argv[1] == "teste"
    data = datetime.now(BRT).strftime("%Y-%m-%d")
    feitos, erros = [], []
    for periodo in ["noite"]:   # 23/12/2026: 1 Short por dia (o canal gêmeo em inglês foi removido por "spam": menos e melhor)
        ja = [p for p in ler(EST / "publicacoes.json", []) if p["data"] == data and p["periodo"] == periodo]
        if ja and not teste:
            print("já feito:", periodo); continue
        if not teste:   # trava 2: outra rodada do robô pode ter feito e ainda não salvo — confere direto no YouTube
            hh, mm = map(int, HORARIOS[periodo].split(":"))
            alvo = datetime.strptime(data, "%Y-%m-%d").replace(hour=hh, minute=mm, tzinfo=BRT).astimezone(timezone.utc)
            try:
                existe = ja_agendado(alvo.strftime("%Y-%m-%dT%H:%M:%SZ"))
            except Exception as e:
                existe = None; print("AVISO não consegui conferir o YouTube:", e)
            if existe:
                print("já existe no YouTube para", periodo, ":", existe); continue
        try:
            r, vid = um_short(periodo, data, publicar=not teste)
            feitos.append(f"{HORARIOS[periodo]} {r['titulo']}")
        except Exception:
            erros.append(periodo); traceback.print_exc()
    if not teste:
        msg = "Abrazo del Padre — orações agendadas hoje no YouTube:\n" + "\n".join(feitos) if feitos else "Nenhuma oração agendada hoje."
        if erros:
            msg += f"\n⚠️ Falhou: {', '.join(erros)} (o robô tenta de novo na próxima rodada)"
        avisar(msg)
    if erros and not feitos:
        sys.exit(1)


if __name__ == "__main__":
    main()
