#!/usr/bin/env python3
"""Portão de QA de vídeo curto vertical: confere o que dá para medir num render, sem gastar tokens.

Uso: python3 -I qc_gate.py <mp4 ou pasta> [--fps 23.976] [--proibido "regex"] [--duracao 30-60]
Espera, ao lado do mp4: cortes.json (ou cortes_rN.json) e legendas.srt (ou legendas_rN.srt).
Escreve <mp4>.portao.json e imprime o resultado. Sai com código 0 se passou, 1 se reprovou.
Regras: ../SKILL.md e ../references/. Variável WHISPER_MODEL aponta o modelo do whisper.cpp (sem ele, as checagens de fala são puladas).
"""
import array, difflib, json, math, os, re, statistics, subprocess, sys, tempfile, wave

import argparse, shutil
MODELO = os.environ.get("WHISPER_MODEL", "")
ap = argparse.ArgumentParser()
ap.add_argument("alvo"); ap.add_argument("--fps", type=float, default=0, help="fps exigido (0 = só exige fps constante)")
ap.add_argument("--proibido", default="", help="regex de texto que não pode aparecer na legenda (grafia errada, domínio errado)")
ap.add_argument("--duracao", default="15-60", help="faixa de duração em segundos")
ARGS = ap.parse_args()
falhas, avisos, ok = [], [], []


def tc(s):
    m, s = divmod(max(0, s), 60)
    return f"{int(m)}:{s:05.2f}"


def falha(chave, onde, msg, como):
    falhas.append({"checagem": chave, "tempo": onde, "problema": msg, "como_corrigir": como})


def niveis_db(wav, passo=0.005):
    """Nível RMS (dBFS) do wav mono em janelas de 5 ms."""
    w = wave.open(wav); n = int(w.getframerate() * passo)
    a = array.array("h", w.readframes(w.getnframes()))
    return [10 * math.log10(sum(x * x for x in a[i:i + n]) / n / 32768 ** 2 + 1e-12) for i in range(0, len(a) - n, n)]


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def srt_ler(caminho):
    out = []
    blocos = re.split(r"\n\s*\n", open(caminho, encoding="utf-8").read().strip())
    for b in blocos:
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", b)
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        ini = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        fim = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        texto = " ".join(l for l in b.splitlines()[b.splitlines().index(next(l for l in b.splitlines() if "-->" in l)) + 1:]).strip()
        out.append({"ini": ini, "fim": fim, "texto": re.sub(r"<[^>]+>|\{[^}]+\}", "", texto)})
    return out


def norm(p):
    return re.sub(r"[^a-z0-9.]", "", p.lower())


def achar(pasta, base, versao):
    for nome in (f"{base}_r{versao}.json" if base == "cortes" else f"{base}_r{versao}.srt",
                 f"{base}.json" if base == "cortes" else f"{base}.srt"):
        c = os.path.join(pasta, nome)
        if os.path.exists(c):
            return c
    return None


