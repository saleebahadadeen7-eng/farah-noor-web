import sys

path = sys.argv[1]
with open(path, encoding='utf-8') as f:
    src = f.read()
with open('speak-v5.js', encoding='utf-8') as f:
    new = f.read()

a = src.index('function speak(text, opts) {')
b = src.index('function maybeAutoSpeak(text) {')
src = src[:a] + new + src[b:]

with open(path, 'w', encoding='utf-8') as f:
    f.write(src)
print('speak v5 applied')
