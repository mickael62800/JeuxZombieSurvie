"""Nettoie reference.png par matière : peinture orange et métal gris (le reste est comblé par la couleur voisine)."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
A = np.asarray(Image.open('reference.png').convert('RGB')).astype(float); H, W, _ = A.shape
yy, xx = np.mgrid[:H, :W]; r, g, b = A[..., 0], A[..., 1], A[..., 2]; lum = A.mean(2)
fg = nd.binary_erosion(np.abs(A - np.array([215, 215, 215])).max(2) > 26, iterations=2)
views = [(0, 450), (450, 668), (668, 1115)]
def fill(img, mask, med, loin=6):
    i = nd.distance_transform_edt(~mask, return_distances=False, return_indices=True); d = nd.distance_transform_edt(~mask)
    out = img[i[0], i[1]]; flou = np.stack([nd.gaussian_filter(out[..., c], 3) for c in range(3)], -1)
    k = np.exp(-d / loin)[..., None]; out = flou * k + med * (1 - k); m = nd.gaussian_filter(mask.astype(float), .8)[..., None]; return img * m + out * (1 - m)
def garder(mask, n=60):
    l, k = nd.label(mask); return np.isin(l, 1 + np.where(nd.sum(mask, l, range(1, k + 1)) > n)[0]) if k else mask
# zones lumineuses et bandes jaunes : modélisées à part, donc exclues
exclu = np.zeros((H, W), bool)
for x, y, q in ((235, 191, 44), (235, 92, 32), (483, 197, 40), (507, 100, 26)): exclu |= (xx - x) ** 2 + (yy - y) ** 2 < q * q
jaune = garder((r > 140) & (g / np.maximum(r, 1) > .655) & (b / np.maximum(g, 1) < .52), 12); bandes = np.zeros((H, W), bool)
for x0, x1, y0, y1 in ((50, 150, 98, 168), (330, 406, 98, 164), (116, 190, 424, 464), (278, 352, 424, 464), (518, 554, 106, 150), (518, 556, 420, 460)): bandes[y0:y1, x0:x1] = True
exclu |= nd.binary_dilation(nd.binary_closing(jaune & bandes, iterations=9), iterations=4)
for x0, x1, y0, y1 in ((334, 404, 102, 164), (526, 552, 106, 150), (522, 554, 420, 458)): exclu[y0:y1, x0:x1] = True     # bandes usées : tout le rectangle
haut = yy < 540
orange = fg & haut & ~exclu & (r > 118) & (r - b > 58) & (g / np.maximum(r, 1) < .66)
orange = nd.binary_closing(garder(orange, 200), iterations=3) & ~exclu; orange = garder(nd.binary_erosion(orange, iterations=2), 100)
gris = fg & haut & ~exclu & (lum > 66) & (r - b > 8) & (r - b < 58) & ~nd.binary_dilation(orange, iterations=4)
gris = garder(nd.binary_erosion(nd.binary_closing(garder(gris, 80), iterations=2), iterations=2), 60)
def feuille(nom, mask):
    out = np.zeros_like(A); med = np.median(A[mask], 0)
    for a, z in views: m = mask[:, a:z]; out[:, a:z] = fill(A[:, a:z], m, med) if m.sum() > 100 else med
    out[:, views[-1][1]:] = med; Image.fromarray(out.clip(0, 255).astype('uint8')).save(f'textures/{nom}.png'); print(nom, int(mask.sum()), med.astype(int))
feuille('orange', orange); feuille('gris', gris)
for n, (x, y) in dict(orange=(240, 135), orange_ombre=(150, 165), gris_plaque=(890, 185), pied=(140, 512), graphite=(168, 130), sombre=(110, 190), chrome=(112, 185), jaune=(122, 125), noir=(105, 125), crochet=(110, 350), pot=(175, 75), poing=(410, 330), bague=(203, 215), eclat=(1075, 775), clair=(1130, 760)).items(): print(n, A[y - 2:y + 3, x - 2:x + 3].reshape(-1, 3).mean(0).astype(int))
