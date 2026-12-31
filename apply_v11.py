import sys

files = sys.argv[1:]

count = 0
for path in files:
    with open(path, encoding='utf-8') as f:
        s = f.read()
    before = s
    s = s.replace('الفرح والنور', '§A§')
    s = s.replace('فرح والنور', 'الفرح والنور')
    s = s.replace('§A§', 'الفرح والنور')
    if s != before:
        count += 1
        with open(path, 'w', encoding='utf-8') as f:
            f.write(s)

print('changed files:', count)
