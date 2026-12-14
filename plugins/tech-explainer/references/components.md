# Components

Every block the house style has, as HTML to copy. All classes live in `assets/base.css`. Colour slots are
`blue teal plum amber olive slate`, plus `good` and `bad`; replace `SLOT` below with one.
Icons are Nerd Font codepoints written as entities (`&#xF0982;`); find them with `scripts/icons.py`.

## Page frame

The head tags, header (eyebrow, h1, lead, legend, table of contents), a hero and the script marker are in
`assets/template.html`. Each `<section>` gets an `id` the table of contents links to, and a heading with an
icon badge:

```html
<section id="startup">
  <h2><span class="ib SLOT"><i class="nf">&#xF0425;</i></span>When the container starts</h2>
  <div class="prose"><p>One or two short sentences on what the block below shows.</p></div>
  …the block that carries it: figure, table, config, code proof, gallery…
</section>
```

`.ib` alone is a plain badge; `.ib SLOT` tints it. An `h3` takes the same badge. `.muted` greys text,
`.c-SLOT` colours an icon or a word, `.mono` sets JetBrains Mono. A legend chip carries `data-c="name"`
(see "Find a component everywhere").

## Hero

The first thing under the header: ONE of real media, a verdict, or the main diagram (the template's
stepping diagram). Not a row of cards: readers skip them.

```html
<section class="hero" aria-label="At a glance">
  <figure class="fig">
    <img class="shot" src="img/demo.gif" alt="What happens in the clip, in a sentence." loading="lazy">
    <figcaption>What to watch for. <a class="src-link" href="https://…">Source: project README</a></figcaption>
  </figure>
</section>
```

A video hero uses the "Video" block below inside the same `figure`.

## Verdict

For "should I use / install / trust this?". States: `good`, `warn`, `bad`, or none (unknown, slate).

```html
<div class="verdict good">
  <i class="nf">&#xF0CC8;</i>
  <div><b>Safe to install, with one caveat.</b><p>Reads the repo only; the installer downloads a binary.</p></div>
  <span class="tag">safe</span>
</div>
```

The bold line is the answer; the line under it is the one reason. Link the proof section below it if needed.

## Gallery

Screenshots, GIFs and clips of the real thing, each with a one-line caption and its source.

```html
<div class="gal">
  <figure class="fig">
    <img class="shot" src="img/sidebar.png" alt="What the screenshot shows." loading="lazy">
    <figcaption>What to look at. <a class="src-link" href="https://…">Source</a></figcaption>
  </figure>
  <figure class="fig">…</figure>
</div>
```

Every `img` has `alt` saying what it shows (check.py fails without it). Media files live in `img/` beside
`src.html`; `build.py` copies them out and `publish_files` sends them with the page.

## Video

Short clips (under ~15 s) as MP4 or WebM: far smaller than a GIF of the same length.

```html
<video class="shot" src="img/flow.mp4" autoplay loop muted playsinline aria-label="What the clip shows."></video>
```

`autoplay` needs `muted playsinline`; `explainer.js` pauses it and shows controls under reduced motion. For
a longer clip drop `autoplay loop` and add `controls preload="metadata" poster="img/flow.png"`.

## Before and after

Two images side by side, labelled (works everywhere, no script):

```html
<div class="pair">
  <div><span class="lbl">Before: default</span><img class="shot" src="img/before.png" alt="…" loading="lazy"></div>
  <div><span class="lbl">After: with the preset</span><img class="shot" src="img/after.png" alt="…" loading="lazy"></div>
</div>
```

Or one view at a time with a switch, when the difference is in the same place and flipping shows it best
(screens, configs, diagrams, tables; any block can be a view):

```html
<figure class="fig" data-toggle>
  <div class="seg" role="group" aria-label="Show">
    <button type="button" data-show="before" aria-pressed="true">Before</button>
    <button type="button" data-show="after" aria-pressed="false">After</button>
  </div>
  <div data-view="before"><img class="shot" src="img/before.png" alt="…"></div>
  <div data-view="after"><img class="shot" src="img/after.png" alt="…"></div>
  <figcaption>What changes, in a sentence.</figcaption>
</figure>
```

Without the script the switch hides and both views show, one after the other. More than two views is fine
(`data-show="a|b|c"`); keep the views the same size so the page does not jump.

## No image

When a section would show media but none exists, say so; never draw a fake screenshot.

```html
<div class="noimg">The repo has no screenshots or demo.</div>
```

## User evidence

What real users report, as cards: source and date, a few quoted words, what it means for the reader.

```html
<div class="evidence">
  <div class="ev good">
    <div class="ev-head"><i class="nf">&#xF02A4;</i><a href="https://…">Hacker News thread</a><span>2026-12-02</span></div>
    <p><q>a few words they said</q></p>
    <p class="means">What it means: the setup takes minutes, not hours.</p>
  </div>
</div>
```

`good`, `warn` and `bad` mark the card's top edge. Quote a handful of words, never a whole post; say how many
reports agree when it is a pattern ("12 of 15 comments"). Keep each card's source link so the claim can be checked.

## Find a component everywhere

Give each component the same `data-c` on its legend chip, its diagram group (`<g data-c="worker">`) and its
table rows (`<tr data-c="worker">`). Hovering or focusing a chip lights that component up and dims the
others; a tap or Enter pins it. Hovering a diagram group does the same. Nothing else to write.

## Figure

```html
<figure class="fig">
  <div class="scroll"><svg class="dg" viewBox="0 0 1160 H" role="img" aria-label="What it shows, in a sentence.">…</svg></div>
  <figcaption>How to read it, in a sentence or two.</figcaption>
</figure>
```

Drawing rules: `references/diagrams.md`.

