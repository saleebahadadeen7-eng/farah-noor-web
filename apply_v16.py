import sys

app_path = sys.argv[1]
css_path = sys.argv[2]

with open(app_path, encoding='utf-8') as f:
    s = f.read()
with open(css_path, encoding='utf-8') as f:
    c = f.read()

if 'function convertCanvasWithText(' in s:
    sys.stderr.write('ALREADY\n')
    sys.exit(1)

marker = 'function renderConvert() {'
if marker not in s:
    sys.stderr.write('MISSING marker\n')
    sys.exit(1)
idx = s.index(marker)
s = s[:idx] + "function convertCanvasWithText(text) {\n  const W = 1100;\n  const maxW = W - 56;\n  const lineH = 62;\n  const font = 'bold 40px sans-serif';\n  const meas = document.createElement('canvas').getContext('2d');\n  meas.font = font;\n\n  function wrapLines(para) {\n    const words = para.split(/\\s+/).filter(Boolean);\n    const lines = [];\n    let line = '';\n    words.forEach(function (wd) {\n      const test = line ? line + ' ' + wd : wd;\n      if (meas.measureText(test).width > maxW && line) { lines.push(line); line = wd; }\n      else line = test;\n    });\n    lines.push(line);\n    return lines;\n  }\n\n  const blocks = [];\n  (text || '').split('\\n').forEach(function (para) {\n    if (!para.trim()) return;\n    const lines = wrapLines(para);\n    const units = brailleCellsForText(para);\n    const bc = brailleUnitsToCanvas(units);\n    blocks.push({ lines: lines, bc: bc, textH: lines.length * lineH + 18 });\n  });\n  if (!blocks.length) return brailleUnitsToCanvas(brailleCellsForText(text || ''));\n\n  let totalH = 28;\n  blocks.forEach(function (b) { totalH += b.textH + b.bc.height + 20; });\n\n  const cv = document.createElement('canvas');\n  cv.width = W;\n  cv.height = totalH;\n  const g = cv.getContext('2d');\n  g.fillStyle = '#ffffff';\n  g.fillRect(0, 0, cv.width, cv.height);\n  g.font = font;\n  g.fillStyle = '#1b265a';\n  g.textAlign = 'right';\n  g.direction = 'rtl';\n  g.textBaseline = 'top';\n\n  let y = 20;\n  blocks.forEach(function (b) {\n    b.lines.forEach(function (ln, i) { g.fillText(ln, W - 28, y + i * lineH); });\n    y += b.textH;\n    g.drawImage(b.bc, 0, y);\n    y += b.bc.height + 20;\n  });\n  return cv;\n}\n\n" + s[idx:]

old1 = "  const preview = h('div', { 'class': 'convert-preview' });\n  wrap.appendChild(preview);"
new1 = "  const preview = h('div', { 'class': 'convert-preview' });\n  wrap.appendChild(preview);\n\n  const includeWrap = h('label', { 'class': 'convert-toggle' });\n  const includeText = h('input', { type: 'checkbox', id: 'convertIncludeText' });\n  includeWrap.appendChild(includeText);\n  includeWrap.appendChild(h('span', null, ' اطبع النص العادي مع البرايل معًا'));\n  wrap.appendChild(includeWrap);"
if old1 not in s:
    sys.stderr.write('MISSING old1\n')
    sys.exit(1)
s = s.replace(old1, new1, 1)

old3 = 'cv = brailleUnitsToCanvas(units);\n    const img = document.createElement'
new3 = 'cv = includeText.checked ? convertCanvasWithText(area.value) : brailleUnitsToCanvas(units);\n    cv._plain = includeText.checked;\n    const img = document.createElement'
if old3 not in s:
    sys.stderr.write('MISSING old3\n')
    sys.exit(1)
s = s.replace(old3, new3, 1)

old4 = '    if (!cv && !convert()) return;'
new4 = '    if ((!cv || cv._plain !== includeText.checked) && !convert()) return;'
s = s.replace(old4, new4)

old5 = "  convBtn.addEventListener('click', convert);"
new5 = "  convBtn.addEventListener('click', convert);\n\n  includeText.addEventListener('change', function () {\n    if (preview.firstChild) convert();\n  });"
if old5 not in s:
    sys.stderr.write('MISSING old5\n')
    sys.exit(1)
s = s.replace(old5, new5, 1)

if '.convert-toggle' not in c:
    c = c + '\n' + ".convert-toggle {\n  display: flex;\n  align-items: center;\n  justify-content: center;\n  gap: 10px;\n  font-size: 1rem;\n  color: var(--muted);\n  min-height: 44px;\n}\n"

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(s)
with open(css_path, 'w', encoding='utf-8') as f:
    f.write(c)
print('patched ok')
