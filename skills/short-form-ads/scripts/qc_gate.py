#!/usr/bin/env python3
"""QC gate for short vertical videos: checks everything that can be measured on a render, without spending tokens.

Usage: python3 -I qc_gate.py <mp4 or folder> [--fps 23.976] [--forbidden "regex"] [--duration 30-60]
Expects, next to the mp4: cuts.json (or cuts_rN.json) and captions.srt (or captions_rN.srt).
Falls back to the older names cortes.json / cortes_rN.json and legendas.srt / legendas_rN.srt.
Writes <mp4>.qc.json and prints the result. Exit code 0 if it passed, 1 if it failed.
Rules: ../SKILL.md and ../references/. The WHISPER_MODEL variable points to the whisper.cpp model (without it, the speech checks are skipped).
"""
import array, difflib, json, math, os, re, statistics, subprocess, sys, tempfile, wave

import argparse, shutil
MODELO = os.environ.get("WHISPER_MODEL", "")
ap = argparse.ArgumentParser()
ap.add_argument("alvo"); ap.add_argument("--lang", default="auto", help="speech language for whisper (auto, en, pt, es...)"); ap.add_argument("--fps", type=float, default=0, help="required fps (0 = only require constant fps)")
ap.add_argument("--forbidden", default="", help="regex for text that must not appear in the captions (wrong spelling, wrong domain)")
ap.add_argument("--duration", default="15-60", help="allowed duration range in seconds")
ARGS = ap.parse_args()
falhas, avisos, ok = [], [], []


def tc(s):
    m, s = divmod(max(0, s), 60)
    return f"{int(m)}:{s:05.2f}"


def falha(chave, onde, msg, como):
    falhas.append({"check": chave, "time": onde, "problem": msg, "how_to_fix": como})


