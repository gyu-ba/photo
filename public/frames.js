// 프레임을 캔버스에 직접 그립니다. 이미지 파일 없이 인쇄 해상도로 만들어져요.
(() => {
const LAYOUTS = {
  grid:  { name: '두 줄', w: 1200, h: 1800, top: 340, foot: 240, cells: [[70,340,505,575],[625,340,505,575],[70,985,505,575],[625,985,505,575]] },
  strip: { name: '한 줄', w: 800, h: 2400, top: 340, foot: 240, cells: [0,1,2,3].map(i => [80, 340 + i * 463, 640, 415]) },
};
const TITLE = '빤지네컷';
const DISPLAY = '"Yeon Sung"', BODY = '"Gowun Dodum"';

const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const poly = (c, p) => { c.beginPath(); p.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); };
const circle = (c, x, y, r, f) => { c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = f; c.fill(); };
const rr = (c, x, y, w, h, r) => { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); };

const DAY = { hue: 9, sat: 50, lum: 35, mortar: '#c3a48c', sky: ['#8fa7ab', '#dcd6c4'], wood: '#4a2c20', trim: '#f0e2c6', snow: '#fbf8f0', shade: '#d5dcda', glow: 0 };
const NIGHT = { hue: 8, sat: 46, lum: 20, mortar: '#4a3a3c', sky: ['#141d38', '#3b4468'], wood: '#24161a', trim: '#e8cf9f', snow: '#dfe6f1', shade: '#a5b2cc', glow: 1 };

// cols × rows 장의 벽돌. 좌우·상하가 이어져서 배경 타일로도 씁니다.
function bricks(c, x, y, cols, rows, bw, bh, p, seed = 7) {
  const g = 5 * bh / 40, r = rng(seed), tone = [];
  c.fillStyle = p.mortar; c.fillRect(x, y, cols * bw, rows * bh);
  c.save(); c.beginPath(); c.rect(x, y, cols * bw, rows * bh); c.clip();
  for (let j = 0; j < rows; j++) {
    tone.length = 0;
    for (let i = 0; i < cols; i++) tone.push([r(), r(), r()]);
    for (let i = -1; i < cols; i++) {
      const t = tone[(i + cols) % cols], bx = x + i * bw + (j % 2 ? bw / 2 : 0) + g / 2, by = y + j * bh + g / 2, w = bw - g, h = bh - g;
      const burnt = t[2] > .9 ? -9 : 0;
      c.fillStyle = `hsl(${p.hue + t[1] * 9 - 4} ${p.sat + t[2] * 12 - 6}% ${p.lum + t[0] * 11 - 5 + burnt}%)`;
      rr(c, bx, by, w, h, g * .7); c.fill();
      c.fillStyle = 'rgba(255,225,190,.13)'; c.fillRect(bx + g, by, w - 2 * g, g * .6);
      c.fillStyle = 'rgba(30,5,5,.22)'; c.fillRect(bx + g, by + h - g * .7, w - 2 * g, g * .7);
      const s = rng(Math.floor(t[0] * 1e6));
      for (let k = 0; k < 7; k++) {
        c.fillStyle = s() > .5 ? 'rgba(255,220,190,.14)' : 'rgba(35,5,5,.18)';
        const q = g * (.3 + s() * .6); c.fillRect(bx + g + s() * (w - 3 * g), by + g + s() * (h - 3 * g), q * 1.6, q);
      }
    }
  }
  c.restore();
}

