// Christmas Fan Quiz (แฟนพันธุ์แท้คริสต์มาส): teacher-only big-screen quiz, no server, students answer out loud.
// A board of 30 emoji billboards; each hides a shuffled question of one of four kinds, so nobody can guess what comes next.
// 3-minute timer with the same suspense effects as Word Arena.
import { h, $, show } from '../../core/dom.js';
import { mountSky, confetti, FLAGS, THEME } from '../../core/scene.js';
import { sfx, unlockAudio, startMusic, stopMusic, muteButton, startGameMusic, setGameMusicFast, stopGameMusic } from '../../core/sfx.js';
import { tension, calm, banner, drumroll, countdown, pauseOverlay } from '../../core/fx.js';
import { renderTimer } from '../../core/timer.js';
import { QUESTIONS, FACES } from './data.js';

export const ROUND_MS = 180_000, PIECES = 16, CLUES = 5, FLASH_MS = 3000;
const KINDS = {
  billboard: { icon: '❓', en: 'Question', th: 'คำถามปริศนา' },
  jigsaw: { icon: '🧩', en: 'Jigsaw', th: 'จิ๊กซอว์' },
  clues: { icon: '🔎', en: 'Five Clues', th: 'คำใบ้ 5 ป้าย' },
  fast: { icon: '⚡', en: 'Flash Photo', th: 'รูปแวบเดียว' },
};
const emoji = (hex, cls) => h('img', { class: cls, src: `vendor/openmoji/${hex}.svg`, alt: '' });

// how many pieces/clues are open after `elapsed` ms (always at least one clue; jigsaw starts fully covered)
export const autoOpen = (kind, elapsed) => kind === 'clues'
  ? Math.min(CLUES, 1 + Math.floor(elapsed / (ROUND_MS / CLUES)))
  : Math.min(PIECES, Math.floor(elapsed / (ROUND_MS / PIECES)));
console.assert(autoOpen('clues', 0) === 1 && autoOpen('clues', ROUND_MS) === 5 && autoOpen('jigsaw', 0) === 0 && autoOpen('jigsaw', ROUND_MS) === 16, 'autoOpen');

// ---------- game state on this device: which question sits behind which billboard, and which are done ----------
const KEY = 'fp:game';
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
let game = (() => { try { const g = JSON.parse(localStorage.getItem(KEY)); if (g?.order?.length === QUESTIONS.length && g.order.every(id => QUESTIONS.some(q => q.id === id))) return g; } catch {} return null; })();
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(game)); } catch {} };
const byId = id => QUESTIONS.find(q => q.id === id);

// preload photos so they are ready (and cached) before the show
const imgCache = new Map();
for (const q of QUESTIONS) if (q.image) { const i = new Image(); i.src = q.image.url; i.alt = ''; imgCache.set(q.id, i); }
const photo = q => { const i = imgCache.get(q.id).cloneNode(); i.className = 'fp-photo'; i.onerror = () => i.replaceWith(h('p', { class: 'fp-photo-err', lang: 'th' }, 'โหลดรูปไม่ได้ ตรวจอินเทอร์เน็ต (รูปมาจาก Wikimedia Commons)')); return i; };

// ---------- start screen ----------
function start() {
  stopTimer(); calm(); pauseOverlay(false); stopGameMusic(); startMusic(); document.body.classList.remove('fp-playing');
  const left = game ? game.order.length - game.done.length : 0;
  $('#resume').hidden = !game || left === 0;
  $('#resume').textContent = `↩ Continue (${left} left)`;
  show('start');
}
$('#startFaces').append(...FACES.slice(0, 7).map(f => emoji(f, 'fp-face')));
$('#newGame').onclick = () => {
  unlockAudio(); sfx.pop();
  if (game && game.done.length && game.done.length < game.order.length && !confirm('Start a new game? The billboards will be shuffled again.')) return;
  game = { order: shuffle(QUESTIONS.map(q => q.id)), done: [] }; save(); board();
};
$('#resume').onclick = () => { unlockAudio(); sfx.pop(); board(); };

