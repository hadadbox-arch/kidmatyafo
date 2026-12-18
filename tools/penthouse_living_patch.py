import re, json, sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60]); s = s.replace(old, new)
m = re.search(r'^const D = (.*);\s*$', s, re.M); D = json.loads(m.group(1))
# --- living room: one corner sofa, its three-seat wing running from the window into the room
st = [f for f in D['furn'] if f['t'] == 'sofa' and abs(f['x0'] + 3.15) < .05]; assert len(st) == 1; D['furn'].remove(st[0])
g5 = D['rot'][5]; assert [f['t'] for f in g5['furn']] == ['sofa']
g5['furn'] = [ {'x0':.09, 'x1':.84, 'z0':-3.7, 'z1':0, 't':'sofa', 'back':'W', 'nl':1, 'n':4, 'soft':1} ]
# the side seat follows the south glazing (square to the sheet), not the turned west window
D['furn'].append({'x0':-3.40, 'x1':-2.2, 'z0':1.31, 'z1':2.06, 't':'sofa', 'back':'S', 'nr':1, 'n':1, 'soft':1})
g4 = D['rot'][4]; assert [f['t'] for f in g4['furn']] == ['ctable', 'tvshelf', 'arm']
g4['furn'][0].update(x0=-.5, x1=.65, z0=-1.7, z1=-.7)
del g4['furn'][2]  # no armchair: the seating stays open towards the kitchen
b = g4['lights']; assert len(b) == 1 and b[0]['t'] == 'boom'; b[0].update(x=-1.4, z=-3.1, tx=.08, tz=-1.2)
s = s[:m.start(1)] + json.dumps(D, separators=(',', ':')) + s[m.end(1):]
# --- sofa: seat count can be given, cushions run to an armless end
rep("const n = Math.max(1, Math.round(w / .95)), aw = .2, cw = (w - aw * 2) / n, U = outdoor",
    "const aw = .2, aL = (q0 && q0.nl) ? 0 : aw, aR = (q0 && q0.nr) ? 0 : aw, n = (q0 && q0.n) || Math.max(1, Math.round(w / .95)), cw = (w - aL - aR) / n, U = outdoor")
rep("for (let i = 0; i < n; i++) { const x = -w / 2 + aw + cw * (i + .5);\n    rbox(cw - .015, .19, d - .26, x, y + .17, .11, C, o, .09);",
    "for (let i = 0; i < n; i++) { const x = -w / 2 + aL + cw * (i + .5);\n    rbox(cw - .015, .19, d - .26, x, y + .17, .11, C, o, .09);")
# --- arrow keys move the view (standing rule); in the walk view the keys keep walking
rep("const hint = document.getElementById('hint');", """function panKey(k) { if (EYE) return false; const d = { ArrowLeft:[-1, 0], ArrowRight:[1, 0], ArrowUp:[0, 1], ArrowDown:[0, -1] }[k]; if (!d) return false;
  const e = camera.matrixWorld.elements, rt = new THREE.Vector3(e[0], 0, e[2]).normalize(), up = new THREE.Vector3(e[4], 0, e[6]); if (up.lengthSq() < 1e-6) up.set(-e[8], 0, -e[10]); up.normalize();
  const st = 1.0, o = rt.multiplyScalar(-d[0] * st).add(up.multiplyScalar(-d[1] * st)); anim = null; controls.autoRotate = false; camera.position.add(o); controls.target.add(o); return true; }
window.addEventListener('keydown', ev => { if (panKey(ev.key)) ev.preventDefault(); });
window.addEventListener('message', ev => { if (ev.data && ev.data.panKey) panKey(ev.data.panKey); });
const hint = document.getElementById('hint');""")


