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
views = [(0, 400), (400, 610), (610, 980)]          # face, profil gauche, dos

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

coat = (b > r + 2) & (g > r + 3) & (lum > 26) & (lum < 125)
save('manteau', nd.binary_erosion(fg & coat & (yy > 118) & (yy < 452)))
save('pantalon', nd.binary_erosion(fg & (yy > 270) & (yy < 519) & (lum < 100) & (lum > 30) & (r - b > 6) & (r - b < 34) & (r >= g)))
save('bottes', fg & (yy > 540) & (yy < 617))
save('bandeau', nd.binary_erosion(fg & (yy > 24) & (yy < 112) & (r - g > 38) & (b > g - 12) & (lum > 95)))
save('toile', nd.binary_erosion(fg & (yy > 282) & (yy < 376) & (((xx > 90) & (xx < 156)) | ((xx > 850) & (xx < 910))) & (lum > 95) & (r - g < 45) & (r - b > 26)))

# Visage : gros plan de face, mèches retirées puis comblées par diffusion.
OX, OY = 333, 610
F = A[OY:OY + 414, OX:OX + 370]; h, w, _ = F.shape
poly = [(502,740),(533,740),(550,757),(562,772),(572,790),(574,832),(569,850),(558,866),(544,879),(518,888),(491,880),(475,866),(465,848),(460,830),(463,808),(463,782),(476,768),(484,752)]
im = Image.new('L', (w * 2, h * 2)); ImageDraw.Draw(im).polygon([((x - OX) * 2, (y - OY) * 2) for x, y in poly], fill=255)
m = np.asarray(im.resize((w, h))) > 200; Y_ = np.mgrid[:h, :w][0] + OY
m &= ~nd.binary_dilation((F.mean(2) < 100) & (Y_ < 768), iterations=2)
skin = np.array([178., 118, 82]); out = fill(F, m, 1, skin)
for _ in range(60):                                  # équation de Laplace hors du masque
    s = np.stack([nd.uniform_filter(out[..., c], 5) for c in range(3)], -1); out = np.where(m[..., None], F, s)
out = np.where(m[..., None], out, np.maximum(out, skin * .9))
k = nd.gaussian_filter(m.astype(float), 1.5)[..., None]; out = out * k + np.stack([nd.gaussian_filter(out[..., c], 3) for c in range(3)], -1) * (1 - k)
Image.fromarray(out.clip(0, 255).astype('uint8')).resize((w * 3, h * 3), Image.LANCZOS).save('textures/face.png')
