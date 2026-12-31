import sys

app_path = sys.argv[1]
gen_path = sys.argv[2]

with open(app_path, encoding='utf-8') as f:
    s = f.read()
with open(gen_path, encoding='utf-8') as f:
    g = f.read()

if 'function unitSpeakText(u) {' in s:
    sys.stderr.write('ALREADY\n')
    sys.exit(1)

marker = 'function brailleUnitsToCanvas(units) {'
if marker not in s:
    sys.stderr.write('MISSING marker\n')
    sys.exit(1)
idx = s.index(marker)
s = s[:idx] + "function unitSpeakText(u) {\n  if (!u || u.gap || u.unknown) return '';\n  const nm = (u.name && u.name !== 'علامة العدد') ? u.name : '';\n  return (nm ? nm + ': ' : '') + 'النقاط ' + dotsSpoken(u.dots);\n}\n\nfunction allBrailleSpeechTexts() {\n  const out = [];\n  ARABIC_BRAILLE.forEach(function (L) { out.push(unitSpeakText({ name: L.name, dots: L.dots })); });\n  EXTRA_BRAILLE.forEach(function (e) { out.push(unitSpeakText({ name: e.name, dots: e.dots })); });\n  out.push(unitSpeakText({ name: 'لام ألف', dots: [1, 2, 3, 6] }));\n  out.push(unitSpeakText({ name: '', dots: [3, 4, 5, 6] }));\n  Object.keys(BRAILLE_MARKS).forEach(function (k) {\n    out.push(unitSpeakText({ name: BRAILLE_MARKS[k].name, dots: BRAILLE_MARKS[k].dots }));\n  });\n  Object.keys(BRAILLE_DIGITS).forEach(function (k) {\n    out.push(unitSpeakText({ name: 'رقم ' + k, dots: BRAILLE_DIGITS[k] }));\n  });\n  Object.keys(BRAILLE_PUNCT).forEach(function (k) {\n    BRAILLE_PUNCT[k].forEach(function (d) { out.push(unitSpeakText({ name: 'علامة ' + k, dots: d })); });\n  });\n  return Array.from(new Set(out.filter(function (t) { return t; })));\n}\n\n" + s[idx:]

old_upd = "  function update() {\n    preview.innerHTML = '';\n    const units = brailleCellsForText(area.value || '');\n    const unknown = [];"
new_upd = "  let lastUnitCount = 0;\n\n  function update() {\n    preview.innerHTML = '';\n    const units = brailleCellsForText(area.value || '');\n    if (units.length > lastUnitCount) {\n      let lastUnit = null;\n      for (let k = units.length - 1; k >= 0; k--) {\n        if (!units[k].gap) { lastUnit = units[k]; break; }\n      }\n      if (lastUnit && !lastUnit.unknown) {\n        const say = unitSpeakText(lastUnit);\n        if (say) speak(say);\n      }\n    }\n    lastUnitCount = units.length;\n    const unknown = [];"
if old_upd not in s:
    sys.stderr.write('MISSING upd\n')
    sys.exit(1)
s = s.replace(old_upd, new_upd, 1)

old_gen = "const texts = JSON.parse(raw).filter(function (t) { return t && t.length <= 180; });"
new_gen = "const extraRaw = vm.runInContext('(typeof allBrailleSpeechTexts === \"function\") ? JSON.stringify(allBrailleSpeechTexts()) : \"[]\"', ctx);\nconst texts = Array.from(new Set(JSON.parse(raw).concat(JSON.parse(extraRaw)))).filter(function (t) { return t && t.length <= 180; });"
if old_gen not in g:
    sys.stderr.write('MISSING gen\n')
    sys.exit(1)
g = g.replace(old_gen, new_gen, 1)

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(s)
with open(gen_path, 'w', encoding='utf-8') as f:
    f.write(g)
print('patched ok')
