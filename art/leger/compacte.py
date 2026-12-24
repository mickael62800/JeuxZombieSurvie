"""Réécrit un .glb avec des sommets compacts (KHR_mesh_quantization) : normales sur 8 bits, UV sur 16 bits, poids et os sur 8 bits.
python art/leger/compacte.py entrée.glb sortie.glb"""
import json, struct, sys, os
import numpy as np
src, dst = sys.argv[1:3]; b = open(src, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); data = b[28 + n:]
TY = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def lire(i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = NC[a['type']]; t = np.dtype(TY[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); pas = v.get('byteStride', c * t.itemsize)
    return np.ndarray((a['count'], c), t, data, o, (pas, t.itemsize)).copy()
vues, blob, neuf = [], bytearray(), {}
def poser(octets, cible=None, pas=None):
    while len(blob) % 4: blob.append(0)
    v = {'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(octets)}
    if cible: v['target'] = cible
    if pas: v['byteStride'] = pas
    blob.extend(octets); vues.append(v); return len(vues) - 1
sommets, indices = {}, set()
for m in j['meshes']:
    for p in m['primitives']:
        for k in [k for k in p['attributes'] if k.startswith('COLOR')]:             # masques d’atelier : inutiles au jeu, sauf une vraie teinte
            c = lire(p['attributes'][k]).astype('f8'); c = c / {'u': np.iinfo(lire(p['attributes'][k]).dtype).max if lire(p['attributes'][k]).dtype.kind == 'u' else 1}.get(lire(p['attributes'][k]).dtype.kind, 1)
            print(k, 'min', c.min(0).round(3), 'max', c.max(0).round(3))
            if k != 'COLOR_0' or c.min() > .995: p['attributes'].pop(k)
        for k, i in p['attributes'].items(): sommets[i] = k
        indices.add(p['indices'])
# accesseurs encore utilisés, renumérotés à la fin
utiles = sorted(set(sommets) | indices | {x[k] for a in j.get('animations', []) for x in a['samplers'] for k in ('input', 'output')} | {x['inverseBindMatrices'] for x in j.get('skins', [])})
for i in utiles:
    a = j['accessors'][i]; d = lire(i); k = sommets.get(i, ''); a.pop('byteOffset', None); norme = False
    if k == 'NORMAL': d = np.concatenate([np.clip(np.round(d * 127), -127, 127).astype('i1'), np.zeros((len(d), 1), 'i1')], 1); a['componentType'] = 5120; norme = True
    elif k == 'TANGENT': d = np.clip(np.round(d * 127), -127, 127).astype('i1'); a['componentType'] = 5120; norme = True
    elif k.startswith('TEXCOORD') and d.dtype.kind == 'f' and d.min() >= 0 and d.max() <= 1: d = np.round(d * 65535).astype('<u2'); a['componentType'] = 5123; norme = True
    elif k.startswith('WEIGHTS'):
        d = d.astype('f8'); d = d / d.sum(1, keepdims=True) * 255 if d.dtype.kind == 'f' else d; q = np.round(d).astype(int); q[np.arange(len(q)), q.argmax(1)] += 255 - q.sum(1); d = q.astype('u1'); a['componentType'] = 5121; norme = True
    elif k.startswith('JOINTS') and d.max() < 256: d = d.astype('u1'); a['componentType'] = 5121
    elif i in indices and d.max() < 65535: d = d.astype('<u2'); a['componentType'] = 5123
    if norme: a['normalized'] = True; a.pop('min', None); a.pop('max', None)
    a['bufferView'] = poser(d.tobytes(), 34962 if k else 34963 if i in indices else None, d.shape[1] * d.dtype.itemsize if k else None)
for i in j.get('images', []): v = j['bufferViews'][i['bufferView']]; i['bufferView'] = poser(data[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])
rang = {i: k for k, i in enumerate(utiles)}; j['accessors'] = [j['accessors'][i] for i in utiles]
for m in j['meshes']:
    for p in m['primitives']: p['attributes'] = {k: rang[i] for k, i in p['attributes'].items()}; p['indices'] = rang[p['indices']]
for a in j.get('animations', []):
    for x in a['samplers']: x['input'], x['output'] = rang[x['input']], rang[x['output']]
for x in j.get('skins', []): x['inverseBindMatrices'] = rang[x['inverseBindMatrices']]
j['bufferViews'] = vues
while len(blob) % 4: blob.append(0)
j['buffers'] = [{'byteLength': len(blob)}]
for k in ('extensionsUsed', 'extensionsRequired'): j[k] = sorted(set(j.get(k, [])) | {'KHR_mesh_quantization'})
t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' ' * (-len(t) % 4)
open(dst, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(blob)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
print(os.path.basename(dst), len(b) // 1024, '->', os.path.getsize(dst) // 1024, 'Ko', 'sommets', sum(j['accessors'][p['attributes']['POSITION']]['count'] for m in j['meshes'] for p in m['primitives']), sorted(set(sommets.values())))
