import os
import math
from collections import Counter

# Папки
folder = os.path.dirname(os.path.abspath(__file__))
input_folder = os.path.join(folder, 'original')
output_folder = os.path.join(folder, 'compressed')
os.makedirs(input_folder, exist_ok=True)
os.makedirs(output_folder, exist_ok=True)

def lzw_compress(data):
    # Начальный словарь: все 256 одиночных байтов
    dictionary = {bytes([i]): i for i in range(256)}
    w = b''
    result = []

    for byte in data:
        c = bytes([byte])
        wc = w + c

        # Ищем наиболее длинную известную фразу
        if wc in dictionary:
            w = wc
        else:
            result.append(dictionary[w])
            # Индекс занимает 16 бит, поэтому словарь ограничен
            if len(dictionary) < 65536:
                dictionary[wc] = len(dictionary)
            w = c

    if w:
        result.append(dictionary[w])
    return result


def lzw_decompress(codes):
    if not codes:
        return b''
    # Обратный словарь: индекс -> фраза
    dictionary = {i: bytes([i]) for i in range(256)}
    w = dictionary[codes[0]]
    result = bytearray(w)

    for code in codes[1:]:
        if code in dictionary:
            entry = dictionary[code]
        elif code == len(dictionary) and len(dictionary) < 65536:
            # Особый случай LZW: фраза ещё не добавлена декодером
            entry = w + w[:1]
        else:
            raise ValueError('Некорректный индекс LZW')

        result.extend(entry)
        if len(dictionary) < 65536:
            dictionary[len(dictionary)] = w + entry[:1]
        w = entry

    return bytes(result)


def codes_to_bytes(codes):
    # Каждый индекс записываем двумя байтами
    data = bytearray()
    for code in codes:
        data.extend(code.to_bytes(2, 'big'))
    return bytes(data)


def bytes_to_codes(data):  #обратное преобразование байтов в индексы
    if len(data) % 2 != 0:
        raise ValueError('Неполный индекс LZW')
    codes = []
    for i in range(0, len(data), 2):
        codes.append(int.from_bytes(data[i:i+2], 'big'))
    return codes


def entropy(data):
    # Энтропия Шеннона в битах на байт
    counts = Counter(data)
    H = 0
    for count in counts.values():
        p = count / len(data)
        H -= p * math.log2(p)
    return H


def main():
    files = sorted(name for name in os.listdir(input_folder)
                   if os.path.isfile(os.path.join(input_folder, name)))

    if not files:
        print('Помести исходные файлы в папку:', input_folder)
        return
    if len(files) != 5:
        print(f'Для задания нужно 5 файлов. Сейчас найдено: {len(files)}')

    print(f"{'Файл':<30}{'До, Б':<12}{'После, Б':<12}"
          f"{'H до':<12}{'H после':<12}{'K':<10}Проверка")
    print('-' * 100)

    for name in files:
        with open(os.path.join(input_folder, name), 'rb') as f:
            original = f.read()

        # Сжимаем данные и сохраняем бинарный файл
        compressed = codes_to_bytes(lzw_compress(original))
        output_path = os.path.join(output_folder, name + '.lzw')
        with open(output_path, 'wb') as f:
            f.write(compressed)

        H_before = entropy(original)
        H_after = entropy(compressed)
        K = len(original) / len(compressed) if compressed else None

        # Проверяем распаковку
        with open(output_path, 'rb') as f:
            restored = lzw_decompress(bytes_to_codes(f.read()))
        check = original == restored
        k_text = f'{K:.4f}' if K is not None else '—'

        print(f'{name:<30}{len(original):<12}{len(compressed):<12}'
              f'{H_before:<12.4f}{H_after:<12.4f}{k_text:<10}{check}')

    print('\nСжатые файлы:', output_folder)


if __name__ == '__main__':
    main()
