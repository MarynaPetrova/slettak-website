#!/usr/bin/env python3
"""Kompakt liste med artikkeltitler nederst på sidene (rett over footeren).

Kjør til slutt:  python3 tools/build_rad_list.py
Norske sider får alle artikler i /rad/, engelske sider alle artikler i /en/advice/.
"""
import glob, html, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from rad_articles import ARTICLES
from rad_i18n import T, UI

ROOT = os.path.join(os.path.dirname(__file__), '..', 'public')
e = html.escape
START, END = '<!--rad-liste-->', '<!--/rad-liste-->'
STYLE = ('<style>.rlist{max-width:1080px;margin:48px auto 0;padding:28px 20px 24px;border-top:1px solid rgba(0,0,0,.1);'
         'display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:24px 32px}'
         '.rlist h2{font-size:1rem;margin:0 0 10px}.rlist ul{list-style:none;margin:0;padding:0}'
         '.rlist li{margin:0 0 7px;font-size:.92rem;line-height:1.4;padding-left:14px;position:relative}'
         '.rlist li:before{content:"";position:absolute;left:0;top:.55em;width:5px;height:5px;border:1px solid currentColor;border-radius:50%;opacity:.55}'
         '.rlist a{color:inherit;text-decoration:none}.rlist a:hover{text-decoration:underline}.rlist a[aria-current]{font-weight:700}</style>')

NO_COLS = [
    ('Tjenester', [('Hva er strekktak?', '/hva-er-strekktak/'), ('Pris på strekktak', '/strekktak-pris/'), ('Lys i taket', '/lys-i-taket/'),
                   ('Strekktak på bad', '/strekktak-bad/'), ('Tak på barnerommet', '/strekktak-barnerom/'), ('Senke taket', '/senke-taket/'),
                   ('Pusse opp taket', '/pusse-opp-tak/'), ('Tak i bygårdsleilighet', '/strekktak-bygard-oslo/'),
                   ('Tak i kontor og butikk', '/strekktak-kontor/'), ('Nytt tak før innflytting', '/oppussing-etter-boligkjop/')]),
    ('Områder', [('Strekktak i Oslo', '/strekktak-oslo/'), ('Strekktak i Asker', '/strekktak-asker/'),
                 ('Strekktak i Bærum', '/strekktak-baerum/'), ('Strekktak i Akershus', '/strekktak-akershus/')]),
]
EN_COLS = [
    ('Services', [('Stretch ceilings in Oslo and Akershus', '/en'), ('Ceiling renovation in Oslo', '/ceiling-renovation-oslo/')]),
]
CONTACT_NO = ('Kontakt', [('Ring 968 05 961', 'tel:+4796805961'), ('info@taknova.com', 'mailto:info@taknova.com'), ('Gratis befaring', '/#kontakt')])
CONTACT_EN = ('Contact', [('Call +47 968 05 961', 'tel:+4796805961'), ('info@taknova.com', 'mailto:info@taknova.com'), ('Free site visit', '/en#kontakt')])

def block(label, cols):
    html_cols = ''
    for title, items in cols:
        lis = ''.join(f'<li><a href="{u}">{e(n)}</a></li>' for n, u in items)
        html_cols += f'<div><h2>{e(title)}</h2><ul>{lis}</ul></div>'
    return f'{START}{STYLE}<nav class="rlist" aria-label="{e(label)}">{html_cols}</nav>{END}\n'


def inject(rel, html_block, self_url):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return 0
    t = open(p, encoding='utf-8').read()
    t = re.sub(re.escape(START) + '.*?' + re.escape(END) + r'\n?', '', t, flags=re.S)
    anchor = '<footer class="site-footer">'
    if anchor not in t:
        anchor = '</body>'
    b = html_block.replace(f'<li><a href="{self_url}">', f'<li><a href="{self_url}" aria-current="page">') if self_url else html_block
    t = t.replace(anchor, b + anchor, 1)
    open(p, 'w', encoding='utf-8').write(t)
    return 1


def url_of(rel):
    return '/' + rel[:-len('index.html')] if rel.endswith('/index.html') else None


def run():
    os.chdir(ROOT)
    NO_PAGES = ['index.html', 'rad/index.html'] + [p for p in glob.glob('*/index.html')
                if p.split('/')[0] in ('hva-er-strekktak', 'lys-i-taket', 'oppussing-etter-boligkjop', 'pusse-opp-tak', 'senke-taket')
                or p.startswith('strekktak-')] + glob.glob('rad/*/index.html')
    EN_PAGES = ['en.html', 'en/index.html', 'en/advice/index.html', 'ceiling-renovation-oslo/index.html'] + glob.glob('en/advice/*/index.html')
    arts = sorted(ARTICLES, key=lambda a: a.get('date', '2026-11-22'), reverse=True)
    no = block('Sider og artikler', NO_COLS[:1] + [('Råd og tips', [(x['card'], f'/rad/{x["slug"]}/') for x in arts])] + NO_COLS[1:] + [CONTACT_NO])
    keys = sorted([k for k in T if 'en' in T[k]], key=lambda k: T[k].get('date', '2026-11-22'), reverse=True)
    en = block('Pages and articles', EN_COLS + [('Advice', [(T[k]['en']['card'], f'{UI["en"]["base"]}{T[k]["en"]["slug"]}/') for k in keys])] + [CONTACT_EN])
    n = sum(inject(r, no, url_of(r)) for r in sorted(set(NO_PAGES)))
    m = sum(inject(r, en, url_of(r)) for r in sorted(set(EN_PAGES)))
    print('ok:', n, 'norske og', m, 'engelske sider')


if __name__ == '__main__':
    run()
