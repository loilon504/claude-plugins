---
name: tech-explainer
description: Explains how a technical system works as a published artifact page in one house style - Maple Mono and JetBrains Mono, Nerd Font icons, one colour per component, hand-drawn SVG diagrams, annotated config files, exact code proofs with line numbers, side-by-side file changes, light and dark themes. Use when the user asks to explain or document how services, pipelines, configs or code paths work together, to answer how/why questions about code or infrastructure with proof, to lay out a plan of file changes, or names tech-explainer, "text explainer", an explainer page, or "an artifact like the last one". Pages lead with real media (screenshots, GIFs, short videos) and can step through a flow, toggle before/after, or light up a component on hover.
---

# tech-explainer

Makes one HTML page (plus its media files) that explains a technical system to someone who has to act on it:
what the parts are, how they talk, where each name and file goes, what to change, and the proof for each
claim. The look is fixed so every page reads the same; the work is in the facts.

Readers look before they read: real media of the thing, a diagram that moves through the flow, and a table
or annotated file carry the page. Text is the caption, never the wall.

`$SKILL` below is this skill's base directory (shown when the skill loads).

## Workflow

1. **Facts first.** Read the real sources: code, configs, templates, logs, the running system. Note every
   file:line, commit, image tag and log date as you go; the page cites them. When behaviour can be shown
   cheaply (a throwaway container, a config check such as `haproxy -c`, a dry run), run it and show the
   output. Never invent a name, port or path: mark it as assumed and list it under "not checked".
2. **Gather real media** (a default step, not an extra). Pages with the real thing on screen convince far
   more than prose and drawings. In order of preference:
   - the project's own screenshots, GIFs and demo videos (README, docs, release notes, issues);
   - capture your own: `node $SKILL/scripts/capture.cjs URL img/ NAME=JS ...` saves page elements at 2x
     (sharp on high-density screens) with cookie banners and sticky headers hidden; a terminal shot; or a
     short recording (keep clips under ~15 s; MP4 or WebM over a long GIF). A 1x browser-pane screenshot
     looks blurred once the page shows it on a 2x screen: use it only when nothing else runs. Open each
     shot before using it: a lazy page can leave icons broken or a panel blank;
   - real user evidence: issues, forum and social posts, reviews, with date and link (components.md, "User
     evidence"). Quote a few words at most; say what it means for the reader.
   Save files as `img/<name>.png|gif|webp|mp4|webm` beside `src.html` (WebP for photos and UI shots: a 2x
   shot is about a third the size of its PNG). Note each one's source for the
   footer. When none exists, say so with the "No image" block rather than faking one.
3. **Plan the page.** One thesis (the `h1` and a one- or two-sentence lead), then **one hero** the eye lands
   on: real media of the thing working, a verdict card when the reader asked "should I?", or the main
   diagram stepping through the flow. Then sections in the order the reader needs them, ending with the
   answers to the user's questions. Give each component one colour slot, one icon (`scripts/icons.py`) and
   one `data-c` name, and keep that triple on every mention. Plan where a reader would rather *try* than
   read: a flow to step through, a before/after to flip, a component to find everywhere.
4. **Start from the template.** Copy `$SKILL/assets/template.html` to the working folder (the scratchpad
   unless the user names one) as `src.html`. Keep its `/*@FONTS@*/`, `/*@BASE@*/` and `/*@JS@*/` markers and
   its head tags; set `lang`, the title and `claude:search`. `src.html` is not the page: never open or show
   it, it has no styles until built.
5. **Write it** from `$SKILL/references/components.md` (every block, as HTML) and
   `$SKILL/references/diagrams.md` (how to draw, and how to animate). For file changes, write the new files
   beside copies of the old ones and use the side-by-side placeholder.
6. **Check:** `python3 $SKILL/scripts/check.py src.html`. Fix every ERROR (head tags, missing media, diagram
   labels over their box via `svgfit.py`, step notes). Treat each WARN about a long paragraph as a cue to
   move the explanation into a figure, table or annotated block.
7. **Build:** `python3 $SKILL/scripts/build.py src.html out/`. It fills the side-by-side tables, inlines
   `base.css` and `explainer.js`, embeds the fonts and cuts the icon font to the icons used (it runs itself
   through `uv run --with fonttools` when fontTools is missing). It writes `out/index.html`, copies the
   media into `out/img/`, and writes `out/preview.html` with the media inlined. It stops on an icon that
   will not show or a missing media file.
8. **Look once.** Serve the folder on localhost and open `out/index.html` in the browser pane (local
   `file://` pages render as a static snapshot: no scripts, no relative images; `preview.html` at least
   shows the images there). Check light, dark and a ~390px phone width, step through each animated diagram,
   and flip each toggle. With Playwright installed, `node $SKILL/scripts/shoot.cjs out/preview.html shots/
   [selectors]` takes the same shots. Fix what the look shows in one pass.
9. **Publish** with the artifact server: read its `guide` topic `pages` once per session; this skill is the
   page's existing design system, so its rules come first. Publish the folder with `publish_files`:
   `index.html` plus every `img/...` file, served at the same relative paths (never `preview.html`). With
   no media, `publish_version` with the content of `out/index.html` also works. The title is the `h1`: a
   name of two to four words. To update, edit `src.html`, rebuild, and republish the changed files with the
   slug and version. Keep `src.html`, `img/` and `out/` on disk: the page must be rebuildable after an
   account switch.
10. **Check the published link** in the real artifact viewer: open it with Claude in Chrome (the person's
   own Chrome, already signed in to claude.ai; the desktop browser pane usually is not). Confirm the media
   load from their relative paths, flip each toggle, step each diagram by hand, pin a legend chip. The
   viewer runs the page in an iframe and honours the OS reduced-motion setting, so note which mode you saw
   and make sure nothing breaks in it (no autoplay, no packets). Read the console for errors. Republish
   the changed files if anything is off.
11. **Reply** with the link and a short account of what the page says, in the user's language.

## Writing rules

- **Ignore nitpicks and edge cases.** Mention one in a single line at most, and never go deep into it. The
  page is for the main path; detail that does not change what the reader does makes it harder to read.
- **Back each important insight with a little proof.** Right beside a key finding, show one short piece of
  evidence the reader can check: the exact code lines, a count from a log, a command and its output, the
  result of a quick test. A little is enough to make it trustworthy; it is not a full investigation.
- **Show, don't write walls.** A text block is at most two or three short sentences; a `.prose` block holds
  at most two of them. When an explanation needs more, it belongs in a picture, a diagram, a table, an
  annotated config or a code proof, with the words as its caption. `check.py` warns past 3 sentences or 60
  words a paragraph.
- **Let the reader try** where it beats reading: step through a flow (`data-steps`), flip before/after
  (`data-toggle`), hover a component to find it everywhere (`data-c`). One idea each; motion explains,
  never decorates, and every part works with reduced motion and without the script.
  The template's `<html data-sound>` gives each press a short, quiet click (Kenney "click_002", CC0,
  built in), never on autoplay. Another sound: `<audio data-sfx="name" src="sfx/...">` beside the page
  (short, level-matched, licence in the footer); `<select data-sound-pick>` lets the reader choose; remove
  the attribute for a silent page.
