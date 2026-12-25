(() => {
const { LAYOUTS, FRAMES, FILTERS, compose, wall, lights } = Booth, $ = id => document.getElementById(id);
const S = { layout: 'grid', frame: 'brick', filter: 'none', shots: [], timer: 5, facing: 'user', source: 'camera', retake: null };
const now = new Date(), date = `${now.getFullYear()}. ${now.getMonth() + 1}. ${now.getDate()}.`;
let stream = null, run = 0, audio = null, blob = null, url = null, built = 0;
const wait = ms => new Promise(r => setTimeout(r, ms));
const cell = () => LAYOUTS[S.layout].cells[0];

function show(step) {
  for (const id of ['start', 'shoot', 'result']) $(id).hidden = id !== step;
  document.body.dataset.step = step; scrollTo(0, 0);
}
function chips(box, items, key, on) {
  box.replaceChildren(...items.map(([v, name]) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = name; b.setAttribute('aria-pressed', S[key] === v); b.onclick = () => { S[key] = v; [...box.children].forEach(x => x.setAttribute('aria-pressed', x === b)); on && on(); }; return b; }));
}
function frameButtons() {
  document.querySelectorAll('[data-frames]').forEach(box => box.replaceChildren(...Object.entries(FRAMES).map(([k, f]) => {
    const b = document.createElement('button'); b.type = 'button'; b.dataset.k = k; b.append(compose({ layout: 'grid', frame: k, scale: .16, date }), f.name);
    b.onclick = () => { S.frame = k; mark(); $('result').hidden ? preview() : develop(); }; return b;
  }))); mark();
}
const mark = () => document.querySelectorAll('[data-frames] button').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === S.frame));
function preview() { const c = compose({ layout: S.layout, frame: S.frame, scale: .6, date }), p = $('preview'); p.width = c.width; p.height = c.height; p.getContext('2d').drawImage(c, 0, 0); }

