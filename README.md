# eo-chess

Esperanto coverage of the World Chess Championship 2026 (Gukesh – Sindarov): the site
https://eo.chess.lipu.dev/ and the helpers for the YouTube channel ŝakludo.

- `site/`: the static site (`site/public/`), deployed as the Cloudflare Worker `chess-eo`
  with `cd site && npx wrangler deploy`. Details and local checks: `site/README.md`.
- `site-tp/`: the same match in Toki Pona, https://tp.chess.lipu.dev/ (Worker `chess-tp`,
  `cd site-tp && npx wrangler deploy`; game pages from `tools/musi_site.py`). The first address,
  tp-chess.lipu.dev, answers 301 to it (`site-tp/src/index.js`).
- `tools/`: generators for the site pages (`partioj_site.py`, `tekstoj_site.py`, …), the
  per-game helper `partio.py`, cards and the audio chain (`tools/sono/README.md`).
- `data/`: PGNs from Lichess broadcasts, Natural Earth maps, Commons photos (`data/fotoj/FONTOJ.txt`).
- `videos/`: scripts, YouTube texts and subtitles per video. Audio, video and images are not
  in git (see `.gitignore`).
- `glosaro.md`: the chess terms used in the videos (Esperanto with short definitions, English, Russian; small boards for tactics); the only source of https://eo.chess.lipu.dev/glosaro/, built with `tools/glosaro_site.py`.
