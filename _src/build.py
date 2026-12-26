"""Build the Huan Mao website from _src/ into the repo root.

Run from anywhere:  python3 _src/build.py
- _src/template.html : English master page (edit content here)
- _src/i18n.py       : (en, zh-Hant, ja, vi) string table; every English string that
                       changes in template.html must be updated here too
- _src/products.py   : product catalogue in all four languages (menus, category tiles, products page)
- _src/products.html : products page; its header, footer and CSS are taken from template.html
- img/               : photos (shared by all languages)
Output: index.html, zh/index.html, ja/index.html, vi/index.html, products/index.html (and one per language), robots.txt, sitemap.xml, llms.txt
"""
import os, sys, re

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
sys.path.insert(0, SRC)
from i18n import T, LANGS
from products import Catalogue

# Staging: owner approved going public on huanmao.co (2026-11-30). Set True again only if the owner asks.
STAGING = False
DOMAIN = 'https://huanmao.co/'
ORDER = [('en', 'EN'), ('zh', '中文'), ('ja', '日本語'), ('vi', 'Tiếng Việt')]
NAV_LABEL = {'en': 'Language', 'zh': '語言', 'ja': '言語', 'vi': 'Ngôn ngữ'}

src = open(f'{SRC}/template.html', encoding='utf-8').read()
src = src.replace('{{MARK}}', open(f'{SRC}/mark-copper.b64').read()).replace('{{CUT}}', open(f'{SRC}/cut.svg.txt').read())

# The products page shares the home page's CSS, header and footer.
def between(a, b):
    i = src.index(a)
    return src[i:src.index(b, i) + len(b)]
psrc = open(f'{SRC}/products.html', encoding='utf-8').read()
psrc = (psrc.replace('{{ICONS}}', between('<link rel="icon"', '&display=swap">')).replace('{{STYLE}}', between('<style>', '</style>'))
        .replace('{{HEADER}}', between('<header>', '</header>')).replace('{{FOOTER}}', between('<footer>', '</footer>')))

problems = []
used = set()  # i18n rows that products.py reads directly

def page(lang, kind='home'):
    """kind: 'home' or 'products'."""
    t = src if kind == 'home' else psrc
    sub = lang != 'en'
    up = '../' * (sub + (kind == 'products'))   # from this page to the site root
    home = '../' if kind == 'products' else ''  # from this page to the home page in the same language
    tail = 'products/' if kind == 'products' else ''
    here = lambda c: ('' if c == 'en' else c + '/') + tail
    cat = Catalogue(lang, T, used)
    if sub:
        L = LANGS[lang]
        for row in sorted(T, key=lambda r: -len(r[0])):
            en, tr = row[0], row[L['idx']]
            if not tr:
                continue
            if en in t:
                t = t.replace(en, tr)
            elif lang == 'zh' and kind == 'home' and en not in used and '&#x27;' not in en:
                problems.append('i18n string not found in template: ' + en[:80])
        t = t.replace('<title>Huan Mao International</title>', f'<title>{L["title"]}</title>')
        t = re.sub(r'family=Zilla\+Slab[^"&]*(&family=Work\+Sans[^"&]*)?', L['fonts'], t, count=1)
        t = t.replace('</style>', f':root{{--display:{L["display"]};--body:{L["body"]}}}\n</style>', 1)
    plink = home + 'products/' if kind == 'home' else './'
    menu = plink if kind == 'home' else ''
    for k, v in {'PRODUCTS': plink, 'PRODUCT_NAV': cat.nav_links(menu), 'MENU_LABEL': cat.ui('menu'), 'PRODUCTS_LABEL': cat.ui('products'),
                 'HOME_LEDE': cat.ui('home_lede'), 'PRODUCT_TILES': cat.tiles(menu), 'VIEW_ALL': cat.ui('view_all'),
                 'PREFILL': cat.ui('prefill'), 'PRODUCT_NAMES': cat.names()}.items():
        t = t.replace('{{' + k + '}}', v)
    if kind == 'products':
        url = DOMAIN + here(lang)
        t = re.sub(r'href="#(top|capabilities|equipment|oem-odm|factory|faq|contact)"(?! aria-label="Back)', rf'href="{home}#\1"', t)
        for k, v in {'URL': url, 'SIDE': cat.side(), 'OPTIONS': cat.options(), 'SECTIONS': cat.sections(home), 'DATA': cat.data(up),
                     'JSONLD': cat.jsonld(url, DOMAIN + ('' if lang == 'en' else lang + '/'))}.items():
            t = t.replace('{{' + k + '}}', v)
        t = re.sub(r'\{\{t:(\w+)\}\}', lambda m: cat.ui(m.group(1)), t)
    if up:
        t = t.replace('src="img/', f'src="{up}img/')
    if '{{' in t:
        problems.append(f'{lang}/{kind}: unfilled placeholder ' + t[t.index('{{'):][:40])
    alt = [f'<link rel="alternate" hreflang="{"zh-Hant" if c == "zh" else c}" href="{DOMAIN}{here(c)}">' for c, _ in ORDER]
    alt.append(f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}{tail}">')
    alt.append(f'<link rel="canonical" href="{DOMAIN}{here(lang)}">')
    t = t.replace('<link rel="preconnect"', '\n'.join(alt) + '\n<link rel="preconnect"', 1)
    links = []
    for c, name in ORDER:
        href = up + here(c) + 'index.html'
        cur = ' aria-current="true"' if c == lang else ''
        hl = 'zh-Hant' if c == 'zh' else c
        links.append(f'<a href="{href}" hreflang="{hl}" lang="{hl}"{cur}>{name}</a>')
    bar = '<div class="langbar"><div class="wrap"><nav aria-label="' + NAV_LABEL[lang] + '">' + ''.join(links) + '</nav></div></div>\n'
    t = t.replace('<header>', '<header>\n' + bar, 1)
    css = ('.langbar{border-bottom:1px solid var(--line);font:500 .78rem/1 var(--body)}'
           '.langbar nav{display:flex;justify-content:flex-end;gap:16px;padding-block:7px;flex-wrap:wrap}'
           '.langbar a{text-decoration:none;color:var(--muted)}.langbar a:hover{color:var(--ink)}'
           '.langbar a[aria-current]{color:var(--accent);font-weight:600}\n')
    t = t.replace('/* fact strip */', css + '/* fact strip */', 1)
    if lang != 'vi':  # vi headings use Be Vietnam Pro, which needs no punctuation tightening
        tight = lambda h: re.sub(r'>([^<]*)', lambda x: '>' + re.sub(r'(?<=[A-Za-z])([.,])', r'<span class="tp">\1</span>', x.group(1)), h)
        t = re.sub(r'<h([123])\b[^>]*>.*?</h\1>', lambda m: tight(m.group(0)), t, flags=re.S)
    for m in re.findall(r'"(?:\.\./)*(img/[^"]+)"', t):
        if not os.path.exists(f'{ROOT}/{m}'):
            problems.append(f'{lang}: missing image {m}')
    return t

