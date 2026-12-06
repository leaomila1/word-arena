// Christmas Fan Quiz (แฟนพันธุ์แท้คริสต์มาส): teacher-only big-screen quiz, no server, students answer out loud.
// Four rounds: billboards, jigsaw, five clues, fast picture. 3-minute timer with the same suspense effects as Word Arena.
import { h, $, show } from '../../core/dom.js';
import { mountSky, confetti, FLAGS, THEME } from '../../core/scene.js';
import { sfx, unlockAudio, startMusic, stopMusic, muteButton, startGameMusic, setGameMusicFast, stopGameMusic } from '../../core/sfx.js';
import { tension, calm, banner, drumroll, countdown, pauseOverlay } from '../../core/fx.js';
import { renderTimer } from '../../core/timer.js';
import { QUESTIONS } from './data.js';

export const ROUND_MS = 180_000, PIECES = 16, CLUES = 5, FLASH_MS = 3000;
const LANGS = ['en', 'fr', 'ru', 'ko', 'zh'];
const ROUNDS = {
  billboard: { icon: '🪧', en: 'Billboards', th: 'เปิดป้ายตอบคำถาม' },
  jigsaw: { icon: '🧩', en: 'Jigsaw', th: 'จิ๊กซอว์ค่อย ๆ เปิดรูป' },
  clues: { icon: '🔎', en: 'Five Clues', th: 'เปิดคำใบ้ทีละป้าย' },
  fast: { icon: '⚡', en: 'Fast Picture', th: 'ดูรูปแวบเดียวแล้วตอบ' },
};
const flagImg = (lang, cls = 'fp-flag') => h('img', { class: cls, src: `vendor/openmoji/${FLAGS[lang]}.svg`, alt: '' });

// how many pieces/clues are open after `elapsed` ms (always at least one clue; jigsaw starts fully covered)
export const autoOpen = (round, elapsed) => round === 'clues'
  ? Math.min(CLUES, 1 + Math.floor(elapsed / (ROUND_MS / CLUES)))
  : Math.min(PIECES, Math.floor(elapsed / (ROUND_MS / PIECES)));

// ---------- progress (which questions were played), kept on this device ----------
const KEY = 'fp:done';
const done = (() => { try { return new Set(JSON.parse(localStorage.getItem(KEY) || '[]')); } catch { return new Set(); } })();
const save = () => { try { localStorage.setItem(KEY, JSON.stringify([...done])); } catch {} };

// preload photos so they are ready (and cached) before the show
const imgCache = new Map();
for (const q of QUESTIONS) if (q.image) { const i = new Image(); i.src = q.image.url; i.alt = ''; imgCache.set(q.id, i); }
const photo = q => { const i = imgCache.get(q.id).cloneNode(); i.className = 'fp-photo'; i.onerror = () => i.replaceWith(h('p', { class: 'fp-photo-err', lang: 'th' }, 'โหลดรูปไม่ได้ ตรวจอินเทอร์เน็ต (รูปมาจาก Wikimedia Commons)')); return i; };

// ---------- menu ----------
function menu() {
  stopTimer(); calm(); pauseOverlay(false); stopGameMusic(); startMusic();
  $('#rounds').replaceChildren(...Object.entries(ROUNDS).map(([r, info]) => {
    const qs = QUESTIONS.filter(q => q.round === r);
    return h('div', { class: 'card stack fp-round' },
      h('h2', { style: 'margin:0' }, `${info.icon} ${info.en}`), h('p', { class: 'muted', lang: 'th', style: 'margin:0' }, info.th),
      r === 'billboard'
        ? h('button', { class: 'btn btn--go', onclick: () => { sfx.pop(); board(); } }, `Open board (${qs.filter(q => done.has(q.id)).length}/${qs.length}) ▶`)
        : h('div', { class: 'fp-picks' }, ...qs.map(q => h('button', { class: `btn ${done.has(q.id) ? 'btn--ghost fp-done' : 'btn--sun'}`, 'aria-label': `${info.en} ${q.lang}`, onclick: () => start(q) }, flagImg(q.lang), done.has(q.id) ? ' ✓' : ''))));
  }));
  show('menu');
}

// ---------- billboard board ----------
function board() {
  stopTimer(); calm(); show('board');
  const qs = QUESTIONS.filter(q => q.round === 'billboard');
  $('#board').replaceChildren(...qs.map((q, i) => {
    const b = h('button', { class: `fp-bill${done.has(q.id) ? ' fp-bill--done' : ''}`, 'aria-label': `Billboard ${i + 1}` },
      h('span', { class: 'fp-bill-panel' }, h('span', { class: 'fp-bill-front' }, flagImg(q.lang, 'fp-bill-flag'), h('b', {}, String(i + 1))), h('span', { class: 'fp-bill-back' }, '?')),
      h('span', { class: 'fp-bill-legs' }));
    b.onclick = () => { unlockAudio(); b.classList.add('flip'); sfx.whoosh(); setTimeout(() => start(q), 700); };
    return b;
  }));
}

// ---------- one question ----------
let cur = null, lastRound = null, stop = null, endsAt = 0, left = ROUND_MS, paused = false, opened = 0;
function stopTimer() { stop?.(); stop = null; }