function bulbs(c, x0, y0, x1, y1, sag, n, on = 1, size = 9) {
  const mx = (x0 + x1) / 2, my = (y0 + y1) / 2 + sag * 2;
  c.strokeStyle = '#20301f'; c.lineWidth = size * .4; c.beginPath(); c.moveTo(x0, y0); c.quadraticCurveTo(mx, my, x1, y1); c.stroke();
  const col = ['#ffca5c', '#e4523b', '#ffca5c', '#6fa56a'];
  for (let i = 0; i < n; i++) {
    const t = (i + .5) / n, u = 1 - t, x = u * u * x0 + 2 * u * t * mx + t * t * x1, y = u * u * y0 + 2 * u * t * my + t * t * y1, k = col[i % 4];
    if (on) { const gr = c.createRadialGradient(x, y + size, 0, x, y + size, size * 4); gr.addColorStop(0, k + 'aa'); gr.addColorStop(1, k + '00'); c.fillStyle = gr; c.fillRect(x - size * 4, y - size * 3, size * 8, size * 8); }
    c.fillStyle = '#20301f'; c.fillRect(x - size * .4, y - size * .2, size * .8, size * .7);
    c.fillStyle = k; c.beginPath(); c.ellipse(x, y + size * 1.2, size * .62, size, 0, 0, 7); c.fill();
    circle(c, x - size * .2, y + size * .9, size * .2, 'rgba(255,255,255,.75)');
  }
}

// 선을 따라 소복하게 쌓인 눈
function snowLine(c, x0, y0, x1, y1, th, p, seed) {
  const r = rng(seed), len = Math.hypot(x1 - x0, y1 - y0), a = Math.atan2(y1 - y0, x1 - x0);
  c.save(); c.translate(x0, y0); c.rotate(a);
  const shape = () => {
    const q = rng(seed); c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(0, -th, th, -th);
    c.lineTo(len - th, -th); c.quadraticCurveTo(len, -th, len, 0);
    let x = len; while (x > 0) { const s = Math.min(x, th * (1.1 + q() * 1.5)); c.quadraticCurveTo(x - s / 2, th * (.35 + q() * .9), x - s, 0); x -= s; }
    c.closePath();
  };
  c.save(); c.translate(0, th * .22); shape(); c.fillStyle = p.shade; c.fill(); c.restore();
  shape(); c.fillStyle = p.snow; c.fill(); c.restore();
}

function fir(c, x, y, h, p, col = '#294b38') {
  c.fillStyle = '#4a2c20'; c.fillRect(x - h * .04, y - h * .12, h * .08, h * .14);
  for (let i = 0; i < 4; i++) {
    const w = h * (.33 - i * .062), by = y - h * (.08 + i * .2), ty = by - h * .33;
    poly(c, [[x - w, by], [x, ty], [x + w, by]]); c.fillStyle = col; c.fill();
    c.fillStyle = p.snow; c.beginPath(); c.moveTo(x, ty); c.lineTo(x + w * .48, ty + h * .16); c.quadraticCurveTo(x + w * .2, ty + h * .12, x, ty + h * .17); c.quadraticCurveTo(x - w * .2, ty + h * .11, x - w * .4, ty + h * .135); c.closePath(); c.fill();
  }
}

function bow(c, x, y, s, col = '#b3262a', dark = '#7d161c') {
  c.save(); c.translate(x, y); c.scale(s, s);
  c.fillStyle = dark; poly(c, [[-6, 0], [-34, 58], [-20, 54], [-12, 64], [4, 6]]); c.fill(); poly(c, [[6, 0], [34, 58], [20, 54], [12, 64], [-4, 6]]); c.fill();
  for (const d of [-1, 1]) { c.fillStyle = col; c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(d * 20, -40, d * 62, -34, d * 56, 0); c.bezierCurveTo(d * 60, 30, d * 20, 26, 0, 0); c.fill(); c.fillStyle = dark; c.beginPath(); c.ellipse(d * 34, -2, 13, 9, 0, 0, 7); c.fill(); }
  c.fillStyle = col; rr(c, -11, -12, 22, 24, 7); c.fill(); c.restore();
}

