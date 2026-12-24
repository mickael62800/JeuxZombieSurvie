"""Assemble les images de ce dossier en une seule planche, lue par apps/web/src/scene/scenery/surfaces.ts.

Usage : python art/textures/planche.py (demande Pillow). L’ordre doit rester celui de `surfaces`.
"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
NAMES = ['asphalt', 'pavement', 'grass', 'dirt', 'cobbles', 'parquet', 'tiles', 'concrete', 'brick', 'plaster', 'metal', 'wood', 'foliage']
SIZE = 768

sheet = Image.new('RGB', (SIZE, SIZE * len(NAMES)))
for index, name in enumerate(NAMES):
    image = Image.open(HERE / f'{name}.webp').convert('RGB').resize((SIZE, SIZE), Image.LANCZOS)
    sheet.paste(image, (0, index * SIZE))
target = HERE.parents[1] / 'apps/web/src/assets/textures/surfaces.webp'
sheet.save(target, quality=60, method=6)
print(target, target.stat().st_size // 1024, 'Ko')
