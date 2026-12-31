import sys

path = sys.argv[1]
with open(path, encoding='utf-8') as f:
    s = f.read()

pairs = []

# 1) lab: لا ينطق الناطق عبارة التشجيع
pairs.append((
    "      playApplause();\n      const phrase = rand(CHEER_PHRASES);\n      setTimeout(function () { speak(phrase, { pitch: 1.4, rate: 1.05 }); }, 220);",
    "      playApplause();\n      const phrase = rand(CHEER_PHRASES);"
))

# 2) الإجابة الخطأ: الضحكة فقط
pairs.append((
    "  playGiggle();\n  setTimeout(function () { speak(WRONG_PHRASE, { pitch: 1.15, rate: 0.95 }); }, 80);",
    "  playGiggle();"
))

# 3) الإجابة الصح: تصفيق بلا نطق
pairs.append((
    "  const phrase = rand(CHEER_PHRASES);\n  playApplause();\n  setTimeout(function () { speak(phrase, { pitch: 1.4, rate: 1.05 }); }, 220);",
    "  const phrase = rand(CHEER_PHRASES);\n  playApplause();"
))

# 4) الانتقال التلقائي للسؤال التالي
old4 = """  announce(phrase + ' \u0625\u062c\u0627\u0628\u0629 \u0635\u062d\u064a\u062d\u0629');

  const nextBtn = document.getElementById('nextBtn');
  if (nextBtn) {
    nextBtn.hidden = false;
    const isLast = session.index >= session.total;
    nextBtn.textContent = isLast ? '\u0639\u0631\u0636 \u0627\u0644\u0646\u062a\u064a\u062c\u0629' : '\u0627\u0644\u062a\u0627\u0644\u064a \u2190';
    nextBtn.setAttribute('aria-label', isLast ? '\u0639\u0631\u0636 \u0646\u062a\u064a\u062c\u0629 \u0627\u0644\u062c\u0648\u0644\u0629' : '\u0627\u0644\u0633\u0624\u0627\u0644 \u0627\u0644\u062a\u0627\u0644\u064a');
    nextBtn.focus();
  }
}"""
new4 = """  announce('\u0625\u062c\u0627\u0628\u0629 \u0635\u062d\u064a\u062d\u0629');

  const nextBtn = document.getElementById('nextBtn');
  if (nextBtn) nextBtn.hidden = true;

  const mySession = session;
  if (mySession.autoTimer) clearTimeout(mySession.autoTimer);
  mySession.autoTimer = setTimeout(function () {
    if (session !== mySession) return;
    if (!mySession.solvedCurrent) return;
    if (mySession.index >= mySession.total) finishExercise();
    else renderQuestion();
  }, 2100);
}"""
pairs.append((old4, new4))

for old, new in pairs:
    if old not in s:
        sys.stderr.write('MISSING: ' + old[:60] + '\n')
        sys.exit(1)
    s = s.replace(old, new, 1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(s)
print('patched ok')
