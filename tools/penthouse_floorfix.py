import json, base64, io, math, re, sys
import numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read(); m = re.search(r'^const D = (.*);\s*$', s, re.M); D = json.loads(m.group(1))
r = D['floor']['rect']; img = np.array(Image.open(io.BytesIO(base64.b64decode(D['floor']['img'].split(',', 1)[1]))).convert('RGB')).astype(np.float32)
H, W = img.shape[:2]; sx = W / (r['x1'] - r['x0']); sz = H / (r['z1'] - r['z0']); P = 1.2 * sx
px = lambda x, z: ((x - r['x0']) * sx, (z - r['z0']) * sz)
# 1. heal the old baked shadows in the living zone from the clean tile band north of it
x0, y0 = map(int, px(-4.45, -1.95)); x1, y1 = map(int, px(-1.0, 2.07)); by = int(px(0, -3.1)[1])
lum = img.mean(2); sat = img.max(2) - img.min(2)
ys, xs = np.mgrid[y0:y1, x0:x1]; sy = (by + np.mod(ys - by, P)).round().astype(int)
ref = img[sy, xs]; dark = (ref.mean(2) - lum[y0:y1, x0:x1] > 9) & (sat[y0:y1, x0:x1] < 22) & (ref.max(2) - ref.min(2) < 22)
dark = cv2.dilate(dark.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & (sat[y0:y1, x0:x1] < 30)
a = cv2.GaussianBlur(dark.astype(np.float32), (0, 0), 2)[..., None]
before = lum[y0:y1, x0:x1][dark].mean(); img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + ref * a
print('healed px', int(dark.sum()), 'lum', round(float(before), 1), '->', round(float(img[y0:y1, x0:x1].mean(2)[dark].mean()), 1))
# 2. bake the contact shadows of the new pieces, same strength as the old ones
sh = np.zeros((H, W), np.float32)
def foot(g, f, grow=.03):
    c, sn = math.cos(g['a']), math.sin(g['a']); pts = []
    for lx, lz in ((f['x0'] - grow, f['z0'] - grow), (f['x1'] + grow, f['z0'] - grow), (f['x1'] + grow, f['z1'] + grow), (f['x0'] - grow, f['z1'] + grow)):
        pts.append(px(g['x'] + lx * c + lz * sn, g['z'] - lx * sn + lz * c))
    cv2.fillPoly(sh, [np.array(pts, np.int32)], 1.0)
g5, g4 = D['rot'][5], D['rot'][4]
for f in g5['furn']: foot(g5, f)
for f in D['furn']:
    if f.get('soft'): foot({'x':0,'z':0,'a':0}, f)
for f in g4['furn']:
    if f['t'] in ('ctable', 'arm'): foot(g4, f, 0)
sh = cv2.GaussianBlur(sh, (0, 0), 5)[..., None]
img *= (1 - .5 * sh)
buf = io.BytesIO(); Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(buf, 'WEBP', quality=82, method=6)
D['floor']['img'] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
s = s[:m.start(1)] + json.dumps(D, separators=(',', ':')) + s[m.end(1):]; open(dst, 'w').write(s); print('ok', len(s))
