# tech-explainer: feedback log (temporary note)

Skill: `tech-explainer@loi-plugins` v0.1.1 (`~/.claude/plugins/cache/loi-plugins/tech-explainer/0.1.1`).
Collected while building three pages in one session on 2026-12-14:
"herdr hay Rex?", "herdr trong thực tế", "reviewr và sidebar herdr".
Add new items at the bottom; mark each as **works** (keep) or **gap** (fix later).

## What works (keep)

1. **works: Real media + real user evidence make a page convincing.** Adding the plugins' own
   GIFs/screenshots (before/after pair, demo GIF, short MP4) and a table of real user signals
   (GitHub issues, HN threads, star counts, a fixed security PR) made "reviewr và sidebar herdr"
   far more persuasive than prose and diagrams alone. (User's own observation; re-confirmed on
   2026-12-15 after viewing the published page: "much more convincing" with the images and GIFs.)
   Make real media a default step of the skill, not an extra.
2. **works: Code proofs with file:line** next to each safety claim (`src/git.rs:12-24`,
   `src/herdr.rs:684-693`, `SECURITY.md`) gave a short, checkable reason to trust the verdict.
3. **works: Numbers from the user's own machine** (sessions, concurrency peak, config lines)
   tie a generic comparison to "what fits *you*".
4. **works: `svgfit.py`** caught a real label overflow in a diagram before publishing.
5. **works: The "Checked / Not checked" block** keeps claims honest.

## Gaps (fix later)

1. **gap: No gallery / media component.** I had to write page-only CSS (`.gal`, `.shot`,
   `.pair`, `.noimg`) for screenshot cards, a before/after pair, a GIF and an MP4.
   Add these to `base.css` + `references/components.md`, e.g. "Gallery", "Before/after",
   "No image available".
2. **gap: No "user evidence" component.** A standard block for source → what they said →
   what it means (issues, HN, Reddit, reviews), with date and link, would make this repeatable.
3. **gap: `build.py` ignores image files.** Pages with images must be published as several files
   (`index.html` + `img/*`). The skill says "publish the built file" (one file). Document the
   multi-file publish, or add `--inline-images` to embed small images as data URIs.
4. **gap: Local preview shows no images.** The desktop Browser pane renders local files as a
   static snapshot, so relative `img/...` paths don't load. Option: a preview build that inlines
   images, or instructions to serve the folder over localhost.
5. **gap: The unbuilt `src.html` looks bare and confused the user.** The Browser pane opened
   `src.html` (no CSS/fonts, only `/*@BASE@*/` markers) and the user thought the artifact was
   "sơ sài". Fix: link `base.css` from the template for previews, or always open/preview the built
   file, and tell the user which file is the real page.
6. **gap: impeccable `flat-type-hierarchy` false positive on every `src.html`.** The design hook
   scans the template before `base.css` is inlined. Each page needed a per-file ignore. Fix: let
   the template include real heading sizes (or a linked `base.css`), or ship a documented ignore.
7. **gap: Missing `fonttools` silently drops icons.** `build.py` only prints a note
   ("will not show: F000F, …"). Make it fail loudly, or run itself through
   `uv run --with fonttools` automatically.
8. **gap: `shoot.cjs` needs Playwright, which isn't installed.** Add a fallback: "use the
   built-in browser pane at 1280×900 and screenshot the diagrams".
9. **gap: Template misses artifact-required head tags.** Add `<!DOCTYPE html>`,
   `<html lang>`, `<meta charset>`, `<meta name="viewport">` and a `claude:search` placeholder
   to `assets/template.html` (I added them by hand to every page).
10. **gap: Step 7 says "load `artifact-design` first".** No such tool/skill here; the artifact
    server's `guide` (topic `pages`) is what exists. Update the wording.
11. **gap: Name confusion.** The user calls it "text explainer". Consider adding that phrase to the
    skill's trigger description.
