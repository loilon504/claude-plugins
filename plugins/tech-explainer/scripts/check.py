#!/usr/bin/env python3
"""Checks a tech-explainer src.html before it is built and published.

    python3 check.py src.html

ERROR (exit 1), the page will break or be refused:
  - a head tag the artifact server needs: <!DOCTYPE html>, <html lang>, <meta charset>, viewport, <title>,
    <meta name="claude:search"> right after the title
  - media the page references that is not beside it, or an <img> without alt text
  - a [data-steps] figure whose parts name a step with no note
  - a diagram label that leaves its box (svgfit.py)
WARN, the page will be skimmed past:
  - a paragraph over 3 sentences or 60 words, or a .prose block over 120 words: carry it with a figure,
    table, annotated config or code proof and keep the words as the caption
  - three or more paragraphs in one .prose block
  - the old key cards (.keys): open with a hero (media, verdict or the main diagram) instead
  - no real media at all (screenshot, GIF or video)
  - an autoplaying video without muted and playsinline
"""
import html
import os
import re
import subprocess
import sys

MAX_SENT, MAX_WORDS, MAX_BLOCK = 3, 60, 120
HERE = os.path.dirname(os.path.abspath(__file__))


def text(fragment):
    t = re.sub(r'<(pre|code|svg)\b.*?</\1>', ' x ', fragment, flags=re.S | re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()


def sentences(t):
    # a sentence ends with . ! ? or … before a space and a capital, digit or quote, or at the end
    parts = re.split(r'(?<=[.!?…])\s+(?=[A-ZÀ-Ỹ0-9"“(])', t)
    return [p for p in parts if len(p.split()) > 1]


def line_of(src, pos):
    return src.count('\n', 0, pos) + 1


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    src = open(path, encoding='utf-8').read()
    base = os.path.dirname(os.path.abspath(path))
    errors, warns = [], []
    head = src[:8192]

    # ---- head tags ----
    if not re.match(r'\s*<!DOCTYPE html>', src, re.I):
        errors.append('line 1: the page must begin with <!DOCTYPE html>')
    for pat, what in [(r'<html\s[^>]*lang="[^"]+"', '<html lang="..">'), (r'<meta\s+charset=', '<meta charset="utf-8">'),
                      (r'<meta\s+name="viewport"', '<meta name="viewport" content="width=device-width, initial-scale=1">'),
                      (r'<title>[^<]+</title>', '<title>')]:
        if not re.search(pat, head, re.I):
            errors.append(f'head: missing {what} in the first 8 KB')
    if not re.search(r'</title>\s*<meta\s+name="claude:search"\s+content="[^"]{40,}"', head):
        errors.append('head: <meta name="claude:search" content="two to four sentences"> must follow <title>')

    # ---- prose length ----
    for m in re.finditer(r'<p\b[^>]*>(.*?)</p>', src, re.S):
        cls = re.search(r'class="([^"]*)"', m.group(0)[:80])
        t = text(m.group(1))
        n_w, n_s = len(t.split()), len(sentences(t))
        limit = MAX_WORDS + 20 if cls and 'lead' in cls.group(1) else MAX_WORDS
        if n_s > MAX_SENT or n_w > limit:
            warns.append(f'line {line_of(src, m.start())}: paragraph of {n_s} sentences, {n_w} words '
                         f'(max {MAX_SENT}, {limit}): "{t[:70]}…"')
    for m in re.finditer(r'<div class="prose">(.*?)</div>', src, re.S):
        n_w, n_p = len(text(m.group(1)).split()), m.group(1).count('<p')
        if n_w > MAX_BLOCK or n_p >= 3:
            warns.append(f'line {line_of(src, m.start())}: .prose block of {n_p} paragraphs, {n_w} words '
                         f'(max 2, {MAX_BLOCK}): split it with a figure, table or code proof')

    # ---- frame ----
    if 'class="keys"' in src:
        warns.append('key cards (.keys) are rarely read: open with a .hero (media, .verdict or the main diagram)')
    if not re.search(r'<(img|video)\b', src):
        warns.append('no screenshot, GIF or video: real media of the thing makes the page convincing (SKILL.md step 2)')

    # ---- media ----
    for m in re.finditer(r'\b(?:src|poster)="([^"#?:]+)"', src):
        if not os.path.isfile(os.path.join(base, m.group(1))):
            errors.append(f'line {line_of(src, m.start())}: media not found: {m.group(1)}')
    for m in re.finditer(r'<img\b[^>]*>', src):
        if not re.search(r'\balt="[^"]+"', m.group(0)):
            errors.append(f'line {line_of(src, m.start())}: <img> without alt text')
    for m in re.finditer(r'<video\b[^>]*>', src):
        tag = m.group(0)
        if 'autoplay' in tag and not ('muted' in tag and 'playsinline' in tag):
            warns.append(f'line {line_of(src, m.start())}: autoplay video needs muted and playsinline')
        if 'aria-label' not in tag:
            warns.append(f'line {line_of(src, m.start())}: <video> without aria-label (say what it shows)')

    # ---- interactive parts ----
    if re.search(r'data-(steps|toggle)\b|data-c="', src) and '/*@JS@*/' not in src:
        errors.append('data-steps / data-toggle / data-c need <script>/*@JS@*/</script> at the end of the page')
    for m in re.finditer(r'<figure\b[^>]*data-steps[^>]*>(.*?)</figure>', src, re.S):
        fig = m.group(1)
        notes = re.search(r'<ol class="step-notes">(.*?)</ol>', fig, re.S)
        n = len(re.findall(r'<li\b', notes.group(1))) if notes else 0
        steps = [int(x) for x in re.findall(r'data-step="(\d+)"', fig)]
        if not notes:
            errors.append(f'line {line_of(src, m.start())}: [data-steps] figure without <ol class="step-notes">')
        elif steps and max(steps) > n:
            errors.append(f'line {line_of(src, m.start())}: step {max(steps)} used but only {n} notes')

    # ---- diagram labels ----
    fit = subprocess.run([sys.executable, os.path.join(HERE, 'svgfit.py'), path], capture_output=True, text=True)
    over = re.search(r'labels over: (\d+)', fit.stdout)
    if fit.returncode or not over:
        errors.append('svgfit.py failed: ' + (fit.stderr.strip().splitlines() or ['?'])[-1])
    elif int(over.group(1)):
        errors.extend('svgfit: ' + x for x in fit.stdout.strip().splitlines()[:-1])

    for x in errors:
        print('ERROR ' + x)
    for x in warns:
        print('WARN  ' + x)
    print(f'{len(errors)} errors, {len(warns)} warnings')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