- Conclusion first, then the evidence. Each section opens by saying what it shows, in one line.
- Plain words. Explain a term the first time it appears, or leave it out.
- Every claim about code cites `file:line`; quote the lines exactly (components.md, "Code proof"). Every
  figure from a log says which log and which dates.
- Say what was checked and what was not. An assumption is labelled as one, never stated as fact.
- When the user corrects the goal, rewrite the page around the new goal and delete what no longer applies.
  Do not keep a stale section with a note on it.
- Write the page in the language the user writes in (the fonts cover Vietnamese). Code, paths and config
  stay as they are.
- Structure carries meaning: numbers only for real sequences, a callout only for what must not be missed
  (one or two a section), a table when the reader compares rows.

## Design rules

- Fonts: Maple Mono NF for text, JetBrains Mono NF for code, embedded by `build.py`; Nerd Font icons from
  the Material Design set (`md-…`, outline style first).
- Colour: only the tokens in `base.css`: slots `blue teal plum amber olive slate`, plus `good` and `bad`.
  Never a literal colour; every token has light and dark values.
- Layout: `.wrap` holds the page (max 1160px). Running text in `.prose` (about 72 characters); figures,
  tables, code and diff tables run full width and scroll sideways on a phone, never the page.
- Add page-only CSS only when no component fits, in the template's `<style>`, through the tokens.
- Motion: only what `explainer.js` and `base.css` provide (step fades, a packet along an arrow, highlight).
  No scroll effects, no looping decoration. `prefers-reduced-motion` turns off autoplay, packets and
  transitions; stepping by hand still works. Autoplaying videos are muted, `playsinline`, and pause under
  reduced motion.

## Files

| Path | What |
|---|---|
| `assets/template.html` | the starting page: head tags, header, legend, a hero diagram that steps, a section, questions, footer |
| `assets/base.css` | every style; `build.py` inlines it |
| `assets/explainer.js` | steps, before/after toggles, hover highlight, reduced-motion video, press sound; `build.py` inlines it |
| `assets/sfx/click.wav` | the built-in press sound (Kenney, CC0); `build.py` inlines it into the script |
| `references/components.md` | each block as HTML: hero, verdict, gallery, before/after, video, user evidence, tables, annotated configs, code proofs, side-by-side changes, callouts, options, answers |
| `references/diagrams.md` | SVG grid, box and text classes, arrows, sequence diagrams, step-through and moving packets |
| `scripts/check.py` | head tags, long paragraphs, media, step notes, diagram labels (runs `svgfit.py`) |
| `scripts/build.py` | builds `out/` (index, media, preview) or one `.html` with media inlined |
| `scripts/icons.py` | `icons.py rocket launch` finds icons by name; `--code f14df` names one |
| `scripts/svgfit.py` | lists diagram labels that leave their box |
| `scripts/capture.cjs` | sharp 2x shots of elements of a live page for `img/`, overlays hidden (headless Chrome, no Playwright) |
| `scripts/shoot.cjs` | screenshots at light, dark and phone width (needs Playwright; else use the browser pane) |
| `fonts/` | the fonts (SIL Open Font License, see the license files), Nerd Font glyph names |
