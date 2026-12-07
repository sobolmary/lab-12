from pathlib import Path
from task1 import entropy

BASE = Path(__file__).resolve().parent
ESC = 255
# Словари статичные
DICTIONARIES = {
    '.py': [b'    ', b'        ', b'def ', b'class ', b'return ', b'import ', b'from ', b'self.', b'if ', b'else:', b'elif ', b'raise ', b'Exception', b'None', b'True', b'False', b'for ', b' in ', b'with ', b' as ', b'print(', b'__init__', b'\n    ', b'\n        '],
    '.html': [b'<div', b'</div>', b'<span', b'</span>', b'<a ', b'</a>', b'href="', b'class="', b'id="', b'<p>', b'</p>', b'<code', b'</code>', b'<td', b'</td>', b'<tr', b'</tr>', b'<table', b'</table>', b'<pre', b'</pre>', b'<h2', b'</h2>', b'&nbsp;', b'&lt;', b'&gt;', b'<link ', b'<meta ', b'title="'],
    '.xml': [b'<message name="', b'</message>', b'<error>', b'</error>', b'<warning>', b'</warning>', b'<exception>', b'</exception>', b'<fatalerror>', b'</fatalerror>', b'    ', b'        ', b'\n    ', b'\n        ', b'">', b'<?xml ', b'<!ELEMENT ', b'<!ATTLIST '],
}


def static_compress(data, dictionary):
    # Длинные фразы проверяем первыми ID остаются фиксированными.
    phrases = sorted(enumerate(dictionary), key=lambda item: -len(item[1]))
    result = bytearray()
    i = 0
    while i < len(data):
        for code, phrase in phrases:
            if data.startswith(phrase, i):
                result.extend((ESC, code))
                i += len(phrase)
                break
        else:
            # Обычные байты копируем, а сам ESC экранируем.
            if data[i] == ESC:
                result.extend((ESC, ESC))
            else:
                result.append(data[i])
            i += 1
    return bytes(result)


def static_decompress(data, dictionary):
    result = bytearray()
    i = 0
    while i < len(data):
        b = data[i]
        i += 1
        if b != ESC:
            result.append(b)
        else:
            code = data[i]
            i += 1
            if code == ESC:
                result.append(ESC)
            else:
                result.extend(dictionary[code])
    return bytes(result)


def main():
    out = BASE / 'compressed3'
    out.mkdir(exist_ok=True)
    print(f'{"Файл":<20}{"До, Б":>12}{"После, Б":>12}{"H до":>12}{"H после":>12}{"K":>10}  Проверка')
    for path in sorted((BASE / 'static_original').iterdir()):
        if path.suffix not in DICTIONARIES:
            continue
        dictionary = DICTIONARIES[path.suffix]
        original = path.read_bytes()
        compressed = static_compress(original, dictionary)
        target = out / (path.name + '.static')
        target.write_bytes(compressed)
        check = static_decompress(target.read_bytes(), dictionary) == original
        k = len(original) / len(compressed) if compressed else 0
        print(f'{path.name:<20}{len(original):>12}{len(compressed):>12}{entropy(original):>12.4f}{entropy(compressed):>12.4f}{k:>10.4f}  {check}')
        assert check


if __name__ == '__main__':
    main()