// ---------- billboard board ----------
function board() {
  stopTimer(); calm(); pauseOverlay(false); stopGameMusic(); startMusic(); document.body.classList.remove('fp-playing');
  $('#left').textContent = `${game.order.length - game.done.length} / ${game.order.length} left`;
  $('#board').replaceChildren(...game.order.map((id, i) => {
    const q = byId(id), done = game.done.includes(id), k = KINDS[q.round];
    const b = h('button', { class: `fp-bill${done ? ' fp-bill--done' : ''}`, 'aria-label': `Billboard ${i + 1}${done ? ', already played' : ''}` },
      h('span', { class: 'fp-bill-panel' },
        h('span', { class: 'fp-bill-front' }, emoji(FACES[i], 'fp-bill-emoji'), h('b', {}, String(i + 1))),
        h('span', { class: 'fp-bill-back' }, h('span', { class: 'fp-bill-kind' }, k.icon), h('small', {}, k.en))),
      h('span', { class: 'fp-bill-legs' }));
    b.onclick = () => {
      unlockAudio(); stopMusic(); b.classList.add('flip'); sfx.whoosh();
      setTimeout(() => banner(h('b', {}, `${k.icon} ${k.en}!  `, h('span', { lang: 'th' }, k.th)), { tone: 'hint', ms: 1800, sound: 'pop' }), 500);
      setTimeout(() => play(q), 1700);
    };
    return b;
  }));
  show('board');
}

// ---------- one question ----------
let cur = null, stop = null, endsAt = 0, left = ROUND_MS, paused = false, opened = 0;
function stopTimer() { stop?.(); stop = null; }

async function play(q) {
  cur = q; opened = 0; paused = false; left = ROUND_MS;
  const k = KINDS[q.round];
  document.body.classList.add('fp-playing');
  $('#playTitle').textContent = `${k.icon} ${k.en}`;
  $('#pause').textContent = '⏸ Pause';
  $('#credit').textContent = q.image ? `Photo: ${q.image.author} · ${q.image.license} · Wikimedia Commons` : '';
  const more = $('#more');
  more.hidden = q.round === 'billboard'; more.disabled = false;
  more.textContent = { jigsaw: '🧩 Open a piece', clues: '🔎 Next clue', fast: '👀 Show again' }[q.round] ?? '';
  more.onclick = () => (q.round === 'fast' ? flash() : (opened++, draw(true)));
  $('#stage').className = `card fp-stage fp-stage--${q.round}`;
  $('#stage').replaceChildren(...build(q));
  $('#timer').textContent = '3:00';
  show('play');
  await countdown();
  if (cur !== q) return;
  if (q.round === 'fast') await flash();
  if (cur !== q) return;
  endsAt = Date.now() + left; run(); startGameMusic();
}

function build(q) {
  const ask = (en = q.q_en, th = q.q_th) => h('div', { class: 'fp-ask' }, h('p', { class: 'fp-q' }, en), h('p', { class: 'fp-q-th', lang: 'th' }, th));
  if (q.round === 'billboard') return [h('div', { class: 'fp-sign' }, ask())];
  if (q.round === 'jigsaw') {
    const tiles = Array.from({ length: PIECES }, (_, i) => h('span', { class: 'fp-tile', style: `--d:${i % 4 + Math.floor(i / 4)}` }, String(i + 1)));
    return [h('div', { class: 'fp-media fp-jig', 'data-order': shuffle(tiles.map((_, i) => i)).join(',') }, photo(q), h('div', { class: 'fp-tiles' }, ...tiles)), ask()];
  }
  if (q.round === 'clues') return [h('ol', { class: 'fp-clues' }, ...q.clues_en.map((c, i) =>
    h('li', { class: 'fp-clue' }, h('span', { class: 'fp-clue-n' }, String(i + 1)), h('span', { class: 'fp-clue-t' }, h('b', {}, c), h('small', { lang: 'th' }, q.clues_th[i]))))),
    ask('What is it?', 'คืออะไร')];
  return [h('div', { class: 'fp-media fp-flash' }, h('span', { class: 'fp-flash-cover' }, '📷')), ask()];
}

