# short-form-ads · a Claude skill for short vertical ads

A skill that teaches Claude to edit, review and deliver short-form ads (Reels, TikTok, Shorts, Meta Ads) to the standard a demanding editor signs off on. Everything here comes from a real production: 4 product ads, 3 hooks each, many review rounds from the editor and the client. Every rule is a correction someone had to ask for.

## What's inside
- `skills/short-form-ads/SKILL.md`: the method and the rules that mattered most.
- `skills/short-form-ads/references/`: one chapter per stage (references, hooks, cutting and b-roll, captions, sound, social proof and CTA, QC, feedback and versions, other formats).
- `skills/short-form-ads/scripts/`:
  - `qc_gate.py`: QC gate for a render (format, loudness, speech start, silences, shot rhythm, captions, end card);
  - `compare.sh`: compares a new version with the approved one (is the audio identical, where did the picture change);
  - `find_text.sh`: finds a name or brand on screen with OCR;
  - `contact_sheet.sh`: a contact sheet to review a whole video at once.
- `vendor/`: 22 public hook skills from four authors, with their original licenses (MIT and Apache 2.0). Pinned versions in `vendor/VERSIONS.txt`.

## Install (Claude Code)
```bash
git clone https://github.com/camara-ely/short-form-ads-skill.git
cd short-form-ads-skill && bash install.sh
```
Start a new conversation and ask, for example:

> Use the short-form-ads skill. The brief and raw footage are in this folder: [folder]. The references are: [links]. Measure the references, show me the edit table with 3 hooks using different mechanisms and, once I pick, build it, run the QC and tell me what passed, what failed and what you could not check.

In other apps (Claude.ai, ChatGPT, Cursor), attach `SKILL.md` and the files in `references/` and ask it to follow them.

## Script requirements
`ffmpeg`, `python3` and, for OCR, `tesseract`. `qc_gate.py` uses `whisper-cli` (whisper.cpp) for the speech checks; point it to a model with `WHISPER_MODEL=/path/to/ggml-large-v3-turbo.bin`. The speech language is detected automatically; force it with `--lang pt` (or en, es...). Without it, those checks are skipped with a warning.

## Notes
- The skills in `vendor/` are third-party; read them before use. The PostPlus ones ask Claude to append an ad for their site to its answers; `short-form-ads` tells it to ignore that.
- The rules were validated by editor and client review, not by ad performance. Test hooks in your ad account.
- Public footage (YouTube, TikTok) is not a license for paid ads. Log the source and confirm usage rights.
