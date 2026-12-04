# Asset guide

Do not hand-edit generated art. Change `tools/build.py`, then run `python3 tools/build.py`.

| Asset | Animated | Static fallback |
|---|---|---|
| Hero | `hero/hero.gif` | `hero/hero-static.png`, `hero/hero.svg` |
| Avatar (full-resolution SVG plus animated scenes) | `character/avatar.gif` | `character/avatar-static.png`, full-resolution `character/avatar.svg` |
| Profile, tech, engineering, divider | `sections/*.gif` | `sections/*.svg` |
| Projects | `projects/*.gif` | `projects/*.svg` |
| Footer | `footer/footer.gif` | `footer/footer.svg` |
| Link buttons | none | `footer/btn-*.svg` |
| Stats | none (data card: contributions, languages, repositories, stars, forks, followers, following and yearly activity) | `stats/dashboard.svg` |

## System
- Colours and 5x7 font: `tools/pixel.py`. Text in art is drawn as pixels, so no web fonts are needed.
- README captions and labels are generated as pixel-font SVGs in `assets/readme/`; GitHub strips custom CSS fonts from README HTML.
- Canvas is 440 logical px, exported at 2x (880 px).
- Loop: 24 frames at 125 ms (3 s). Change `N` and `MS` in `build.py`.
- Hero and character-profile SVGs embed the full-resolution portrait in their framed avatar slots. Their GIF and static PNG variants use the portrait at the slot's native output resolution; GIF colors remain palette-limited for animation.
- All motion is in GIFs; SVGs are deliberately static (no CSS, SMIL, filters or foreignObject).

## Common edits
- Skills: `STACK` in `build.py`. Project text: `ledger()`, `syncora()`, `rag()`.
- Also update the matching alt text and captions in `README.md`.
- The ledger rows are decorative bars, not transaction data.
- Text on phones is small inside images, which is why key facts are repeated as README text and alt text.

## Before you publish
- **Syncora:** the card says Apache Kafka, as in your brief. The public `syncora` repository showed no Kafka
  dependency when checked on 2026-12-04 (it uses WebSockets and Ably). Push the Kafka work or edit the card.
- **Syncora and RAG Chatbot** have no repository links because none were supplied.