// open jigsaw pieces / clues up to `opened`
function draw(manual = false) {
  if (cur.round === 'jigsaw') {
    const jig = $('.fp-jig'); if (!jig) return;
    opened = Math.min(opened, PIECES);
    const tiles = jig.querySelectorAll('.fp-tile');
    jig.dataset.order.split(',').map(Number).forEach((t, i) => { if (i < opened && !tiles[t].classList.contains('gone')) { tiles[t].classList.add('gone'); manual ? sfx.pop() : sfx.sparkle(); } });
    $('#more').disabled = opened >= PIECES;
  } else if (cur.round === 'clues') {
    opened = Math.min(opened, CLUES);
    document.querySelectorAll('.fp-clue').forEach((c, i) => { if (i < opened && !c.classList.contains('open')) { c.classList.add('open'); sfx.sparkle(); } });
    $('#more').disabled = opened >= CLUES;
  }
}

// flash photo: on screen for 3 seconds, then hidden again
async function flash() {
  const box = $('.fp-flash'); if (!box) return;
  const p = photo(cur); box.append(p); box.classList.add('on'); sfx.whoosh();
  $('#more').disabled = true;
  await new Promise(r => setTimeout(r, FLASH_MS));
  p.remove(); box.classList.remove('on'); $('#more').disabled = false;
}

function run() {
  stopTimer();
  stop = renderTimer($('#timer'), endsAt, { onTick: s => {
    left = s * 1000;
    tension(s, { heartbeat: true }); setGameMusicFast(s <= 30);
    if (s > 0) s <= 10 ? sfx.tick() : sfx.clock(s);
    if (cur.round === 'jigsaw' || cur.round === 'clues') { opened = Math.max(opened, autoOpen(cur.round, ROUND_MS - s * 1000)); draw(); }
    if (s === 0) { stopGameMusic(); calm(); sfx.drum(true); banner(h('b', {}, "⏰ Time's up!  ", h('span', { lang: 'th' }, 'หมดเวลา')), { tone: 'hint', sound: 'whoosh' }); }
  } });
}

$('#pause').onclick = () => {
  if (!cur || (!stop && !paused) || $('#timer').textContent === '0:00') return;
  paused = !paused; $('#pause').textContent = paused ? '▶ Continue' : '⏸ Pause';
  pauseOverlay(paused);
  if (paused) { stopTimer(); stopGameMusic(); }
  else { endsAt = Date.now() + left; sfx.start(); run(); startGameMusic({ fast: left <= 30_000 }); }
};

$('#reveal').onclick = async () => {
  const q = cur; if (!q) return;
  stopTimer(); stopGameMusic(); calm(); pauseOverlay(false); cur = null;
  await drumroll();
  if (!game.done.includes(q.id)) game.done.push(q.id); save();
  sfx.fanfare(); confetti(70); document.body.classList.remove('fp-playing');
  $('#answerCard').replaceChildren(h('div', { class: 'card stack center pop fp-answer' },
    h('p', { class: 'head muted row center', style: 'margin:0;font-size:22px;gap:8px' }, `The answer · ${q.country}`, emoji(FLAGS[q.lang], 'fp-flag')),
    h('div', { class: 'answer fp-answer-en' }, q.a_en), h('p', { class: 'fp-answer-th', lang: 'th' }, q.a_th),
    q.image ? h('figure', { class: 'fp-fig' }, photo(q), h('figcaption', {}, h('a', { href: q.image.page, target: '_blank', rel: 'noopener' }, `Photo: ${q.image.author}`), ` · ${q.image.license} · Wikimedia Commons`)) : null,
    h('p', { class: 'fp-note' }, q.note_en), h('p', { class: 'fp-note muted', lang: 'th' }, q.note_th)));
  show('answer');
};

const back = () => (game.done.length >= game.order.length ? (sfx.fanfare(), confetti(150), start()) : board());
document.querySelectorAll('.js-start').forEach(b => (b.onclick = start));
document.querySelectorAll('.js-board').forEach(b => (b.onclick = back));
$('#themeBtn').textContent = THEME === 'magic' ? '☀️ Sky theme' : '❄️ Magic theme';
$('#themeBtn').onclick = () => { try { localStorage.setItem('wa:theme', THEME === 'magic' ? 'sky' : 'magic'); } catch {} location.reload(); };
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('[data-view=play]').hidden && confirm('Leave this question? It stays on the board.')) { cur = null; board(); } });

mountSky(); document.body.append(muteButton());
start();
