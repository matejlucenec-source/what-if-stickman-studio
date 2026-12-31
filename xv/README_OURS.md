# xv: our engine built on doorlessai/explainer-video (MIT, copy of core/ styles/ skills/)
Added 2026-12-31 on the owner's order ("celé to pridaj do našich repozitárov a sprav z toho enginy").
134 styles, each `styles/<slug>/STYLE.md` (the look rules) + `demo/index.html` (a working film in three.js/canvas).
Our change: render-video.mjs takes `--start <sec>` (chunked renders on GitHub runners).

## Make a film
1. Pick a style for the channel (table below), copy `styles/<slug>/demo/index.html` to `films/<slug-of-video>/index.html`
   (imports stay absolute: /core/runtime/...).
2. Rewrite chapters, captions, events, scene code for OUR topic and OUR voice timings (never reuse their demo story).
   Read the style's STYLE.md first. Keep text inside the 9:16 safe zone.
3. Stills first for the owner: `node core/render/render-video.mjs films/<x>/index.html --aspect 9:16 --poster p.webp --poster-time 3`
4. After the owner's "sprav to": local `--aspect 9:16 --fps 24 --audio voice.wav --out film.mp4`, or GitHub workflow
   xv-render.yml (10 chunks in parallel, pushes the mp4 to branch preview-xv).
Setup: `npm i three@0.170 playwright-core` here (node_modules is git-ignored); Chromium of the runner/cloud.

## Style per channel (proposal 2026-12-31, waits for owner's approval of stills)
| channel | styles |
|---|---|
| They Sealed the Door | aviation-blackbox-radar, crash-physics-3d, billion-dark-cinema |
| 3D Versteht | civic-infra-exploded, canon-ship-turntable, branch-hardware-3d |
| Get New Infos / Naučíme sa (with Nori) | kurzgesagt-cosmos, bio-cellular-micro, anatomy-orbit-tutorial for explainer parts |
| Nowmation / Príbehobox | cgpgrey-stick-logic, casually-minimal-doodle, infographics-flat-motion |
| Atlas Geography | ancient-civ-mapboard, border-microcartography, 3d-globe-network |
| Quietly Legendary | dayone-docu-essay, coldfusion-empire |

## Also in this repo
`../opuscar/`: lemo-opuscar CODE only (MIT: core/ tools/ plugin/ styleboard/, styles/*/demo code, 100 styles).
Their STYLE.md/DEMO.md docs are CC BY-NC (not for monetized channels): read them online only, never copy them here.
hyperframes (Apache-2.0): use with `npx hyperframes` (skills copy in kreslene-videa/ext/hyperframes).
OpenMontage (AGPL-3.0): learning only, kreslene-videa/ext/OpenMontage; never paste its code into our engines.
