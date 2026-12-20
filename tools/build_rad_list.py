#!/usr/bin/env python3
"""Kolonner med lenker i footeren, som en sitemap i stolper.

Kjør til slutt:  python3 tools/build_rad_list.py
Footeren får kolonnene Tjenester, Råd og tips, Områder foran Meny og Kontakt.
Norske sider får norske artikler, engelske sider engelske, ukrainske og polske sider
artiklene på sitt språk. Den gamle lenkeavsnittet «footer-areas» fjernes.
"""
import glob, html, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from rad_articles import ARTICLES
from rad_i18n import T, UI

ROOT = os.path.join(os.path.dirname(__file__), '..', 'public')
e = html.escape
OLD = ('<!--rad-liste-->', '<!--/rad-liste-->')
START, END = '<!--fcols-->', '<!--/fcols-->'
GRID = '<div class="wrap site-footer-grid">'
GRID_NEW = '<div class="wrap site-footer-grid has-cols">'
STYLE = ('<style>.site-footer-grid.has-cols{display:flex;flex-wrap:wrap;gap:40px 32px}'
         '.site-footer-grid.has-cols>*{flex:1 1 140px;min-width:0}'
         '.site-footer-grid.has-cols .site-footer-about{flex-basis:100%;display:flex;flex-wrap:wrap;align-items:center;gap:12px 40px}'
         '.site-footer-grid.has-cols .site-footer-about .brand-custom-logo{margin-bottom:0}'
         '.site-footer-grid.has-cols .site-footer-about p{max-width:60ch}'
         '.site-footer-grid.has-cols .site-footer-col a:not(.site-footer-phone),.site-footer-grid.has-cols .site-footer-col span{font-size:.94rem;line-height:1.4;padding:5px 0}'
         '.site-footer-col.fcol a[aria-current]{font-weight:700}</style>')

RLIST_STYLE = ('<style>.rlist{max-width:1080px;margin:48px auto 0;padding:28px 20px 24px;border-top:1px solid rgba(0,0,0,.1);'
               'display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:24px 32px}'
               '.rlist h3{font-size:1rem;margin:0 0 10px}.rlist a{display:block;margin:0 0 7px;font-size:.92rem;line-height:1.4;color:inherit;text-decoration:none}'
               '.rlist a:hover{text-decoration:underline}.rlist a[aria-current]{font-weight:700}</style>')

NO_COLS = {
    'Tjenester': [('Hva er strekktak?', '/hva-er-strekktak/'), ('Pris på strekktak', '/strekktak-pris/'), ('Lys i taket', '/lys-i-taket/'),
                  ('Strekktak på bad', '/strekktak-bad/'), ('Tak på barnerommet', '/strekktak-barnerom/'), ('Senke taket', '/senke-taket/'),
                  ('Pusse opp taket', '/pusse-opp-tak/'), ('Tak i bygårdsleilighet', '/strekktak-bygard-oslo/'),
                  ('Tak i kontor og butikk', '/strekktak-kontor/'), ('Nytt tak før innflytting', '/oppussing-etter-boligkjop/')],
    'Områder': [('Strekktak i Oslo', '/strekktak-oslo/'), ('Strekktak i Asker', '/strekktak-asker/'),
                ('Strekktak i Bærum', '/strekktak-baerum/'), ('Strekktak i Drammen', '/strekktak-drammen/'),
                ('Strekktak i Akershus', '/strekktak-akershus/')],
}
EN_COLS = {
    'Services': [('Stretch ceilings in Oslo and Akershus', '/en'), ('Ceiling renovation in Oslo', '/ceiling-renovation-oslo/')],
}
# språk -> (tittel på artikkelkolonnen, sider)
ALL = {'uk': 'Усі поради', 'pl': 'Wszystkie porady'}
LANG = {
    'uk': ('Поради', ['natyazhni-steli-oslo/index.html', 'uk/porady/index.html'] + glob.glob(os.path.join(ROOT, 'uk/porady/*/index.html'))),
    'pl': ('Porady', ['sufity-napinane-oslo/index.html', 'pl/porady/index.html'] + glob.glob(os.path.join(ROOT, 'pl/porady/*/index.html'))),
}