def niveis_db(wav, passo=0.005):
    """RMS level (dBFS) of the mono wav in 5 ms windows."""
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
    """Look for the English file name first (cuts / captions), then the older Portuguese one (cortes / legendas)."""
    ext = ".json" if base == "cuts" else ".srt"
    antigo = "cortes" if base == "cuts" else "legendas"
    for b in (base, antigo):
        for nome in (f"{b}_r{versao}{ext}", f"{b}{ext}"):
            c = os.path.join(pasta, nome)
            if versao != "" or "_r" not in nome:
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
    print(f"QC gate · {nome}")

    # 1. format
    pr = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", alvo]).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
    dur = float(pr["format"]["duration"])
    num, den = (int(x) for x in v["r_frame_rate"].split("/"))
    fps = num / den
    if (v["width"], v["height"]) != (1080, 1920): falha("format", "-", f"resolution {v['width']}x{v['height']}", "Render at 1080x1920.")
    if v["codec_name"] != "h264": falha("format", "-", f"codec {v['codec_name']}", "Use H.264.")
    if not a or a["codec_name"] != "aac": falha("format", "-", "audio is not AAC", "Use AAC 48 kHz.")
    if ARGS.fps and abs(fps - ARGS.fps) > 0.01: falha("format", "-", f"{fps:.3f} fps", f"Use a constant {ARGS.fps} fps, the same as the main footage.")
    if v.get("avg_frame_rate") and v["avg_frame_rate"] != v["r_frame_rate"]: avisos.append(f"average fps {v['avg_frame_rate']} differs from nominal {v['r_frame_rate']}: check that it is constant.")
    d0, d1 = (float(x) for x in ARGS.duration.split("-"))
    if not d0 <= dur <= d1: falha("duration", "-", f"duration {dur:.1f} s", f"Stay between {d0:g} and {d1:g} s.")
    if not re.search(r"_r\d+", nome): avisos.append(f"name '{nome}' has no version number (_rN): a version that was already sent is never overwritten.")

    # 2. loudness
    r = run(["ffmpeg", "-nostats", "-i", alvo, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
    if abs(I + 14) > 1: falha("loudness", "-", f"integrated loudness {I} LUFS", "Normalize the speech to -14 LUFS (loudnorm I=-14:TP=-1.5).")
    if tp > -1: falha("true_peak", "-", f"true peak {tp} dBTP", "Limit the peak to -1 dBTP.")

    # word-by-word transcription of the render
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "a.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", alvo, "-ar", "16000", "-ac", "1", wav])
    if not (MODELO and os.path.exists(MODELO) and shutil.which("whisper-cli")):
        avisos.append("whisper-cli or WHISPER_MODEL missing: speech, splice and sync checks skipped.")
        open(os.path.join(tmp, "w.srt"), "w").close()
    else: run(["whisper-cli", "-m", MODELO, "-l", ARGS.lang, "-ml", "1", "-sow", "-osrt", "-of", os.path.join(tmp, "w"), wav])
    palavras = [p for p in srt_ler(os.path.join(tmp, "w.srt")) if norm(p["texto"])]

    # 3. speech start
    if palavras and palavras[0]["ini"] > 0.3:
        falha("speech_start", tc(0), f"the first word only starts at {palavras[0]['ini']:.2f} s", "Trim the beginning: speech must start within 0.3 s.")

    # cuts.json
    cj = achar(pasta, "cuts", versao)
    cortes = json.load(open(cj)) if cj else None
    if not cortes:
        falha("cuts_json", "-", "cuts.json is missing", "Create cuts.json in the format of cuts.example.json.")
    clips = (cortes or {}).get("clips", [])
    aparelho = [(c["inicio"], c["fim"]) for c in clips if c.get("som_aparelho")]

    # 4. silences
    r = run(["ffmpeg", "-nostats", "-i", alvo, "-af", "silencedetect=n=-40dB:d=0.6", "-f", "null", "-"]).stderr
    for s_ini, s_fim in zip(re.findall(r"silence_start: ([\d.]+)", r), re.findall(r"silence_end: ([\d.]+)", r)):
        s_ini, s_fim = float(s_ini), float(s_fim)
        if s_fim > dur - 3.2 or any(x <= s_ini + 0.3 and s_fim - 0.3 <= y for x, y in aparelho):
            continue
        falha("silence", tc(s_ini), f"silence of {s_fim - s_ini:.2f} s", "Tighten the splice or cover it with speech; only the device sound may have a pause (mark som_aparelho).")

    if clips:
        # 5. takes and shots
        aroll = [c for c in clips if c.get("tipo") == "aroll"]
        for i in range(1, len(aroll) - 1):
            A, B, C = aroll[i - 1], aroll[i], aroll[i + 1]
            if A.get("take") == C.get("take") and B.get("take") != A.get("take") and B["fim"] - B["inicio"] < 3:
                falha("take_sandwich", tc(B["inicio"]), f"take '{B.get('take')}' appears for only {B['fim'] - B['inicio']:.1f} s between two parts of '{A.get('take')}'",
                      "Keep take B for 3 s or more, finishing the idea, or use only its audio with b-roll on top.")
        for i, c in enumerate(clips):
            d = c["fim"] - c["inicio"]
            ant = clips[i - 1] if i else None
            continua = ant and ant.get("tipo") == "aroll" and ant.get("take") == c.get("take")
            if c.get("tipo") == "aroll" and d < 2 and not continua:
                falha("short_aroll", tc(c["inicio"]), f"A-roll '{c.get('take')}' lasts {d:.2f} s", "A new A-roll shot must last at least 2 s; if it is shorter, put b-roll on top.")
            if c.get("tipo") == "broll" and not c.get("montagem") and not 0.8 <= d <= 3.5:
                falha("broll_duration", tc(c["inicio"]), f"b-roll lasts {d:.2f} s", "B-roll must last 0.8 to 3.5 s (or set montagem: true on a fast sequence of 3+).")
            if d > 4.5 and c.get("tipo") not in ("final",) and not (i == 0 and c.get("tipo") == "aroll"):
                falha("long_shot", tc(c["inicio"]), f"shot of {d:.2f} s", "Break it up with b-roll or a punch-in; no shot may exceed 4.5 s.")
        meio = [c["fim"] - c["inicio"] for c in clips if c.get("tipo") != "final"]
        med = statistics.median(meio)
        if not 1.1 <= med <= 2.5:
            falha("pacing", "-", f"median shot of {med:.2f} s", "Adjust the pacing: the median shot in the references is between 1.1 and 2.5 s.")
        if not any(c.get("tipo") == "final" and 1.5 <= c["fim"] - c["inicio"] <= 3.2 for c in clips[-2:]):
            falha("end_card", tc(dur - 3), "no end card of 1.5 to 3 s in cuts.json", "Close with the logo and site for 1.5 to 3 s.")

        # 6. audio splices cutting a word
        audio = cortes.get("audio", [])
        niveis = niveis_db(wav)
        ref_voz = sorted(niveis)[int(len(niveis) * 0.9)] if niveis else 0
        for x, y in zip(audio, audio[1:]):
            mesma = x.get("fonte") == y.get("fonte") and abs((x.get("entrada", 0) + x["fim"] - x["inicio"]) - y.get("entrada", 0)) < 0.05
            if mesma:
                continue
            t = y["inicio"]
            # Whisper misplaces word timings by up to ~0.3 s. It only counts as a cut word
            # if there is also voice at the splice point (±10 ms above voice -20 dB).
            i = int(t / 0.005)
            janela = niveis[max(0, i - 2):i + 3]
            if janela and min(janela) < ref_voz - 20:
                continue
            for p in palavras:
                if p["ini"] < t - 0.04 and p["fim"] > t + 0.04:
                    falha("word_cut", tc(t), f"the audio splice cuts the word '{p['texto'].strip()}'", "Move the splice to the breath before or after the word and apply a 1 to 2 frame crossfade.")
                    break

        # 7. music
        if cortes.get("musica") and not (cortes["musica"].get("fonte") and cortes["musica"].get("id")):
            falha("music_license", "-", "music without a source and license id", "Use music with a known license and record the source and id in cuts.json.")

    # 8. captions
    lj = achar(pasta, "captions", versao)
    if not lj:
        falha("captions", "-", "captions.srt is missing", "Export the .srt for this version.")
    else:
        leg = srt_ler(lj)
        for c in leg:
            n = len(c["texto"].split())
            d = c["fim"] - c["ini"]
            if not 1 <= n <= 4: falha("caption_words", tc(c["ini"]), f"caption with {n} words: '{c['texto']}'", "Split into blocks of 1 to 4 words.")
            if not 0.25 <= d <= 2.0: falha("caption_duration", tc(c["ini"]), f"caption of {d:.2f} s: '{c['texto']}'", "Each caption must last 0.25 to 2 s.")
            if ARGS.forbidden and re.search(ARGS.forbidden, c["texto"], re.I): falha("forbidden_text", tc(c["ini"]), f"forbidden text in caption: '{c['texto']}'", "Fix the spelling (brand, name, site).")
        for c1, c2 in zip(leg, leg[1:]):
            if c2["ini"] < c1["fim"] - 0.01: falha("caption_overlap", tc(c2["ini"]), "two captions at the same time", "Remove the overlap.")
        # sync and text vs. speech
        lw = [(norm(w), c["ini"], i == 0) for c in leg for i, w in enumerate(c["texto"].split()) if norm(w)]
        fw = [(norm(p["texto"]), p["ini"]) for p in palavras]
        sm = difflib.SequenceMatcher(a=[w for w, _, _ in lw], b=[w for w, _ in fw], autojunk=False)
        if fw and sm.ratio() < 0.85:
            falha("caption_text", "-", f"the caption text matches only {sm.ratio():.0%} of the speech in the render", "Redo the captions from the transcription of the final render.")
        # Sync (v3, 07/12): whisper's word timing varies by up to ~2 s when the audio changes little
        # (tested with a limiter), so it is not a fine ruler. Two measures:
        # (a) waveform: a caption that starts in silence, with voice only arriving >0.15 s later, came in before the speech;
        # (b) whisper only in aggregate: the median offset of all captions catches an overall delay/advance.
        niv = niveis_db(wav)
        ref = sorted(niv)[int(len(niv) * 0.9)] if niv else 0
        voz = [x > ref - 14 for x in niv]
        for c in leg:
            i = int(c["ini"] / 0.005)
            if i >= len(voz) or any(voz[max(0, i - 2):i + 6]):
                continue
            j = next((k for k in range(i, min(len(voz), i + 400)) if voz[k]), None)
            if j is not None and 0.15 < (j - i) * 0.005 < 2:
                avisos.append(f"{tc(c['ini'])} the caption '{c['texto']}' may be {(j - i) * 0.005:.2f} s ahead of the voice (words starting with s/f/th fool this measure; the bot checks it on the frame).")
        desvios = []
        for bl in sm.get_matching_blocks():
            for k in range(bl.size):
                w, t_leg, primeira = lw[bl.a + k]
                if primeira:
                    desvios.append(t_leg - fw[bl.b + k][1])
        if len(desvios) >= 8:
            med = statistics.median(desvios)
            if abs(med) > 0.15:
                falha("caption_offset", "-", f"the captions are, on median, {abs(med):.2f} s {'before' if med < 0 else 'after'} the speech",
                      f"Shift all captions by {-med:+.2f} s.")

    # 9. static end card
    r = run(["ffmpeg", "-nostats", "-ss", str(max(0, dur - 1.6)), "-i", alvo, "-vf", "freezedetect=n=0.003:d=1.2", "-an", "-f", "null", "-"]).stderr
    if "freeze_start" not in r:
        avisos.append("The last 1.6 s are not still: check that the end card with the logo exists and is stable.")

    import hashlib, datetime
    def impressao(f):
        if not f or not os.path.exists(f): return None
        h = hashlib.sha256()
        with open(f, "rb") as fh:
            for bloco in iter(lambda: fh.read(1 << 20), b""): h.update(bloco)
        return {"file": os.path.basename(f), "bytes": os.path.getsize(f),
                "modified": datetime.datetime.fromtimestamp(os.path.getmtime(f)).strftime("%Y-%m-%d %H:%M:%S"), "sha256": h.hexdigest()[:16]}
    impressoes = [impressao(alvo), impressao(cj), impressao(lj)]
    print("  fingerprint:", " | ".join(f"{x['file']} {x['bytes']} B {x['modified']} sha {x['sha256']}" for x in impressoes if x))
    res = {"video": alvo, "passed": not falhas, "fingerprints": impressoes, "failures": falhas, "warnings": avisos,
           "measures": {"duration": round(dur, 2), "lufs": I, "true_peak": tp, "words_transcribed": len(palavras)}}
    json.dump(res, open(alvo + ".qc.json", "w"), ensure_ascii=False, indent=2)
    print("PASSED" if not falhas else f"FAILED · {len(falhas)} problem(s)")
    for f in falhas:
        print(f"  [{f['check']}] {f['time']} · {f['problem']} → {f['how_to_fix']}")
    for w in avisos:
        print(f"  warning: {w}")
    sys.exit(0 if not falhas else 1)


if __name__ == "__main__":
    main()
