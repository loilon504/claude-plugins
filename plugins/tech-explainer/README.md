# tech-explainer

A Claude Code skill, packaged as a plugin, that turns "how does this system work?" into one published artifact
page: real screenshots, GIFs and short clips of the thing, hand-drawn SVG diagrams that step through a flow,
before/after toggles, annotated config files, code proofs quoted with line numbers, and side-by-side file
changes. Monospace type (Maple Mono, JetBrains Mono), Nerd Font icons, one colour per component. Light and
dark, phone width, reduced motion respected.

Ask for it in words ("explain how X and Y work together, as a page") or by name. The workflow and rules are in
`SKILL.md`; the blocks in `references/`.

## Install

```
/plugin install tech-explainer --marketplace loilon504/claude-plugins
```

(`claude plugin install tech-explainer --marketplace loilon504/claude-plugins` from a shell.)

## Needs

- Python 3. The build cuts the icon font with fontTools; when it is not installed and `uv` is, the build runs
  itself through `uv run --with fonttools --with brotli`. With neither, a built-in set of 158 common icons is
  embedded and the build stops if the page uses another.
- Optional: Node 22+ and Google Chrome or Chromium, for `scripts/capture.cjs` shots of live pages.
- Optional: Node with Playwright and Chromium, for `scripts/shoot.cjs` screenshots (else the desktop app's
  browser pane, over localhost).

## Fonts

Maple Mono NF and JetBrains Mono Nerd Font, under the SIL Open Font License 1.1 (`fonts/*-license.txt`).
`fonts/glyphnames.json` is from Nerd Fonts 3.5.1.

## Sound

`assets/sfx/click.wav`, the press sound, is `click_002` from Kenney's Interface Sounds, CC0
(`assets/sfx/LICENSE.txt`).
