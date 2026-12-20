# Sound

- -14 LUFS integrated (±1); true peak at most -1 dBTP, measured on the final file.
- No edit cuts a word. A 1 to 3 frame crossfade on every edit; equal-power (qsin) for edits inside the same clip.
- J and L cuts between takes: the next take's audio comes in 2 to 6 frames before its picture, or the previous one carries over the b-roll.
- No silence over 0.6 s inside the speech, except the planned moment (the device's own sound).
- Music 18 to 22 dB under the voice (with the voice at -14 LUFS, the music alone sits near -33 LUFS), no vocals fighting the speech. It can rise on the end card. Always with a known, logged license.
- **Use silence:** when the line says the product is quiet, fade the music out there and bring it back after.
- Notable actions get a sound effect: impact, jackhammer, something breaking on "smashed", a discreet whoosh on a featured cut. The transient lands on the contact frame.
- TV or podcast clips: a light high-shelf cut and high-pass to match the studio voice.

## Misses that got through
- **Audio in the cloud:** a render came out with 14 s of silence because the voice file lived in Google Drive online-only and the editor read chunks that had not downloaded. Download everything before rendering and compare the audio level against the previous version across the whole video.
- **A "muted" track playing:** the music layer had its visibility off and its audio on. Check that every layer with audio is really muted.