async function start(q) {
  unlockAudio(); stopMusic(); calm();
  cur = q; opened = 0; paused = false; left = ROUND_MS;
  const info = ROUNDS[q.round];
  $('#playTitle').replaceChildren(`${info.icon} ${info.en} `, flagImg(q.lang));
  $('#pause').textContent = '⏸ Pause';
  $('#credit').textContent = q.image ? `Photo: ${q.image.author} · ${q.image.license} · Wikimedia Commons` : '';
  const more = $('#more');
  more.hidden = q.round === 'billboard';
  more.textContent = { jigsaw: '🧩 Open a piece', clues: '🔎 Next clue', fast: '👀 Show again' }[q.round] ?? '';
  more.onclick = () => (q.round === 'fast' ? flash() : (opened++, draw(true)));
  $('#stage').replaceChildren(...build(q));
  show('play');
  await countdown();
  if (cur !== q) return;
  if (q.round === 'fast') await flash();
  endsAt = Date.now() + left; run(); startGameMusic();
}

function build(q) {
  const ask = () => [h('p', { class: 'fp-q' }, q.q_en), h('p', { class: 'fp-q-th', lang: 'th' }, q.q_th)];
  if (q.round === 'billboard') return [h('div', { class: 'fp-sign' }, ...ask())];
  if (q.round === 'jigsaw') {
    const tiles = Array.from({ length: PIECES }, (_, i) => h('span', { class: 'fp-tile', style: `--d:${i % 4 + Math.floor(i / 4)}` }, String(i + 1)));
    const order = tiles.map((_, i) => i).sort(() => Math.random() - .5);
    return [h('div', { class: 'fp-jig', 'data-order': order.join(',') }, photo(q), h('div', { class: 'fp-tiles' }, ...tiles)), ...ask()];
  }
  if (q.round === 'clues') return [h('ol', { class: 'fp-clues' }, ...q.clues_en.map((c, i) =>
    h('li', { class: 'fp-clue' }, h('span', { class: 'fp-clue-n' }, String(i + 1)), h('span', { class: 'fp-clue-t' }, h('b', {}, c), h('small', { lang: 'th' }, q.clues_th[i]))))),
    h('p', { class: 'fp-q' }, 'What is it?'), h('p', { class: 'fp-q-th', lang: 'th' }, 'คืออะไร')];
  return [h('div', { class: 'fp-flash' }, h('span', { class: 'fp-flash-cover' }, '📷')), ...ask()];
}

// open jigsaw pieces / clues up to `opened`
function draw(manual = false) {
  const q = cur;
  if (q.round === 'jigsaw') {
    const jig = $('.fp-jig'); if (!jig) return;
    opened = Math.min(opened, PIECES);
    const order = jig.dataset.order.split(',').map(Number), tiles = jig.querySelectorAll('.fp-tile');
    order.forEach((t, i) => { if (i < opened && !tiles[t].classList.contains('gone')) { tiles[t].classList.add('gone'); manual ? sfx.pop() : sfx.sparkle(); } });
  } else if (q.round === 'clues') {
    opened = Math.min(opened, CLUES);
    document.querySelectorAll('.fp-clue').forEach((c, i) => { if (i < opened && !c.classList.contains('open')) { c.classList.add('open'); sfx.sparkle(); } });
    $('#more').disabled = opened >= CLUES;
  }
  if (q.round === 'jigsaw') $('#more').disabled = opened >= PIECES;
}

// fast round: picture on screen for 3 seconds, then hidden again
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
  if (!cur || $('#timer').textContent === '0:00') return;
  paused = !paused; $('#pause').textContent = paused ? '▶ Continue' : '⏸ Pause';
  pauseOverlay(paused);
  if (paused) { stopTimer(); stopGameMusic(); }
  else { endsAt = Date.now() + left; sfx.start(); run(); startGameMusic({ fast: left <= 30_000 }); }
};

$('#reveal').onclick = async () => {
  const q = cur; if (!q) return;
  stopTimer(); stopGameMusic(); pauseOverlay(false); cur = null;
  await drumroll();
  done.add(q.id); save(); lastRound = q.round;
  sfx.fanfare(); confetti(70);
  $('#answerCard').replaceChildren(h('div', { class: 'card stack center pop fp-answer' },
    h('p', { class: 'head muted row center', style: 'margin:0;font-size:22px;gap:8px' }, `The answer · ${q.country}`, flagImg(q.lang)),
    h('div', { class: 'answer fp-answer-en' }, q.a_en), h('p', { class: 'fp-answer-th', lang: 'th' }, q.a_th),
    q.image ? h('figure', { class: 'fp-fig' }, photo(q), h('figcaption', {}, h('a', { href: q.image.page, target: '_blank', rel: 'noopener' }, `Photo: ${q.image.author}`), ` · ${q.image.license} · Wikimedia Commons`)) : null,
    h('p', { class: 'fp-note' }, q.note_en), h('p', { class: 'fp-note muted', lang: 'th' }, q.note_th)));
  show('answer');
};

document.querySelectorAll('.js-menu').forEach(b => (b.onclick = menu));
$('.js-back').onclick = () => (lastRound === 'billboard' ? board() : menu());
$('#reset').onclick = () => { if (confirm('Clear the ✓ marks and play every question again?')) { done.clear(); save(); menu(); } };
$('#themeBtn').textContent = THEME === 'magic' ? '☀️ Sky theme' : '❄️ Magic theme';
$('#themeBtn').onclick = () => { try { localStorage.setItem('wa:theme', THEME === 'magic' ? 'sky' : 'magic'); } catch {} location.reload(); };
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('[data-view=play]').hidden && confirm('Leave this question?')) menu(); });

mountSky(); document.body.append(muteButton());
menu();