## Table

```html
<div class="tblwrap">
  <table>
    <thead><tr><th>Program</th><th>Command</th><th>Started by</th></tr></thead>
    <tbody>
      <tr><td class="k">haproxy</td><td><code>/usr/local/sbin/haproxy -f …</code></td><td>supervisord</td></tr>
      <tr class="hl"><td class="k">upload</td><td>…</td><td>the row that is wrong, tinted red</td></tr>
    </tbody>
  </table>
</div>
```

`td.k` is the bold first column. `.tblwrap` scrolls sideways on a phone instead of the page.

## Annotated config file

A real file, cut down, with notes in the margin. The italic amber notes (`.an`) are the page's, never part of
the file; say so once in the section's intro.

```html
<div class="cfg">
  <div class="cfg-head"><b>/etc/supervisor/supervisord.conf.tpl</b><span>→ rendered to /srv/app/…/supervisord.conf</span></div>
<pre><span class="sec">[program:worker]</span>
<span class="kw">command</span>=<span class="mark">/srv/app/bin/report_worker</span>   <span class="an">← the name the installer writes</span>
<span class="kw">autostart</span>=false
<span class="gap">…  redis, mosquitto, cron</span></pre>
</div>
```

`.sec` a section header, `.sech` an amber one (haproxy), `.kw` a key, `.mark` a highlighted value,
`.cm` a comment in the file, `.gap` lines left out. Short inline diffs: `<span class="del">-…</span>` and
`<span class="add">+…</span>` in the `pre`. For whole files, use the side-by-side table below.

## Code proof

When a claim rests on code, show the exact lines: copied, never paraphrased, with their line numbers and
the file's path above them. Skip lines with a gap in the numbers, not with invented `...`.

```html
<pre><span class="cm">scheduler/pkg/jobs/queue_helper.go</span>
<span class="ln">352</span>  		for _, queueId := range queueList {
<span class="ln">353</span>  			<span class="mark">if queueId != config.DEFAULT_QUEUE_ID {</span>
<span class="ln">354</span>  				jobs.DrainQueue(queueId)    <span class="an">← drain step</span></pre>
```

Keep the source's tabs. Code fonts render `!=` and `==` as written (ligatures are off).
A log is proof too: count what it shows (a small table: app, step, count) rather than pasting pages of it.

## Side-by-side file changes

Old on the left, new on the right, line for line, unchanged stretches folded. `build.py` fills it from
two files on disk:

```html
<div class="files">
  <div class="diff">
    <div class="diff-head"><span class="badge mod"><i class="nf">&#xF11E8;</i>changed</span><b>Dockerfile</b><p>What changed and why, in a sentence or two.</p></div>
    <!--@SBS old="old/Dockerfile" new="new/Dockerfile"@-->
  </div>
  <div class="diff">
    <div class="diff-head"><span class="badge new"><i class="nf">&#xF0EED;</i>new</span><b>app.conf</b><span class="muted">→ /etc/supervisor/conf.d/app.conf</span><p>…</p></div>
    <!--@SBS old="" new="new/app.conf"@-->
  </div>
  <div class="diff">
    <div class="diff-head"><span class="badge del"><i class="nf">&#xF1037;</i>removed</span><b>stub.conf</b><p>…</p></div>
    <!--@SBS old="old/stub.conf" new=""@-->
  </div>
</div>
```

Paths are relative to `build.py --root` (default: the page's folder). Keep the old copies as they were and
write the new ones beside them, so the table shows exactly what will change. `context="5"` shows more
unchanged lines around each change (default 3). Labels follow the page language (Vietnamese or English).

## Callouts

```html
<div class="callout"><i class="nf">&#xF02FD;</i><p>A side fact the reader should not miss (amber).</p></div>
<div class="callout good"><i class="nf">&#xF06E9;</i><p>The recommendation.</p></div>
<div class="callout bad"><i class="nf">&#xF15D1;</i><div class="stack"><p><b>A blocker, in one bold line.</b></p><p>Why, and the ways around it.</p></div></div>
```

One or two callouts a section at most; a page of callouts has none.

## Options side by side

```html
<div class="opts">
  <div class="opt">
    <h3><span class="ib teal"><i class="nf">&#xF171A;</i></span>Option A: … <span class="tag">recommended</span></h3>
    <ol><li>Step</li><li>Step</li></ol>
  </div>
  <div class="opt">…</div>
</div>
```

Follow with a `.tblwrap` table comparing them row by row (one row per question a reader would ask).
The same `.opts` pair makes the "Checked / Not checked" block that closes a plan:
`<h3><i class="nf c-good">&#xF05E1;</i>Checked</h3>` and `<h3><i class="nf c-bad">&#xF002A;</i>Not checked</h3>`.

## Questions and answers

```html
<div class="answers">
  <div class="answer"><span class="n">1</span><b>The answer in one sentence.</b><p>Why, and the file:line that shows it.</p></div>
  <div class="answer wide" id="q-2"><span class="n">2</span><div class="body">
    <b>An answer that needs its proof shown.</b>
    <p>…</p>
    <pre>…exact code lines…</pre>
    <p>What that means for the reader.</p>
  </div></div>
</div>
```

`.answer.wide` is for answers carrying code or a table; it runs wider than the plain ones. Give it an `id` so
other sections can link to it ("why: see <a href="#q-2">question 2</a>").

## Footer

```html
<footer>
  <p><i class="nf">&#xF062C;</i> Read on 2026-11-17 from: repo at commit 0e5e0121f; image app-server:2.4.1 (templates); the installer's log of 2026-11-16.</p>
</footer>
```

Every source the page rests on, with its commit, tag or date, so a reader can tell when it goes stale.
