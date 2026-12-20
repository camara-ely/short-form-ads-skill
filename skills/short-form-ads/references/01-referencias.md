# Referências

Antes do primeiro corte, meça de 3 a 5 anúncios de referência. Na produção de origem, cinco referências deram:

| Referência | Duração | Planos | Plano mediano | Mais curto | Fala |
|---|---|---|---|---|---|
| A | 36 s | 30 | 1,1 s | 0,5 s | 213 palavras/min |
| B | 48 s | 21 | 2,1 s | 0,4 s | 180 palavras/min |
| C | 56 s | 10 | 2,4 s | 0,8 s | 142 palavras/min |
| D | 45 s | 24 | 1,4 s | 0,3 s | 155 palavras/min |
| E | 36 s | 21 | 1,6 s | 1,0 s | 264 palavras/min |

Padrões: a fala começa em 0,0 s; planos com menos de 1 s são sempre b-roll sobre uma fala contínua; o plano mediano fica entre 1,1 e 2,5 s.

## Como medir
- Cortes: `ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep pts_time`
- Fala: transcreva com tempo por palavra (whisper.cpp `-ml 1 -sow`) e conte palavras por minuto.
- Folha de quadros: `scripts/folha.sh ref.mp4` e olhe gancho, legenda, cor e tipografia.

## Copiar a referência
Quando o cliente escolhe um anúncio específico como modelo, siga ele de perto: sequência, planos, ritmo, texto, legenda, tipografia, cores, oferta e CTA. Adapte só o que o produto, os fatos e o pedido exigem. Não invente selo, preço, aviso ou bloco de texto que não está no original. A referência precisa ser anúncio pago, do mesmo tipo de produto e para o mesmo público; aula de criador e outro nicho servem só como ideia de gancho. Na revisão, compare lado a lado e aponte as diferenças.
