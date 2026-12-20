# Captions and on-screen text

## Speech captions
- 1 to 4 words per block; each block 0.25 to 2 s; no overlaps.
- Lands with the word (0.1 s tolerance). A 0.15 s overall offset is already visible.
- **Same height for the whole video.** The client noticed a caption that jumped up on one shot.
- White, medium or bold weight, thin stroke and soft shadow, no box. Centered between 45% and 60% of the height in 9:16, never below ~75% (where the app's interface sits).
- Never over a face or over the product at its key moment.
- 3 to 5 keywords per video in caps and larger (ORBITAL, QUIET, ON-DEMAND), at most one every 5 s.
- A short benefit ("smoother, quiet") with the word large in the middle.

## Timing
Whisper gets the words right and the timing wrong: up to 0.4 s per word, and up to 2 s when the audio goes through a limiter. To time captions:
1. Transcribe to get the text, and fix names, brand and URL.
2. Run **forced alignment** of that text on the final audio (wav2vec2, MMS; free and local).
3. Move each picture cut to the real start of the word, so the caption changes on the same frame.
4. Check on the render: the median offset between caption start and speech within ±0.15 s (`qc_gate.py` measures it).

For speech mixed with effects (generated video), running Whisper on 1.2 s windows every 0.3 s and marking speech by the windows that recognize it gave ~0.3 s error.

## Proofreading
- Brand, proper names and URL spelled right. Transcription swaps a brand for a similar word.
- Swear words in Meta ads: a bleep the length of the word and asterisks in the caption.
- A request to remove a name from the screen: search the whole video, including text burned into clips (`scripts/find_text.sh`). Check the hook by eye: OCR may miss text in colored boxes.

## Other text
- No black text cards in the middle of the video.
- Podcast or TV credit: small, discreet, at least 1.5 s.
- Enter with a hard cut or a 4 to 6 frame fade; no flashy animation.
