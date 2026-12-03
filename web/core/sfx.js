import { THEME } from './scene.js';
const MAGIC = THEME === 'magic';
// Sound effects synthesised with the Web Audio API (no audio files, nothing to license or download).
// Browsers only allow sound after a tap/click: call unlockAudio() inside a click handler.

let ctx = null;
const store = { get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch {} } };
let muted = store.get('wa:mute') === '1';

function ac() {
  if (!ctx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return null; ctx = new C(); }
  if (ctx.state === 'suspended') ctx.resume();
  return ctx;
}
export function unlockAudio() { ac(); }

function tone(freq, at = 0, dur = .15, { type = 'sine', vol = .18, to } = {}) {
  if (muted) return;
  const c = ac(); if (!c) return;
  const t = c.currentTime + at, o = c.createOscillator(), g = c.createGain();
  o.type = type; o.frequency.setValueAtTime(freq, t);
  if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .01); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  o.connect(g).connect(c.destination); o.start(t); o.stop(t + dur + .02);
}
// short burst of filtered noise (snare / whoosh)
function noise(at = 0, dur = .08, { vol = .12, freq = 1800, q = .8, to } = {}) {
  if (muted) return;
  const c = ac(); if (!c) return;
  const t = c.currentTime + at, len = Math.ceil(c.sampleRate * dur), buf = c.createBuffer(1, len, c.sampleRate), d = buf.getChannelData(0);
  for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
  const src = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
  src.buffer = buf; f.type = 'bandpass'; f.frequency.setValueAtTime(freq, t); f.Q.value = q;
  if (to) f.frequency.exponentialRampToValueAtTime(to, t + dur);
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  src.connect(f).connect(g).connect(c.destination); src.start(t);
}
const arp = (notes, step = .08, opts) => notes.forEach((f, i) => tone(f, i * step, .25, opts));

export const sfx = {
  pop: () => tone(520, 0, .12, { type: 'triangle', to: 880, vol: .15 }),              // player joins / button
  start: () => arp([392, 523, 659, 784, 1047], .09, { type: 'triangle', vol: .16 }),   // round starts
  tick: () => tone(1200, 0, .06, { type: 'square', vol: .08 }),                         // last 10 seconds (louder)
  clock: (s) => tone(s % 2 ? 1500 : 1100, 0, .03, { type: 'sine', vol: .045 }),          // tick-tock every second
  guess: () => tone(660, 0, .08, { type: 'triangle', vol: .07, to: 880 }),               // someone guessed (host)
  far: () => tone(220, 0, .18, { type: 'sine', vol: .14, to: 160 }),                    // red guess
  warm: () => arp([440, 554], .07, { type: 'triangle', vol: .12 }),                     // orange guess
  close: () => arp([659, 880, 1109], .06, { type: 'triangle', vol: .13 }),              // green guess
  correct: () => arp([784, 988, 1175, 1568, 2093], .07, { type: 'sine', vol: .18 }),    // found it
  wrong: () => tone(196, 0, .22, { type: 'sawtooth', vol: .06, to: 147 }),             // Davini wrong
  unlock: () => { tone(300, 0, .35, { type: 'sine', vol: .08, to: 1200 }); arp([1047, 1319], .1, { vol: .12 }); }, // code cracked
  drum: (big = false) => { tone(big ? 90 : 130, 0, big ? .5 : .3, { type: 'sine', vol: .35, to: 45 }); noise(0, .06, { vol: .08, freq: 900 }); }, // 3-2-1 beats
  drumroll: (sec = 1.6) => { const n = Math.round(sec / .045); for (let i = 0; i < n; i++) noise(i * .045, .05, { vol: .03 + .09 * i / n, freq: 2200 }); tone(80, sec, .6, { vol: .35, to: 40 }); noise(sec, .5, { vol: .2, freq: 6000, q: .3 }); },
  heartbeat: () => { tone(70, 0, .16, { vol: .3, to: 45 }); tone(65, .2, .16, { vol: .22, to: 42 }); },     // last 30 s
  whoosh: () => noise(0, .45, { vol: .12, freq: 400, to: 3000, q: 1.2 }),                              // banner flies in
  sparkle: () => arp([1568, 2093, 2637, 3136], .05, { type: 'sine', vol: .07 }),                      // new hint
  fanfare: () => { arp([523, 659, 784], .12, { type: 'triangle', vol: .16 }); tone(1047, .4, .7, { type: 'triangle', vol: .18 }); }, // reveal
};
export const guessSound = color => ({ gold: sfx.correct, green: sfx.close, orange: sfx.warm, red: sfx.far })[color]?.();

