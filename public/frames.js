// 프레임 = 사진 자리가 뚫린 이미지 + 자리 좌표(1080×1920 기준: 가운데 x, y, 기울기°)
const Booth = (() => {
  const W = 1440, H = 2560, K = W / 1080, PW = 560, PH = 600, CW = 392, CH = 420;
  const FRAMES = {
    fir: { name: '전나무와 리본', cells: [[280, 560, -5], [800, 752, 7], [272, 1206, 5], [806, 1398, -6]], title: [414, 166, -2.4], date: 2 },
    scrap: { name: '빈티지 스크랩북', cells: [[276, 618, -6], [806, 560, 8], [282, 1262, 4], [800, 1200, -7]], title: [385, 178, -1.6], date: 2 },
  };
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const rad = a => a * Math.PI / 180, images = {};
  const load = k => images[k] ||= new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => { delete images[k]; no(new Error('frame')); }; i.src = `frames/${k}.webp`; });

  let fx; try { fx = FX(PW, PH); } catch { fx = null; }
  fx?.cv.addEventListener('webglcontextlost', () => { fx = null; });
  const filter = (src, k, seed = 1) => fx && LOOKS[k].o ? fx.draw(src, { ...LOOKS[k].o, seed }) : src;

  // 화면용 글꼴에 없는 글자를 입력하면 전체 글꼴을 그때 불러옵니다
  const HAND = '"Nanum Pen", "Nanum Pen Full", sans-serif';
  const font = s => Promise.race([document.fonts.load('40px "Nanum Pen Full"', s || ' ').catch(() => {}), new Promise(r => setTimeout(r, 6000))]);
  const fit = (c, s, size, max) => { c.font = `${size}px ${HAND}`; const w = c.measureText(s).width; if (w > max) c.font = `${size * max / w}px ${HAND}`; };

  async function compose({ frame, shots = [], look = 'none', scale = 1, title, caption }) {
    const F = FRAMES[frame], im = await load(frame); if (title !== '심심네컷' || /[^\d. ]/.test(caption)) await font(title + caption);
    const o = mk(Math.round(W * scale), Math.round(H * scale)), c = o.getContext('2d');
    c.scale(K * scale, K * scale); c.imageSmoothingQuality = 'high';
    const at = ([x, y, a], f) => { c.save(); c.translate(x, y); c.rotate(rad(a)); f(); c.restore(); }, w = CW + 8, h = CH + 8;
    F.cells.forEach((cell, i) => at(cell, () => {
      if (shots[i]) c.drawImage(filter(shots[i], look, i + 1), -w / 2, -h / 2, w, h);
      else { const g = c.createLinearGradient(-w / 2, -h / 2, w / 2, h / 2); g.addColorStop(0, '#4b4640'); g.addColorStop(.5, '#2c2826'); g.addColorStop(1, '#3d3733'); c.fillStyle = g; c.fillRect(-w / 2, -h / 2, w, h); }
      for (const [x1, y1, x2, y2] of [[0, -CH / 2, 0, -CH / 2 + 12], [-CW / 2, 0, -CW / 2 + 9, 0]]) { const g = c.createLinearGradient(x1, y1, x2, y2); g.addColorStop(0, 'rgba(25,14,6,.4)'); g.addColorStop(1, 'rgba(25,14,6,0)'); c.fillStyle = g; c.fillRect(-w / 2, -h / 2, w, h); }
    }));
    c.drawImage(im, 0, 0, 1080, 1920);
    c.textAlign = 'center'; c.textBaseline = 'middle'; c.globalCompositeOperation = 'multiply';
    at(F.title, () => { c.fillStyle = '#8f1d22'; fit(c, title, 196, 510); c.fillText(title, 0, 6); });
    at(F.cells[F.date], () => { c.fillStyle = '#5a3a30'; fit(c, caption, 64, 370); c.fillText(caption, 0, CH / 2 + 48); });
    return o;
  }
  return { FRAMES, PW, PH, compose, filter, mk, canFilter: () => !!fx };
})();
