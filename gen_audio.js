"use strict";
/* builds audio/tts/<hash>.mp3 for every text the app speaks */
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const https = require('https');

const appPath = process.argv[2] || '_site/farah/app.js';
const outDir = process.argv[3] || '_site/farah/audio/tts';

function ttsHash(s) {
  let h = 5381;
  for (let i = 0; i < s.length; i++) h = ((h * 33) ^ s.charCodeAt(i)) >>> 0;
  return h.toString(36);
}

const ctx = { console: console, setTimeout: setTimeout, clearTimeout: clearTimeout, localStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} }, navigator: { language: 'ar' } };
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(appPath, 'utf8'), ctx, { filename: 'app.js' });

const raw = vm.runInContext(`(function () {
  var out = [];
  function add(t) { if (t) out.push(String(t)); }
  function take(q) { if (!q) return; add(q.speakText || q.instruction); add('تلميح. ' + q.hint); }
  ARABIC_BRAILLE.forEach(function (L) { add(letterSpeech(L)); add('حرف ' + L.name); add(L.name); });
  EXERCISE_MODES.forEach(function (mode) {
    for (var k = 0; k < 400; k++) {
      try {
        take(generateQuestion({ modeId: mode.id, index: (k % 5) + 1, paramLetter: null, fixedWord: '', family: FAMILIES[k % FAMILIES.length], total: 5, wrongThisQuestion: 0, lastKey: '' }));
      } catch (e) {}
    }
  });
  ARABIC_BRAILLE.forEach(function (L) {
    ['letter-from-dots', 'dots-from-letter', 'missing-dot', 'extra-dot', 'build-lab'].forEach(function (kind) {
      for (var k = 0; k < 5; k++) {
        try {
          take(generateQuestion({ modeId: kind, index: k + 1, paramLetter: L, fixedWord: '', family: null, total: 5, wrongThisQuestion: 0, lastKey: '' }));
        } catch (e) {}
      }
    });
  });
  ARABIC_WORDS.forEach(function (w) {
    try {
      take(generateQuestion({ modeId: 'word-build', index: 1, paramLetter: null, fixedWord: w, family: null, total: 1, wrongThisQuestion: 0, lastKey: '' }));
    } catch (e) {}
  });
  return JSON.stringify(Array.from(new Set(out)));
})()`, ctx);

const texts = JSON.parse(raw).filter(function (t) { return t && t.length <= 180; });
console.log('texts:', texts.length);
fs.mkdirSync(outDir, { recursive: true });

function fetchMp3(text) {
  return new Promise(function (resolve) {
    const url = 'https://translate.googleapis.com/translate_tts?ie=UTF-8&client=tw-ob&tl=ar&q=' + encodeURIComponent(text);
    const req = https.get(url, { headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36', 'Referer': 'https://translate.google.com/' }, timeout: 15000 }, function (res) {
      if (res.statusCode !== 200 || !/audio/.test(res.headers['content-type'] || '')) { res.resume(); return resolve(null); }
      const chunks = [];
      res.on('data', function (c) { chunks.push(c); });
      res.on('end', function () { resolve(Buffer.concat(chunks)); });
    });
    req.on('error', function () { resolve(null); });
    req.on('timeout', function () { req.destroy(); resolve(null); });
  });
}

(async function () {
  const todo = [];
  for (const t of texts) {
    const file = path.join(outDir, ttsHash(t) + '.mp3');
    if (fs.existsSync(file) && fs.statSync(file).size > 500) continue;
    todo.push({ text: t, file: file });
  }
  console.log('to fetch:', todo.length);
  let made = 0, failed = 0, i = 0;
  async function worker() {
    while (i < todo.length) {
      const job = todo[i++];
      const buf = await fetchMp3(job.text);
      if (buf && buf.length > 500) { fs.writeFileSync(job.file, buf); made++; } else { failed++; }
      await new Promise(function (r) { setTimeout(r, 80); });
    }
  }
  await Promise.all([worker(), worker(), worker(), worker()]);
  console.log('made:', made, 'failed:', failed);
})();
