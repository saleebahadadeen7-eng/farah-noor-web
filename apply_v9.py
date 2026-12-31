import sys

path = sys.argv[1]
with open(path, encoding='utf-8') as f:
    s = f.read()

old = ".word-cells {\n  display: flex;\n  flex-wrap: wrap;\n  justify-content: center;\n  align-items: flex-end;\n  gap: 10px;\n  direction: rtl;\n}"
new = ".word-cells {\n  display: flex;\n  flex-wrap: wrap;\n  justify-content: center;\n  align-items: flex-end;\n  gap: 10px;\n  direction: ltr;\n}"

if old not in s:
    sys.stderr.write('MISSING\n')
    sys.exit(1)

s = s.replace(old, new, 1)
with open(path, 'w', encoding='utf-8') as f:
    f.write(s)
print('patched ok')