def full(t, lang):
    hl = 'zh-Hant' if lang == 'zh' else lang
    head = '<meta name="robots" content="noindex, nofollow">\n' if STAGING else ''
    return (f'<!doctype html>\n<html lang="{hl}">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n' + head
            + t.replace('<header>', '</head>\n<body>\n<header>', 1) + '\n</body>\n</html>\n')

for c, _ in ORDER:
    for kind in ('products', 'home'):  # products first: it records the i18n rows it reads in `used`
        path = f'{ROOT}/{"" if c == "en" else c + "/"}{"products/" if kind == "products" else ""}index.html'
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w', encoding='utf-8').write(full(page(c, kind), c))

open(f'{ROOT}/robots.txt', 'w').write(
    ("User-agent: *\nDisallow: /\n" if STAGING else
     "User-agent: *\nAllow: /\nDisallow: /_src/\n\nUser-agent: GPTBot\nAllow: /\nUser-agent: OAI-SearchBot\nAllow: /\n"
     "User-agent: ClaudeBot\nAllow: /\nUser-agent: PerplexityBot\nAllow: /\nUser-agent: Google-Extended\nAllow: /\n\n"
     f"Sitemap: {DOMAIN}sitemap.xml\n"))
urls = ''.join(f'  <url><loc>{DOMAIN}{"" if c == "en" else c + "/"}{p}</loc></url>\n' for p in ('', 'products/') for c, _ in ORDER)
open(f'{ROOT}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')
open(f'{ROOT}/llms.txt', 'w', encoding='utf-8').write(
    "# Huan Mao International Company Limited (環貿國際有限公司)\n\n"
    "> ISO 9001 and ISO 14001 certified OEM/ODM manufacturer of melamine particleboard and MDF furniture in Hai Phong, Vietnam. "
    "Supplies U.S. furniture brands with classroom storage, tall filing cabinets, side cabinets, office credenzas, consoles, sliding-door cabinets, electric standing desks, "
    "collaborative, training and whiteboard desks, side tables and ready-to-assemble (RTA) furniture.\n\n"
    "- Established: 2024, Taiwanese management, about 100 employees\n- Annual sales: about US$10 million\n"
    "- Factory: Quan Goi Quarter, Thuong Khuong Hamlet, Ke Sat Commune, Hai Phong City, Vietnam\n"
    "- Equipment: Nanxing computer panel saws with automatic loaders, Nanxing CNC nesting centres with automatic loading/unloading, "
    "Nanxing CNC point-to-point machining centre, Nanxing CNC boring, automatic and double-end edge banders, profile edge wrapping, "
    "glue spreader and 60-ton hydraulic cold press\n"
    "- Contact: sales@huanmao.co, +84 978 145 977 (Vietnam), +81 80 9740 5168 (Japan)\n\n"
    f"## Pages\n- [English]({DOMAIN})\n- [中文]({DOMAIN}zh/)\n- [日本語]({DOMAIN}ja/)\n- [Tiếng Việt]({DOMAIN}vi/)\n"
    f"- [Product catalogue]({DOMAIN}products/)\n- [產品目錄]({DOMAIN}zh/products/)\n- [製品一覧]({DOMAIN}ja/products/)\n- [Danh mục sản phẩm]({DOMAIN}vi/products/)\n")

if problems:
    print('PROBLEMS:'); print('\n'.join('  ' + p for p in problems)); sys.exit(1)
print('built OK (staging=%s)' % STAGING)
