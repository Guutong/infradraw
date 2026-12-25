(() => {
const main = document.querySelector('main'), svg = document.getElementById('wires');
const byId = {}; document.querySelectorAll('[data-id]').forEach(e => byId[e.dataset.id] = e);
const rect = e => { const r = e.getBoundingClientRect(), m = main.getBoundingClientRect();
  return {x1: Math.round(r.left - m.left), y1: Math.round(r.top - m.top), x2: Math.round(r.right - m.left), y2: Math.round(r.bottom - m.top)}; };
const cx = r => Math.round((r.x1 + r.x2) / 2), cy = r => Math.round((r.y1 + r.y2) / 2);
const warnings = [];

// align: put the listed nodes on one horizontal line by pushing the higher ones down
for (const group of DATA.align) {
  const els = group.map(i => byId[i]).filter(Boolean);
  // pin first: a centred box moves again each time its neighbour grows
  for (const el of els) for (const other of els) {
    let top = el; while (top.parentElement && !top.parentElement.contains(other)) top = top.parentElement;
    if (el !== other && top.parentElement.classList.contains('row')) top.style.alignSelf = 'flex-start';
  }
  for (let pass = 0; pass < 5; pass++) {
    const low = els.reduce((a, b) => cy(rect(b)) > cy(rect(a)) ? b : a, els[0]);
    for (const el of els) {
      const diff = cy(rect(low)) - cy(rect(el));
      if (diff < 1) continue;
      let pick = null, top = el;
      for (let p = el; p.parentElement && !p.contains(low); p = p.parentElement) {
        top = p; if (p.parentElement.classList.contains('col') && !p.parentElement.contains(low)) pick = p;
      }
      const t = pick || top;
      t.style.marginTop = (parseFloat(t.style.marginTop) || 0) + diff + 'px';
    }
  }
  if (els.length) { const ys = els.map(e => cy(rect(e)));
    if (Math.max(...ys) - Math.min(...ys) > 1) warnings.push('could not align: ' + group.join(', ')); }
}

const cards = [...document.querySelectorAll('.card')], zones = [...document.querySelectorAll('.zone')];
const solid = [...cards.map(e => ({el: e, r: rect(e), pad: 8})), ...zones.map(z => ({el: z.firstChild, r: rect(z.firstChild), pad: 2}))];
const W = Math.ceil(main.getBoundingClientRect().width), H = Math.ceil(main.getBoundingClientRect().height);
const top0 = rect(document.getElementById('root')).y1 - 12, STUB = 16;
const inside = (x, y, r, p) => x > r.x1 - p && x < r.x2 + p && y > r.y1 - p && y < r.y2 + p;

const X = new Set(), Y = new Set();
for (const e of [...cards, ...zones]) { const r = rect(e);
  for (const d of [STUB, 28]) { X.add(r.x1 - d); X.add(r.x2 + d); Y.add(r.y1 - d); Y.add(r.y2 + d); }
  X.add(cx(r)); Y.add(cy(r)); }
const xs = [...X].filter(v => v > 8 && v < W - 8).sort((a, b) => a - b), ys = [...Y].filter(v => v > top0 && v < H - 8).sort((a, b) => a - b);
const xi = new Map(xs.map((v, i) => [v, i])), yi = new Map(ys.map((v, i) => [v, i]));
const DX = [1, 0, -1, 0], DY = [0, 1, 0, -1];   // right, down, left, up
const done = [];                                // routed edges: {edge, pts}

function ports(id, other) {
  const el = byId[id], r = rect(el), zone = el.classList.contains('zone'), o = rect(byId[other]), out = [];
  const span = (lo, hi, mid, lines, want) => {
    const c = new Map([[mid, 0]]);
    for (const v of lines) if (v > lo + 14 && v < hi - 14) c.set(v, zone ? (v === want ? 0 : 12) : (v === want ? 14 : 40 + Math.abs(v - mid)));
    return c;
  };
  for (const [y, c] of span(r.y1, r.y2, cy(r), ys, cy(o))) if (yi.has(y)) out.push({x: r.x2, y, d: 0, c}, {x: r.x1, y, d: 2, c});
  for (const [x, c] of span(r.x1, r.x2, cx(r), xs, cx(o))) if (xi.has(x)) out.push({x, y: r.y2, d: 1, c}, {x, y: r.y1, d: 3, c});
  return out.map(p => ({...p, sx: p.x + DX[p.d] * STUB, sy: p.y + DY[p.d] * STUB})).filter(p => xi.has(p.sx) && yi.has(p.sy));
}
const overlap = (a1, a2, b1, b2) => Math.min(Math.max(a1, a2), Math.max(b1, b2)) - Math.max(Math.min(a1, a2), Math.min(b1, b2));
// cost of a segment against lines already drawn
function clash(edge, x1, y1, x2, y2) {
  let cost = 0; const hor = y1 === y2;
  for (const o of done) {
    const kin = o.edge.kind === edge.kind && (o.edge.from === edge.from || o.edge.to === edge.to);
    for (let i = 1; i < o.pts.length; i++) {
      const [ax, ay] = o.pts[i - 1], [bx, by] = o.pts[i], oh = ay === by;
      if (oh === hor) {
        const gap = hor ? Math.abs(ay - y1) : Math.abs(ax - x1), ov = hor ? overlap(ax, bx, x1, x2) : overlap(ay, by, y1, y2);
        if (gap < 9 && ov > 0 && !(kin && gap === 0)) cost += 1500;
      } else {
        const [h, v] = hor ? [[x1, x2, y1], [ay, by, ax]] : [[ax, bx, ay], [y1, y2, x1]];
        if (v[2] > Math.min(h[0], h[1]) && v[2] <= Math.max(h[0], h[1]) && h[2] > Math.min(v[0], v[1]) && h[2] <= Math.max(v[0], v[1]) && !kin) cost += 220;
      }
    }
  }
  return cost;
}
function route(edge) {
  const A = byId[edge.from], B = byId[edge.to], nx = xs.length, ny = ys.length;
  const walls = [...solid];
  for (const z of [A, B]) if (z.classList.contains('zone') && !z.contains(z === A ? B : A)) walls.push({el: z, r: rect(z), pad: 2});
  const foreign = zones.filter(z => !z.contains(A) && !z.contains(B)).map(rect);
  const free = new Uint8Array(nx * ny);
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) free[j * nx + i] = walls.some(w => inside(xs[i], ys[j], w.r, w.pad)) ? 0 : 1;
  const open = (i, j) => i >= 0 && j >= 0 && i < nx && j < ny && free[j * nx + i];
  const hit = (x1, y1, x2, y2) => walls.some(w => Math.max(x1, x2) > w.r.x1 - w.pad && Math.min(x1, x2) < w.r.x2 + w.pad && Math.max(y1, y2) > w.r.y1 - w.pad && Math.min(y1, y2) < w.r.y2 + w.pad);
  const dist = new Float64Array(nx * ny * 4).fill(Infinity), prev = new Int32Array(nx * ny * 4).fill(-1), heap = [];
  const push = (c, s) => { heap.push([c, s]); let i = heap.length - 1; while (i) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
  const pop = () => { const t = heap[0], l = heap.pop(); if (heap.length) { heap[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[i][0] <= heap[c][0]) break; [heap[c], heap[i]] = [heap[i], heap[c]]; i = c; } } return t; };
  const start = new Map(), goal = new Map();
  for (const p of ports(edge.from, edge.to)) { const i = xi.get(p.sx), j = yi.get(p.sy); if (!open(i, j)) continue;
    const s = (j * nx + i) * 4 + p.d, c = p.c + clash(edge, p.x, p.y, p.sx, p.sy); if (c < dist[s]) { dist[s] = c; start.set(s, p); push(c, s); } }
  for (const p of ports(edge.to, edge.from)) { const i = xi.get(p.sx), j = yi.get(p.sy); if (!open(i, j)) continue;
    const s = (j * nx + i) * 4 + (p.d + 2) % 4, c = p.c + clash(edge, p.sx, p.sy, p.x, p.y); if (!goal.has(s) || goal.get(s).cost > c) goal.set(s, {p, cost: c}); }
  // neighbours that face each other closer than two stubs: draw the straight line
  let best = Infinity, end = -1, direct = null;
  for (const p of ports(edge.from, edge.to)) for (const q of ports(edge.to, edge.from)) {
    if ((p.d + 2) % 4 !== q.d) continue;
    const len = (q.x - p.x) * DX[p.d] + (q.y - p.y) * DY[p.d], off = p.d % 2 ? q.x - p.x : q.y - p.y;
    if (off || len <= 0 || len > 2 * STUB + 8) continue;
    const c = p.c + q.c + len + clash(edge, p.x, p.y, q.x, q.y); if (c < best) { best = c; direct = [[p.x, p.y], [q.x, q.y]]; }
  }
  const memo = new Map();
  while (heap.length) {
    const [c, s] = pop(); if (c > dist[s]) continue; if (c >= best) break;
    if (goal.has(s) && c + goal.get(s).cost < best) { best = c + goal.get(s).cost; end = s; direct = null; }
    const d = s & 3, n = s >> 2, i = n % nx, j = (n - i) / nx;
    for (const nd of [d, (d + 1) % 4, (d + 3) % 4]) {
      const a = i + DX[nd], b = j + DY[nd]; if (!open(a, b)) continue;
      const x1 = xs[i], y1 = ys[j], x2 = xs[a], y2 = ys[b], key = n * 4 + nd;
      let step = memo.get(key);
      if (step === undefined) {
        if (hit(x1, y1, x2, y2)) step = Infinity;
        else { step = Math.abs(x2 - x1) + Math.abs(y2 - y1);
          if (foreign.some(r => inside((x1 + x2) / 2, (y1 + y2) / 2, r, 0))) step *= 2;
          step += clash(edge, x1, y1, x2, y2); }
        memo.set(key, step);
      }
      const nc = c + step + (nd === d ? 0 : 70), t = (b * nx + a) * 4 + nd;
      if (nc < dist[t]) { dist[t] = nc; prev[t] = s; start.delete(t); push(nc, t); }
    }
  }
  if (direct) return direct;
  if (end < 0) return null;
  const g = goal.get(end).p, pts = [[g.x, g.y]]; let s = end;
  for (;;) { const n = s >> 2, i = n % nx; pts.push([xs[i], ys[(n - i) / nx]]); if (prev[s] < 0) break; s = prev[s]; }
  const p = start.get(s); pts.push([p.x, p.y]); pts.reverse();
  return pts.filter((q, i) => !i || i === pts.length - 1 || !((pts[i - 1][0] === q[0] && q[0] === pts[i + 1][0]) || (pts[i - 1][1] === q[1] && q[1] === pts[i + 1][1])));
}

const far = e => { const a = rect(byId[e.from]), b = rect(byId[e.to]); return Math.abs(cx(a) - cx(b)) + Math.abs(cy(a) - cy(b)); };
for (const edge of [...DATA.edges].sort((a, b) => far(a) - far(b))) {
  const pts = route(edge);
  if (pts) done.push({edge, pts}); else warnings.push(`no free path: ${edge.from} -> ${edge.to}`);
}

// independent check of the result, not of the search
let crossings = 0;
const segs = o => o.pts.slice(1).map((p, i) => [...o.pts[i], ...p]);
done.forEach((o, k) => {
  for (const [x1, y1, x2, y2] of segs(o)) for (const c of cards) { const r = rect(c);
    if (Math.max(x1, x2) > r.x1 + 1 && Math.min(x1, x2) < r.x2 - 1 && Math.max(y1, y2) > r.y1 + 1 && Math.min(y1, y2) < r.y2 - 1)
      warnings.push(`line ${o.edge.from} -> ${o.edge.to} goes over ${c.dataset.id}`); }
  for (const q of done.slice(k + 1)) { const kin = o.edge.kind === q.edge.kind && (o.edge.from === q.edge.from || o.edge.to === q.edge.to);
    if (kin) continue;
    for (const [a, b, c, d] of segs(o)) for (const [e, f, g, h] of segs(q)) {
      if ((b === d) === (f === h)) { const hor = b === d;
        if ((hor ? Math.abs(b - f) : Math.abs(a - e)) < 5 && (hor ? overlap(a, c, e, g) : overlap(b, d, f, h)) > 2)
          warnings.push(`lines overlap: ${o.edge.from} -> ${o.edge.to} and ${q.edge.from} -> ${q.edge.to}`);
      } else if (overlap(a, c, e, g) >= 0 && overlap(b, d, f, h) >= 0) crossings++;
    } }
});

let out = '<defs>' + Object.entries(DATA.kinds).map(([k, v], i) => `<marker id="m${i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="${v.color}"/></marker>`).join('') + '</defs>';
const names = Object.keys(DATA.kinds), taken = [], texts = [];
for (const {edge, pts} of done) { const k = DATA.kinds[edge.kind];
  const p = pts.map(q => [...q]), n = p.length - 1;   // stop just before the target
  if (p[n][0] === p[n - 1][0]) p[n][1] -= 2 * Math.sign(p[n][1] - p[n - 1][1]); else p[n][0] -= 2 * Math.sign(p[n][0] - p[n - 1][0]);
  out += `<path d="M${p.map(q => q.join(' ')).join('L')}" stroke="${k.color}" stroke-width="3" stroke-linejoin="round" ${k.dash ? 'stroke-dasharray="9 7"' : ''} marker-end="url(#m${names.indexOf(edge.kind)})"/>`;
  if (!edge.label) continue;
  const w = edge.label.length * 7.4, blocks = [...solid.map(s => s.r), ...taken,
    ...done.flatMap(segs).map(([a, b, c, d]) => ({x1: Math.min(a, c) - 3, y1: Math.min(b, d) - 3, x2: Math.max(a, c) + 3, y2: Math.max(b, d) + 3}))]; let spot = null;
  for (const [x1, y1, x2, y2] of segs({pts}).sort((a, b) => Math.hypot(b[0] - b[2], b[1] - b[3]) - Math.hypot(a[0] - a[2], a[1] - a[3])))
    for (const t of [.5, .35, .65, .2, .8]) { if (spot) break;
      const mx = x1 + (x2 - x1) * t, my = y1 + (y2 - y1) * t;
      for (const [lx, ly] of y1 === y2 ? [[mx - w / 2, my - 22], [mx - w / 2, my + 6]] : [[mx + 9, my - 8], [mx - 9 - w, my - 8]]) {
        const r = {x1: lx, y1: ly, x2: lx + w, y2: ly + 16};
        if (r.x1 > 0 && r.x2 < W && !blocks.some(b => r.x1 < b.x2 && r.x2 > b.x1 && r.y1 < b.y2 && r.y2 > b.y1)) { spot = r; break; } } }
  if (!spot) { warnings.push(`no room for label "${edge.label}"`); continue; }
  taken.push(spot); const t = document.createElement('i'); t.textContent = edge.label;
  texts.push(`<text x="${spot.x1}" y="${spot.y1 + 13}" fill="${k.color}">${t.innerHTML}</text>`);
}
svg.setAttribute('width', W); svg.setAttribute('height', H); svg.innerHTML = out + texts.join('');
document.body.dataset.result = JSON.stringify({w: W, h: H, lines: done.length, crossings, warnings: [...new Set(warnings)]});
})();
