"""Inside walk ("eye level") for a built 3D plan page, same behaviour as the Upper House (ddd-fyi tools/peloponnese/build_site.py).
usage: walk_patch.py page.html "<button label>" "<back label>" px,py,pz tx,ty,tz
Adds a full-width button under the view buttons; pressing it puts the camera at eye height inside the apartment with
full-height walls and a ceiling, drag to look around, on-screen pad / arrow keys / wheel to walk. No collisions."""
import sys
f, label, back, pos, tgt = sys.argv[1:6]
T = open(f).read()
def rep(a, b):
    global T
    assert T.count(a) == 1, (T.count(a), a[:70])
    T = T.replace(a, b)
assert 'walkEl' not in T, 'already patched'
# the view itself
i = T.index('const VIEWS = ['); j = T.index('\n];', i)
assert T[:j].rstrip().endswith(',')
T = T[:j] + "\n  { id:'eye', t:'%s', pos:[%s], tgt:[%s], eye:true }," % (label, pos, tgt) + T[j:]
if "const fv = frameView(v), tgt = fv.tgt, pos = fv.pos;" in T:
    rep("const fv = frameView(v), tgt = fv.tgt, pos = fv.pos;", "const fv = v.eye ? { tgt:new THREE.Vector3(...v.tgt), pos:new THREE.Vector3(...v.pos) } : frameView(v), tgt = fv.tgt, pos = fv.pos;")
else:
    rep("pos = fv ? fv.pos : new THREE.Vector3(...v.pos).sub(tgt).multiplyScalar(fit()).add(tgt);", "pos = fv ? fv.pos : new THREE.Vector3(...v.pos).sub(tgt).multiplyScalar(v.eye ? 1 : fit()).add(tgt);")
# ceiling over the interior, only in the inside view
rep("slab(D.interior, null, D.floor, .3, L0);", "slab(D.interior, null, D.floor, .3, L0); { const cm = new THREE.MeshBasicMaterial({ color:0xE9E5DC, side:THREE.DoubleSide }); extrude(shapeOf(D.interior), .06, [cm, cm], FULL - .01, UP, false); }")
# pieces that the dollhouse cuts at 1.5 m get their upper part while standing inside: wall claddings, doors with a lintel, curtains, tall joinery, glazing of turned groups
rep("function glazing(r, y0, y1, group) {", """const CUTBARS = [];
function topUp(list, G) { list.forEach(f => { if (f.x0 === undefined) return; const cx = (f.x0 + f.x1) / 2, cz = (f.z0 + f.z1) / 2, w0 = f.x1 - f.x0, d0 = f.z1 - f.z0, ax = w0 > d0, H = FULL - .02;
  const doorTop = (mat, y0) => { box(f, y0, 2.1 - y0, mat, G, false); box({ x0:f.x0 - (ax ? 0 : .05), x1:f.x1 + (ax ? 0 : .05), z0:f.z0 - (ax ? .05 : 0), z1:f.z1 + (ax ? .05 : 0) }, 2.1, H - 2.1, M.wall, G, false); };
  if (f.t === 'panel') { if (f.m === 'grey') return doorTop(std('#8B8E90', { roughness:.55, metalness:.25 }), 1.497); const cc = f.m === 'conc'; if (cc && !M.conc) return; box(f, 1.497, H - 1.497, cc ? M.conc : M.oak, G, false);
    if (cc) { for (let y = 1.5; y < H - .02; y += .1) lbox(w0 + .003, .005, d0 + .003, cx, y, cz, M.concJ, G, false); } else { const len = ax ? w0 : d0, st = f.s || .6, hh = H - 1.497, ym = 1.497 + hh / 2; for (let q = st; q < len - .08; q += st) ax ? lbox(.008, hh, d0 + .004, f.x0 + q, ym, cz, M.ashJ, G, false) : lbox(w0 + .004, hh, .008, cx, ym, f.z0 + q, M.ashJ, G, false); } }
  else if (f.t === 'door' || f.t === 'doorw' || f.t === 'door2') doorTop(M.doorW, 1.44);
  else if (f.t === 'curtain') box(ax ? { x0:f.x0, x1:f.x1, z0:cz - .03, z1:cz + .03 } : { x0:cx - .03, x1:cx + .03, z0:f.z0, z1:f.z1 }, 1.44, H - 1.5, M.curtain, G, false);
  else if (f.t === 'tall' || f.t === 'ktall') box(f, 1.42, 2.4 - 1.42, M.walnut, G, false);
}); }
function glazing(r, y0, y1, group) {""")
rep("box(e2, y1, .05, M.frame, group, false); if (y0 < .01)", "{ const cb = box(e2, y1, .05, M.frame, group, false); if (y1 < FULL - .5) CUTBARS.push(cb); } if (y0 < .01)")
rep("furnish(D.furn, L0);", "furnish(D.furn, L0); topUp(D.furn, UP);")
if "furnish(q.furn || [], G);" in T:
    rep("furnish(q.furn || [], G);", "furnish(q.furn || [], G); { const GU = new THREE.Group(); GU.position.copy(G.position); GU.rotation.y = q.a; UP.add(GU); (q.glass || []).forEach(r => glazing(r, CUT + .04, FULL - .04, GU)); topUp(q.furn || [], GU); }")