// Gentle lobby music: pentatonic melody over a soft bass, generated on the fly.
let musicTimer = null;
export function startMusic() {
  if (musicTimer || muted || !ac()) return;
  if (MAGIC) { musicTimer = carol(WISH, 112, .8); return; }
  const scale = [523, 587, 659, 784, 880, 1047], bass = [131, 175, 196, 165];
  let step = 0;
  musicTimer = setInterval(() => {
    if (muted) return;
    if (step % 8 === 0) tone(bass[(step / 8) % 4], 0, 1.6, { type: 'sine', vol: .07 });
    if (Math.random() < .7) tone(scale[Math.floor(Math.random() * scale.length)], 0, .5, { type: 'triangle', vol: .045 });
    step++;
  }, 260);
}
export function stopMusic() { clearInterval(musicTimer); musicTimer = null; stopGameMusic(); }

// In-game music (big screen only): bouncy C–Am–F–G loop, bass + arpeggio + hi-hat.
// setGameMusicFast(true) in the last 30 s: faster tempo, busier hi-hat, octave up — builds tension.
const CHORDS = [[262, 330, 392], [220, 262, 330], [175, 220, 262], [196, 247, 294]];
const BASS = [131, 110, 87, 98];
let game = { timer: null, fast: false, step: 0 };
function gameStep() {
  if (muted) return;
  const s = game.step++, bar = Math.floor(s / 8) % 4, beat = s % 8, ch = CHORDS[bar], up = game.fast ? 2 : 1;
  if (beat % 4 === 0) tone(BASS[bar], 0, .35, { type: 'triangle', vol: .11 });
  if (beat % 4 === 2) tone(BASS[bar] * 1.5, 0, .2, { type: 'triangle', vol: .07 });
  tone(ch[[0, 1, 2, 1][beat % 4]] * 2 * up, 0, .14, { type: 'square', vol: .022 });
  if (game.fast || beat % 2 === 1) noise(0, .03, { vol: game.fast ? .035 : .025, freq: 8000, q: .5 });
  if (beat === 0 && bar === 0) tone(ch[2] * 4, 0, .3, { type: 'sine', vol: .03 });
}
function schedule() { clearInterval(game.timer); game.timer = MAGIC ? carol(JINGLE, game.fast ? 200 : 150, 1, true) : setInterval(gameStep, game.fast ? 170 : 230); }
export function startGameMusic({ fast = false } = {}) { if (game.timer && game.fast === fast) return; game.fast = fast; game.step = 0; if (!ac()) return; schedule(); }
export function setGameMusicFast(on) { if (!game.timer || game.fast === on) return; game.fast = on; schedule(); }
export function stopGameMusic() { clearInterval(game.timer); game.timer = null; }
export const gameMusicOn = () => !!game.timer;

export function muteButton() {
  const b = document.createElement('button');
  b.className = 'mute'; b.type = 'button';
  const draw = () => { b.textContent = muted ? '🔇' : '🔊'; b.setAttribute('aria-label', muted ? 'Sound off. Turn sound on' : 'Sound on. Turn sound off'); b.setAttribute('aria-pressed', String(muted)); };
  b.onclick = () => { muted = !muted; store.set('wa:mute', muted ? '1' : '0'); if (muted) stopMusic(); else { unlockAudio(); sfx.pop(); } draw(); b.dispatchEvent(new CustomEvent('mutechange', { bubbles: true, detail: muted })); };
  draw();
  return b;
}
export const isMuted = () => muted;

