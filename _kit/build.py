#!/usr/bin/env python3
"""Builds a corantic docs-style site from _src/ into the repo root.

    python3 _kit/build.py            # from the repo root

_src/site.json   name, nav, header links, variables
_src/pages/*.md  pages with a small front matter block (title, description, layout)
_src/img/        pictures, copied to /img/
_src/generate.py optional: extend(site, src) -> {"pages": [...], "nav": [...]}

Everything the build writes is listed in .built, so the next build can clear it first.
"""
import hashlib, html, importlib.util, json, os, re, shutil, sys
from pathlib import Path

import markdown
from markdown.extensions.toc import slugify
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name, TextLexer
from pygments.util import ClassNotFound

ROOT = Path.cwd()
KIT = Path(__file__).resolve().parent
SRC = ROOT / '_src'
KEEP = {'.git', '_src', '_kit', 'CNAME', 'README.md', '.built', '.gitignore', '_tests', 'LICENSE'}


def esc(s):
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------- front matter
def read_page(path):
    text = path.read_text()
    meta = {}
    if text.startswith('---\n'):
        head, text = text[4:].split('\n---\n', 1)
        for line in head.splitlines():
            if ':' in line:
                k, v = line.split(':', 1)
                meta[k.strip()] = v.strip()
    return meta, text.lstrip('\n')


# ---------------------------------------------------------------- markdown
FENCE = re.compile(r'^(```+|~~~+)([^\n]*)\n(.*?)\n\1[ \t]*$', re.S | re.M)
TOKEN = 'CORANTICBLK{:04d}X'
TOKEN_RE = re.compile(r'CORANTICBLK\d{4}X')


class Page:
    def __init__(self, site):
        self.site = site
        self.blocks = {}   # token -> html
        self.codes = {}    # token -> {"title", "lang", "code"}
        self.ids = set()

    def token(self, html_):
        t = TOKEN.format(len(self.blocks))
        self.blocks[t] = html_
        return t

    def uid(self, text):
        base = slugify(text, '-') or 'section'
        i, out = 1, base
        while out in self.ids:
            i += 1
            out = f'{base}-{i}'
        self.ids.add(out)
        return out


def code_html(lang, code, title=None, bar=True):
    try:
        lexer = get_lexer_by_name(lang) if lang else TextLexer()
    except ClassNotFound:
        lexer = TextLexer()
    body = highlight(code, lexer, HtmlFormatter(nowrap=True))
    label = title or {'sh': 'Terminal', 'bash': 'Terminal', 'shell': 'Terminal', 'console': 'Terminal'}.get(lang, lang or 'text')
    top = (f'<div class="code-bar"><span class="code-title">{esc(label)}</span>'
           f'<button class="copy" type="button" aria-label="Copy code">Copy</button></div>') if bar else ''
    return f'<div class="code">{top}<pre tabindex="0"><code class="hl">{body}</code></pre></div>'


def extract_code(text, page):
    def repl(m):
        info = m.group(2).strip()
        lang = info.split()[0] if info else ''
        title = re.search(r'title="([^"]*)"', info)
        title = title.group(1) if title else None
        code = m.group(3)
        t = page.token(code_html(lang, code, title))
        page.codes[t] = {'title': title or lang, 'lang': lang, 'code': code}
        return f'\n{t}\n'
    return FENCE.sub(repl, text)


ALERT = re.compile(r'^> \[!(NOTE|TIP|WARNING|IMPORTANT|CAUTION)\]\n((?:>.*\n?)*)', re.M)


def alerts_to_containers(text):
    def repl(m):
        kind = {'IMPORTANT': 'note', 'CAUTION': 'warning'}.get(m.group(1), m.group(1).lower())
        body = '\n'.join(l[2:] if l.startswith('> ') else l[1:] for l in m.group(2).rstrip('\n').split('\n'))
        return f':::{kind}\n{body}\n:::\n'
    return ALERT.sub(repl, text)


ICONS = {
    'note': '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.25" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 7.2v4M8 4.9v.2" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    'tip': '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5.6 11.2h4.8M6.2 13.4h3.6M8 2.2a4 4 0 0 0-2.4 7.2c.4.3.6.8.6 1.3v.5h3.6v-.5c0-.5.2-1 .6-1.3A4 4 0 0 0 8 2.2Z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg>',
    'warning': '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2.2 14.2 13H1.8L8 2.2Z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/><path d="M8 6.6v3M8 11.3v.2" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
}