# eye mode: full-height walls, normal lens, look around by dragging
rep("controls.autoRotate = false;\n  [...chips.children]",
    "controls.autoRotate = false;\n  EYE = !!v.eye; walkEl.style.display = EYE ? 'flex' : 'none'; chips.style.display = EYE ? 'none' : ''; document.documentElement.classList.toggle('eye', EYE); controls.enableZoom = !EYE; document.getElementById('walkH').textContent = '1.60 m'; UP.visible = EYE; CUTBARS.forEach(m => { m.visible = !EYE; }); UP.position.y = -.012; camera.fov = EYE ? (stage.clientWidth < stage.clientHeight ? 80 : 62) : 20; camera.near = EYE ? .08 : 6; camera.updateProjectionMatrix(); controls.minDistance = EYE ? .3 : 10; controls.maxDistance = EYE ? 1.2 : 330; controls.maxPolarAngle = Math.PI * (EYE ? .58 : .45); controls.minPolarAngle = EYE ? Math.PI * .32 : 0; controls.rotateSpeed = EYE ? -.35 : 1;\n  [...chips.children]")
a = "if (v.roof || v.hl) b.className = 'roof';" if "if (v.roof || v.hl) b.className = 'roof';" in T else "if (v.roof) b.className = 'roof';"
rep(a, a + " if (v.eye) b.className = 'wide';")
rep("const chips = document.getElementById('chips'); let anim = null;", """const chips = document.getElementById('chips'); let anim = null, EYE = false;
const walkEl = document.createElement('div'); walkEl.id = 'walk';
walkEl.innerHTML = '<button class="x" data-x="1">&#8249; %s</button><span class="sp"></span><button data-k="d" aria-label="Lower">&minus;</button><span id="walkH"></span><button data-k="u" aria-label="Higher">+</button><span class="sp"></span><button data-k="l" aria-label="Left">&#9664;</button><button data-k="f" aria-label="Forward">&#9650;</button><button data-k="b" aria-label="Back">&#9660;</button><button data-k="r" aria-label="Right">&#9654;</button>';
{ const nv = document.querySelector('nav'); nv.insertBefore(walkEl, nv.querySelector('.note')); }
walkEl.addEventListener('click', ev => { if (ev.target.dataset && ev.target.dataset.x) go(VIEWS[0]); });
function walk(k, st) { const dir = new THREE.Vector3().subVectors(controls.target, camera.position); dir.y = 0; if (dir.lengthSq() < 1e-8) return; dir.normalize(); const o = new THREE.Vector3();
  if (k === 'f') o.copy(dir).multiplyScalar(st); else if (k === 'b') o.copy(dir).multiplyScalar(-st); else if (k === 'l') o.set(dir.z, 0, -dir.x).multiplyScalar(st); else if (k === 'r') o.set(-dir.z, 0, dir.x).multiplyScalar(st);
  else { const ny = Math.min(2.6, Math.max(.6, camera.position.y + (k === 'u' ? 1 : -1) * st * .35)); o.y = ny - camera.position.y; }
  anim = null; camera.position.add(o); controls.target.add(o); document.getElementById('walkH').textContent = camera.position.y.toFixed(2) + ' m'; }
let walkT = null; const walkStop = () => { clearInterval(walkT); walkT = null; };
walkEl.addEventListener('pointerdown', ev => { const k = ev.target.dataset && ev.target.dataset.k; if (!k) return; ev.preventDefault(); walkStop(); walk(k, .14); walkT = setInterval(() => walk(k, .14), 60); });
['pointerup', 'pointercancel', 'blur'].forEach(n => window.addEventListener(n, walkStop)); walkEl.addEventListener('pointerleave', walkStop); walkEl.addEventListener('contextmenu', ev => ev.preventDefault());
renderer.domElement.addEventListener('wheel', ev => { if (EYE) { walk(ev.deltaY < 0 ? 'f' : 'b', .3); ev.preventDefault(); } }, { passive:false });
window.addEventListener('keydown', ev => { if (!EYE) return; const wk = { ArrowUp:'f', w:'f', W:'f', ArrowDown:'b', s:'b', S:'b', ArrowLeft:'l', a:'l', A:'l', ArrowRight:'r', d:'r', D:'r', PageUp:'u', e:'u', E:'u', PageDown:'d', q:'d', Q:'d' }[ev.key]; if (wk) { walk(wk, .25); ev.preventDefault(); } });""" % back)
rep("  button.roof { border:3px solid", "  .chips button.wide { grid-column:1 / -1; padding:8px 4px; }\n  #walk { display:none; align-items:center; flex-wrap:wrap; gap:5px; padding:6px 2px 8px; user-select:none; -webkit-user-select:none; direction:ltr; }\n  #walk button { width:34px; height:34px; padding:0; font-size:13px; letter-spacing:0; touch-action:none; -webkit-tap-highlight-color:transparent; flex:none; }\n  #walk button:active { background:var(--ink); color:var(--bg); }\n  #walk button.x { width:auto; padding:0 10px; font-size:10px; letter-spacing:.1em; }\n  #walk .sp { flex:1; }\n  @media (max-width:360px) { #walk { gap:3px; } #walk button { width:29px; height:32px; } #walk button.x { padding:0 6px; } #walkH { display:none; } }
  #walkH { font-size:10px; letter-spacing:.06em; min-width:44px; text-align:center; font-variant-numeric:tabular-nums; }\n  html.eye .lab, html.eye .dimlab { display:none !important; }\n  button.roof { border:3px solid")
open(f, 'w').write(T); print('ok', f)
