#!/usr/bin/env python3
"""Převede PNG snímky do img/<jazyk>/ jako WebP + zmenšenou variantu -sm.

Použití (z kořene repa): python3 tools/snimky/na_webp.py <složka-s-png> cs|en
Název PNG = název na webu (např. grid-kapacita.png → img/cs/grid-kapacita.webp).
Obrázky širší než 1000 px dostanou i -sm.webp v poloviční velikosti (náhledy, koláž).
"""
import sys
from pathlib import Path
from PIL import Image

src, lang = Path(sys.argv[1]), sys.argv[2]
out = Path(__file__).resolve().parents[2] / 'img' / lang
out.mkdir(parents=True, exist_ok=True)
for f in sorted(src.glob('*.png')):
    im = Image.open(f).convert('RGB')
    im.save(out / f'{f.stem}.webp', 'WEBP', quality=86, method=6)
    if im.width > 1000:
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(out / f'{f.stem}-sm.webp', 'WEBP', quality=86, method=6)
    print(lang, f.stem, im.size)