function holly(c, x, y, s, rot = 0) {
  c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s);
  for (const [a, col] of [[-.35, '#2f5a3f'], [Math.PI + .35, '#24482f']]) {
    c.save(); c.rotate(a); c.fillStyle = col; c.beginPath(); c.moveTo(0, 0);
    const pts = [[14, -16], [28, -15], [42, -14], [60, 0], [42, 14], [28, 15], [14, 16], [0, 0]]; let px = 0, py = 0;
    for (const [qx, qy] of pts) { c.quadraticCurveTo((px + qx) / 2, (py + qy) / 2 * .55, qx, qy); px = qx; py = qy; }
    c.fill(); c.strokeStyle = 'rgba(230,240,210,.45)'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(4, 0); c.lineTo(52, 0); c.stroke(); c.restore();
  }
  for (const [a, b] of [[-7, 3], [7, 4], [0, -8]]) { circle(c, a, b, 8.5, '#b8262a'); circle(c, a - 2.5, b - 3, 2.2, '#f4b6a6'); }
  c.restore();
}

function wreath(c, x, y, r) {
  const q = rng(5);
  for (let i = 0; i < 90; i++) { const a = q() * 7, d = r + (q() - .5) * r * .42; c.save(); c.translate(x + Math.cos(a) * d, y + Math.sin(a) * d); c.rotate(q() * 7); c.fillStyle = ['#23432f', '#2f5a3f', '#3d6b49'][i % 3]; c.beginPath(); c.ellipse(0, 0, r * .24, r * .08, 0, 0, 7); c.fill(); c.restore(); }
  for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283 + .3; circle(c, x + Math.cos(a) * r, y + Math.sin(a) * r, r * .085, i % 3 ? '#c23a30' : '#f0bd58'); }
  bow(c, x, y + r, r / 75);
}