def container(name, args, inner, page):
    if name in ('note', 'tip', 'warning'):
        return (f'<div class="callout {name}"><span class="callout-icon">{ICONS[name]}</span>'
                f'<div class="callout-body">{render(inner, page)}</div></div>')
    if name == 'steps':
        parts = re.split(r'^### (.+)$', inner, flags=re.M)
        lis = []
        for title, body in zip(parts[1::2], parts[2::2]):
            i = page.uid(title)
            lis.append(f'<li class="step"><h3 class="step-title" id="{i}">{inline(title)}</h3>'
                       f'<div class="step-body">{render(body, page)}</div></li>')
        return f'<ol class="steps">{"".join(lis)}</ol>'
    if name == 'tabs':
        toks = TOKEN_RE.findall(inner)
        toks = [t for t in toks if t in page.codes]
        tabs, panels = [], []
        for n, t in enumerate(toks):
            c = page.codes[t]
            sel = 'true' if n == 0 else 'false'
            tabs.append(f'<button type="button" role="tab" aria-selected="{sel}" data-tab="{esc(c["title"])}">{esc(c["title"])}</button>')
            panels.append(f'<div role="tabpanel" data-tab="{esc(c["title"])}"{"" if n == 0 else " hidden"}>'
                          f'{code_html(c["lang"], c["code"], bar=False)}</div>')
        return (f'<div class="code tabs"><div class="code-bar tab-bar"><div role="tablist">{"".join(tabs)}</div>'
                f'<button class="copy" type="button" aria-label="Copy code">Copy</button></div>{"".join(panels)}</div>')
    if name == 'cards':
        cards = []
        for m in re.finditer(r'^- \[([^\]]+)\]\(([^)]+)\)\s*(.*)$', inner, re.M):
            cards.append(f'<a class="card" href="{esc(m.group(2))}"><span class="card-title">{inline(m.group(1))}</span>'
                         f'<span class="card-text">{inline(m.group(3))}</span></a>')
        return f'<div class="cards">{"".join(cards)}</div>'
    if name == 'html':
        return inner
    raise SystemExit(f'unknown container :::{name}')


def extract_containers(text, page):
    lines = text.split('\n')
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^:::(\w+)\s*(.*)$', line)
        e = re.match(r'^::endpoint\s+(\w+)\s+(\S+)\s*$', line)
        if e:
            method, path = e.group(1).upper(), e.group(2)
            out += ['', page.token(f'<div class="endpoint"><span class="method {method.lower()}">{method}</span>'
                                   f'<code>{esc(path)}</code></div>'), '']
            i += 1
            continue
        if not m:
            out.append(line)
            i += 1
            continue
        depth, j = 1, i + 1
        while j < len(lines):
            if re.match(r'^:::\w+', lines[j]):
                depth += 1
            elif lines[j].strip() == ':::':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        inner = '\n'.join(lines[i + 1:j])
        out += ['', page.token(container(m.group(1), m.group(2), inner, page)), '']
        i = j + 1
    return '\n'.join(out)


def inline(s):
    h = markdown.markdown(s.strip(), extensions=['attr_list'])
    return re.sub(r'^<p>|</p>$', '', h)


def md(text, page, toc=False):
    m = markdown.Markdown(extensions=['tables', 'attr_list', 'sane_lists', 'toc'],
                          extension_configs={'toc': {'slugify': lambda v, s: page.uid(v), 'toc_depth': '2-3'}})
    out = m.convert(text)
    return (out, m.toc_tokens) if toc else out


def render(text, page, toc=False):
    text = extract_containers(alerts_to_containers(text), page)
    res = md(text, page, toc)
    return res


def finish(h, page, img_dir):
    for _ in range(6):
        if not TOKEN_RE.search(h):
            break
        for t, b in page.blocks.items():
            h = h.replace(f'<p>{t}</p>', b).replace(t, b)
    h = re.sub(r'<table>', '<div class="table-wrap"><table>', h).replace('</table>', '</table></div>')

    def fig(m):
        attrs = m.group(1)
        src = re.search(r'src="([^"]+)"', attrs).group(1)
        alt = re.search(r'alt="([^"]*)"', attrs)
        title = re.search(r'title="([^"]*)"', attrs)
        size = ''
        f = img_dir / src.split('/img/', 1)[-1] if '/img/' in src else None
        if f and f.exists():
            try:
                from PIL import Image
                w, hh = Image.open(f).size
                size = f' width="{w}" height="{hh}"'
            except Exception:
                pass
        cap = f'<figcaption>{title.group(1)}</figcaption>' if title else ''
        return (f'<figure class="shot"><img src="{src}" alt="{alt.group(1) if alt else ""}"{size} loading="lazy" decoding="async">'
                f'{cap}</figure>')
    h = re.sub(r'<p><img ([^>]+?)\s*/?></p>', fig, h)
    h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" rel="noopener"', h)
    return h