def col(title, items):
    lis = ''.join(f'<a href="{u}">{e(n)}</a>' for n, u in items)
    return f'<div class="site-footer-col fcol"><h3>{e(title)}</h3>{lis}</div>'


def inject(rel, block, self_url):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return 0
    t = open(p, encoding='utf-8').read()
    for a, b in (OLD, (START, END)):
        t = re.sub(re.escape(a) + '.*?' + re.escape(b) + r'\n?', '', t, flags=re.S)
    t = re.sub(r'<p class="footer-areas">.*?</p>', '', t, flags=re.S)
    if GRID not in t and GRID_NEW not in t:
        # side uten vanlig footer (f.eks. prissiden): egne kolonner rett over footeren
        anchor = '<footer' if '<footer' in t else '</body>'
        if self_url:
            block = block.replace(f'<a href="{self_url}">', f'<a href="{self_url}" aria-current="page">')
        t = t.replace(anchor, OLD[0] + RLIST_STYLE + '<nav class="rlist" aria-label="Sider og artikler">' + block + '</nav>' + OLD[1] + '\n' + anchor, 1)
        open(p, 'w', encoding='utf-8').write(t)
        return 1
    t = t.replace(GRID, GRID_NEW, 1)
    i = t.find(GRID_NEW)
    k = t.find('<div class="site-footer-col">', i)
    if k < 0:
        print('hopper over (ingen footer-kolonne):', rel)
        return 0
    if self_url:
        block = block.replace(f'<a href="{self_url}">', f'<a href="{self_url}" aria-current="page">')
    t = t[:k] + START + STYLE + block + END + t[k:]
    open(p, 'w', encoding='utf-8').write(t)
    return 1


def url_of(rel):
    return '/' + rel[:-len('index.html')] if rel.endswith('/index.html') else None


def run():
    os.chdir(ROOT)
    no_pages = ['index.html', 'rad/index.html'] + [p for p in glob.glob('*/index.html')
                if p.split('/')[0] in ('hva-er-strekktak', 'lys-i-taket', 'oppussing-etter-boligkjop', 'pusse-opp-tak', 'senke-taket')
                or p.startswith('strekktak-')] + glob.glob('rad/*/index.html')
    en_pages = ['en.html', 'en/index.html', 'en/advice/index.html', 'ceiling-renovation-oslo/index.html'] + glob.glob('en/advice/*/index.html')
    arts = sorted(ARTICLES, key=lambda a: a.get('date', '2026-11-22'), reverse=True)
    no = (col('Tjenester', NO_COLS['Tjenester']) + col('Råd og tips', [(x['card'], f'/rad/{x["slug"]}/') for x in arts])
          + col('Områder', NO_COLS['Områder']))
    def by_lang(lang):
        keys = sorted([k for k in T if lang in T[k]], key=lambda k: T[k].get('date', '2026-11-22'), reverse=True)
        return [(T[k][lang]['card'], f'{UI[lang]["base"]}{T[k][lang]["slug"]}/') for k in keys]
    en = col('Services', EN_COLS['Services']) + col('Advice', by_lang('en'))
    n = sum(inject(r, no, url_of(r)) for r in sorted(set(no_pages)))
    m = sum(inject(r, en, url_of(r)) for r in sorted(set(en_pages)))
    o = 0
    for lang, (title, pages) in LANG.items():
        b = col(title, [(ALL[lang], UI[lang]['base'])] + by_lang(lang))
        o += sum(inject(os.path.relpath(r, ROOT) if os.path.isabs(r) else r, b, url_of(os.path.relpath(r, ROOT) if os.path.isabs(r) else r)) for r in pages)
    print('ok:', n, 'norske,', m, 'engelske og', o, 'ukrainske/polske sider')


if __name__ == '__main__':
    run()
