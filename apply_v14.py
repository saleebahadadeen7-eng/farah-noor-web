import sys

app_path = sys.argv[1]
css_path = sys.argv[2]

with open(app_path, encoding='utf-8') as f:
    s = f.read()
with open(css_path, encoding='utf-8') as f:
    c = f.read()

if 'function renderConvert() {' in s:
    sys.stderr.write('ALREADY\n')
    sys.exit(1)

pairs = []
pairs.append(("    case 'type':\n      title = 'اكتب';\n      renderType();\n      break;", "    case 'type':\n      title = 'اكتب';\n      renderType();\n      break;\n    case 'convert':\n      title = 'حوّل';\n      renderConvert();\n      break;"))
pairs.append(("    { path: '/type', icon: '⌨', title: 'اكتب', desc: 'اكتب بالكيبورد وشوف الحروف بخلايا برايل فورًا' },", "    { path: '/type', icon: '⌨', title: 'اكتب', desc: 'اكتب بالكيبورد وشوف الحروف بخلايا برايل فورًا' },\n    { path: '/convert', icon: '⇄', title: 'حوّل', desc: 'الصق أي جملة وحوّلها إلى برايل، واحفظها صورة أو اطبعها' },"))

for old, new in pairs:
    if old not in s:
        sys.stderr.write('MISSING app\n')
        sys.exit(1)
    s = s.replace(old, new, 1)

marker = 'function renderType() {'
if marker not in s:
    sys.stderr.write('MISSING marker\n')
    sys.exit(1)
