"""Интерпретатор для учебной виртуальной машины (Вариант 27)."""

import sys
import json

# Константы опкодов
OP_LOAD = 12
OP_READ = 14
OP_WRITE = 50
OP_SGN = 30

# Константы размеров команд в байтах
SIZE_LOAD = 6
SIZE_READ = 8
SIZE_WRITE = 7
SIZE_SGN = 7

# Размер памяти данных (условно 100 ячеек)
MEMORY_SIZE = 100


def mask(n):
    """Возвращает двоичную маску из n единиц."""
    return 2 ** n - 1


def decode_instruction(data, offset):
    """Декодирует одну инструкцию из байтового массива."""
    # Читаем первые 6 бит для определения опкода
    op = data[offset] & mask(6)
    
    if op == OP_LOAD:
        size = SIZE_LOAD
        # Собираем байты в целое число (little-endian)
        chunk = int.from_bytes(data[offset:offset + size], 'little')
        B = (chunk >> 6) & mask(24)
        C = (chunk >> 30) & mask(16)
        return {"op": "load", "B": B, "C": C, "size": size}
        
    elif op == OP_READ:
        size = SIZE_READ
        chunk = int.from_bytes(data[offset:offset + size], 'little')
        B = (chunk >> 6) & mask(9)
        C = (chunk >> 15) & mask(24)
        D = (chunk >> 39) & mask(24)
        return {"op": "read", "B": B, "C": C, "D": D, "size": size}
        
    elif op == OP_WRITE:
        size = SIZE_WRITE
        chunk = int.from_bytes(data[offset:offset + size], 'little')
        B = (chunk >> 6) & mask(24)
        C = (chunk >> 30) & mask(24)
        return {"op": "write", "B": B, "C": C, "size": size}
        
    elif op == OP_SGN:
        size = SIZE_SGN
        chunk = int.from_bytes(data[offset:offset + size], 'little')
        B = (chunk >> 6) & mask(24)
        C = (chunk >> 30) & mask(24)
        return {"op": "sgn", "B": B, "C": C, "size": size}
        
    else:
        raise ValueError(f"Неизвестный опкод: {op}")


def execute(bytecode):
    """Основной цикл интерпретации."""
    # Память данных (список из 100 нулей)
    data_memory = [0] * MEMORY_SIZE
    offset = 0
    
    while offset < len(bytecode):
        cmd = decode_instruction(bytecode, offset)
        
        if cmd["op"] == "load":
            # Результат: значение в памяти по адресу B = константа C
            data_memory[cmd["B"]] = cmd["C"]
            
        elif cmd["op"] == "read":
            # Операнд: память[C] + B. Результат: память[D]
            addr = data_memory[cmd["C"]] + cmd["B"]
            data_memory[cmd["D"]] = data_memory[addr]
            
        elif cmd["op"] == "write":
            # Операнд: память[C]. Результат: память[B]
            data_memory[cmd["B"]] = data_memory[cmd["C"]]
            
        elif cmd["op"] == "sgn":
            # sgn(x) = 1, если x > 0
            # sgn(x) = 0, если x == 0
            # sgn(x) = -1, если x < 0 (но у нас беззнаковая УВМ, 
            # поэтому этот случай не встретится без доп. кода)
            val = data_memory[cmd["C"]]
            if val > 0:
                data_memory[cmd["B"]] = 1
            elif val < 0:
                data_memory[cmd["B"]] = -1
            else:
                data_memory[cmd["B"]] = 0
            
        offset += cmd["size"]
        
    return data_memory


def dump_memory_json(memory, start_addr, end_addr, filename):
    """Сохраняет диапазон памяти в файл формата JSON."""
    # Ограничиваем диапазон размерами памяти
    end = min(end_addr, len(memory))
    dump_data = {}
    
    for i in range(start_addr, end):
        dump_data[str(i)] = memory[i]
        
    with open(filename, 'w', encoding='utf-8') as file:
        json.dump(dump_data, file, indent=4)


def main():
    """Точка входа CLI-приложения интерпретатора."""
    if len(sys.argv) < 5:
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
    
    # Выполняем программу
    final_memory = execute(bytecode)
    
    # Сохраняем дамп памяти
    dump_memory_json(final_memory, start_addr, end_addr, output_path)
    print(f"Дамп памяти сохранен в {output_path}")


if __name__ == '__main__':
    main()