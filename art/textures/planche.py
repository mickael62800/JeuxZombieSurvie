"""Assemble les images de ce dossier en planches, lues par apps/web/src/scene/scenery/surfaces.ts.

Usage : python art/textures/planche.py (demande Pillow et NumPy). L’ordre doit rester celui de surfaces.ts.
Une planche par carte (`arcades`, `sables`) et une planche commune (`commun`).
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
OUT = HERE.parents[1] / 'apps/web/src/assets/textures'
SIZE = 768
SHEETS = {
    'arcades': ['asphalt', 'pavement', 'grass', 'dirt', 'cobbles', 'parquet', 'tiles', 'concrete', 'brick', 'plaster', 'foliage'],
    'commun': ['metal', 'wood', 'armor', 'carpaint', 'rust', 'bark', 'stone', 'fabric', 'leather', 'paintwood', 'rubble'],
    'sables': ['track', 'slabs', 'sand', 'cracked', 'souk', 'parquet', 'zellige', 'concrete', 'mudbrick', 'adobe', 'foliage'],
}

means = {}
for sheet_name, names in SHEETS.items():
    if not all((HERE / f'{name}.webp').exists() for name in names):
        print('incomplet :', sheet_name)
        continue
    sheet = Image.new('RGB', (SIZE, SIZE * len(names)))
    means[sheet_name] = []
    for index, name in enumerate(names):
        image = Image.open(HERE / f'{name}.webp').convert('RGB').resize((SIZE, SIZE), Image.LANCZOS)
        sheet.paste(image, (0, index * SIZE))
        value = np.asarray(image, dtype=float) / 255
        linear = np.where(value <= .04045, value / 12.92, ((value + .055) / 1.055) ** 2.4)
        means[sheet_name].append([round(float(part), 4) for part in linear.mean((0, 1))])
    target = OUT / f'{sheet_name}.webp'
    sheet.save(target, quality=62, method=6)
    print(target.name, target.stat().st_size // 1024, 'Ko')
(OUT / 'moyennes.json').write_text(json.dumps(means, indent=1), encoding='utf-8')