// ── 카메라 ──
async function openCamera() {
  closeCamera();
  if (!navigator.mediaDevices?.getUserMedia) throw new Error('unsupported');
  const s = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: S.facing, width: { ideal: 1920 }, height: { ideal: 1080 } } });
  if ($('shoot').hidden) { s.getTracks().forEach(t => t.stop()); return; }
  stream = s; $('video').srcObject = s;
  const facing = s.getVideoTracks()[0].getSettings().facingMode; $('window').classList.toggle('mirror', facing ? facing !== 'environment' : S.facing === 'user');
  await $('video').play();
}
function closeCamera() { stream?.getTracks().forEach(t => t.stop()); stream = null; $('video').srcObject = null; }
async function enterShoot() {
  const [, , w, h] = cell(); S.source = 'camera';
  $('shoot').style.setProperty('--ar', w / h); $('shootMsg').textContent = '카메라를 켜고 있어요.'; show('shoot'); slots(); ready(false);
  $('shutter').disabled = true;
  try { await openCamera(); if (!stream) return; $('shootMsg').textContent = S.retake === null ? '시작하면 네 장을 이어서 찍어요.' : `${S.retake + 1}번째 사진만 다시 찍어요.`; $('shutter').disabled = false; }
  catch (e) {
    if ($('shoot').hidden) return;
    const m = { NotAllowedError: '카메라 권한이 꺼져 있어요. 브라우저 설정에서 이 사이트의 카메라를 허용해 주세요.', NotFoundError: '연결된 카메라가 없어요. 앨범 사진으로 만들 수 있어요.', NotReadableError: '다른 앱이 카메라를 쓰고 있어요. 그 앱을 닫고 다시 눌러 주세요.' }[e.name] || '이 브라우저에서는 카메라를 켤 수 없어요. Safari나 Chrome에서 열거나 앨범 사진을 골라 주세요.';
    if (S.retake !== null) { S.retake = null; show('result'); $('saveMsg').textContent = m; } else { show('start'); $('startMsg').textContent = m; }
  }
}
function slots() {
  $('slots').replaceChildren(...[0, 1, 2, 3].map(i => { const li = document.createElement('li'); if (S.shots[i] && i !== S.retake) li.append(copy(S.shots[i], .3)); return li; }));
}
function copy(src, k) { const c = document.createElement('canvas'); c.width = src.width * k; c.height = src.height * k; c.getContext('2d').drawImage(src, 0, 0, c.width, c.height); return c; }
function crop(src, sw, sh, mirror) {
  const [, , w, h] = cell(), c = document.createElement('canvas'), k = Math.max(w / sw, h / sh); c.width = w; c.height = h; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high';
  if (mirror) { x.translate(w, 0); x.scale(-1, 1); } x.drawImage(src, (w - sw * k) / 2, (h - sh * k) / 2, sw * k, sh * k); return c;
}
function beep(f, d = .09) { if (!audio) return; const o = audio.createOscillator(), g = audio.createGain(), t = audio.currentTime; o.frequency.value = f; g.gain.setValueAtTime(.12, t); g.gain.exponentialRampToValueAtTime(.001, t + d); o.connect(g).connect(audio.destination); o.start(t); o.stop(t + d); }
function ready(running) { $('shutter').textContent = running ? '멈추기' : '촬영 시작'; $('flip').disabled = running; $('timers').querySelectorAll('button').forEach(b => b.disabled = running); }
async function shoot() {
  if ($('shutter').textContent === '멈추기') { stop(); $('shootMsg').textContent = '멈췄어요. 다시 시작하면 이어서 찍어요.'; return; }
  const me = ++run; ready(true); $('shootMsg').textContent = '';
  try { audio ||= new (window.AudioContext || window.webkitAudioContext)(); audio.resume(); } catch {}
  const list = S.retake !== null ? [S.retake] : [0, 1, 2, 3].filter(i => !S.shots[i]);
  for (const i of list) {
    [...$('slots').children].forEach((li, k) => li.classList.toggle('now', k === i));
    for (let n = S.timer; n > 0; n--) { $('count').textContent = n; beep(n === 1 ? 1180 : 880); await wait(1000); if (me !== run) return; }
    $('count').textContent = ''; const v = $('video');
    if (!v.videoWidth) { stop(); $('shootMsg').textContent = '카메라 화면이 끊겼어요. 나갔다가 다시 들어와 주세요.'; return; }
    S.shots[i] = crop(v, v.videoWidth, v.videoHeight, $('window').classList.contains('mirror')); $('slots').children[i].replaceChildren(copy(S.shots[i], .3));
    $('flash').classList.remove('on'); void $('flash').offsetWidth; $('flash').classList.add('on'); beep(1600, .05);
    await wait(900); if (me !== run) return;
  }
  stop(); closeCamera(); finish();
}
function stop() { run++; $('count').textContent = ''; ready(false); document.querySelectorAll('.slots .now').forEach(e => e.classList.remove('now')); }

// ── 앨범 ──
function pick(multiple) { const f = $('file'); f.multiple = multiple; f.value = ''; f.click(); }
async function picked() {
  const files = [...$('file').files]; if (!files.length) return;
  const at = S.retake !== null ? [S.retake] : [0, 1, 2, 3].filter(i => !S.shots[i]); S.source = 'album'; let bad = 0, n = 0;
  for (const f of files) { if (n >= at.length) break; const u = URL.createObjectURL(f), im = new Image(); im.src = u; try { await im.decode(); S.shots[at[n]] = crop(im, im.naturalWidth, im.naturalHeight, false); n++; } catch { bad++; } URL.revokeObjectURL(u); }
  const left = 4 - S.shots.filter(Boolean).length;
  if (left) { $('startMsg').textContent = `${bad ? '열 수 없는 파일은 뺐어요. ' : ''}${left}장 더 골라 주세요.`; $('album').textContent = `앨범에서 ${left}장 더 고르기`; }
  else finish();
}

