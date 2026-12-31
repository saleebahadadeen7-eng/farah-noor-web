import sys

files = sys.argv[1:]

count = 0
for path in files:
    with open(path, encoding='utf-8') as f:
        s = f.read()
    if 'صليبة' in s:
        count += s.count('صليبة')
        s = s.replace('صليبة', 'صليبا')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(s)

print('replaced:', count)