12. **gap: The three key cards under the header are rarely read.** (User, 2026-12-15.) SKILL.md
    step 2 asks for "three key cards" on every page (`assets/template.html`), but the user skips
    them. Fix: drop them from the default frame, or replace them with something the eye lands on,
    such as one hero image/GIF, a verdict card, or the diagram itself.
13. **gap: Long blocks of prose are rarely read.** (User, 2026-12-15.) Paragraphs in `.prose`
    get skipped. Fix: cap a text block at about 2-3 short sentences; carry the explanation with a
    picture, diagram, table, annotated config or code proof, and use text only as the caption.
    Add this rule to SKILL.md and give `svgfit.py` (or a new check) a warning for long `<p>` blocks.
14. **gap: No support for motion or interaction.** The skill has no component or guidance for
    video, animation or interactive parts (`grep -i 'animat|interactiv|video'` finds nothing in
    SKILL.md or `references/`). See the idea below.

## Ideas

- A "verdict card" component (safe / unsafe / unknown + one-line reason) for tool reviews.
- A sources footer helper that marks which links failed (403/404/429) automatically.
- **Show, then let the reader try** (user, 2026-12-15): short videos, animations and interactive
  parts make the thing being explained easier to understand. Candidates:
  - Short screen recordings (MP4/GIF) of the real tool doing the step being explained.
  - Animated diagrams: a request or message moving along the arrows, step by step, with a
    play/step button and `prefers-reduced-motion` respected.
  - Interactive pieces: toggle a config option and see the result change (e.g. sidebar
    before/after), hover a component to highlight it everywhere, click through a flow.
  - Keep each one small and in the house style; add them to `references/components.md`.

## Status after 0.2.0 (branch `tech-explainer-media-motion`, 2026-12-15)

