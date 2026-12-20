# Other formats (4:5, 1:1)

A plain center crop from 9:16 to 4:5 cuts off the speaker's forehead and eyes and the hook text. Reframe shot by shot.

## Process used
1. **Start from the textless plates** (the edited video before captions) and the captions as transparent PNGs. If they do not exist, re-render the 9:16 without text.
2. **Find the cuts** (frame difference, top and bottom halves separately: a split screen cuts each half at different times).
3. **One vertical offset per shot:** 0 is the top of the 9:16, 570 is the bottom (1920 - 1350). Faces with room above the head; the product centered.
4. **Split screens:** rebuild them, cropping each half separately and joining them in the middle; the hook headline sits on the seam.
5. **Captions at one fixed height** across every video in the batch. In 4:5, about 64% of the height worked.
6. Check that the render has the same frame count as the 9:16 and identical audio (`md5` of the stream).
7. A contact sheet per video, looking for captions over eyes, cut-off heads and off-center products. Adjust and render again.

## Problems that came up
- A caption landing on the eyes in a shot where the person sits low in the frame: lower the crop for that shot only.
- A crop switching 1 frame before the picture cut: use the exact detected cut frame.
- The end card must not carry the last caption.
