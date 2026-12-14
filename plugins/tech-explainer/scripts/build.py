#!/usr/bin/env python3
"""Builds a tech-explainer page.

    python3 build.py src.html out/          a folder to publish with publish_files (the usual way)
    python3 build.py src.html page.html     one self-contained file (media inlined as data: URIs)
    options: [--root DIR] [--lang vi|en]

Folder output:
  out/index.html     the page, loading its media by relative path (img/..., as written in src.html)
  out/img/...        every image or video the page references, copied from beside src.html
  out/preview.html   the same page with media inlined, for the desktop Browser pane, which shows local
                     files without their relative images. Do not publish it.

In order:
  1. <!--@SBS old="..." new="..."@-->  becomes a side-by-side diff table (paths relative to --root,
                                        which defaults to the page's own folder)
  2. /*@BASE@*/                         becomes assets/base.css
  3. /*@JS@*/                           becomes assets/explainer.js (steps, toggles, highlight, press
                                        sound), with assets/sfx/click.wav inlined at its /*@CLICK@*/
  4. /*@FONTS@*/                        becomes the @font-face rules: Maple Mono NF (5 styles), JetBrains
                                        Mono NF (2), and an icon font holding the Nerd Font icons the page uses

The icon font is cut with fontTools. When fontTools is missing, the build runs itself again through
`uv run --with fonttools --with brotli`; with no uv either, it falls back to the 158-icon common set and
stops with an error if the page uses an icon outside that set.
"""
import argparse
import base64
import io
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
FONTS = os.path.join(SKILL, 'fonts')
sys.path.insert(0, HERE)
import sbs  # noqa: E402

TEXT_FACES = [
    ('Maple Mono NF', 'maple-regular.woff2', '400', 'normal'),
    ('Maple Mono NF', 'maple-medium.woff2', '500', 'normal'),
    ('Maple Mono NF', 'maple-semibold.woff2', '600', 'normal'),
    ('Maple Mono NF', 'maple-bold.woff2', '700', 'normal'),
    ('Maple Mono NF', 'maple-italic.woff2', '400', 'italic'),
    ('JetBrainsMono NF', 'jbmono-regular.woff2', '400', 'normal'),
    ('JetBrainsMono NF', 'jbmono-semibold.woff2', '600', 'normal'),
]
ICON_SOURCE = os.path.join(FONTS, 'maple-mono-nf-regular.ttf')
ICON_FALLBACK = os.path.join(FONTS, 'maple-icons-common.woff2')
MEDIA_TYPES = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif',
               '.webp': 'image/webp', '.svg': 'image/svg+xml', '.mp4': 'video/mp4', '.webm': 'video/webm',
               '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.m4a': 'audio/mp4'}
MEDIA_RE = re.compile(r'''(\b(?:src|poster|href)=")([^"#?:]+?\.(?:png|jpe?g|gif|webp|svg|mp4|webm|wav|mp3|ogg|m4a|avif|heic))"''', re.I)
VI_LETTERS = set('ăâđêôơưạảãáàặẳẵắằậẩẫấầẹẻẽéèệểễếềịỉĩíìọỏõóòộổỗốồợởỡớờụủũúùựửữứừỵỷỹýỳ')


def face(family, data, mime, fmt, weight, style):
    b = base64.b64encode(data).decode()
    return (f'@font-face {{ font-family: "{family}"; src: url(data:{mime};base64,{b}) format("{fmt}"); '
            f'font-weight: {weight}; font-style: {style}; font-display: swap; }}')


def icons_used(page):
    cps = set()
    for m in re.finditer(r'&#x([0-9A-Fa-f]+);', page):
        cps.add(int(m.group(1), 16))
    for m in re.finditer(r'&#(\d+);', page):
        cps.add(int(m.group(1)))
    cps.update(ord(ch) for ch in page)
    return sorted(c for c in cps if 0xE000 <= c <= 0xF8FF or 0xF0000 <= c <= 0xFFFFD)


def icon_font(cps):
    """Returns (bytes, mime, format, note)."""
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError:
        data = open(ICON_FALLBACK, 'rb').read()
        with open(ICON_FALLBACK.replace('.woff2', '.txt'), encoding='utf-8') as f:
            have = {int(x, 16) for x in f.read().split()}
        missing = [f'{c:X}' for c in cps if c not in have]
        note = 'fontTools not installed (pip install fonttools): embedded the common icon set'
        if missing:
            note += f'; NOT in that set, will not show: {", ".join(missing)}'
        return data, 'font/woff2', 'woff2', note
    cmap = TTFont(ICON_SOURCE, lazy=True).getBestCmap()
    missing = [f'{c:X}' for c in cps if c not in cmap]
    opts = subset.Options()
    opts.layout_features = ['*']; opts.name_IDs = ['*']; opts.name_languages = ['*']
    opts.hinting = False; opts.notdef_outline = True; opts.glyph_names = False
    try:
        import brotli  # noqa: F401
        opts.flavor, mime, fmt = 'woff2', 'font/woff2', 'woff2'
    except ImportError:
        opts.flavor, mime, fmt = None, 'font/ttf', 'truetype'
    font = TTFont(ICON_SOURCE)
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=[c for c in cps if c in cmap] + [0x20])
    sub.subset(font)
    font.flavor = opts.flavor
    buf = io.BytesIO(); font.save(buf)
    note = f'icon font: {len(cps) - len(missing)} icons ({fmt})'
    if missing:
        note += f'; NOT in Maple Mono NF, will not show: {", ".join(missing)}'
    return buf.getvalue(), mime, fmt, note


