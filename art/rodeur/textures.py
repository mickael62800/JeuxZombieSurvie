"""Nettoie reference.png par matière : peinture crème, pieds rouillés, gros plans du crâne (le reste est comblé par la couleur voisine)."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
A = np.asarray(Image.open('reference.png').convert('RGB')).astype(float); H, W, _ = A.shape
yy, xx = np.mgrid[:H, :W]; r, g, b = A[..., 0], A[..., 1], A[..., 2]; lum = A.mean(2)
fg = nd.binary_erosion(np.abs(A - np.array([207, 207, 209])).max(2) > 26, iterations=2)
views = [(0, 420), (420, 660), (660, 1090)]
def fill(img, mask, med, loin=6):
    i = nd.distance_transform_edt(~mask, return_distances=False, return_indices=True); d = nd.distance_transform_edt(~mask)
    out = img[i[0], i[1]]; flou = np.stack([nd.gaussian_filter(out[..., c], 3) for c in range(3)], -1)
    k = np.exp(-d / loin)[..., None]; out = flou * k + med * (1 - k); m = nd.gaussian_filter(mask.astype(float), .8)[..., None]; return img * m + out * (1 - m)
def garder(mask, n=60):
    l, k = nd.label(mask); return np.isin(l, 1 + np.where(nd.sum(mask, l, range(1, k + 1)) > n)[0]) if k else mask
# crème + écailles brunes à l'intérieur des plaques (les petits trous du masque sont gardés)
creme = fg & (lum > 128) & (r - b > 26) & (r - b < 100) & (r - g < 48)
teal = (g > r + 8); creme &= ~nd.binary_dilation(teal, iterations=3)
def plaques(m): m = garder(m, 300); m = nd.binary_closing(m, iterations=3); return garder(nd.binary_erosion(garder(m, 300), iterations=3), 120)
def feuille(nom, mask):
    out = np.zeros_like(A); med = np.median(A[mask], 0)
    for a, z in views: m = mask[:, a:z]; out[:, a:z] = fill(A[:, a:z], m, med) if m.sum() > 100 else med
    out[:, views[-1][1]:] = med; Image.fromarray(out.clip(0, 255).astype('uint8')).save(f'textures/{nom}.png'); print(nom, int(mask.sum()), med.astype(int))
feuille('creme', plaques(creme & (yy < 540)))
feuille('pieds', nd.binary_erosion(fg & (yy > 531) & (yy < 577) & (lum > 60) & (r - b > 18), iterations=1))
for nom, x0, y0, oeil in (('tete_face', 180, 600, (403, 741, 38, 40)), ('tete_profil', 630, 600, (672, 747, 26, 42))):
    s = np.s_[y0:y0 + 414, x0:x0 + 370]; F = A[s]; Y, X = yy[s], xx[s]
    m = fg[s] & (lum[s] > 105) & (r[s] - b[s] > 24) & (Y < 864); m = garder(m, 400); m = nd.binary_closing(m, iterations=4); m = nd.binary_erosion(m, iterations=3)
    m &= ((X - oeil[0]) / oeil[2]) ** 2 + ((Y - oeil[1]) / oeil[3]) ** 2 > 1; m = garder(m, 3000); med = np.median(F[m], 0); print(nom, int(m.sum()), med.astype(int), X[m].min(), X[m].max(), Y[m].min(), Y[m].max())
    Image.fromarray(fill(F, m, med, 8).clip(0, 255).astype('uint8')).resize((1110, 1242), Image.LANCZOS).save(f'textures/{nom}.png')
for n, (x, y) in dict(graphite=(211, 210), taupe=(154, 393), acier=(295, 205), cable=(328, 215), semelle=(130, 571), sarcelle=(240, 133), disque=(546, 50), manchette=(338, 275), doigt=(48, 380), doigt2=(1230, 950), cou=(210, 95)).items(): print(n, A[y - 2:y + 3, x - 2:x + 3].reshape(-1, 3).mean(0).astype(int))