// ── Unwrap the Magic: public-domain carols on a music-box voice with sleigh bells ──
// note:eighths, e.g. 'E4:2' = quarter note. Each tune loops; bass gives the bar's root.
const JINGLE = { bar: 8, bass: 'C3 C3 C3 C3 F3 C3 G3 G3 C3 C3 C3 C3 F3 C3 G3 C3',
  tune: 'E4:2 E4:2 E4:4 E4:2 E4:2 E4:4 E4:2 G4:2 C4:3 D4:1 E4:8 F4:2 F4:2 F4:3 F4:1 F4:2 E4:2 E4:2 E4:1 E4:1 E4:2 D4:2 D4:2 E4:2 D4:4 G4:4 '
      + 'E4:2 E4:2 E4:4 E4:2 E4:2 E4:4 E4:2 G4:2 C4:3 D4:1 E4:8 F4:2 F4:2 F4:3 F4:1 F4:2 E4:2 E4:2 E4:1 E4:1 G4:2 G4:2 F4:2 D4:2 C4:8' }; // Jingle Bells (1857)
const WISH = { bar: 6, bass: 'G3 C3 A3 D3 E3 C3 D3 G3',
  tune: 'G4:2 G4:1 A4:1 G4:1 F#4:1 E4:2 E4:2 E4:2 A4:2 A4:1 B4:1 A4:1 G4:1 F#4:2 D4:2 D4:2 B4:2 B4:1 C5:1 B4:1 A4:1 G4:2 E4:2 D4:1 D4:1 E4:2 A4:2 F#4:2 G4:4 D4:2' }; // We Wish You a Merry Christmas (trad.)
const DECK = { bar: 8, bass: 'C3 C3 G3 C3 C3 C3 G3 C3',
  tune: 'G4:3 F4:1 E4:2 D4:2 C4:2 D4:2 E4:2 C4:2 D4:1 E4:1 F4:1 D4:1 E4:3 D4:1 C4:2 B3:2 C4:4 '
      + 'G4:3 F4:1 E4:2 D4:2 C4:2 D4:2 E4:2 C4:2 D4:1 E4:1 F4:1 D4:1 E4:3 D4:1 C4:2 B3:2 C4:4' }; // Deck the Halls (trad.)
const hz = n => { const m = /^([A-G])(#?)(\d)$/.exec(n); return 440 * 2 ** (({ C: -9, D: -7, E: -5, F: -4, G: -2, A: 0, B: 2 }[m[1]] + (m[2] ? 1 : 0) + (m[3] - 4) * 12) / 12); };
const bells = (vol = .04) => { for (let i = 0; i < 4; i++) noise(i * .035, .07, { vol, freq: 7500, q: 3 }); };
function carol(song, bpm, vol = 1, sleigh = false) {
  const notes = []; let at = 0;
  for (const t of song.tune.split(' ')) { const [n, len] = t.split(':'); notes.push([at, hz(n), +len]); at += +len; }
  const bass = song.bass.split(' ').map(hz), len = at, eighth = 60 / bpm / 2;
  let step = 0;
  return setInterval(() => {
    if (muted) return;
    const s = step++ % len;
    for (const [t, f, l] of notes) if (t === s) { tone(f, 0, l * eighth * 1.8, { type: 'sine', vol: .1 * vol }); tone(f * 2, 0, l * eighth, { type: 'triangle', vol: .025 * vol }); }
    if (s % song.bar === 0) tone(bass[(s / song.bar) % bass.length], 0, song.bar * eighth, { type: 'triangle', vol: .07 * vol });
    if (sleigh && s % 2 === 0) bells(.03 * vol);
  }, eighth * 1000);
}
export function podiumMusic() { stopMusic(); if (MAGIC && !muted && ac()) musicTimer = carol(DECK, 120, 1, true); else sfx.fanfare(); }
// festive sound effects: add sleigh bells to the happy moments
if (MAGIC) for (const k of ['start', 'correct', 'fanfare', 'unlock', 'sparkle']) { const f = sfx[k]; sfx[k] = (...a) => { f(...a); bells(.05); }; }