idx = s.index(marker)
s = s[:idx] + "function brailleUnitsToCanvas(units) {\n  const CELL_W = 96, CELL_H = 126, GAP_W = 46, PAD = 28, MAX_W = 1100, DOT_R = 11;\n  const cols = [30, 62], rowsY = [30, 62, 94];\n  const rows = [];\n  let cur = [], curW = PAD;\n  units.forEach(function (u) {\n    const w = u.gap ? GAP_W : CELL_W;\n    if (!u.gap && curW + w + PAD > MAX_W && cur.length) { rows.push(cur); cur = []; curW = PAD; }\n    cur.push({ u: u, w: w });\n    curW += w;\n  });\n  if (cur.length) rows.push(cur);\n\n  const canvas = document.createElement('canvas');\n  canvas.width = MAX_W;\n  canvas.height = PAD * 2 + Math.max(rows.length, 1) * CELL_H;\n  const g = canvas.getContext('2d');\n  g.fillStyle = '#ffffff';\n  g.fillRect(0, 0, canvas.width, canvas.height);\n\n  rows.forEach(function (row, ri) {\n    let x = PAD;\n    const baseY = PAD + ri * CELL_H;\n    row.forEach(function (item) {\n      const u = item.u;\n      if (u.gap) { x += GAP_W; return; }\n      if (u.unknown) {\n        g.fillStyle = '#b03a5b';\n        g.font = 'bold 44px sans-serif';\n        g.textAlign = 'center';\n        g.fillText('؟', x + CELL_W / 2, baseY + 76);\n        x += CELL_W;\n        return;\n      }\n      for (let n = 1; n <= 6; n++) {\n        const cx = x + cols[(n - 1) % 2];\n        const cy = baseY + rowsY[Math.floor((n - 1) / 2)];\n        g.beginPath();\n        g.arc(cx, cy, DOT_R, 0, Math.PI * 2);\n        g.fillStyle = u.dots.indexOf(n) !== -1 ? '#12204f' : '#e8ecf8';\n        g.fill();\n      }\n      if (u.shown) {\n        g.fillStyle = '#5c6788';\n        g.font = '22px sans-serif';\n        g.textAlign = 'center';\n        g.fillText(u.shown, x + CELL_W / 2, baseY + 118);\n      }\n      x += CELL_W;\n    });\n  });\n\n  return canvas;\n}\n\nfunction renderConvert() {\n  const wrap = h('div', { 'class': 'page' });\n  wrap.appendChild(h('h2', { 'class': 'screen-title' }, 'حوّل'));\n  wrap.appendChild(h('p', { 'class': 'lead' }, 'الصق أي جملة في المربع واضغط «حوّل»، فتظهر خلايا برايل. وبعدها تقدر تطبعها أو تحفظها صورة أو تشاركها.'));\n\n  const area = h('textarea', {\n    'class': 'type-input',\n    id: 'convertInput',\n    rows: '4',\n    dir: 'rtl',\n    lang: 'ar',\n    placeholder: 'الصق النص هنا…',\n    'aria-label': 'النص المطلوب تحويله إلى برايل'\n  });\n  wrap.appendChild(area);\n\n  const actions = h('div', { 'class': 'btn-row' });\n  const convBtn = h('button', { type: 'button', 'class': 'btn btn-primary' }, 'حوّل');\n  const printBtn = h('button', { type: 'button', 'class': 'btn btn-soft' }, 'طباعة / PDF');\n  const saveBtn = h('button', { type: 'button', 'class': 'btn btn-soft' }, 'حفظ كصورة');\n  const shareBtn = h('button', { type: 'button', 'class': 'btn btn-soft' }, 'مشاركة');\n  actions.appendChild(convBtn);\n  actions.appendChild(printBtn);\n  actions.appendChild(saveBtn);\n  actions.appendChild(shareBtn);\n  wrap.appendChild(actions);\n\n  const preview = h('div', { 'class': 'convert-preview' });\n  wrap.appendChild(preview);\n\n  const note = h('p', { 'class': 'prompt-note' }, '');\n  wrap.appendChild(note);\n\n  let cv = null;\n\n  function convert() {\n    preview.innerHTML = '';\n    cv = null;\n    const units = brailleCellsForText(area.value || '');\n    if (!units.length) {\n      note.textContent = 'المربع فارغ، الصق نصًا ثم اضغط «حوّل».';\n      announce('المربع فارغ');\n      return false;\n    }\n    cv = brailleUnitsToCanvas(units);\n    const img = document.createElement('img');\n    img.src = cv.toDataURL('image/png');\n    img.alt = 'خلايا برايل للنص المحوّل';\n    img.className = 'convert-image';\n    preview.appendChild(img);\n    const unknown = [];\n    units.forEach(function (u) { if (u.unknown && unknown.indexOf(u.shown) === -1) unknown.push(u.shown); });\n    note.textContent = unknown.length ? 'هذه الرموز غير معروفة في جدول برايل: ' + unknown.join(' ') : '';\n    const n = units.filter(function (u) { return !u.gap; }).length;\n    announce('تم التحويل، عدد الخلايا ' + n);\n    return true;\n  }\n\n  convBtn.addEventListener('click', convert);\n\n  printBtn.addEventListener('click', function () {\n    if (!cv && !convert()) return;\n    const win = window.open('', '_blank');\n    if (!win) { announce('المتصفح منع فتح نافذة الطباعة'); return; }\n    win.document.write('<!doctype html><html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\"><title>برايل</title><style>body{margin:16px;font-family:sans-serif}img{max-width:100%;height:auto}</style></head><body><img src=\"' + cv.toDataURL('image/png') + '\" alt=\"خلايا برايل\"></body></html>');\n    win.document.close();\n    win.focus();\n    setTimeout(function () { try { win.print(); } catch (e) {} }, 400);\n  });\n\n  saveBtn.addEventListener('click', function () {\n    if (!cv && !convert()) return;\n    const a = document.createElement('a');\n    a.href = cv.toDataURL('image/png');\n    a.download = 'braille.png';\n    document.body.appendChild(a);\n    a.click();\n    document.body.removeChild(a);\n    announce('تم حفظ الصورة');\n  });\n\n  shareBtn.addEventListener('click', function () {\n    if (!cv && !convert()) return;\n    const text = area.value || '';\n    if (!navigator.share) { announce('المشاركة غير متاحة هنا، استخدم حفظ كصورة'); return; }\n    if (cv.toBlob) {\n      cv.toBlob(function (blob) {\n        let file = null;\n        try { file = new File([blob], 'braille.png', { type: 'image/png' }); } catch (e) { file = null; }\n        if (file && navigator.canShare && navigator.canShare({ files: [file] })) {\n          navigator.share({ files: [file], title: 'برايل', text: text }).catch(function () {});\n        } else {\n          navigator.share({ title: 'برايل', text: text }).catch(function () {});\n        }\n      }, 'image/png');\n    } else {\n      navigator.share({ title: 'برايل', text: text }).catch(function () {});\n    }\n  });\n\n  dom.view.appendChild(wrap);\n  focusHeading();\n  try { area.focus(); } catch (e) {}\n}\n\n" + s[idx:]

if '.convert-image' not in c:
    c = c + "\n.convert-preview { display: flex; justify-content: center; }\n\n.convert-image {\n  max-width: 100%;\n  height: auto;\n  border-radius: 16px;\n  background: #fff;\n  padding: 8px;\n}\n"

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(s)
with open(css_path, 'w', encoding='utf-8') as f:
    f.write(c)
print('patched ok')