| # | Item | Status |
|---|---|---|
| works 1 | Real media | **fixed**: SKILL.md step 2 "Gather real media" is a default step; hero, gallery, video, before/after, no-image components |
| gap 1 | No gallery / media component | **fixed**: `.gal .shot .pair .noimg` + Video, Hero in `base.css` and `components.md` |
| gap 2 | No user-evidence component | **fixed**: `.evidence .ev` (source, date, a few words, what it means) |
| gap 3 | build ignores images | **fixed**: `build.py src.html out/` copies `img/*`, prints the `publish_files` list; `.html` output inlines media |
| gap 4 | Local preview shows no images | **fixed**: `out/preview.html` has media inlined; SKILL.md says serve over localhost to run scripts (file:// is a static snapshot: no JS, no relative images) |
| gap 5 | Bare `src.html` confused the user | **fixed**: SKILL.md says never open `src.html`; look at `out/` |
| gap 6 | impeccable flat-type-hierarchy | **still open**: the per-write hook passed, but the end-of-turn scan flagged the new template and both test pages. Suppressed with file-scoped `ignore-value` in `.impeccable/config.json` (not committed). Real fix still to choose |
| gap 7 | Missing fonttools drops icons | **fixed**: build reruns itself via `uv run --with fonttools --with brotli`; without uv it stops on a missing icon |
| gap 8 | shoot.cjs needs Playwright | **fixed**: browser-pane fallback documented; shoot.cjs now takes whole documents and keeps relative images |
| gap 9 | Template head tags | **fixed**: DOCTYPE, lang, charset, viewport, `claude:search`; `check.py` fails without them |
| gap 10 | "artifact-design" wording | **fixed**: artifact server `guide` topic `pages` + `publish_files` |
| gap 11 | "text explainer" trigger | **fixed**: in the description |
| gap 12 | Key cards rarely read | **fixed**: replaced by one hero (media, verdict, or stepping diagram); `.keys` CSS kept for old pages; `check.py` warns |
| gap 13 | Walls of text | **fixed**: rule (2-3 short sentences, max 2 per `.prose`); `check.py` warns past 3 sentences / 60 words / 120-word block |
| gap 14 | No motion or interaction | **fixed**: `assets/explainer.js`: `data-steps` (step-through + moving packets), `data-toggle`, `data-c` hover highlight, reduced-motion video pause |
| idea | Verdict card | **done** (`.verdict good/warn/bad`) |
| idea | Sources footer marks failed links | not done |
| new | Media upscaled past natural size in the hero | **fixed** during the test (`.shot` max-width: max-content; hero centres it) |

### Old vs new test: "Claude Duet" (same research: `test/duet/research.md`)

- A, skill 0.1.1: https://claude.ai/artifact/WH4ip6c2VAZNdQU5GTxaeN (source `test/duet/a/src.html`)
- B, skill 0.2.0: https://claude.ai/artifact/G9YFZAo7dBGWB6vF7T4dWd (source `test/duet/b/src.html`, media `test/duet/b/img/`)

| Measure (`check.py` + word count) | A | B |
|---|---|---|
| visible words | 1,520 | 1,285 |
| longest paragraph | 113 words | 48 words |
| paragraphs over 60 words | 9 | 0 |
| real screenshots | 0 | 4 |
| interactive parts | 0 | 3 (time toggle, 5-step loop, hover highlight) |
| `check.py` warnings | 12 | 0 |
| icons lost without fonttools | 4 (had to swap by hand) | 0 (build reran under uv) |

### Checked on the published pages (Claude in Chrome, 2026-12-15)

The desktop browser pane cannot open claude.ai artifacts (sign-in page); the user's own Chrome can.
Chrome there runs with `prefers-reduced-motion: reduce`, which the artifact viewer passes into the page.

- B: all 4 images load from `img/`; time toggle works; manual stepping works; no autoplay (correct under
  reduced motion); no console errors. A: renders.
- **fixed** a stray packet at the diagram's (0,0) under reduced motion: packets now show only while their
  animation runs (`.pkt.go`).
- **fixed** highlight left arrows and unnamed boxes bright: every unchosen diagram part now fades, and a
  pinned component shows even in a later step.
- SKILL.md step 10: check the published link with Claude in Chrome, in whichever motion mode it runs.
- **fixed** (user comment on B: "ảnh demo bị vỡ và mờ"): the hero shots were 1x browser-pane crops (695x500)
  shown on a 2x screen, and the lazy page left icons broken. New `scripts/capture.cjs` takes element shots
  at 2x in headless Chrome with overlays hidden; B now uses 1454x1072 WebP shots (29-50 KB each). SKILL.md
  step 2 says to capture at 2x and open every shot before using it.
- **added** (user comment on B: soft click sounds on presses): `<html data-sound>` in the template gives
  step, view and chip presses a ~20 ms band-passed noise click made with Web Audio (no file, never on
  autoplay; pinning clicks higher than letting go). Checked in headless Chrome: 4 presses, 4 sounds, one
  AudioContext. Not heard by ear here.
- **changed** (user: the made click "chưa hay"; wants soft, not harsh, a bit catchy): pages can play sound
  files. `<audio data-sfx>` + `<html data-sound="name">`, a `select[data-sound-pick]`, build.py copies
  wav/mp3/ogg/m4a. B now offers 12 Kenney Interface Sounds (CC0, from the Calinou/kenney-interface-sounds
  mirror; kenney.nl answers 403 to scripts), trimmed, mono, all at -6 dBFS peak, 88 KB in all; default
  `drop`. Checked in headless Chrome (pick, press, pin, synth, off). In the artifact viewer the frame's
  requests are not visible to the extension, so the sound there is for the user to hear. The user picks
  the default for the skill.
- **changed** (user: liked click 2, click 3, bong; asked for all of them quieter): press volume 0.7 -> 0.4
  (about -5 dB; the made click 0.35 -> 0.2). B defaults to `click2` and lists the three liked ones first.
- **decided** (user picked click 2): Kenney `click_002` (CC0) is now the skill's built-in press sound,
  `assets/sfx/click.wav`, inlined by build.py and decoded without fetch. Fixed on the way: a press that
  disables its own button (Back at step 1, Next at the last) made no sound; the listener now runs in the
  capture phase. Checked in headless Chrome: built-in click, synth and off.
