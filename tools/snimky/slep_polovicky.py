#!/usr/bin/env python3
"""Slepí levou a pravou polovinu snímku obrazovky do jednoho ostrého obrázku.

Proč: nástroj prohlížeče umí „zoom“ výřezu v 1,5násobném rozlišení, ale jen do šířky
~960 px. Celé okno 1280 px se proto vyfotí jako dvě poloviny (0–640 a 640–1280)
a tady se spojí. Posledních 18 px vpravo se ořízne (posuvník okna).

Použití: python3 slep_polovicky.py levá.png pravá.png výstup.png
"""
import sys
from PIL import Image

l, r, out = sys.argv[1:4]
a, b = Image.open(l).convert('RGB'), Image.open(r).convert('RGB')
im = Image.new('RGB', (a.width + b.width, max(a.height, b.height)))
im.paste(a, (0, 0))
im.paste(b, (a.width, 0))
im = im.crop((0, 0, im.width - 18, im.height))
im.save(out)
print(out, im.size)
