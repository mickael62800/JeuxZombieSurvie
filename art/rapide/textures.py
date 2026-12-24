"""Nettoie reference.png par matière : peinture jaune et lames (le reste est comblé par la couleur voisine)."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
A = np.asarray(Image.open('reference.png').convert('RGB')).astype(float); H, W, _ = A.shape
yy, xx = np.mgrid[:H, :W]; r, g, b = A[..., 0], A[..., 1], A[..., 2]; lum = A.mean(2)
fg = nd.binary_erosion(np.abs(A - 211).max(2) > 26, iterations=2); views = [(0, 410), (410, 660), (660, 1075)]
def fill(img, mask, med, loin=7):
    i = nd.distance_transform_edt(~mask, return_distances=False, return_indices=True); d = nd.distance_transform_edt(~mask); out = img[i[0], i[1]]; flou = np.stack([nd.gaussian_filter(out[..., c], 3) for c in range(3)], -1)
    k = np.exp(-d / loin)[..., None]; out = flou * k + med * (1 - k); m = nd.gaussian_filter(mask.astype(float), .8)[..., None]; return img * m + out * (1 - m)
def garder(mask, n): l, k = nd.label(mask); return np.isin(l, 1 + np.where(nd.sum(mask, l, range(1, k + 1)) > n)[0]) if k else mask
def feuille(nom, mask):
    out = np.zeros_like(A); med = np.median(A[mask], 0)
    for a, z in views: m = mask[:, a:z]; out[:, a:z] = fill(A[:, a:z], m, med) if m.sum() > 100 else med
    out[:, views[-1][1]:] = med; Image.fromarray(out.clip(0, 255).astype('uint8')).save(f'textures/{nom}.png'); print(nom, int(mask.sum()), med.astype(int))
j = fg & (r - b > 85) & (g - b > 45) & (lum > 85); j = garder(nd.binary_closing(j, iterations=2), 200); feuille('jaune', nd.binary_erosion(j & (yy < 470), iterations=2))
feuille('lame', nd.binary_erosion(fg & (yy > 462) & (yy < 574) & (r - b < 60), iterations=1))
q = lambda x, y, n=3: np.median(A[y - n:y + n + 1, x - n:x + n + 1].reshape(-1, 3), 0).astype(int)
for n, p in dict(jaune=(212, 160), jaune_clair=(330, 690), jaune_ombre=(600, 175), graphite=(212, 215), disque=(812, 754), acier=(146, 350), lame=(111, 500), lame_cote=(560, 505), griffe=(1412, 340), cable=(890, 190), cable2=(848, 830), visiere=(325, 790), visiere_bord=(325, 800), sombre=(720, 820), aileron=(915, 858)).items(): print(n, q(*p))
