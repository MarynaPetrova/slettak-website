"""Bilder som viser samme rom i ulike utsnitt regnes som samme bilde."""
SAME_SCENE = [
    {'/eksempler/1-soverom-kutt.jpg', '/eksempler/detalj-lyslist-pendler.jpg',
     '/eksempler/1-soverom-skinner.jpg', '/eksempler/soverom-lyslinje-skinne.jpg'},
    {'/eksempler/2-sort-nisje-vindu.jpg', '/eksempler/sort-skyggefuge-vindu.jpg'},
    {'/eksempler/3-lyslinjer.jpg', '/eksempler/lyslinjer-trekant.jpg'},
]


def scene(img):
    for g in SAME_SCENE:
        if img in g:
            return min(g)
    return img


def pick_cards(cards, used_imgs, n=4):
    """Velg opptil n kort uten at bilder (eller samme motiv) gjentas."""
    used = {scene(i) for i in used_imgs}
    out = []
    for c in cards:
        s = scene(c['img'])
        if s in used or c in out:
            continue
        out.append(c); used.add(s)
        if len(out) == n:
            break
    return out
