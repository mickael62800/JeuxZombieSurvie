"""Prépare, à partir de reference.png, une planche nettoyée par matière (le reste est comblé par la couleur voisine)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
A = np.asarray(Image.open('reference.png').convert('RGB')).astype(float)
H, W, _ = A.shape
r, g, b = A[..., 0], A[..., 1], A[..., 2]; lum = A.mean(2)
yy, xx = np.mgrid[:H, :W]
bg = np.abs(A - 205).sum(2) < 45
fg = nd.binary_erosion(~bg, iterations=2)
views = [(0, 440), (440, 665), (665, 1040)]          # face, profil gauche, dos

def fill(img, mask, soft=2.5, med=None):
    out = img.copy()
    idx = nd.distance_transform_edt(~mask, return_distances=False, return_indices=True)
    out = img[idx[0], idx[1]]
    if med is not None:                               # au loin, retour à la couleur moyenne
        far = 1 - np.exp(-nd.distance_transform_edt(~mask) / 9)[..., None]; out = out * (1 - far) + med * far
    blur = np.stack([nd.gaussian_filter(out[..., c], soft) for c in range(3)], -1)
    k = nd.gaussian_filter((~mask).astype(float), 1.2)[..., None].clip(0, 1)
    return out * (1 - k) + blur * k

def save(name, mask, small=40):
    lab, n = nd.label(mask)
    if n: mask = np.isin(lab, 1 + np.where(nd.sum(mask, lab, range(1, n + 1)) > small)[0])
    out = np.zeros_like(A); med = np.median(A[mask], 0)
    for x0, x1 in views:                              # chaque vue est comblée séparément
        m = mask[:, x0:x1]
        out[:, x0:x1] = fill(A[:, x0:x1], m, med=med) if m.sum() > 200 else med
    Image.fromarray(out.clip(0, 255).astype('uint8')).save(f'textures/{name}.png'); print(name, int(mask.sum()), med.astype(int))

up = yy < 352
olive = (r - g < 19) & (g - b > 11) & (g - b > r - g + 1) & (lum > 34) & (lum < 125)
save('jacket', nd.binary_erosion(fg & up & olive & (yy > 125)))
save('scarf', nd.binary_erosion(fg & (yy > 95) & (yy < 270) & (r - g > 28) & (b >= g - 8) & (lum < 130)))
save('hair', nd.binary_opening(fg & (yy < 122) & (lum < 92) & (r - g > 6) & (r - g < 30) & ~((b >= g - 3) & (r - g > 28)), iterations=1))
save('trousers', nd.binary_erosion(fg & (yy > 340) & (yy < 522) & (lum < 84) & (r - b < 34) & (r - b > 6)))
save('boots', fg & (yy > 517) & (yy < 606))
leather = (r - g > 9) & (r - g < 48) & (g - b > 3) & (lum < 118)
save('leather', nd.binary_erosion(fg & leather & (yy > 180) & (yy < 286) & (((xx > 790) & (xx < 912)) | ((xx > 566) & (xx < 640)))))
save('blanket', nd.binary_erosion(fg & (yy > 134) & (yy < 188) & (xx > 775) & (xx < 930) & (lum > 72) & (r - b < 60)))

# Visage : gros plan de face, mèches retirées puis comblées par diffusion.
F = A[610:1024, 350:720]; h, w, _ = F.shape
poly = [(330,240),(420,238),(450,268),(476,303),(494,322),(492,420),(478,462),(454,500),(420,532),(372,545),(322,536),(290,508),(264,470),(256,420),(258,336),(266,322),(290,306),(312,276)]
im = Image.new('L', (w * 2, h * 2)); ImageDraw.Draw(im).polygon(poly, fill=255)
m = np.asarray(im.resize((w, h))) > 200
m &= ~((F.mean(2) < 95) & ((np.mgrid[:h, :w][0] < 150)))
out = fill(F, m, 1, np.array([192., 122, 82]))
for _ in range(60):                                  # équation de Laplace hors du masque
    s = np.stack([nd.uniform_filter(out[..., c], 5) for c in range(3)], -1); out = np.where(m[..., None], F, s)
k = nd.gaussian_filter(m.astype(float), 1.5)[..., None]; out = out * k + np.stack([nd.gaussian_filter(out[..., c], 3) for c in range(3)], -1) * (1 - k)
Image.fromarray(out.clip(0, 255).astype('uint8')).resize((w * 3, h * 3), Image.LANCZOS).save('textures/face.png')
print('visage', w, h, 'peau', np.median(F[150:220, 130:240].reshape(-1, 3), 0))
