"""Prépare, à partir de reference.png, une planche nettoyée par matière (le reste est comblé par la couleur voisine)."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
A = np.asarray(Image.open('reference.png').convert('RGB')).astype(float); H, W, _ = A.shape
r, g, b = A[..., 0], A[..., 1], A[..., 2]; lum = A.mean(2); yy, xx = np.mgrid[:H, :W]
fg = nd.binary_erosion(np.abs(A - 209).sum(2) > 60, iterations=2)
views = [(0, 395), (395, 640), (640, 1030)]                          # face, profil gauche, dos
def fill(img, mask, soft=2.5, med=None):
    i = nd.distance_transform_edt(~mask, return_distances=False, return_indices=True); out = img[i[0], i[1]]
    if med is not None: far = 1 - np.exp(-nd.distance_transform_edt(~mask) / 9)[..., None]; out = out * (1 - far) + med * far
    blur = np.stack([nd.gaussian_filter(out[..., c], soft) for c in range(3)], -1); k = nd.gaussian_filter((~mask).astype(float), 1.2)[..., None].clip(0, 1); return out * (1 - k) + blur * k
def boucher(mask, aire):                                             # garde les accrocs entourés de tissu
    lab, n = nd.label(nd.binary_fill_holes(mask) & ~mask); s = nd.sum(np.ones_like(mask), lab, range(1, n + 1)); return mask | np.isin(lab, 1 + np.where(np.asarray(s) < aire)[0])
def save(name, mask, small=60, aire=0):
    if aire: mask = boucher(nd.binary_closing(mask, iterations=2), aire)
    lab, n = nd.label(mask); mask = np.isin(lab, 1 + np.where(nd.sum(mask, lab, range(1, n + 1)) > small)[0]); out = np.zeros_like(A); med = np.median(A[mask], 0)
    for x0, x1 in views: m = mask[:, x0:x1]; out[:, x0:x1] = fill(A[:, x0:x1], m, med=med) if m.sum() > 200 else med
    Image.fromarray(out.clip(0, 255).astype('uint8')).save(f'textures/{name}.png'); print(name, int(mask.sum()), med.astype(int))
def zone(*polys):
    im = Image.new('L', (W, H))
    for p in polys: ImageDraw.Draw(im).polygon(p, fill=255)
    return np.asarray(im) > 0
save('gilet', nd.binary_erosion(fg & (yy > 88) & (yy < 262) & (r - b > 62) & (r - g > 18) & (g - b > 34) & (g - b > .8 * (r - g)) & ~zone([(20, 175), (112, 175), (117, 262), (20, 262)], [(270, 175), (360, 175), (360, 262), (263, 262)], [(486, 168), (560, 168), (560, 262), (505, 262)], [(640, 175), (764, 175), (764, 262), (640, 262)], [(914, 175), (1030, 175), (1030, 262), (912, 262)], [(160, 60), (225, 60), (225, 125), (160, 125)])), aire=700)
save('chemise', nd.binary_erosion(fg & zone([(176, 128), (218, 128), (214, 180), (222, 250), (176, 250)], [(92, 122), (114, 132), (114, 180), (76, 162)], [(272, 122), (292, 122), (306, 165), (266, 180)], [(495, 128), (545, 120), (563, 140), (561, 160), (530, 158), (492, 168)], [(722, 130), (742, 122), (764, 160), (764, 180), (724, 166)], [(916, 130), (936, 122), (956, 166), (914, 182)]) & (lum > 60)), aire=500)
save('pantalon', nd.binary_erosion(fg & (yy > 288) & (yy < 510) & (lum < 108) & (r - b < 34)), aire=1300)
save('bottes', fg & (yy > 514) & (yy < 612) & (lum < 190))
save('cuir', nd.binary_erosion(fg & (yy > 262) & (yy < 334) & (r - b > 26) & (lum < 120) & ((xx < 158) | (xx > 244)) & (xx < 395)))
# visage : gros plan de face, mèches retirées puis comblées par diffusion
OX, OY = 352, 610; F = A[OY:OY + 414, OX:OX + 370]; h, w, _ = F.shape; P = lambda x, y: ((420 + x / 3 - OX) * 2, (625 + y / 3 - OY) * 2)
poly = [(200, 286), (326, 276), (362, 280), (380, 276), (500, 282), (522, 300), (534, 440), (538, 555), (505, 612), (440, 660), (372, 680), (300, 670), (232, 632), (172, 555), (170, 440), (182, 310)]
im = Image.new('L', (w * 2, h * 2)); ImageDraw.Draw(im).polygon([P(*p) for p in poly], fill=255); m = np.asarray(im.resize((w, h))) > 200
skin = np.array([205., 146, 102]); out = fill(F, m, 1, skin)
for _ in range(60): s = np.stack([nd.uniform_filter(out[..., c], 5) for c in range(3)], -1); out = np.where(m[..., None], F, s)
k = nd.gaussian_filter(m.astype(float), 1.5)[..., None]; out = out * k + np.stack([nd.gaussian_filter(out[..., c], 3) for c in range(3)], -1) * (1 - k)
Image.fromarray(out.clip(0, 255).astype('uint8')).resize((w * 3, h * 3), Image.LANCZOS).save('textures/face.png')
q = lambda x0, y0, x1, y1: np.median(A[y0:y1, x0:x1].reshape(-1, 3), 0).astype(int)
for n, z in dict(peau_bras=(85, 200, 105, 225), peau_front=(520, 700, 550, 715), barbe=(500, 822, 520, 835), bande=(30, 275, 60, 290), laine=(140, 85, 160, 110), cheveux=(500, 665, 580, 680), sangle=(146, 143, 180, 154), ceinture=(160, 266, 178, 280), boucle=(183, 258, 214, 262), sacoche=(105, 300, 150, 325), semelle=(75, 600, 140, 612), lacet=(100, 540, 130, 552), bois=(1435, 120, 1475, 180), bois_bas=(1445, 340, 1465, 400), epaule=(95, 118, 108, 126)).items(): print(n, q(*z))
B = np.abs(A - 209).sum(2) > 60
for y in (64, 66, 70, 80, 100, 150, 200, 250, 300, 350, 400, 412, 420, 480, 540, 562, 566, 572, 580, 590, 596): xs = np.where(B[y, 1400:1510])[0]; print('batte', y, xs.min() + 1400, xs.max() + 1400, end=' | ') if len(xs) else None
