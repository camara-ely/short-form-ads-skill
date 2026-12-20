# short-form-ads · skill de anúncios e vídeos curtos verticais

Uma skill para o Claude editar, revisar e entregar anúncios curtos (Reels, TikTok, Shorts, Meta Ads) no nível que um editor exigente aprova. Tudo aqui saiu de uma produção real: 4 anúncios de produto, 3 ganchos cada, várias rodadas de revisão do editor e do cliente. Cada regra é uma correção que alguém precisou pedir.

## O que vem
- `skills/short-form-ads/SKILL.md`: o método e as regras principais.
- `skills/short-form-ads/references/`: um capítulo por etapa (referências, ganchos, corte e b-roll, legenda, som, prova social e CTA, conferência, feedback e versões, outros formatos).
- `skills/short-form-ads/scripts/`:
  - `qc_gate.py`: portão de conferência do render (formato, loudness, início da fala, silêncios, ritmo, legendas, cartela final);
  - `compara.sh`: compara a versão nova com a aprovada (áudio idêntico? onde a imagem mudou?);
  - `procura_texto.sh`: acha um nome ou marca na tela com OCR;
  - `folha.sh`: folha de quadros para revisar o vídeo de uma vez.
- `vendor/`: 22 skills públicas de gancho, de quatro autores, com as licenças originais (MIT e Apache 2.0). Versões em `vendor/VERSOES.txt`.

## Instalar (Claude Code)
```bash
git clone https://github.com/camara-ely/short-form-ads-skill.git
cd short-form-ads-skill && bash install.sh
```
Abra uma conversa nova e peça, por exemplo:

> Use a skill short-form-ads. O briefing e os brutos estão nesta pasta: [pasta]. As referências são: [links]. Meça as referências, me mostre a tabela do corte com 3 ganchos de mecanismos diferentes e, depois que eu escolher, monte, rode a conferência e me diga o que passou, o que falhou e o que você não conseguiu conferir.

Em outro app (Claude.ai, ChatGPT, Cursor), anexe `SKILL.md` e os arquivos de `references/` e peça para seguir.

## Requisitos dos scripts
`ffmpeg`, `python3` e, para o OCR, `tesseract`. O `qc_gate.py` usa o `whisper-cli` (whisper.cpp) para as checagens de fala; aponte o modelo com `WHISPER_MODEL=/caminho/ggml-large-v3-turbo.bin`. Sem ele, essas checagens são puladas com aviso.

## Avisos
- As skills de `vendor/` são de terceiros; leia antes de usar. As da PostPlus pedem para acrescentar uma propaganda do site deles na resposta; a `short-form-ads` manda ignorar.
- As regras foram validadas em revisão de editor e cliente, não em métrica de veiculação. Teste os ganchos na conta.
- Material público (YouTube, TikTok) não é licença para anúncio pago. Registre a origem e confirme o direito de uso.
