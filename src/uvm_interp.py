"""Интерпретатор для учебной виртуальной машины (Вариант 27)."""

import sys
import json

OP_LOAD = 12
OP_READ = 14
OP_WRITE = 50
OP_SGN = 30

CMD_LOAD = "load"
CMD_READ = "read"
CMD_WRITE = "write"
CMD_SGN = "sgn"

SIZE_LOAD = 6
SIZE_READ = 8
SIZE_WRITE = 7
SIZE_SGN = 7

MEMORY_SIZE = 100

SGN_POSITIVE = 1
SGN_NEGATIVE = -1
SGN_ZERO = 0
ZERO_VALUE = 0

MIN_ARGS = 5
SHIFT_6 = 6
SHIFT_15 = 15
SHIFT_30 = 30
SHIFT_39 = 39


def mask(n):
    """Возвращает двоичную маску из n единиц."""
    return 2 ** n - 1


def decode_instruction(data, offset):
    """Декодирует одну инструкцию из байтового массива."""
    op = data[offset] & mask(SHIFT_6)
    
    if op == OP_LOAD:
        size = SIZE_LOAD
        chunk = int.from_bytes(data[offset:offset + size], 'little')
        b = (chunk >> SHIFT_6) & mask(24)
        c = (chunk >> SHIFT_30) & mask(16)
        return {"op": CMD_LOAD, "b": b, "c": c, "size": size}
        
    elif op == OP_READ:
        size = SIZE_READ
        chunk = int.from_bytes(data[offset:offset + size], 'little')
        b = (chunk >> SHIFT_6) & mask(9)
        c = (chunk >> SHIFT_15) & mask(24)
        d = (chunk >> SHIFT_39) & mask(24)
        return {"op": CMD_READ, "b": b, "c": c, "d": d, "size": size}
        
    elif op == OP_WRITE:
        size = SIZE_WRITE
        chunk = int.from_bytes(data[offset:offset + size], 'little')
        b = (chunk >> SHIFT_6) & mask(24)
        c = (chunk >> SHIFT_30) & mask(24)
        return {"op": CMD_WRITE, "b": b, "c": c, "size": size}
        
    elif op == OP_SGN:
        size = SIZE_SGN
        chunk = int.from_bytes(data[offset:offset + size], 'little')
        b = (chunk >> SHIFT_6) & mask(24)
        c = (chunk >> SHIFT_30) & mask(24)
        return {"op": CMD_SGN, "b": b, "c": c, "size": size}
        
    else:
        raise ValueError(f"Неизвестный опкод: {op}")


def execute(bytecode):
    """Основной цикл интерпретации."""
    data_memory = [0] * MEMORY_SIZE
    offset = 0
    
    while offset < len(bytecode):
        cmd = decode_instruction(bytecode, offset)
        
        if cmd["op"] == CMD_LOAD:
            data_memory[cmd["b"]] = cmd["c"]
            
        elif cmd["op"] == CMD_READ:
            addr = data_memory[cmd["c"]] + cmd["b"]
            data_memory[cmd["d"]] = data_memory[addr]
            
        elif cmd["op"] == CMD_WRITE:
            data_memory[cmd["b"]] = data_memory[cmd["c"]]
            
        elif cmd["op"] == CMD_SGN:
            val = data_memory[cmd["c"]]
            if val > ZERO_VALUE:
                data_memory[cmd["b"]] = SGN_POSITIVE
            elif val < ZERO_VALUE:
                data_memory[cmd["b"]] = SGN_NEGATIVE
            else:
                data_memory[cmd["b"]] = SGN_ZERO
            
        offset += cmd["size"]
        
    return data_memory


def dump_memory_json(memory, start_addr, end_addr, filename):
    """Сохраняет диапазон памяти в файл формата JSON."""
    end = min(end_addr, len(memory))
    dump_data = {}
    
    for i in range(start_addr, end):
        dump_data[str(i)] = memory[i]
        
    with open(filename, 'w', encoding='utf-8') as file:
        json.dump(dump_data, file, indent=4)


def main():
    """Точка входа CLI-приложения интерпретатора."""
    if len(sys.argv) < MIN_ARGS:
        print("Использование: py uvm_interp.py <input.bin> <output.json> "
              "<start_addr> <end_addr>")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]
    start_addr = int(sys.argv[3])
    end_addr = int(sys.argv[4])

    with open(input_path, 'rb') as file:
        bytecode = file.read()

    print(f"Загружено байтов: {len(bytecode)}")
    
    final_memory = execute(bytecode)
    dump_memory_json(final_memory, start_addr, end_addr, output_path)
    print(f"Дамп памяти сохранен в {output_path}")


if __name__ == '__main__':
    main()