# ---------------------------------------------------------------- site
def load_site():
    site = json.loads((SRC / 'site.json').read_text())
    pages = []
    for p in sorted((SRC / 'pages').glob('**/*.md')):
        meta, body = read_page(p)
        slug = str(p.relative_to(SRC / 'pages'))[:-3]
        pages.append({'slug': slug, 'body': body, **meta})
    gen = SRC / 'generate.py'
    if gen.exists():
        spec = importlib.util.spec_from_file_location('generate', gen)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        extra = mod.extend(site, SRC)
        pages += extra.get('pages', [])
        if extra.get('nav'):
            site['nav'] = extra['nav']
    for p in pages:
        for k, v in site.get('vars', {}).items():
            p['body'] = p['body'].replace('{{' + k + '}}', v)
    return site, {p['slug']: p for p in pages}


def url_of(slug):
    return '/' if slug == 'index' else f'/{slug}/'


def mark_svg(site):
    return (KIT / 'mark.svg').read_text().strip()


def theme_init():
    return ("<script>try{var t=localStorage.getItem('corantic-docs-theme');"
            "if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';"
            "document.documentElement.dataset.theme=t}catch(e){document.documentElement.dataset.theme='light'}</script>")


ICON_SEARCH = '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.6" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="m10.4 10.4 3.4 3.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'
ICON_MENU = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 4.5h11M2.5 8h11M2.5 11.5h11" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'
ICON_THEME = '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="5.6" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 2.4a5.6 5.6 0 0 1 0 11.2Z" fill="currentColor"/></svg>'


