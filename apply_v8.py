import sys

path = sys.argv[1]
with open(path, encoding='utf-8') as f:
    s = f.read()

pairs = []

pairs.append(("function playNextChunk() {\n  if (!ttsQueue.length) { ttsAudio = null; return; }\n  const part = ttsQueue.shift();\n  if (typeof Audio === 'undefined') { ttsQueue = []; speakLocal(part, ttsOpts); return; }\n  const a = new Audio(ttsUrl(part));\n  ttsAudio = a;\n  let failed = false;\n  function fallback() {\n    if (failed) return;\n    failed = true;\n    ttsQueue = [];\n    speakLocal(part, ttsOpts);\n  }\n  a.onended = function () { if (ttsAudio === a) playNextChunk(); };\n  a.onerror = fallback;\n  try {\n    const pr = a.play();\n    if (pr && pr.catch) pr.catch(fallback);\n  } catch (e) { fallback(); }\n}\n\n", "function ttsHash(text) {\n  let h = 5381;\n  for (let i = 0; i < text.length; i++) h = ((h * 33) ^ text.charCodeAt(i)) >>> 0;\n  return h.toString(36);\n}\n\nfunction playNextChunk() {\n  if (!ttsQueue.length) { ttsAudio = null; return; }\n  const part = ttsQueue.shift();\n  if (typeof Audio === 'undefined') { ttsQueue = []; speakLocal(part, ttsOpts); return; }\n  playAudioPart(part, 'audio/tts/' + ttsHash(part) + '.mp3', true);\n}\n\nfunction playAudioPart(part, src, allowRemote) {\n  const a = new Audio(src);\n  ttsAudio = a;\n  let failed = false;\n  function fallback() {\n    if (failed) return;\n    failed = true;\n    if (allowRemote) { playAudioPart(part, ttsUrl(part), false); return; }\n    ttsQueue = [];\n    speakLocal(part, ttsOpts);\n  }\n  a.onended = function () { if (ttsAudio === a) playNextChunk(); };\n  a.onerror = fallback;\n  try {\n    const pr = a.play();\n    if (pr && pr.catch) pr.catch(fallback);\n  } catch (e) { fallback(); }\n}\n\n"))

for old, new in pairs:
    if old not in s:
        sys.stderr.write('MISSING\n')
        sys.exit(1)
    s = s.replace(old, new, 1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(s)
print('patched ok')
