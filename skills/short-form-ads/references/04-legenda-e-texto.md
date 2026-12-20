# Legenda e texto na tela

## Legenda da fala
- 1 a 4 palavras por bloco; cada bloco de 0,25 a 2 s; nenhum sobreposto.
- Entra junto com a palavra (tolerância de 0,1 s). Erro geral de 0,15 s já é visível.
- **Altura fixa no vídeo inteiro.** O cliente percebeu uma legenda que subia num plano.
- Branca, peso médio ou bold, contorno fino e sombra leve, sem caixa. Centralizada entre 45% e 60% da altura no 9:16, nunca abaixo de ~75% (onde entra a interface do app).
- Nunca sobre o rosto nem sobre o produto no momento de destaque.
- 3 a 5 palavras-chave por vídeo em caixa alta e maiores (ORBITAL, QUIET, ON-DEMAND), no máximo uma a cada 5 s.
- Benefício curto ("smoother, quiet") com a palavra grande no meio.

## Sincronia
O Whisper acerta o texto e erra o tempo: até 0,4 s por palavra, e até 2 s quando o áudio passa por limitador. Para cronometrar:
1. Transcreva para ter o texto e corrija nomes, marca e site.
2. Faça **alinhamento forçado** do texto sobre o áudio final (wav2vec2, MMS; gratuito e local).
3. Mova cada corte de imagem para o começo real da palavra, para a legenda trocar no mesmo quadro.
4. Confira no render: mediana do desvio entre início da legenda e da fala dentro de ±0,15 s (o `qc_gate.py` mede).

Em fala misturada com efeitos (vídeo gerado), rodar o Whisper em janelas de 1,2 s a cada 0,3 s e marcar a fala pelas janelas que a reconhecem deu erro de ~0,3 s.

## Revisão do texto
- Marca, nomes próprios e site escritos certo. Transcrição troca marca por palavra parecida.
- Palavrão em anúncio da Meta: bip do tamanho da palavra e asteriscos na legenda.
- Pedido de tirar um nome da tela: procure no vídeo inteiro, inclusive em texto gravado nos clipes (`scripts/procura_texto.sh`). Confira o gancho no olho: o OCR pode não ler texto em caixa colorida.

## Outros textos
- Nada de cartela preta com texto no meio do vídeo.
- Crédito de podcast ou TV: pequeno, discreto, por pelo menos 1,5 s.
- Entrada por corte seco ou fade de 4 a 6 quadros; nada de animação exagerada.
