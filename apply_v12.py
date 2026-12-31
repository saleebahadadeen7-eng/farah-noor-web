import sys

app_path = sys.argv[1]
css_path = sys.argv[2]

with open(app_path, encoding='utf-8') as f:
    s = f.read()
with open(css_path, encoding='utf-8') as f:
    c = f.read()

if 'function renderType() {' in s:
    sys.stderr.write('ALREADY\n')
    sys.exit(1)

pairs = []
pairs.append(("    case 'lab':\n      title = 'مختبر برايل';\n      renderLab();\n      break;", "    case 'lab':\n      title = 'مختبر برايل';\n      renderLab();\n      break;\n    case 'type':\n      title = 'اكتب';\n      renderType();\n      break;"))
pairs.append(("    { path: '/lab', icon: '⠿', title: 'مختبر برايل', desc: 'اكتب الحرف بنفسك بتفعيل النقاط الست' },", "    { path: '/lab', icon: '⠿', title: 'مختبر برايل', desc: 'اكتب الحرف بنفسك بتفعيل النقاط الست' },\n    { path: '/type', icon: '⌨', title: 'اكتب', desc: 'اكتب بالكيبورد وشوف الحروف بخلايا برايل فورًا' },"))

for old, new in pairs:
    if old not in s:
        sys.stderr.write('MISSING app\n')
        sys.exit(1)
    s = s.replace(old, new, 1)

s = s.replace('function renderWords() {', "function renderType() {\n  const wrap = h('div', { 'class': 'page' });\n  wrap.appendChild(h('h2', { 'class': 'screen-title' }, 'اكتب'));\n  wrap.appendChild(h('p', { 'class': 'lead' }, 'اكتب بالكيبورد بحروف عادية، وشوف كل حرف يتحوّل إلى خلية برايل بست نقاط فوق.'));\n  wrap.appendChild(h('p', { 'class': 'prompt-note' }, 'البرايل يُقرأ من اليسار إلى اليمين، فأول حرف كتبته هو أول خلية على اليسار.'));\n\n  const preview = h('div', { 'class': 'word-cells', id: 'typePreview', 'aria-live': 'polite', role: 'group', 'aria-label': 'خلايا برايل للحروف المكتوبة' });\n  wrap.appendChild(preview);\n\n  const unknownNote = h('p', { 'class': 'prompt-note', id: 'typeUnknown', hidden: true }, '');\n  wrap.appendChild(unknownNote);\n\n  const area = h('textarea', {\n    'class': 'type-input',\n    id: 'typeInput',\n    rows: '2',\n    dir: 'rtl',\n    lang: 'ar',\n    placeholder: 'اكتب هنا… مثال: صليبا',\n    'aria-label': 'اكتب الحروف هنا'\n  });\n  wrap.appendChild(area);\n\n  const actions = h('div', { 'class': 'btn-row' });\n  const clearBtn = h('button', { type: 'button', 'class': 'btn btn-soft' }, 'مسح');\n  const listenBtn = h('button', { type: 'button', 'class': 'btn btn-soft' }, 'اسمع الحروف');\n  actions.appendChild(listenBtn);\n  actions.appendChild(clearBtn);\n  wrap.appendChild(actions);\n\n  function update() {\n    preview.innerHTML = '';\n    const text = area.value || '';\n    const unknown = [];\n    for (let i = 0; i < text.length; i++) {\n      const ch = text.charAt(i);\n      if (ch === ' ') {\n        preview.appendChild(h('span', { 'class': 'type-gap', 'aria-hidden': 'true' }, ' '));\n        continue;\n      }\n      if (ch === '\\n' || ch === '\\r' || ch === '\\t') continue;\n      const L = LETTER_BY_CHAR.get(ch);\n      const item = h('div', { 'class': 'word-cell-item' });\n      if (L) {\n        item.appendChild(makeStaticCell(L.dots, { size: 'mid', label: 'الحرف ' + L.name + ': النقاط ' + dotsSpoken(L.dots) }));\n        item.appendChild(h('span', { 'class': 'word-cell-letter', 'aria-hidden': 'true' }, ch));\n      } else {\n        unknown.push(ch);\n        item.appendChild(h('div', { 'class': 'cell mid type-unknown', 'aria-label': 'لا يوجد تمثيل برايل لهذا الرمز: ' + ch }, '؟'));\n        item.appendChild(h('span', { 'class': 'word-cell-letter', 'aria-hidden': 'true' }, ch));\n      }\n      preview.appendChild(item);\n    }\n    if (unknown.length) {\n      const uniq = [];\n      unknown.forEach(function (c) { if (uniq.indexOf(c) === -1) uniq.push(c); });\n      unknownNote.hidden = false;\n      unknownNote.textContent = 'هذه الرموز ليست من الحروف الثمانية والعشرين: ' + uniq.join(' ') + ' — تظهر بعلامة استفهام.';\n    } else {\n      unknownNote.hidden = true;\n      unknownNote.textContent = '';\n    }\n    if (!text) announce('المربع فارغ، اكتب حروفًا لتظهر خلاياها');\n  }\n\n  area.addEventListener('input', update);\n  clearBtn.addEventListener('click', function () {\n    area.value = '';\n    update();\n    try { area.focus(); } catch (e) {}\n  });\n  listenBtn.addEventListener('click', function () {\n    const text = (area.value || '').trim();\n    if (!text) return;\n    const parts = [];\n    text.split('').forEach(function (ch) {\n      if (ch === ' ' || ch === '\\n') return;\n      const L = LETTER_BY_CHAR.get(ch);\n      if (L) parts.push(L.name);\n    });\n    if (parts.length) speak(parts.join('، '));\n  });\n\n  dom.view.appendChild(wrap);\n  update();\n  focusHeading();\n  try { area.focus(); } catch (e) {}\n}\n\n" + 'function renderWords() {', 1)

if '.type-input' not in c:
    c = c + '\n' + "/* لوحة الكتابة */\n.type-input {\n  width: 100%;\n  max-width: 720px;\n  display: block;\n  margin: 0 auto;\n  font-family: inherit;\n  font-size: 1.35rem;\n  color: var(--ink);\n  background: rgba(5, 9, 26, 0.7);\n  border: 2px solid rgba(127, 227, 255, 0.35);\n  border-radius: 18px;\n  padding: 12px 16px;\n  min-height: 90px;\n  resize: vertical;\n  line-height: 1.8;\n}\n\n.type-input:focus { outline: 3px solid var(--focus); outline-offset: 2px; }\n\n.type-gap {\n  display: inline-block;\n  width: 18px;\n}\n\n.type-unknown {\n  font-size: 1.6rem;\n  color: var(--pink);\n  border-color: var(--pink);\n}\n"

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(s)
with open(css_path, 'w', encoding='utf-8') as f:
    f.write(c)
print('patched ok')