def media_refs(page):
    """Relative media paths the page references, in order, without repeats."""
    seen = []
    for m in MEDIA_RE.finditer(page):
        if m.group(2) not in seen:
            seen.append(m.group(2))
    return seen


def inline_media(page, base):
    def sub(m):
        path = os.path.join(base, m.group(2))
        ext = os.path.splitext(path)[1].lower()
        if ext not in MEDIA_TYPES or not os.path.isfile(path):
            return m.group(0)
        b = base64.b64encode(open(path, 'rb').read()).decode()
        return f'{m.group(1)}data:{MEDIA_TYPES[ext]};base64,{b}"'
    return MEDIA_RE.sub(sub, page)


def have_fonttools():
    try:
        import fontTools  # noqa: F401
        return True
    except ImportError:
        return False


def rerun_with_fonttools():
    """Without fontTools, run this build again under uv with it, once."""
    if have_fonttools() or os.environ.get('TECH_EXPLAINER_NO_UV') or not shutil.which('uv'):
        return
    os.environ['TECH_EXPLAINER_NO_UV'] = '1'
    print('fontTools missing: running again through uv run --with fonttools --with brotli', file=sys.stderr)
    sys.stdout.flush()
    os.execvp('uv', ['uv', 'run', '--quiet', '--no-project', '--with', 'fonttools', '--with', 'brotli',
                     'python', os.path.abspath(__file__), *sys.argv[1:]])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('page'); ap.add_argument('out', help='a folder (index.html + media + preview.html) or a .html file')
    ap.add_argument('--root', help='folder the SBS paths are relative to (default: the page folder)')
    ap.add_argument('--lang', choices=['vi', 'en'], help='labels of the diff tables (default: guessed from the page)')
    a = ap.parse_args()

    rerun_with_fonttools()
    src_dir = os.path.dirname(os.path.abspath(a.page))
    page = open(a.page, encoding='utf-8').read()
    lang = a.lang or ('vi' if VI_LETTERS & set(page.lower()) else 'en')
    notes, errors = [], []

    page, n = sbs.fill(page, a.root or src_dir, lang)
    if n:
        notes.append(f'{n} side-by-side tables ({lang})')

    if '/*@BASE@*/' in page:
        page = page.replace('/*@BASE@*/', open(os.path.join(SKILL, 'assets', 'base.css'), encoding='utf-8').read())
    else:
        notes.append('WARNING: no /*@BASE@*/ marker, base.css not included')

    if '/*@JS@*/' in page:
        page = page.replace('/*@JS@*/', open(os.path.join(SKILL, 'assets', 'explainer.js'), encoding='utf-8').read())
        click = base64.b64encode(open(os.path.join(SKILL, 'assets', 'sfx', 'click.wav'), 'rb').read()).decode()
        page = page.replace('/*@CLICK@*/', click)
    elif re.search(r'data-(steps|toggle|c)=?', page):
        notes.append('WARNING: data-steps / data-toggle / data-c used but no /*@JS@*/ marker: they will not move')

    if '/*@FONTS@*/' in page:
        rules = [face(fam, open(os.path.join(FONTS, f), 'rb').read(), 'font/woff2', 'woff2', w, s)
                 for fam, f, w, s in TEXT_FACES]
        cps = icons_used(page)
        if cps:
            data, mime, fmt, note = icon_font(cps)
            rules.append(face('Maple Mono NF Icons', data, mime, fmt, '100 900', 'normal'))
            (errors if 'will not show' in note else notes).append(note)
        page = page.replace('/*@FONTS@*/', '\n'.join(rules))
    else:
        notes.append('WARNING: no /*@FONTS@*/ marker, fonts not embedded')

    if '<title>' not in page[:8192]:
        notes.append('WARNING: no <title> in the first 8 KB')

    refs = media_refs(page)
    missing = [r for r in refs if not os.path.isfile(os.path.join(src_dir, r))]
    if missing:
        errors.append('media not found beside the page: ' + ', '.join(missing))
    odd = [r for r in refs if os.path.splitext(r)[1].lower() in ('.avif', '.heic')]
    if odd:
        errors.append('AVIF/HEIC blocks sharing outside the org, convert to PNG/JPEG/WebP: ' + ', '.join(odd))

    if errors:
        for x in notes:
            print('  ' + x)
        for x in errors:
            print('ERROR: ' + x, file=sys.stderr)
        sys.exit(1)

    if a.out.lower().endswith('.html'):
        if refs:
            page = inline_media(page, src_dir)
            notes.append(f'{len(refs)} media files inlined (a folder build keeps them as files)')
        with open(a.out, 'w', encoding='utf-8') as f:
            f.write(page)
        print(f'{a.out}: {os.path.getsize(a.out) / 1024:.0f} KB')
    else:
        os.makedirs(a.out, exist_ok=True)
        index = os.path.join(a.out, 'index.html')
        with open(index, 'w', encoding='utf-8') as f:
            f.write(page)
        size = os.path.getsize(index)
        for r in refs:
            dst = os.path.join(a.out, r)
            os.makedirs(os.path.dirname(dst) or a.out, exist_ok=True)
            shutil.copyfile(os.path.join(src_dir, r), dst)
            size += os.path.getsize(dst)
        with open(os.path.join(a.out, 'preview.html'), 'w', encoding='utf-8') as f:
            f.write(inline_media(page, src_dir))
        print(f'{index}: {os.path.getsize(index) / 1024:.0f} KB, {len(refs)} media files, {size / 1024:.0f} KB in all')
        print(f'  publish: index.html' + ''.join(f', {r}' for r in refs) + '  (not preview.html)')
        print(f'  look at: {os.path.join(os.path.abspath(a.out), "preview.html")}')
    for x in notes:
        print('  ' + x)


if __name__ == '__main__':
    main()
