#!/usr/bin/env python3
"""Blokken «Råd om dette» på norske tjenestesider.

Kjør etter build_rad.py:  python3 tools/build_service_rad.py
Hver side får 3 artikkelkort fra /rad/ med tema som passer siden.
Nye artikler kommer automatisk med, etter kategori.
Ingen bilder gjentas på samme side (heller ikke samme motiv i et annet utsnitt).
"""
import html, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from rad_articles import ARTICLES, CATEGORIES

ROOT = os.path.join(os.path.dirname(__file__), '..', 'public')
e = html.escape
START, END = '<!--rad-om-dette-->', '<!--/rad-om-dette-->'
CSS = '<link rel="stylesheet" href="/rad-cards.css?v=1">'

# Bilder som viser samme rom i ulike utsnitt, regnes som samme bilde.
SAME_SCENE = [
    {'/eksempler/1-soverom-kutt.jpg', '/eksempler/detalj-lyslist-pendler.jpg'},
]

# side -> kategorier i prioritert rekkefølge
PAGES = {
    'strekktak-bad': ['bad', 'strekktak', 'tak'],
    'lys-i-taket': ['lys', 'strekktak', 'bolig'],
    'strekktak-barnerom': ['lys', 'strekktak', 'tak'],
    'pusse-opp-tak': ['tak', 'strekktak', 'bad'],
    'senke-taket': ['tak', 'strekktak', 'lys'],
    'strekktak-bygard-oslo': ['tak', 'strekktak', 'lys'],
    'oppussing-etter-boligkjop': ['bolig', 'tak', 'lys'],
    'hva-er-strekktak': ['strekktak', 'tak', 'bad', 'lys'],
    'strekktak-pris': ['strekktak', 'tak', 'lys'],
    'strekktak-oslo': ['strekktak', 'tak', 'lys', 'bad'],
    'strekktak-asker': ['strekktak', 'lys', 'tak', 'bad'],
    'strekktak-baerum': ['strekktak', 'bad', 'tak', 'lys'],
    'strekktak-akershus': ['strekktak', 'bolig', 'tak', 'lys'],
    'strekktak-kontor': ['strekktak', 'nytt', 'lys'],
}


def scene(img):
    for g in SAME_SCENE:
        if img in g:
            return frozenset(g)
    return frozenset([img])


def card(a):
    return (f'<a class="rcard" href="/rad/{a["slug"]}/"><img src="{a["image"]}" alt="" loading="lazy" width="480" height="320">'
            f'<span class="rcat">{e(CATEGORIES[a["cat"]])}</span><strong>{e(a["card"])}</strong>'
            f'<span class="rdesc">{e(a["teaser"])}</span></a>')


def pick(cats, used):
    out = []
    newest_first = sorted(ARTICLES, key=lambda a: a.get('date', '2026-11-22'), reverse=True)
    for c in cats:
        for a in newest_first:
            if len(out) == 3:
                return out
            s = scene(a['image'])
            if a['cat'] == c and a not in out and not (s & used):
                out.append(a)
                used |= s
    return out


def run():
    n = 0
    for slug, cats in PAGES.items():
        p = os.path.join(ROOT, slug, 'index.html')
        t = open(p, encoding='utf-8').read()
        t = re.sub(re.escape(START) + '.*?' + re.escape(END), '', t, flags=re.S)
        used = set()
        for img in re.findall(r'<img[^>]*src="([^"?]+)', t):
            used |= scene(img)
        for img in re.findall(r'poster="([^"?]+)', t):
            used |= scene(img)
        chosen = pick(cats, used)
        if not chosen:
            continue
        block = (f'{START}<section class="rrel" id="rad-om-dette"><h2>Råd om dette</h2>'
                 f'<div class="rgrid">{"".join(card(a) for a in chosen)}</div>'
                 f'<p><a href="/rad/">Alle råd og tips</a></p></section>{END}\n')
        anchor = '<p class="more">Les også:'
        if anchor not in t:
            anchor = '</main>'
        if anchor not in t:
            print('hopper over (fant ikke plass til blokken):', slug)
            continue
        t = t.replace(anchor, block + anchor, 1)
        if CSS not in t:
            t = t.replace('</head>', CSS + '</head>', 1)
        open(p, 'w', encoding='utf-8').write(t)
        n += 1
    print('ok:', n, 'tjenestesider')


if __name__ == '__main__':
    run()
