# Conferência antes de mostrar

Passar nas medidas não quer dizer que ficou bom. Compare com a referência visual e assista.

## Medir (scripts)
- [ ] `scripts/qc_gate.py`: formato, fps constante igual ao material principal, -14 LUFS, true peak, fala até 0,3 s, silêncios, ritmo dos planos, legendas, cartela final.
- [ ] Contagem de quadros do mp4 (`ffprobe -count_packets`): render que falha no meio às vezes diz "ok".
- [ ] Nenhum quadro preto fora da cartela (`blackdetect`).
- [ ] Detecção de cena: nenhum plano com menos de 9 quadros sem intenção.
- [ ] Texto da legenda igual à fala transcrita do render.
- [ ] Em correção: `scripts/compara.sh aprovado.mp4 novo.mp4` (áudio idêntico, imagem mudou só no trecho pedido).

## Ver e escutar
- [ ] Folha com um quadro a cada 0,5 s (`scripts/folha.sh`) e um quadro em cada corte.
- [ ] O vídeo inteiro em movimento e com som. Transcreva o áudio final e confira cada emenda.
- [ ] O gancho prende em 3 s; o b-roll combina com cada fala; nada cobre rosto ou produto.
- [ ] Cada item da revisão anterior conferido no render, com o tempo exato.

## Revisor separado
Na produção de origem, um segundo agente revisava cada render antes do editor ver: rodava o portão, olhava as folhas, transcrevia, e só aprovava com cada item do checklist marcado. Quando um erro passava, virava regra no manual e, se dava para medir, uma checagem nova no script, testada num vídeo com o erro (precisa reprovar) e num sem (precisa passar).
