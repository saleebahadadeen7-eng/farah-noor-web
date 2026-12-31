import sys

html_path = sys.argv[1]
app_path = sys.argv[2]
css_path = sys.argv[3]

with open(html_path, encoding='utf-8') as f:
    h = f.read()
with open(app_path, encoding='utf-8') as f:
    s = f.read()
with open(css_path, encoding='utf-8') as f:
    c = f.read()

if 'contact-line' in h or 'contact-link' in s:
    sys.stderr.write('ALREADY\n')
    sys.exit(1)

old1 = "      <p class=\"dedication\">إهداء من أخوكم صليبا حدادين إلى أبنائي الطلبة المكفوفين</p>\n"
new1 = "      <p class=\"dedication\">إهداء من أخوكم صليبا حدادين إلى أبنائي الطلبة المكفوفين</p>\n      <p class=\"contact-line\">للتواصل عبر واتساب: <a class=\"contact-link\" href=\"https://wa.me/962797362692\" target=\"_blank\" rel=\"noopener\">079 736 2692</a></p>\n"
if old1 not in h:
    sys.stderr.write('MISSING html\n')
    sys.exit(1)
h = h.replace(old1, new1, 1)

old2 = "  card.appendChild(h('p', { 'class': 'dedication' }, 'إهداء من أخوكم صليبا حدادين إلى أبنائي الطلبة المكفوفين'));"
new2 = "  card.appendChild(h('p', { 'class': 'dedication' }, 'إهداء من أخوكم صليبا حدادين إلى أبنائي الطلبة المكفوفين'));\n  card.appendChild(h('p', { 'class': 'contact-line' }, 'للتواصل عبر واتساب: ', h('a', { 'class': 'contact-link', href: 'https://wa.me/962797362692', target: '_blank', rel: 'noopener' }, '079 736 2692')));"
if old2 not in s:
    sys.stderr.write('MISSING app\n')
    sys.exit(1)
s = s.replace(old2, new2, 1)

if '.contact-link' not in c:
    c = c + '\n' + ".contact-line {\n  margin: 0;\n  font-size: 1.02rem;\n  color: #dbe6ff;\n}\n\n.contact-link {\n  color: var(--gold);\n  font-weight: 800;\n  text-decoration: underline;\n  direction: ltr;\n  unicode-bidi: embed;\n}\n"

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(h)
with open(app_path, 'w', encoding='utf-8') as f:
    f.write(s)
with open(css_path, 'w', encoding='utf-8') as f:
    f.write(c)
print('patched ok')