def main():
    alvo = ARGS.alvo
    if os.path.isdir(alvo):
        mp4s = sorted([f for f in os.listdir(alvo) if f.endswith(".mp4")], key=lambda f: os.path.getmtime(os.path.join(alvo, f)))
        alvo = os.path.join(alvo, mp4s[-1])
    pasta, nome = os.path.split(os.path.abspath(alvo))
    mv = re.search(r"_r(\d+)", nome)
    versao = mv.group(1) if mv else ""
    print(f"Portão de QA · {nome}")

    # 1. formato
    pr = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", alvo]).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
    dur = float(pr["format"]["duration"])
    num, den = (int(x) for x in v["r_frame_rate"].split("/"))
    fps = num / den
    if (v["width"], v["height"]) != (1080, 1920): falha("formato", "-", f"resolução {v['width']}x{v['height']}", "Renderize em 1080x1920.")
    if v["codec_name"] != "h264": falha("formato", "-", f"codec {v['codec_name']}", "Use H.264.")
    if not a or a["codec_name"] != "aac": falha("formato", "-", "áudio não é AAC", "Use AAC 48 kHz.")
    if ARGS.fps and abs(fps - ARGS.fps) > 0.01: falha("formato", "-", f"{fps:.3f} fps", f"Use {ARGS.fps} fps constantes, o mesmo do material principal.")
    if v.get("avg_frame_rate") and v["avg_frame_rate"] != v["r_frame_rate"]: avisos.append(f"fps médio {v['avg_frame_rate']} diferente do nominal {v['r_frame_rate']}: confira se é constante.")
    d0, d1 = (float(x) for x in ARGS.duracao.split("-"))
    if not d0 <= dur <= d1: falha("duracao", "-", f"duração {dur:.1f} s", f"Fique entre {d0:g} e {d1:g} s.")
    if not re.search(r"_r\d+", nome): avisos.append(f"nome '{nome}' sem número de versão (_rN): versão enviada nunca é regravada.")

    # 2. loudness
    r = run(["ffmpeg", "-nostats", "-i", alvo, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
    if abs(I + 14) > 1: falha("loudness", "-", f"volume integrado {I} LUFS", "Normalize as falas para -14 LUFS (loudnorm I=-14:TP=-1.5).")
    if tp > -1: falha("true_peak", "-", f"true peak {tp} dBTP", "Limite o pico em -1 dBTP.")

    # transcrição palavra a palavra do render
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "a.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", alvo, "-ar", "16000", "-ac", "1", wav])
    if not (MODELO and os.path.exists(MODELO) and shutil.which("whisper-cli")):
        avisos.append("whisper-cli ou WHISPER_MODEL ausente: checagens de fala, emendas e sincronia puladas.")
        open(os.path.join(tmp, "w.srt"), "w").close()
    else: run(["whisper-cli", "-m", MODELO, "-l", "en", "-ml", "1", "-sow", "-osrt", "-of", os.path.join(tmp, "w"), wav])
    palavras = [p for p in srt_ler(os.path.join(tmp, "w.srt")) if norm(p["texto"])]

    # 3. início da fala
    if palavras and palavras[0]["ini"] > 0.3:
        falha("inicio_fala", tc(0), f"a primeira palavra só entra em {palavras[0]['ini']:.2f} s", "Corte o começo: a fala entra até 0,3 s.")

    # cortes.json
    cj = achar(pasta, "cortes", versao)
    cortes = json.load(open(cj)) if cj else None
    if not cortes:
        falha("cortes_json", "-", "falta cortes.json", "Gere o cortes.json no formato de cortes.exemplo.json.")
    clips = (cortes or {}).get("clips", [])
    aparelho = [(c["inicio"], c["fim"]) for c in clips if c.get("som_aparelho")]

    # 4. silêncios
    r = run(["ffmpeg", "-nostats", "-i", alvo, "-af", "silencedetect=n=-40dB:d=0.6", "-f", "null", "-"]).stderr
    for s_ini, s_fim in zip(re.findall(r"silence_start: ([\d.]+)", r), re.findall(r"silence_end: ([\d.]+)", r)):
        s_ini, s_fim = float(s_ini), float(s_fim)
        if s_fim > dur - 3.2 or any(x <= s_ini + 0.3 and s_fim - 0.3 <= y for x, y in aparelho):
            continue
        falha("silencio", tc(s_ini), f"silêncio de {s_fim - s_ini:.2f} s", "Aperte a emenda ou cubra com fala; só o som do aparelho pode ter pausa (marque som_aparelho).")

    if clips:
        # 5. takes e planos
        aroll = [c for c in clips if c.get("tipo") == "aroll"]
        for i in range(1, len(aroll) - 1):
            A, B, C = aroll[i - 1], aroll[i], aroll[i + 1]
            if A.get("take") == C.get("take") and B.get("take") != A.get("take") and B["fim"] - B["inicio"] < 3:
                falha("sanduiche_take", tc(B["inicio"]), f"take '{B.get('take')}' aparece só {B['fim'] - B['inicio']:.1f} s entre dois trechos de '{A.get('take')}'",
                      "Deixe o take B por 3 s ou mais terminando a ideia, ou use só o áudio dele com b-roll por cima.")
        for i, c in enumerate(clips):
            d = c["fim"] - c["inicio"]
            ant = clips[i - 1] if i else None
            continua = ant and ant.get("tipo") == "aroll" and ant.get("take") == c.get("take")
            if c.get("tipo") == "aroll" and d < 2 and not continua:
                falha("aroll_curto", tc(c["inicio"]), f"A-roll '{c.get('take')}' com {d:.2f} s", "A-roll novo fica no mínimo 2 s; se for curto, use b-roll por cima.")
            if c.get("tipo") == "broll" and not c.get("montagem") and not 0.8 <= d <= 3.5:
                falha("broll_duracao", tc(c["inicio"]), f"b-roll com {d:.2f} s", "B-roll entre 0,8 e 3,5 s (ou marque montagem: true numa sequência rápida de 3+).")
            if d > 4.5 and c.get("tipo") not in ("final",) and not (i == 0 and c.get("tipo") == "aroll"):
                falha("plano_longo", tc(c["inicio"]), f"plano de {d:.2f} s", "Quebre com b-roll ou punch-in; nenhum plano passa de 4,5 s.")
        meio = [c["fim"] - c["inicio"] for c in clips if c.get("tipo") != "final"]
        med = statistics.median(meio)
        if not 1.1 <= med <= 2.5:
            falha("ritmo", "-", f"plano mediano de {med:.2f} s", "Ajuste o ritmo: o plano mediano das referências fica entre 1,1 e 2,5 s.")
        if not any(c.get("tipo") == "final" and 1.5 <= c["fim"] - c["inicio"] <= 3.2 for c in clips[-2:]):
            falha("cartela_final", tc(dur - 3), "sem cartela final de 1,5 a 3 s no cortes.json", "Feche com logo e site por 1,5 a 3 s.")

        # 6. emendas de áudio cortando palavra
        audio = cortes.get("audio", [])
        niveis = niveis_db(wav)
        ref_voz = sorted(niveis)[int(len(niveis) * 0.9)] if niveis else 0
        for x, y in zip(audio, audio[1:]):
            mesma = x.get("fonte") == y.get("fonte") and abs((x.get("entrada", 0) + x["fim"] - x["inicio"]) - y.get("entrada", 0)) < 0.05
            if mesma:
                continue
            t = y["inicio"]
            # O whisper erra o tempo das palavras em até ~0,3 s. Só conta como palavra cortada
            # se também houver voz no ponto da emenda (±10 ms acima de voz -20 dB).
            i = int(t / 0.005)
            janela = niveis[max(0, i - 2):i + 3]
            if janela and min(janela) < ref_voz - 20:
                continue
            for p in palavras:
                if p["ini"] < t - 0.04 and p["fim"] > t + 0.04:
                    falha("palavra_cortada", tc(t), f"a emenda de áudio corta a palavra '{p['texto'].strip()}'", "Mova a emenda para o respiro antes ou depois da palavra e aplique crossfade de 1 a 2 frames.")
                    break

        # 7. música
        if cortes.get("musica") and not (cortes["musica"].get("fonte") and cortes["musica"].get("id")):
            falha("musica_licenca", "-", "música sem fonte e id de licença", "Use música com licença conhecida e registre fonte e id no cortes.json.")

    # 8. legendas
    lj = achar(pasta, "legendas", versao)
    if not lj:
        falha("legendas", "-", "falta legendas.srt", "Exporte o .srt da versão.")
    else:
        leg = srt_ler(lj)
        for c in leg:
            n = len(c["texto"].split())
            d = c["fim"] - c["ini"]
            if not 1 <= n <= 4: falha("legenda_palavras", tc(c["ini"]), f"legenda com {n} palavras: '{c['texto']}'", "Quebre em blocos de 1 a 4 palavras.")
            if not 0.25 <= d <= 2.0: falha("legenda_duracao", tc(c["ini"]), f"legenda de {d:.2f} s: '{c['texto']}'", "Cada legenda fica de 0,25 a 2 s.")
            if ARGS.proibido and re.search(ARGS.proibido, c["texto"], re.I): falha("texto_proibido", tc(c["ini"]), f"texto proibido na legenda: '{c['texto']}'", "Corrija a grafia (marca, nome, site).")
        for c1, c2 in zip(leg, leg[1:]):
            if c2["ini"] < c1["fim"] - 0.01: falha("legenda_sobreposta", tc(c2["ini"]), "duas legendas ao mesmo tempo", "Remova a sobreposição.")
        # sincronia e texto x fala
        lw = [(norm(w), c["ini"], i == 0) for c in leg for i, w in enumerate(c["texto"].split()) if norm(w)]
        fw = [(norm(p["texto"]), p["ini"]) for p in palavras]
        sm = difflib.SequenceMatcher(a=[w for w, _, _ in lw], b=[w for w, _ in fw], autojunk=False)
        if fw and sm.ratio() < 0.85:
            falha("legenda_texto", "-", f"o texto das legendas bate só {sm.ratio():.0%} com a fala do render", "Refaça as legendas a partir da transcrição do render final.")
        # Sincronia (v3, 07/12): o tempo de palavra do whisper varia até ~2 s quando o áudio muda pouco
        # (testado com limitador), então ele não serve de régua fina. Duas medidas:
        # (a) forma de onda: legenda que começa em silêncio, com a voz só vindo >0,15 s depois, entrou antes da fala;
        # (b) whisper só no agregado: a mediana do desvio de todas as legendas pega atraso/adiantamento geral.
        niv = niveis_db(wav)
        ref = sorted(niv)[int(len(niv) * 0.9)] if niv else 0
        voz = [x > ref - 14 for x in niv]
        for c in leg:
            i = int(c["ini"] / 0.005)
            if i >= len(voz) or any(voz[max(0, i - 2):i + 6]):
                continue
            j = next((k for k in range(i, min(len(voz), i + 400)) if voz[k]), None)
            if j is not None and 0.15 < (j - i) * 0.005 < 2:
                avisos.append(f"{tc(c['ini'])} a legenda '{c['texto']}' pode estar {(j - i) * 0.005:.2f} s antes da voz (palavras que começam com s/f/th enganam esta medida; o bot confere no frame).")
        desvios = []
        for bl in sm.get_matching_blocks():
            for k in range(bl.size):
                w, t_leg, primeira = lw[bl.a + k]
                if primeira:
                    desvios.append(t_leg - fw[bl.b + k][1])
        if len(desvios) >= 8:
            med = statistics.median(desvios)
            if abs(med) > 0.15:
                falha("legenda_atraso_geral", "-", f"as legendas estão, na mediana, {abs(med):.2f} s {'antes' if med < 0 else 'depois'} da fala",
                      f"Desloque todas as legendas {-med:+.2f} s.")

    # 9. cartela final estática
    r = run(["ffmpeg", "-nostats", "-ss", str(max(0, dur - 1.6)), "-i", alvo, "-vf", "freezedetect=n=0.003:d=1.2", "-an", "-f", "null", "-"]).stderr
    if "freeze_start" not in r:
        avisos.append("Os últimos 1,6 s não estão parados: confira se a cartela final com o logo existe e se está estável.")

    import hashlib, datetime
    def impressao(f):
        if not f or not os.path.exists(f): return None
        h = hashlib.sha256()
        with open(f, "rb") as fh:
            for bloco in iter(lambda: fh.read(1 << 20), b""): h.update(bloco)
        return {"arquivo": os.path.basename(f), "bytes": os.path.getsize(f),
                "modificado": datetime.datetime.fromtimestamp(os.path.getmtime(f)).strftime("%Y-%m-%d %H:%M:%S"), "sha256": h.hexdigest()[:16]}
    impressoes = [impressao(alvo), impressao(cj), impressao(lj)]
    print("  impressão:", " | ".join(f"{x['arquivo']} {x['bytes']} B {x['modificado']} sha {x['sha256']}" for x in impressoes if x))
    res = {"video": alvo, "passou": not falhas, "impressoes": impressoes, "falhas": falhas, "avisos": avisos,
           "medidas": {"duracao": round(dur, 2), "lufs": I, "true_peak": tp, "palavras_transcritas": len(palavras)}}
    json.dump(res, open(alvo + ".portao.json", "w"), ensure_ascii=False, indent=2)
    print("PASSOU" if not falhas else f"REPROVOU · {len(falhas)} problema(s)")
    for f in falhas:
        print(f"  [{f['checagem']}] {f['tempo']} · {f['problema']} → {f['como_corrigir']}")
    for w in avisos:
        print(f"  aviso: {w}")
    sys.exit(0 if not falhas else 1)


if __name__ == "__main__":
    main()