function text(c, s, x, y, size, col, font = DISPLAY) { c.font = `${size}px ${font}, sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = col; c.fillText(s, x, y); }

function board(c, x, y, w, h, date, p) {
  c.strokeStyle = '#2a1a14'; c.lineWidth = 5; for (const d of [-.36, .36]) { c.beginPath(); c.moveTo(x + w * d, y - h / 2 - 30); c.lineTo(x + w * d, y - h / 2 + 4); c.stroke(); }
  c.save(); c.shadowColor = 'rgba(20,5,5,.5)'; c.shadowBlur = 14; c.shadowOffsetY = 7; rr(c, x - w / 2, y - h / 2, w, h, 12); c.fillStyle = '#20402f'; c.fill(); c.restore();
  rr(c, x - w / 2 + 9, y - h / 2 + 9, w - 18, h - 18, 6); c.strokeStyle = '#d9b36c'; c.lineWidth = 3; c.stroke();
  text(c, TITLE, x, y - h * .1, h * .5, '#f6e7c8'); text(c, date, x, y + h * .29, h * .17, '#e2c48b', BODY);
  snowLine(c, x - w / 2 - 4, y - h / 2 + 3, x + w / 2 + 4, y - h / 2 + 3, 13, p, 31);
}

function house(p) {
  return {
    under(c, L, date) {
      const { w, h, top } = L, m = w / 2, eave = top - 62, apex = 58;
      const sky = c.createLinearGradient(0, 0, 0, top); sky.addColorStop(0, p.sky[0]); sky.addColorStop(1, p.sky[1]); c.fillStyle = sky; c.fillRect(0, 0, w, top);
      if (p.glow) { circle(c, w * .13, 82, 34, '#f7e6b4'); circle(c, w * .13 + 15, 72, 30, '#1b2543'); }
      const r = rng(3); for (let i = 0; i < 70; i++) circle(c, r() * w, r() * top, 2 + r() * 4, 'rgba(255,255,255,.8)');
      // 굴뚝
      const cx = w * .77; c.save(); c.beginPath(); c.rect(cx, 74, 96, 200); c.clip(); bricks(c, cx, 74, 3, 9, 48, 24, p, 12); c.restore();
      c.fillStyle = p.wood; c.fillRect(cx - 9, 62, 114, 18); snowLine(c, cx - 11, 64, cx + 107, 64, 17, p, 8);
      for (let i = 0; i < 4; i++) circle(c, cx + 50 + i * 17, 32 - i * 11, 9 + i * 5, `rgba(255,255,255,${.4 - i * .08})`);
      // 벽
      c.save(); poly(c, [[0, h], [0, eave], [m, apex], [w, eave], [w, h]]); c.clip();
      bricks(c, 0, 0, w / 100, Math.ceil(h / 40), 100, 40, p);
      const sh = c.createLinearGradient(0, 0, 0, h); sh.addColorStop(0, 'rgba(25,5,5,.28)'); sh.addColorStop(.25, 'rgba(25,5,5,0)'); sh.addColorStop(1, 'rgba(25,5,5,.18)'); c.fillStyle = sh; c.fillRect(0, 0, w, h); c.restore();
      // 다락 창과 리스
      const ay = apex + 128; const g = c.createRadialGradient(m, ay, 4, m, ay, 46); g.addColorStop(0, '#ffe6a3'); g.addColorStop(1, '#e79a3c'); circle(c, m, ay, 46, g);
      c.strokeStyle = p.trim; c.lineWidth = 6; c.beginPath(); c.moveTo(m - 44, ay); c.lineTo(m + 44, ay); c.moveTo(m, ay - 44); c.lineTo(m, ay + 44); c.stroke(); wreath(c, m, ay, 56);
      // 지붕
      c.lineCap = 'butt'; c.strokeStyle = p.wood; c.lineWidth = 30; c.lineJoin = 'miter'; c.beginPath(); c.moveTo(-20, eave + 10); c.lineTo(m, apex); c.lineTo(w + 20, eave + 10); c.stroke();
      c.save(); c.translate(0, -12); snowLine(c, m - 6, apex, w + 40, eave + 22, 30, p, 4); c.save(); c.translate(w, 0); c.scale(-1, 1); snowLine(c, m - 6, apex, w + 40, eave + 22, 30, p, 9); c.restore(); c.restore(); circle(c, m, apex - 14, 27, p.snow);
      const n = w > 1000 ? 9 : 6; bulbs(c, 8, eave + 8, m - 62, apex + 168, 16, n); bulbs(c, m + 62, apex + 168, w - 8, eave + 8, 16, n);
      // 창틀
      for (const [x, y, cw, ch] of L.cells) {
        c.save(); c.shadowColor = p.glow ? 'rgba(255,186,84,.85)' : 'rgba(20,5,5,.55)'; c.shadowBlur = p.glow ? 46 : 16; c.shadowOffsetY = p.glow ? 0 : 8;
        c.fillStyle = p.trim; c.fillRect(x - 16, y - 16, cw + 32, ch + 32); c.restore();
        c.strokeStyle = 'rgba(80,45,20,.35)'; c.lineWidth = 2; c.strokeRect(x - 7, y - 7, cw + 14, ch + 14);
        for (const [a, b, d, e] of [[x - 16, y - 16, x, y], [x + cw + 16, y - 16, x + cw, y]]) { c.beginPath(); c.moveTo(a, b); c.lineTo(d, e); c.stroke(); }
      }
    },
    over(c, L, date) {
      const { w, h } = L;
      L.cells.forEach(([x, y, cw, ch], i) => {
        const g = c.createLinearGradient(0, y, 0, y + 26); g.addColorStop(0, 'rgba(30,10,5,.35)'); g.addColorStop(1, 'rgba(30,10,5,0)'); c.fillStyle = g; c.fillRect(x, y, cw, 26);
        c.fillStyle = p.trim; c.fillRect(x - 26, y + ch + 4, cw + 52, 18); c.fillStyle = 'rgba(60,30,15,.4)'; c.fillRect(x - 26, y + ch + 18, cw + 52, 4);
        snowLine(c, x - 26, y + ch + 6, x + cw + 26, y + ch + 6, 15, p, 20 + i);
        holly(c, x + (i % 2 ? cw - 18 : 18), y - 6, 1.05, i % 2 ? .25 : -.25);
      });
      // 눈 덮인 마당
      const yd = (o, col) => { c.fillStyle = col; c.beginPath(); c.moveTo(0, h); c.lineTo(0, h - 66 + o); c.bezierCurveTo(w * .22, h - 112 + o, w * .34, h - 32 + o, w * .52, h - 48 + o); c.bezierCurveTo(w * .72, h - 66 + o, w * .82, h - 104 + o, w, h - 62 + o); c.lineTo(w, h); c.fill(); };
      const k = w / 1200; yd(-10, p.shade);
      fir(c, 74 * k + 10, h - 44, 170, p); fir(c, w - 74 * k - 10, h - 40, 176, p); if (k === 1) { fir(c, 192, h - 40, 116, p, '#35604a'); fir(c, w - 194, h - 38, 124, p, '#35604a'); }
      yd(12, p.snow); board(c, w / 2, h - 116, k === 1 ? 430 : 400, 146, date, p);
    },
  };
}

// ── 뜨개 스웨터 ──
const KN = { r: '#9c2529', c: '#f3e6cd', g: '#2b4d3b' };
const M = {
  zig: ['c...', '.c.c', '..c.'],
  tree: ['......c......', '......g......', '.....ggg.....', '....ggggg....', '.....ggg.....', '....ggggg....', '...ggggggg...', '....ggggg....', '...ggggggg...', '..ggggggggg..', '......c......', '......c......'],
  flake: ['.....c.....', '..c..c..c..', '.cc.ccc.cc.', '...c.c.c...', '..c.ccc.c..', 'ccccc.ccccc', '..c.ccc.c..', '...c.c.c...', '.cc.ccc.cc.', '..c..c..c..', '.....c.....'],
};
const sweater = {
  under(c, L) {
    const s = 8, W = L.w / s, H = L.h / s, grid = Array.from({ length: H }, () => Array(W).fill('r'));
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (y % 6 === 2 && (x + (y % 12 > 5 ? 3 : 0)) % 6 === 1) grid[y][x] = 'c';
    const band = (y0, y1, k) => { for (let y = y0; y < y1; y++) grid[y].fill(k); };
    const rep = (m, y0, gap = 0) => { const mw = m[0].length + gap, n = Math.floor((W + gap) / mw), o = mw < 6 ? 0 : Math.round((W - n * mw + gap) / 2); for (let y = 0; y < m.length; y++) for (let x = 0; x < W; x++) { const q = x - o; if (q < 0 || q >= n * mw) { if (mw >= 6) continue; } const ch = m[y][((q % mw) + mw) % mw]; if (ch && ch !== '.') grid[y0 + y][x] = ch; } };
    band(0, 40, 'r'); rep(M.zig, 1); band(5, 6, 'c'); band(34, 35, 'c'); rep(M.zig, 36);
    // 이름을 뜨개 코로 새깁니다
    const t = mk(W, 28), q = t.getContext('2d', { willReadFrequently: true }); let fs = 28; q.font = `${fs}px ${DISPLAY}`; while (q.measureText(TITLE).width > W - 10) q.font = `${--fs}px ${DISPLAY}`;
    q.textAlign = 'center'; q.textBaseline = 'middle'; q.fillText(TITLE, W / 2, 15); const d = q.getImageData(0, 0, W, 28).data;
    for (let y = 0; y < 28; y++) for (let x = 0; x < W; x++) if (d[(y * W + x) * 4 + 3] > 115) grid[6 + y][x] = 'c';
    const f = Math.ceil((L.h - L.foot) / s) + 3; band(f, H, 'c'); band(f + 1, f + 2, 'r'); rep(M.tree.map(l => l.replace(/c/g, 'r')), f + 4, 3); band(f + 18, f + 19, 'r'); band(f + 20, H, 'r'); rep(M.zig, f + 22);
    const tile = {}; for (const k in KN) { const z = mk(s * 2, s * 2), g = z.getContext('2d'); g.scale(2, 2); g.fillStyle = 'rgba(0,0,0,.38)'; g.fillRect(0, 0, s, s); g.fillStyle = KN[k]; g.fillRect(0, 0, s, s); g.fillStyle = 'rgba(0,0,0,.3)'; g.fillRect(0, 0, s, s);
      for (const e of [-1, 1]) { g.save(); g.translate(4 + e * 1.95, 4); g.rotate(e * -.5 * -1); g.fillStyle = KN[k]; g.beginPath(); g.ellipse(0, 0, 1.85, 4.7, 0, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.13)'; g.beginPath(); g.ellipse(-.4, -.6, .6, 3, 0, 0, 7); g.fill(); g.restore(); } tile[k] = z; }
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) c.drawImage(tile[grid[y][x]], x * s, y * s, s, s);
    for (const [x, y, w, h] of L.cells) { c.save(); c.shadowColor = 'rgba(40,0,0,.55)'; c.shadowBlur = 14; c.shadowOffsetY = 4; c.fillStyle = '#f3e6cd'; rr(c, x - 12, y - 12, w + 24, h + 24, 10); c.fill(); c.restore(); c.setLineDash([16, 10]); c.strokeStyle = '#2b4d3b'; c.lineWidth = 3.5; rr(c, x - 6, y - 6, w + 12, h + 12, 6); c.stroke(); c.setLineDash([]); }
  },
  over(c, L, date) {
    const x = L.w / 2, y = L.h - 34; c.save(); c.shadowColor = 'rgba(40,0,0,.5)'; c.shadowBlur = 8; c.shadowOffsetY = 3; c.fillStyle = '#f3e6cd'; rr(c, x - 125, y - 23, 250, 46, 4); c.fill(); c.restore();
    c.setLineDash([9, 6]); c.strokeStyle = '#9c2529'; c.lineWidth = 2; c.strokeRect(x - 118, y - 17, 236, 34); c.setLineDash([]); text(c, date, x, y + 1, 25, '#5b2320', BODY);
  },
};

// ── 타탄 체크 담요 ──
const tartan = {
  under(c, L) {
    const { w, h } = L, T = 200; c.fillStyle = '#23452f'; c.fillRect(0, 0, w, h);
    const st = [[0, 58, 'rgba(12,28,20,.55)'], [80, 34, 'rgba(160,34,38,.72)'], [94, 6, 'rgba(240,222,180,.7)'], [134, 40, 'rgba(12,28,20,.4)'], [180, 5, 'rgba(224,176,86,.85)']];
    for (const [o, s, k] of st) { c.fillStyle = k; for (let x = o - 14; x < w; x += T) c.fillRect(x, 0, s, h); for (let y = o - 14; y < h; y += T) c.fillRect(0, y, w, s); }
    const z = mk(8, 8), g = z.getContext('2d'); g.strokeStyle = 'rgba(0,0,0,.2)'; g.lineWidth = 2; for (const o of [-8, 0, 8]) { g.beginPath(); g.moveTo(o, 8); g.lineTo(o + 8, 0); g.stroke(); } c.fillStyle = c.createPattern(z, 'repeat'); c.fillRect(0, 0, w, h);
    for (const [x, y, cw, ch] of L.cells) { c.save(); c.shadowColor = 'rgba(0,0,0,.55)'; c.shadowBlur = 18; c.shadowOffsetY = 6; c.fillStyle = '#f3e7cf'; c.fillRect(x - 15, y - 15, cw + 30, ch + 30); c.restore(); c.strokeStyle = '#b98b42'; c.lineWidth = 2.5; c.strokeRect(x - 7, y - 7, cw + 14, ch + 14); }
  },
  over(c, L, date) {
    const { w, h } = L, m = w / 2, lw = Math.min(w - 170, 620), y = 176;
    c.save(); c.shadowColor = 'rgba(0,0,0,.5)'; c.shadowBlur = 16; c.shadowOffsetY = 6; c.fillStyle = '#f3e7cf'; rr(c, m - lw / 2, y - 92, lw, 190, 95); c.fill(); c.restore();
    c.strokeStyle = '#9e2a2b'; c.lineWidth = 4; rr(c, m - lw / 2 + 12, y - 80, lw - 24, 166, 83); c.stroke();
    text(c, TITLE, m, y + 14, 124, '#8c2023'); bow(c, m, y - 92, 1.15);
    holly(c, m - lw / 2 + 22, y + 62, 1.5, -.5); holly(c, m + lw / 2 - 22, y + 62, 1.5, .5);
    const fy = h - 112; c.save(); c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = 10; c.shadowOffsetY = 4; c.fillStyle = '#9e2a2b'; c.fillRect(0, fy - 38, w, 76); c.restore();
    c.strokeStyle = '#e0b056'; c.lineWidth = 3; for (const d of [-29, 29]) { c.beginPath(); c.moveTo(0, fy + d); c.lineTo(w, fy + d); c.stroke(); } text(c, date, m, fy + 2, 38, '#f6e7c8', BODY);
    holly(c, m - 190, fy, 1, 0); holly(c, m + 190, fy, 1, 0);
  },
};

const FRAMES = { brick: { name: '빨간 벽돌집', ...house(DAY) }, night: { name: '눈 오는 밤', ...house(NIGHT) }, knit: { name: '뜨개 스웨터', ...sweater }, tartan: { name: '체크 담요', ...tartan } };

// 아직 사진이 없는 창에 그리는 방 안 풍경
function room(c, [x, y, w, h], i) {
  c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
  const g = c.createRadialGradient(x + w / 2, y + h * .45, 10, x + w / 2, y + h / 2, Math.max(w, h) * .75); g.addColorStop(0, '#ffe3a0'); g.addColorStop(.55, '#f0aa4e'); g.addColorStop(1, '#b5602b'); c.fillStyle = g; c.fillRect(x, y, w, h);
  const d = '#5a2a1c', b = y + h, m = x + w / 2, u = h / 415; c.fillStyle = d; c.fillRect(x, b - 40 * u, w, 40 * u); const f = b - 40 * u;
  if (i === 0) { for (let k = 0; k < 4; k++) { const q = (130 - k * 27) * u, t = f - (22 + k * 58) * u; poly(c, [[m - q, t], [m, t - 100 * u], [m + q, t]]); c.fillStyle = d; c.fill(); } c.fillRect(m - 10 * u, f - 26 * u, 20 * u, 26 * u); const r = rng(2); for (let k = 0; k < 16; k++) { const t = r(), q = (r() - .5) * 190 * t * u; circle(c, m + q, f - (240 - t * 205) * u, 6 * u, '#ffe08a'); } c.save(); c.translate(m, f - 302 * u); c.beginPath(); for (let k = 0; k < 10; k++) { const a = k * .6283 - 1.571, q = (k % 2 ? 10 : 24) * u; c.lineTo(Math.cos(a) * q, Math.sin(a) * q); } c.fillStyle = '#fff2c0'; c.fill(); c.restore(); }
  if (i === 1) { for (const [o, l] of [[-84, 90], [0, 150], [84, 112]]) { const q = m + o * u, t = f - l * u; c.fillStyle = d; c.fillRect(q - 19 * u, t, 38 * u, l * u); const gl = c.createRadialGradient(q, t - 28 * u, 0, q, t - 28 * u, 75 * u); gl.addColorStop(0, '#fff8d8ee'); gl.addColorStop(1, '#fff8d800'); c.fillStyle = gl; c.fillRect(q - 75 * u, t - 103 * u, 150 * u, 150 * u); c.fillStyle = '#fffbe6'; c.beginPath(); c.moveTo(q, t - 58 * u); c.quadraticCurveTo(q + 20 * u, t - 20 * u, q, t - 6 * u); c.quadraticCurveTo(q - 20 * u, t - 20 * u, q, t - 58 * u); c.fill(); } }
  if (i === 2) { c.fillStyle = d; c.fillRect(m - 100 * u, f - 110 * u, 120 * u, 110 * u); c.fillRect(m + 32 * u, f - 72 * u, 84 * u, 72 * u); c.fillStyle = '#f3c670'; c.fillRect(m - 50 * u, f - 110 * u, 20 * u, 110 * u); c.fillRect(m + 66 * u, f - 72 * u, 15 * u, 72 * u); bow(c, m - 40 * u, f - 110 * u, u, '#7a2a20', '#4e1712'); bow(c, m + 73 * u, f - 72 * u, .75 * u, '#7a2a20', '#4e1712'); }
  if (i === 3) { c.fillStyle = d; c.strokeStyle = d; rr(c, m - 80 * u, f - 128 * u, 130 * u, 128 * u, 20 * u); c.fill(); c.lineWidth = 18 * u; c.beginPath(); c.arc(m + 54 * u, f - 68 * u, 32 * u, -1.5, 1.5); c.stroke(); c.lineWidth = 9 * u; c.lineCap = 'round'; c.strokeStyle = '#fff3cfbb'; for (const o of [-48, -14, 20]) { c.beginPath(); c.moveTo(m + o * u, f - 150 * u); c.bezierCurveTo(m + (o - 24) * u, f - 180 * u, m + (o + 24) * u, f - 208 * u, m + o * u, f - 240 * u); c.stroke(); } }
  c.fillStyle = '#a02d2c'; for (const s of [-1, 1]) { const e = s < 0 ? x : x + w; c.beginPath(); c.moveTo(e, y); c.lineTo(e - s * w * .34, y); c.quadraticCurveTo(e - s * w * .24, y + h * .5, e, y + h * .66); c.fill(); }
  c.restore();
}

const FILTERS = {
  none: { name: '그대로' },
  warm: { name: '난롯불', f: (r, g, b) => [r * 1.05 + 10, g * 1.01 + 4, b * .87] },
  faded: { name: '빛바랜', f: (r, g, b) => { const l = .3 * r + .59 * g + .11 * b; return [(r * .62 + l * .38) * .84 + 38, (g * .62 + l * .38) * .82 + 29, (b * .62 + l * .38) * .74 + 28]; } },
  mono: { name: '흑백', f: (r, g, b) => { const l = ((.3 * r + .59 * g + .11 * b) - 128) * 1.1 + 132; return [l + 3, l, l - 5]; } },
};
function filtered(src, key) {
  const f = FILTERS[key].f; if (!f) return src;
  const o = mk(src.width, src.height), c = o.getContext('2d', { willReadFrequently: true }); c.drawImage(src, 0, 0); const im = c.getImageData(0, 0, o.width, o.height), d = im.data;
  for (let i = 0; i < d.length; i += 4) { const v = f(d[i], d[i + 1], d[i + 2]); d[i] = v[0]; d[i + 1] = v[1]; d[i + 2] = v[2]; } c.putImageData(im, 0, 0); return o;
}
function compose({ layout, frame, shots = [], filter = 'none', scale = 1, date }) {
  const L = LAYOUTS[layout], F = FRAMES[frame], o = mk(L.w * scale, L.h * scale), c = o.getContext('2d'); c.scale(scale, scale); c.imageSmoothingQuality = 'high';
  c.save(); F.under(c, L, date); c.restore();
  L.cells.forEach((b, i) => shots[i] ? c.drawImage(filtered(shots[i], filter), ...b) : room(c, b, i));
  c.save(); F.over(c, L, date); c.restore(); return o;
}
function wall() { const o = mk(960, 640), c = o.getContext('2d'); bricks(c, 0, 0, 8, 12, 120, 640 / 12, { ...DAY, lum: 25, sat: 47, mortar: '#7d5f50' }, 21); return o; }
function lights(w) { const o = mk(w * 2, 120), c = o.getContext('2d'); c.scale(2, 2); const n = Math.max(2, Math.round(w / 260)); for (let i = 0; i < n; i++) bulbs(c, i * w / n, 4, (i + 1) * w / n, 4, 14, 7, 1, 6); return o; }
window.Booth = { LAYOUTS, FRAMES, FILTERS, compose, wall, lights };
})();
