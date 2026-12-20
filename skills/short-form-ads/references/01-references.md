# References

Before the first cut, measure 3 to 5 reference ads. In the original production, five references gave:

| Reference | Length | Shots | Median shot | Shortest | Speech |
|---|---|---|---|---|---|
| A | 36 s | 30 | 1.1 s | 0.5 s | 213 wpm |
| B | 48 s | 21 | 2.1 s | 0.4 s | 180 wpm |
| C | 56 s | 10 | 2.4 s | 0.8 s | 142 wpm |
| D | 45 s | 24 | 1.4 s | 0.3 s | 155 wpm |
| E | 36 s | 21 | 1.6 s | 1.0 s | 264 wpm |

Patterns: speech starts at 0.0 s; shots under 1 s are always b-roll over continuous speech; the median shot sits between 1.1 and 2.5 s.

## How to measure
- Cuts: `ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep pts_time`
- Speech: transcribe with word timestamps (whisper.cpp `-ml 1 -sow`) and count words per minute.
- Look: `scripts/contact_sheet.sh ref.mp4` and study the hook, captions, color and type.

## Copying a reference
When the client picks a specific ad as the model, follow it closely: sequence, shots, rhythm, text, captions, type, colors, offer and CTA. Adapt only what the product, the facts and the request require. Do not add badges, prices, disclaimers or text blocks the original does not have. The reference must be a paid ad for the same kind of product and the same audience; creator tutorials and other niches only serve as hook ideas. In review, compare side by side and list the differences.