# --- soft sofa: deep plump cushions with a pillow-top crown, fat rounded arms, no loose pillows
rep("function sofa(w, d, o, outdoor, q0) {", """const PUFF = new THREE.SphereGeometry(1, 22, 14);
function puff(rx, ry, rz, x, y, z, mat, o) { const m = new THREE.Mesh(PUFF, mat); m.scale.set(rx, ry, rz); m.position.set(x, y, z); return add(m, o); }
function softSofa(w, d, o, q) { const aw = .24, aL = q.nl ? 0 : aw, aR = q.nr ? 0 : aw, n = q.n || Math.max(1, Math.round((w - aL - aR) / .85)), cw = (w - aL - aR) / n, U = M.sofa, C = M.sofa2, y = .05, sd = d - .2;
  rbox(w - .03, .15, d - .03, 0, y, 0, U, o, .07); rbox(w, .47, .17, 0, y, -d / 2 + .085, U, o, .08);
  [[aL, -1], [aR, 1]].forEach(a => { if (!a[0]) return; const x = a[1] * (w / 2 - aw / 2); rbox(aw, .43, d, x, y, 0, U, o, .115); puff(aw * .47, .06, d * .44, x, y + .42, 0, U, o); });
  for (let i = 0; i < n; i++) { const x = -w / 2 + aL + cw * (i + .5);
    rbox(cw - .012, .22, sd, x, y + .13, .1, C, o, .105); puff(cw * .47, .075, sd * .47, x, y + .315, .1, C, o);
    const b = rbox(cw - .02, .44, .3, x, y + .25, -d / 2 + .27, C, o, .145); b.rotation.x = -.16; puff(cw * .49, .22, .15, x, y + .48, -d / 2 + .285, C, o).rotation.x = -.16; } }
function sofa(w, d, o, outdoor, q0) { if (q0 && q0.soft) return softSofa(w, d, o, q0);""")
# --- contact shadows along the walls (depth pass from the Hadad build)
rep("\n// ---------- labels", """
// contact shadows: a soft dark gradient where walls meet the floor (reads as depth, costs nothing)
(() => { const pin = (x, z, P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > z) !== (b[1] > z) && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  const flat = [D.interior].concat(D.terraces.map(t => t.o || t)), level = (x, z) => flat.some(P => pin(x, z, P)) ? 0 : null;
  const gtex = (() => { const c = document.createElement('canvas'); c.width = 4; c.height = 64; const g = c.getContext('2d'); for (let i = 0; i < 64; i++) { g.fillStyle = 'rgba(46,36,26,' + Math.pow(i / 63, 2.2).toFixed(3) + ')'; g.fillRect(0, i, 4, 1); } return new THREE.CanvasTexture(c); })();
  const B = { pos:[], uv:[] };
  const quad = (y, a, b, c, d, va, vb, vc, vd) => { [a, b, c, a, c, d].forEach(p => B.pos.push(p[0], y, p[1])); [va, vb, vc, va, vc, vd].forEach(v => B.uv.push(.5, v)); };
  const ring = (P, W, hole) => { const n = P.length; let A = 0; for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n]; A += a[0] * b[1] - b[0] * a[1]; } const s = (A > 0 ? 1 : -1) * (hole ? -1 : 1);
    const N = P.map((a, i) => { const b = P[(i + 1) % n], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1; return [dz / l * s, -dx / l * s, l, dx / l, dz / l]; });
    for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n], q = N[i]; if (q[2] < .08) continue;
      const y = level((a[0] + b[0]) / 2 + q[0] * W * .5, (a[1] + b[1]) / 2 + q[1] * W * .5); if (y === null) continue;
      quad(y + .006, a, b, [b[0] + q[0] * W, b[1] + q[1] * W], [a[0] + q[0] * W, a[1] + q[1] * W], 0, 0, 1, 1);
      const p = N[(i + n - 1) % n]; if (p[2] >= .08 && (p[3] * q[4] - p[4] * q[3]) * s > .2) quad(y + .006, a, [a[0] + p[0] * W, a[1] + p[1] * W], [a[0] + (p[0] + q[0]) * W, a[1] + (p[1] + q[1]) * W], [a[0] + q[0] * W, a[1] + q[1] * W], 0, 1, 1, 1); } };
  D.walls.forEach(w => { ring(w.o, .3, false); (w.h || []).forEach(h => ring(h, .3, true)); });
  if (B.pos.length) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(B.pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(B.uv, 2));
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map:gtex, transparent:true, opacity:.3, depthWrite:false, side:THREE.DoubleSide, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-2 })); m.renderOrder = 1; L0.add(m); } })();

// ---------- labels""")
open(dst, 'w').write(s); print('ok', len(s))
