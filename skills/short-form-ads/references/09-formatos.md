# Outros formatos (4:5, 1:1)

Corte central simples do 9:16 para 4:5 corta testa e olhos de quem fala e o texto do gancho. Reenquadre plano a plano.

## Processo usado
1. **Parta das placas sem texto** (o vídeo montado antes da legenda) e das legendas em PNG transparente. Se não existirem, refaça o render do 9:16 sem texto.
2. **Ache os cortes** do vídeo (diferença entre quadros, metade de cima e de baixo separadas: tela dividida corta cada metade em tempos diferentes).
3. **Um deslocamento vertical por plano**: 0 é o topo do 9:16, 570 é o pé (1920 - 1350). Rosto com espaço acima da cabeça; produto no centro.
4. **Tela dividida:** remonte, cortando cada metade separadamente e emendando no meio; o título do gancho fica na emenda.
5. **Legenda numa altura fixa** em todos os vídeos do lote. No 4:5 ficou bem a cerca de 64% da altura.
6. Confira que o render tem o mesmo número de quadros do 9:16 e o áudio idêntico (`md5` do stream).
7. Folha de quadros de cada vídeo, procurando legenda sobre olhos, cabeça cortada e produto fora do centro. Ajuste e renderize de novo.

## Problemas que apareceram
- Legenda caindo nos olhos num plano em que a pessoa está baixa no quadro: desça o recorte só naquele plano.
- Um recorte trocando 1 quadro antes do corte de imagem: use o quadro exato do corte detectado.
- A cartela final precisa ficar sem a legenda por cima.
