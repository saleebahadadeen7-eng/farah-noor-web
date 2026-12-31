const TTS_ENDPOINT = 'https://translate.googleapis.com/translate_tts?ie=UTF-8&client=tw-ob&tl=ar&q=';
let ttsQueue = [];
let ttsAudio = null;
let ttsOpts = null;

function chunkForTts(text) {
  const words = String(text).replace(/\s+/g, ' ').trim().split(' ');
  const parts = [];
  let cur = '';
  words.forEach(function (w) {
    if (!cur) cur = w;
    else if ((cur + ' ' + w).length <= 160) cur += ' ' + w;
    else { parts.push(cur); cur = w; }
  });
  if (cur) parts.push(cur);
  return parts.length ? parts : [String(text)];
}

function stopSpeaking() {
  ttsQueue = [];
  if (ttsAudio) {
    try { ttsAudio.pause(); } catch (e) { /* لا شيء */ }
    ttsAudio = null;
  }
  try { if ('speechSynthesis' in window) window.speechSynthesis.cancel(); } catch (e) { /* لا شيء */ }
}

function speak(text, opts) {
  if (!text) return;
  stopSpeaking();
  ttsOpts = opts || {};
  ttsQueue = chunkForTts(text);
  playNextChunk();
}

function playNextChunk() {
  if (!ttsQueue.length) { ttsAudio = null; return; }
  const part = ttsQueue.shift();
  if (typeof Audio === 'undefined') { ttsQueue = []; speakLocal(part, ttsOpts); return; }
  const a = new Audio(TTS_ENDPOINT + encodeURIComponent(part));
  ttsAudio = a;
  let failed = false;
  function fallback() {
    if (failed) return;
    failed = true;
    ttsQueue = [];
    speakLocal(part, ttsOpts);
  }
  a.onended = function () { if (ttsAudio === a) playNextChunk(); };
  a.onerror = fallback;
  try {
    const pr = a.play();
    if (pr && pr.catch) pr.catch(fallback);
  } catch (e) { fallback(); }
}

function speakLocal(text, opts) {
  if (!text) return;
  if (!('speechSynthesis' in window) || typeof SpeechSynthesisUtterance === 'undefined') return;
  try {
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    const options = opts || {};
    let arVoice = null;
    for (let i = 0; i < state.voices.length; i++) {
      if (/^ar/i.test(state.voices[i].lang || '')) { arVoice = state.voices[i]; break; }
    }
    if (arVoice) {
      u.voice = arVoice;
      u.lang = arVoice.lang;
    } else if (state.voices.length) {
      const fallback = state.voices.find(function (v) { return v.default; }) || state.voices[0];
      u.voice = fallback;
      u.lang = fallback.lang || 'ar';
    } else {
      u.lang = 'ar-SA';
    }
    u.rate = options.rate != null ? options.rate : 0.95;
    u.pitch = options.pitch != null ? options.pitch : 1.05;
    u.volume = 1;
    window.speechSynthesis.speak(u);
  } catch (e) { /* النطق غير متاح */ }
}

