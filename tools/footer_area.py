#!/usr/bin/env python3
"""Arbeidsområde i footer og under logoen: Akershus, Oslo og Drammen.

Kjør:  python3 tools/footer_area.py   (trygt å kjøre flere ganger)
Endrer bare footeren og logo-SVG-en, ikke brødtekst og metadata.
"""
import glob, os, re

ROOT = os.path.join(os.path.dirname(__file__), '..', 'public')

# Tekst i footeren (gammel -> ny), alle språk
FOOTER = [
    ('strekktak i Akershus og Oslo.', 'strekktak i Akershus, Oslo og Drammen.'),
    ('stretch ceilings in Akershus and Oslo.', 'stretch ceilings in Akershus, Oslo and Drammen.'),
    ('w Oslo i Akershus.', 'w Oslo, Akershus i Drammen.'),
    ('в Осло та Акерсгусі.', 'в Осло, Акерсгусі та Драммені.'),
    ('in Oslo und Akershus.', 'in Oslo, Akershus und Drammen.'),
    ('i Oslo och Akershus.', 'i Oslo, Akershus och Drammen.'),
    ('stræklofter i Oslo og Akershus.', 'stræklofter i Oslo, Akershus og Drammen.'),
    ('Osle ir Akershuse.', 'Osle, Akershuse ir Dramene.'),
    ('Oslo un Akershusā.', 'Oslo, Akershusā un Drammenē.'),
    ('<span>Akershus · Oslo</span>', '<span>Akershus · Oslo · Drammen</span>'),
    ('<span>Акерсгус · Осло</span>', '<span>Акерсгус · Осло · Драммен</span>'),
    ('<span>Akershusas · Oslas</span>', '<span>Akershusas · Oslas · Dramenas</span>'),
    ('<span>Akershusa · Oslo</span>', '<span>Akershusa · Oslo · Drammene</span>'),
    ('<span>Akershus og Oslo</span>', '<span>Akershus, Oslo og Drammen</span>'),
    ('<span>Akershus and Oslo</span>', '<span>Akershus, Oslo and Drammen</span>'),
    ('<span>Oslo i Akershus</span>', '<span>Oslo, Akershus i Drammen</span>'),
    ('<span>Осло та Акерсгус</span>', '<span>Осло, Акерсгус і Драммен</span>'),
    ('<span>Oslo und Akershus</span>', '<span>Oslo, Akershus und Drammen</span>'),
    ('<span>Oslo och Akershus</span>', '<span>Oslo, Akershus och Drammen</span>'),
    ('<span>Oslo og Akershus</span>', '<span>Oslo, Akershus og Drammen</span>'),
    ('<span>Oslas ir Akershusas</span>', '<span>Oslas, Akershusas ir Dramenas</span>'),
    ('<span>Oslo un Akershusa</span>', '<span>Oslo, Akershusa un Drammene</span>'),
]

# Logo-SVG (header og footer)
LOGO = [
    ('AKERSHUS OG OSLO', 'AKERSHUS, OSLO OG DRAMMEN'),
    ('AKERSHUS AND OSLO', 'AKERSHUS, OSLO AND DRAMMEN'),
    ('StrekkTak · Akershus og Oslo', 'StrekkTak · Akershus, Oslo og Drammen'),
]
NEW_FONT = 'font-size="42" letter-spacing="7">'
NEW_FONT_LONG = 'font-size="38" letter-spacing="5">'


def run():
    n = 0
    for p in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        t = open(p, encoding='utf-8').read()
        o = t
        for a, b in LOGO:
            t = t.replace(a, b)
        t = re.sub(r'(<text[^>]*?)font-size="52" letter-spacing="13">([^<]*DRAMMEN)',
                   lambda m: m.group(1) + (NEW_FONT_LONG if 'STRETCH' in m.group(2) else NEW_FONT) + m.group(2), t)
        i = t.find('<footer class="site-footer"')
        if i >= 0:
            j = t.find('</footer>', i)
            f = t[i:j]
            for a, b in FOOTER:
                f = f.replace(a, b)
            t = t[:i] + f + t[j:]
        if t != o:
            open(p, 'w', encoding='utf-8').write(t)
            n += 1
    print('ok:', n, 'sider')


if __name__ == '__main__':
    run()
