# Image policy

Readers may be on a phone with a limited data plan, so every image should be as small as it can be without looking worse.

| Kind of image | Format | Notes |
|---|---|---|
| Card with a photographic or illustrated backdrop (`images\scenes`) | JPEG q82, progressive | ~125 KB instead of ~800 KB as PNG. `event_cards.py` and `make_cards.scene_card` do this automatically. |
| Flat-colour card, logo, screenshot with text | PNG (optimised) | Small, and JPEG would blur the text edges. |
| Photo from a camera or phone | JPEG, longest side 1600 px, q80-85 | Blog column is ~800 px wide; 1600 px covers high-DPI screens. |

Rules of thumb:

- A card should stay under **250 KB** (`make_cards.save` warns when it does not).
- Do not publish originals straight from a camera (3-4 MB, 4000+ px wide).
- Photo-based PNG over 300 KB: run `python _maintenance\scripts\optimize_cards.py --apply` (cards only).
- Chirpy already adds `loading="lazy"` to every image, so nothing extra is needed for that.

## Known heavy images (not yet optimised)

16 images referenced by posts are over 500 KB (about 16 MB in total), mostly 3500-4000 px photos such as
`images\azure_saturday_cologne_2019\*.jpg`, `images\Powerbi-Days-Mechelen.jpg` and `images\Azure-Low-Lands-panoramic.jpg`,
plus a few large PNGs (`profile_20150801_191034_2.png`, `20-years-of-blogging-card-silver.png`).
The 429 per-post title cards in `images\posts` average 68 KB as PNG and would be about 37 KB as JPEG.
