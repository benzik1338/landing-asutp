#!/usr/bin/env python3
"""Собирает статические страницы сайта: / (RU), /en/, /de/, sitemap.xml и robots.txt.

Тексты правятся в src/content.json, разметка в src/template.html.
После правки запустите:  python3 build.py
Адрес сайта (для canonical, hreflang и sitemap) задаётся в content.json -> site.base.
"""
import json, html, os, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(ROOT, 'src/content.json'), encoding='utf-8'))
TPL = open(os.path.join(ROOT, 'src/template.html'), encoding='utf-8').read()
BASE = C['site']['base'].rstrip('/')
LANGS = C['site']['order']
SEO = C['seo']
e = lambda s: html.escape(str(s), quote=True)
url = lambda l: BASE + SEO[l]['path']


def latin(s, l):
    # кириллические названия оборудования для EN/DE
    return s if l == 'ru' else s.replace('ОВЕН', 'OWEN').replace('ПЛК', 'PLC').replace('м³/ч', 'm³/h')


def head(l):
    s = SEO[l]
    alt = ''.join(f'<link rel="alternate" hreflang="{x}" href="{url(x)}">\n' for x in LANGS)
    alt += f'<link rel="alternate" hreflang="x-default" href="{url(C["site"]["xdefault"])}">\n'
    og_alt = ''.join(f'<meta property="og:locale:alternate" content="{SEO[x]["locale"]}">\n' for x in LANGS if x != l)
    return f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(s["title"])}</title>
<meta name="description" content="{e(s["desc"])}">
<link rel="canonical" href="{url(l)}">
{alt}<meta property="og:type" content="website">
<meta property="og:url" content="{url(l)}">
<meta property="og:title" content="{e(s["title"])}">
<meta property="og:description" content="{e(s["desc"])}">
<meta property="og:image" content="{BASE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{s["locale"]}">
{og_alt}<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1c1f24">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Condensed:wght@400;600;700&family=IBM+Plex+Mono:wght@500&display=swap" rel="stylesheet">'''


def langs(l):
    a = ''.join(
        f'<a href="{SEO[x]["path"]}" hreflang="{x}" lang="{x}"{" aria-current=\"page\"" if x == l else ""}>{x.upper()}</a>'
        for x in LANGS)
    return f'<nav class="lang" aria-label="{e(SEO[l]["langLabel"])}">{a}</nav>'


def projects(l):
    out = []
    for i, (title, desc) in enumerate(C['T'][l]['p']):
        tag, tech = C['META'][i]
        lis = ''.join(f'<li>{e(latin(t, l))}</li>' for t in tech)
        out.append(f'''      <article class="prj"><div class="pic"><svg viewBox="0 0 400 210" preserveAspectRatio="xMidYMid meet" aria-hidden="true">{C["PIC"][i]}</svg></div><div class="txt"><span class="tag">{e(tag)}</span><h3>{e(title)}</h3><p>{e(desc)}</p><ul class="tags">{lis}</ul></div></article>''')
    return '\n'.join(out)


for l in LANGS:
    page = TPL.replace('{{head}}', head(l)).replace('{{langs}}', langs(l)).replace('{{projects}}', projects(l)).replace('{{lang}}', l)
    for k, v in C['T'][l].items():
        if isinstance(v, str):
            page = page.replace('{{' + k + '}}', e(v))
    page = latin(page, l) if l != 'ru' else page
    assert '{{' not in page, l
    path = os.path.join(ROOT, SEO[l]['path'].strip('/'), 'index.html')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(page)

today = datetime.date.today().isoformat()
alts = ''.join(f'    <xhtml:link rel="alternate" hreflang="{x}" href="{url(x)}"/>\n' for x in LANGS)
alts += f'    <xhtml:link rel="alternate" hreflang="x-default" href="{url(C["site"]["xdefault"])}"/>\n'
urls = ''.join(f'  <url>\n    <loc>{url(l)}</loc>\n    <lastmod>{today}</lastmod>\n{alts}  </url>\n' for l in LANGS)
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + '</urlset>\n')
open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
print('ok:', ', '.join(url(l) for l in LANGS))
