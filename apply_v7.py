import sys

path = sys.argv[1]
with open(path, encoding='utf-8') as f:
    s = f.read()

pairs = []

pairs.append(("function showWrongFeedback(msg) {", "function scheduleAutoNext(delay) {\n  const mySession = session;\n  if (!mySession) return;\n  if (mySession.autoTimer) clearTimeout(mySession.autoTimer);\n  mySession.autoTimer = setTimeout(function () {\n    if (session !== mySession) return;\n    if (mySession.index >= mySession.total) finishExercise();\n    else renderQuestion();\n  }, delay);\n}\n\nfunction showWrongFeedback(msg) {"))
pairs.append(("    const msg = q.explain ? q.explain(ch.id) : q.hint;\n    showWrongFeedback(msg);\n  }\n}", "    const msg = q.explain ? q.explain(ch.id) : q.hint;\n    showWrongFeedback(msg);\n    scheduleAutoNext(1700);\n  }\n}"))
pairs.append(("    if (extra.length) msg += ' زائد عندك: ' + extra.join('، ') + '.';\n    showWrongFeedback(msg);\n  }\n}", "    if (extra.length) msg += ' زائد عندك: ' + extra.join('، ') + '.';\n    showWrongFeedback(msg);\n    scheduleAutoNext(2200);\n  }\n}"))

for old, new in pairs:
    if old not in s:
        sys.stderr.write('MISSING: ' + old[:60] + '\n')
        sys.exit(1)
    s = s.replace(old, new, 1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(s)
print('patched ok')
