import sys

path = sys.argv[1]
with open(path, encoding='utf-8') as f:
    s = f.read()

pairs = []

pairs.append((
    "const TTS_ENDPOINT = 'https://translate.googleapis.com/translate_tts?ie=UTF-8&client=tw-ob&tl=ar&q=';",
    "const TTS_ENDPOINT = 'https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=ar&total=1&idx=0&textlen=';\nfunction ttsUrl(part) { return TTS_ENDPOINT + String(part).length + '&q=' + encodeURIComponent(part); }"
))

pairs.append((
    "  const a = new Audio(TTS_ENDPOINT + encodeURIComponent(part));",
    "  const a = new Audio(ttsUrl(part));"
))

pairs.append((
    "function playApplause() {\n  const ctx = ensureAudio();",
    "function playFxSound(src, onFail) {\n  try {\n    if (typeof Audio === 'undefined') return false;\n    let done = false;\n    function fail() { if (done) return; done = true; try { onFail(); } catch (e) { /* لا شيء */ } }\n    const a = new Audio(src);\n    a.onerror = fail;\n    const pr = a.play();\n    if (pr && pr.catch) pr.catch(fail);\n    return true;\n  } catch (e) { return false; }\n}\n\nfunction playApplause() {\n  if (playFxSound('audio/applause.mp3', playApplauseSynth)) return;\n  playApplauseSynth();\n}\n\nfunction playApplauseSynth() {\n  const ctx = ensureAudio();"
))

pairs.append((
    "function playGiggle() {\n  const ctx = ensureAudio();",
    "function playGiggle() {\n  if (playFxSound('audio/laugh.mp3', playGiggleSynth)) return;\n  playGiggleSynth();\n}\n\nfunction playGiggleSynth() {\n  const ctx = ensureAudio();"
))

for old, new in pairs:
    if old not in s:
        sys.stderr.write('MISSING: ' + old[:60] + '\n')
        sys.exit(1)
    s = s.replace(old, new, 1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(s)
print('patched ok')
