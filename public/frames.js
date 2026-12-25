// 프레임 = 사진 자리가 뚫린 이미지 + 자리 좌표(가운데 x, y, 기울기°, 글자는 크기와 최대 폭까지)
const Booth = (() => {
  const PW = 616, PH = 660, CW = 392, CH = 420;
  // tall: 콜라주·격자용 세로 사진, wide: 한 줄용 가로 사진
  const SIZES = { tall: [PW, PH], wide: [752, 564] };
  const LAYOUTS = {
    collage: { name: '콜라주', w: 1080, h: 1920, k: 4 / 3, cut: 'tall', size: [CW, CH] },
    grid: { name: '격자', w: 1200, h: 1800, k: 1.2, cut: 'tall', size: [510, 546], cells: [[317, 513, 0], [883, 513, 0], [317, 1115, 0], [883, 1115, 0]], title: [600, 1566, -.5, 176, 540], caption: [600, 1668, -.5, 62, 480] },
    strip: { name: '한 줄', w: 800, h: 2400, k: 1.2, cut: 'wide', size: [627, 470], cells: [0, 1, 2, 3].map(i => [400, 375 + 510 * i, 0]), title: [400, 2240, -.7, 132, 390], caption: [400, 2322, -.7, 50, 360] },
  };
  const FRAMES = {
    fir: { name: '전나무와 리본', cells: [[280, 560, -5], [800, 752, 7], [272, 1206, 5], [806, 1398, -6]], title: [414, 166, -2.4, 196, 510] },
    scrap: { name: '빈티지 스크랩북', cells: [[276, 618, -6], [806, 560, 8], [282, 1262, 4], [800, 1200, -7]], title: [385, 178, -1.6, 196, 510] },
  };
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const rad = a => a * Math.PI / 180, images = {};
  const load = k => images[k] ||= new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => { delete images[k]; no(new Error('frame')); }; i.src = `frames/${k}.webp`; });

  // 사진 크기마다 셰이더를 하나씩 만들어 둡니다
  const fx = {};
  const shader = k => { if (!(k in fx)) { try { fx[k] = FX(...SIZES[k]); } catch { fx[k] = null; } fx[k]?.cv.addEventListener('webglcontextlost', () => { fx[k] = null; }); } return fx[k]; };
  const filter = (src, k, seed = 1) => { const f = LOOKS[k].o && shader(src.width === SIZES.wide[0] ? 'wide' : 'tall'); return f ? f.draw(src, { ...LOOKS[k].o, seed }) : src; };

  // 화면용 글꼴에 없는 글자를 입력하면 전체 글꼴을 그때 불러옵니다
  const HAND = '"Nanum Pen", "Nanum Pen Full", sans-serif';
  const font = s => Promise.race([document.fonts.load('40px "Nanum Pen Full"', s || ' ').catch(() => {}), new Promise(r => setTimeout(r, 6000))]);
  // 이모지는 손글씨보다 훨씬 크게 나와서 따로 줄여 그립니다
  const EMOJI = /\p{Extended_Pictographic}|\p{Regional_Indicator}|\u20e3/u, SMALL = .58;
  const chars = s => typeof Intl.Segmenter === 'function' ? [...new Intl.Segmenter('ko', { granularity: 'grapheme' }).segment(s)].map(x => x.segment) : [...s];
  function write(c, s, color, size, max) {
    const runs = []; for (const ch of chars(s)) { const e = EMOJI.test(ch), l = runs[runs.length - 1]; l && l.e === e ? l.s += ch : runs.push({ s: ch, e }); }
    const lay = z => runs.reduce((w, r) => { c.font = `${r.z = r.e ? z * SMALL : z}px ${HAND}`; r.w = c.measureText(r.s).width; return w + r.w; }, 0);
    let w = lay(size); if (w > max) w = lay(size * max / w);
    c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillStyle = color; let x = -w / 2;
    for (const r of runs) { c.font = `${r.z}px ${HAND}`; c.globalCompositeOperation = r.e ? 'source-over' : 'multiply'; c.fillText(r.s, x, 0); x += r.w; }
  }

  async function compose({ layout = 'collage', frame, shots = [], look = 'none', scale = 1, title, caption }) {
    const L = LAYOUTS[layout], F = L.cells ? L : { ...L, ...FRAMES[frame] }, im = await load(L.cells ? `${frame}-${layout}` : frame);
    if (title !== '심심네컷' || /[^\d. ]/.test(caption)) await font(title + caption);
    const [CW, CH] = L.size, o = mk(Math.round(L.w * L.k * scale), Math.round(L.h * L.k * scale)), c = o.getContext('2d');
    c.scale(L.k * scale, L.k * scale); c.imageSmoothingQuality = 'high';
    const at = ([x, y, a], f) => { c.save(); c.translate(x, y); c.rotate(rad(a)); f(); c.restore(); }, w = CW + 8, h = CH + 8;
    F.cells.forEach((cell, i) => at(cell, () => {
      if (shots[i]) c.drawImage(filter(shots[i], look, i + 1), -w / 2, -h / 2, w, h);
      else { const g = c.createLinearGradient(-w / 2, -h / 2, w / 2, h / 2); g.addColorStop(0, '#4b4640'); g.addColorStop(.5, '#2c2826'); g.addColorStop(1, '#3d3733'); c.fillStyle = g; c.fillRect(-w / 2, -h / 2, w, h); }
      for (const [x1, y1, x2, y2] of [[0, -CH / 2, 0, -CH / 2 + 12], [-CW / 2, 0, -CW / 2 + 9, 0]]) { const g = c.createLinearGradient(x1, y1, x2, y2); g.addColorStop(0, 'rgba(25,14,6,.4)'); g.addColorStop(1, 'rgba(25,14,6,0)'); c.fillStyle = g; c.fillRect(-w / 2, -h / 2, w, h); }
    }));
    c.drawImage(im, 0, 0, L.w, L.h);
    at(F.title, () => { c.translate(0, 6); write(c, title, '#8f1d22', F.title[3], F.title[4]); });
    // 콜라주는 세 번째 폴라로이드 아래에 적습니다
    if (F.caption) at(F.caption, () => write(c, caption, '#5a3a30', F.caption[3], F.caption[4]));
    else at(F.cells[2], () => { c.translate(0, CH / 2 + 48); write(c, caption, '#5a3a30', 64, 370); });
    return o;
  }
  return { FRAMES, LAYOUTS, SIZES, compose, filter, mk, canFilter: () => !!shader('tall') };
})();