// ── 결과 ──
function finish() { S.retake = null; show('result'); develop(true); }
async function develop(first) {
  const me = ++built, c = compose({ ...S, date }), b = await new Promise(r => c.toBlob(r, 'image/jpeg', .94)); if (me !== built) return;
  blob = b; const old = url; url = URL.createObjectURL(b); const p = $('print'); p.src = url; if (old) setTimeout(() => URL.revokeObjectURL(old), 2000);
  if (first) { p.classList.remove('out'); void p.offsetWidth; p.classList.add('out'); }
  $('retakes').replaceChildren(...S.shots.map((s, i) => { const x = document.createElement('button'); x.type = 'button'; x.setAttribute('aria-label', `${i + 1}번째 사진 다시`); x.append(copy(s, .3)); x.onclick = () => { S.retake = i; S.source === 'album' ? pick(false) : enterShoot(); }; return x; }));
}
async function save() {
  if (!blob) return;
  const name = `빤지네컷_${now.getFullYear()}${String(now.getMonth() + 1).padStart(2, '0')}${String(now.getDate()).padStart(2, '0')}.jpg`, file = new File([blob], name, { type: 'image/jpeg' });
  if (matchMedia('(pointer:coarse)').matches && navigator.canShare?.({ files: [file] })) { try { await navigator.share({ files: [file] }); return; } catch (e) { if (e.name === 'AbortError') return; } }
  const a = document.createElement('a'); a.href = url; a.download = name; document.body.append(a); a.click(); a.remove(); $('saveMsg').textContent = '저장했어요. 파일이 안 보이면 사진을 길게 눌러 저장하세요.';
}
function reset() { S.shots = []; S.retake = null; S.filter = 'none'; blob = null; $('startMsg').textContent = ''; $('album').textContent = '앨범에서 고르기'; filters(); preview(); show('start'); }
const filters = () => chips($('filters'), Object.entries(FILTERS).map(([k, f]) => [k, f.name]), 'filter', () => develop());

$('go').onclick = () => { S.shots = []; S.retake = null; $('startMsg').textContent = ''; $('album').textContent = '앨범에서 고르기'; enterShoot(); };
$('album').onclick = () => { S.retake = null; pick(true); };
$('file').onchange = picked;
$('file').addEventListener('cancel', () => { S.retake = null; });
$('shutter').onclick = shoot; $('save').onclick = save; $('again').onclick = reset;
$('back').onclick = () => { stop(); closeCamera(); if (S.retake !== null) { S.retake = null; show('result'); } else reset(); };
$('flip').onclick = async () => { S.facing = S.facing === 'user' ? 'environment' : 'user'; await enterShoot(); };
document.addEventListener('visibilitychange', () => { if (document.hidden && !$('shoot').hidden) { stop(); $('shootMsg').textContent = '화면을 벗어나서 멈췄어요. 다시 시작하면 이어서 찍어요.'; } });

// ── 배경 ──
wall().toBlob(b => { document.body.style.backgroundImage = `url(${URL.createObjectURL(b)})`; });
let lw = 0; const garland = () => { if (innerWidth === lw) return; lw = innerWidth; $('lights').style.backgroundImage = `url(${lights(lw).toDataURL()})`; }; garland(); addEventListener('resize', garland);
if (!matchMedia('(prefers-reduced-motion:reduce)').matches) {
  const c = $('snow'), x = c.getContext('2d'); let W, H, last = 0; const size = () => { W = c.width = innerWidth; H = c.height = innerHeight; }; size(); addEventListener('resize', size);
  const fl = Array.from({ length: 38 }, () => ({ x: Math.random(), y: Math.random(), r: 1 + Math.random() * 2.2, p: Math.random() * 7 }));
  const tick = t => { requestAnimationFrame(tick); if (t - last < 33) return; const dt = Math.min(t - last, 100) / 1000; last = t; x.clearRect(0, 0, W, H); if (document.body.dataset.step === 'shoot') return; x.fillStyle = 'rgba(255,250,240,.7)'; for (const f of fl) { f.y += dt * f.r * .022; if (f.y > 1.02) { f.y = -.02; f.x = Math.random(); } x.beginPath(); x.arc(f.x * W + Math.sin(t / 1800 + f.p) * 14, f.y * H, f.r, 0, 7); x.fill(); } }; requestAnimationFrame(tick);
}
// 글꼴이 있어야 프레임 글자가 제대로 그려집니다
const boot = () => { chips($('layouts'), Object.entries(LAYOUTS).map(([k, l]) => [k, l.name]), 'layout', () => { S.shots = []; $('startMsg').textContent = ''; $('album').textContent = '앨범에서 고르기'; preview(); }); chips($('timers'), [[3, '3초'], [5, '5초'], [10, '10초']], 'timer'); filters(); frameButtons(); preview(); };
Promise.race([Promise.all([document.fonts.load('40px "Yeon Sung"', '빤지네컷'), document.fonts.load('40px "Gowun Dodum"', '2026.')]), wait(4000)]).then(boot, boot);
})();