def page_html(site, page, pages, body, toc, prev_, next_, group, asset_v):
    base = site['base'].rstrip('/')
    title = page['title']
    full_title = site['title'] if page['slug'] == 'index' and page.get('home_title') else f'{title} – {site["title"]}'
    desc = page.get('description', site['description'])
    canon = base + url_of(page['slug'])
    nav = []
    for g in site['nav']:
        items = []
        for s in g['pages']:
            if s not in pages:
                raise SystemExit(f'nav lists {s}, which has no page')
            p = pages[s]
            cur = ' aria-current="page"' if s == page['slug'] else ''
            icon = p.get('nav_icon', '')
            items.append(f'<li><a href="{url_of(s)}"{cur}>{icon}<span>{esc(p.get("nav_title", p["title"]))}</span></a></li>')
        nav.append(f'<div class="nav-group"><p class="nav-title">{esc(g["group"])}</p><ul>{"".join(items)}</ul></div>')
    toc_items = []
    for t in toc:
        toc_items.append(f'<li><a href="#{t["id"]}">{esc(html.unescape(t["name"]))}</a></li>')
        for c in t.get('children', []):
            toc_items.append(f'<li class="sub"><a href="#{c["id"]}">{esc(html.unescape(c["name"]))}</a></li>')
    toc_html = (f'<aside class="toc" aria-label="On this page"><p class="toc-title">On this page</p><ul>{"".join(toc_items)}</ul></aside>'
                if len(toc_items) > 1 else '<aside class="toc" aria-hidden="true"></aside>')
    pager = ''
    if prev_ or next_:
        a = (f'<a class="pager-prev" href="{url_of(prev_["slug"])}"><span>Previous</span>{esc(prev_["title"])}</a>' if prev_ else '<span></span>')
        b = (f'<a class="pager-next" href="{url_of(next_["slug"])}"><span>Next</span>{esc(next_["title"])}</a>' if next_ else '<span></span>')
        pager = f'<nav class="pager" aria-label="Previous and next page">{a}{b}</nav>'
    links = ''.join(f'<a href="{esc(l["href"])}">{esc(l["label"])}</a>' for l in site.get('header_links', []))
    cta = site.get('cta')
    cta_html = f'<a class="cta" href="{esc(cta["href"])}">{esc(cta["label"])}</a>' if cta else ''
    foot = ''.join(f'<a href="{esc(l["href"])}">{esc(l["label"])}</a>' for l in site.get('footer_links', []))
    layout = page.get('layout', 'doc')
    crumb = f'<p class="crumb">{esc(group)}</p>' if group and layout == 'doc' else ''
    copy_btn = (f'<button class="copy-page" type="button" data-md="{"/index.md" if page["slug"] == "index" else "/" + page["slug"] + ".md"}">'
                f'<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="5" y="5" width="8.5" height="8.5" rx="1.6" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M3 10.5V3.6C3 3 3.4 2.6 4 2.6h6.6" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>'
                f'<span>Copy page</span></button>')
    og = site.get('og_image', '')
    md_href = '/index.md' if page['slug'] == 'index' else '/' + page['slug'] + '.md'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(site['title'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
{f'<meta property="og:image" content="{base}{og}"><meta name="twitter:card" content="summary_large_image">' if og else ''}
<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#1A1715" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
{"" if page["slug"] == "404" else f'<link rel="alternate" type="text/markdown" href="{md_href}">'}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto+Mono:ital,wght@0,300;0,500;1,300;1,500&display=swap">
<link rel="stylesheet" href="/assets/site.css?v={asset_v}">
{theme_init()}
<script src="/assets/site.js?v={asset_v}" defer></script>
</head>
<body class="layout-{layout}">
<a class="skip" href="#content">Skip to content</a>
<header class="top">
  <div class="top-in">
    <button class="menu-btn" type="button" aria-label="Open navigation" aria-controls="sidebar" aria-expanded="false">{ICON_MENU}</button>
    <a class="brand" href="/" aria-label="{esc(site['title'])} home">{mark_svg(site)}<span class="brand-word">corantic</span><span class="brand-site">{esc(site['name'])}</span></a>
    <button class="search-btn" type="button" data-open-search aria-label="Search the {esc(site['name'])}">{ICON_SEARCH}<span>Search</span><kbd>⌘K</kbd></button>
    <nav class="top-links" aria-label="Elsewhere">{links}{cta_html}<button class="theme-btn" type="button" aria-label="Switch theme">{ICON_THEME}</button></nav>
  </div>
</header>
<div class="shell">
  <aside class="sidebar" id="sidebar" aria-label="Pages"><nav>{"".join(nav)}</nav></aside>
  <div class="scrim" hidden></div>
  <main class="main" id="content">
    <article class="doc">
      <header class="doc-head">
        {crumb}
        <div class="title-row">{page.get("title_icon", "")}<h1>{esc(title)}</h1>{copy_btn if layout == 'doc' else ''}</div>
        {f'<p class="lede">{esc(desc)}</p>' if page.get('description') and layout != 'home' else ''}
      </header>
      <div class="prose">{body}</div>
      {pager}
    </article>
    <footer class="foot"><span>© 2026 corantic</span><nav aria-label="Footer">{foot}</nav></footer>
  </main>
  {toc_html}
</div>
<div class="search" role="dialog" aria-modal="true" aria-label="Search" hidden>
  <div class="search-box">
    <div class="search-field">{ICON_SEARCH}<input type="search" placeholder="Search the {esc(site['name'])}" aria-label="Search" autocomplete="off" spellcheck="false"><kbd>Esc</kbd></div>
    <ul class="search-results" role="listbox" aria-label="Results"></ul>
    <p class="search-empty" hidden>No pages match that yet. Try a device, a command or an error code.</p>
  </div>
</div>
</body>
</html>
'''


def plain_md(page):
    body = page['body']
    body = re.sub(r'^::endpoint\s+(\w+)\s+(\S+)\s*$', lambda m: f'`{m.group(1)} {m.group(2)}`', body, flags=re.M)
    body = re.sub(r'^:::html\n.*?\n:::\n?', '', body, flags=re.S | re.M)
    body = re.sub(r'^:::\w+[^\n]*\n|^:::\s*$\n?', '', body, flags=re.M)
    head = f'# {page["title"]}\n\n'
    if page.get('description'):
        head += f'> {page["description"]}\n\n'
    return head + body.strip() + '\n'


def section_text(h):
    out = []
    parts = re.split(r'(<h[23][^>]*id="[^"]+"[^>]*>.*?</h[23]>)', h, flags=re.S)
    current = (None, '')
    buf = parts[0]
    for i in range(1, len(parts), 2):
        out.append((current, buf))
        hm = re.match(r'<h[23][^>]*id="([^"]+)"[^>]*>(.*?)</h[23]>', parts[i], re.S)
        current = (hm.group(1), re.sub('<[^>]+>', '', hm.group(2)))
        buf = parts[i + 1] if i + 1 < len(parts) else ''
    out.append((current, buf))
    res = []
    for (anchor, name), chunk in out:
        chunk = re.sub(r'<(pre|svg|button)[^>]*>.*?</\1>', ' ', chunk, flags=re.S)
        chunk = re.sub(r'<div class="code-bar[^"]*">.*?</div>', ' ', chunk, flags=re.S)
        chunk = re.sub(r'</?(code|a|strong|em|span|mark|kbd|sup|sub)\b[^>]*>', '', chunk)
        text = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', chunk))).strip()
        res.append((anchor, html.unescape(name) if name else '', text))
    return res


def build():
    site, pages = load_site()
    old = ROOT / '.built'
    if old.exists():
        for rel in old.read_text().split('\n'):
            p = ROOT / rel
            if rel and rel.split('/')[0] not in KEEP and p.is_file():
                p.unlink()
    written = []

    def write(rel, data, mode='w'):
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        (p.write_bytes if mode == 'wb' else p.write_text)(data)
        written.append(rel)

    # assets
    css, js = (KIT / 'site.css').read_text(), (KIT / 'site.js').read_text()
    asset_v = hashlib.sha1((css + js).encode()).hexdigest()[:10]
    write('assets/site.css', css)
    write('assets/site.js', js)
    for f in ('favicon.svg', 'favicon-32.png', 'apple-touch-icon.png'):
        if (KIT / f).exists():
            write(f, (KIT / f).read_bytes(), 'wb')
    img = SRC / 'img'
    if img.exists():
        for f in sorted(img.rglob('*')):
            if f.is_file():
                write('img/' + str(f.relative_to(img)), f.read_bytes(), 'wb')
    write('.nojekyll', '')

    order = [s for g in site['nav'] for s in g['pages']]
    group_of = {s: g['group'] for g in site['nav'] for s in g['pages']}
    index, full = [], []
    for slug, page in pages.items():
        pg = Page(site)
        text = extract_code(page['body'], pg)
        body, toc = render(text, pg, toc=True)
        body = finish(body, pg, img)
        if page.get('toc') == 'h2':
            for t in toc:
                t['children'] = []
        i = order.index(slug) if slug in order else -1
        prev_ = pages[order[i - 1]] if i > 0 else None
        next_ = pages[order[i + 1]] if 0 <= i < len(order) - 1 else None
        if page.get('layout') == 'home':
            prev_ = None
        out = page_html(site, page, pages, body, toc, prev_, next_, group_of.get(slug, ''), asset_v)
        write('index.html' if slug == 'index' else f'{slug}/index.html', out)
        mdtext = plain_md(page)
        write('index.md' if slug == 'index' else f'{slug}.md', mdtext)
        if slug in order:
            full.append((order.index(slug), mdtext))
        for anchor, name, text in section_text(body):
            if not text and not name:
                continue
            index.append({'p': page['title'], 'g': group_of.get(slug, ''), 's': name,
                          'u': url_of(slug) + (f'#{anchor}' if anchor else ''), 'x': text[:280]})
    write('search.json', json.dumps(index, ensure_ascii=False, separators=(',', ':')))

    base = site['base'].rstrip('/')
    lines = [f'# {site["title"]}', '', f'> {site["description"]}', '']
    for g in site['nav']:
        lines.append(f'## {g["group"]}')
        lines.append('')
        for s in g['pages']:
            p = pages[s]
            md_url = f'{base}/index.md' if s == 'index' else f'{base}/{s}.md'
            lines.append(f'- [{p["title"]}]({md_url}): {p.get("description", "")}')
        lines.append('')
    lines += site.get('llms_extra', [])
    write('llms.txt', '\n'.join(lines).rstrip() + '\n')
    write('llms-full.txt', '\n\n---\n\n'.join(t for _, t in sorted(full)))
    urls = ''.join(f'<url><loc>{base}{url_of(s)}</loc></url>' for s in order)
    write('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n')
    nf = {'slug': '404', 'title': 'Page not found', 'description': "That page moved or never existed.", 'layout': 'doc'}
    pg = Page(site)
    body = finish(render('Try the search above, or start from the [home page](/).', pg), pg, img)
    write('404.html', page_html(site, nf, pages, body, [], None, None, '', asset_v).replace('<button class="copy-page"', '<button hidden class="copy-page"'))
    (ROOT / '.built').write_text('\n'.join(sorted(written)) + '\n')
    print(f'built {len(pages)} pages, {len(index)} search entries')


if __name__ == '__main__':
    build()
