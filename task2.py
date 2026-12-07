from pathlib import Path
from collections import Counter
import heapq
import struct
from task1 import lzw_compress, lzw_decompress, codes_to_bytes, bytes_to_codes, entropy

BASE = Path(__file__).resolve().parent


def tree(freq):
    # Узел: (частота, уникальный номер, символ или пара потомков).
    heap = [(n, b, b) for b, n in sorted(freq.items())]
    heapq.heapify(heap)
    index = 256
    while len(heap) > 1:
        a, _, left = heapq.heappop(heap)
        b, _, right = heapq.heappop(heap)
        heapq.heappush(heap, (a + b, index, (left, right)))
        index += 1
    return heap[0][2] if heap else None


def huffman_compress(data):
    freq = Counter(data)
    codes = {}

    def visit(node, code):
        if isinstance(node, int):
            codes[node] = code or '0'
        else:
            visit(node[0], code + '0')
            visit(node[1], code + '1')

    if freq:
        visit(tree(freq), '')
    # Заголовок: число символов и пары (байт, частота).
    # Частоты позволяют декодеру построить то же дерево.
    header = struct.pack('>H', len(freq))
    for b, n in sorted(freq.items()):
        header += struct.pack('>BI', b, n)
    bits = ''.join(codes[b] for b in data)
    bits += '0' * (-len(bits) % 8)
    payload = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))
    return header + payload


def huffman_decompress(data):
    count = struct.unpack_from('>H', data)[0]
    freq = dict(struct.unpack_from('>BI', data, 2 + 5*i) for i in range(count))
    total = sum(freq.values())
    root = tree(freq)
    if root is None:
        return b''
    if isinstance(root, int):
        return bytes([root]) * total
    # Читаем биты до восстановления нужного количества байтов.
    result = bytearray()
    node = root
    for b in data[2 + 5*count:]:
        for shift in range(7, -1, -1):
            node = node[(b >> shift) & 1]
            if isinstance(node, int):
                result.append(node)
                if len(result) == total:
                    return bytes(result)
                node = root
    raise ValueError('Неполный поток Хаффмана')


def ratio(a, b):
    return f'{a/b:.4f}' if b else '—'


def main():
    out = BASE / 'compressed2'
    out.mkdir(exist_ok=True)
    print(f'{"Файл":<18}{"V0":>10}{"V1":>10}{"V2":>10}{"H0":>9}{"H1":>9}{"H2":>9}{"K1":>9}{"K2":>9}{"K общ":>9}  Проверка')
    for path in sorted((BASE / 'original').iterdir()):
        if not path.is_file():
            continue
        original = path.read_bytes()
        stage1 = codes_to_bytes(lzw_compress(original))
        stage2 = huffman_compress(stage1)
        target = out / (path.name + '.lzw.huff')
        target.write_bytes(stage2)
        restored1 = huffman_decompress(target.read_bytes())
        restored = lzw_decompress(bytes_to_codes(restored1))
        a, b, c = map(len, (original, stage1, stage2))
        check = restored1 == stage1 and restored == original  #тру или не тру
        print(f'{path.name:<18}{a:>10}{b:>10}{c:>10}{entropy(original):>9.4f}{entropy(stage1):>9.4f}{entropy(stage2):>9.4f}{ratio(a,b):>9}{ratio(b,c):>9}{ratio(a,c):>9}  {check}')
        assert check


if __name__ == '__main__':
    main()
