"""Ассемблер для учебной виртуальной машины (Вариант 27)."""

import sys
import yaml

# Константы опкодов
OP_LOAD = 12
OP_READ = 14
OP_WRITE = 50
OP_SGN = 30

# Строковые константы команд (для сравнений)
CMD_LOAD = "load"
CMD_READ = "read"
CMD_WRITE = "write"
CMD_SGN = "sgn"

# Ожидаемые результаты для тестов
EXPECT_LOAD = [0x4C, 0x19, 0x00, 0x40, 0x9A, 0x00]
EXPECT_READ = [0x8E, 0x8E, 0x20, 0x01, 0x80, 0x50, 0x00, 0x00]
EXPECT_WRITE = [0x32, 0xCC, 0x00, 0x00, 0x71, 0x00, 0x00]
EXPECT_SGN = [0x5E, 0xBE, 0x00, 0x00, 0x32, 0x00, 0x00]

# Константы для CLI
MIN_ARGS = 3
TEST_FLAG = "--test"


def mask(n):
    """Возвращает двоичную маску из n единиц."""
    return 2 ** n - 1


def asm_const(b, c):
    """Команда загрузки константы (6 байт)."""
    cmd = OP_LOAD
    cmd |= (b & mask(24)) << 6
    cmd |= (c & mask(16)) << 30
    return cmd.to_bytes(6, "little")


def asm_read(b, c, d):
    """Команда чтения значения из памяти (8 байт)."""
    cmd = OP_READ
    cmd |= (b & mask(9)) << 6
    cmd |= (c & mask(24)) << 15
    cmd |= (d & mask(24)) << 39
    return cmd.to_bytes(8, "little")


def asm_write(b, c):
    """Команда записи значения в память (7 байт)."""
    cmd = OP_WRITE
    cmd |= (b & mask(24)) << 6
    cmd |= (c & mask(24)) << 30
    return cmd.to_bytes(7, "little")


def asm_sgn(b, c):
    """Унарная операция sgn() (7 байт)."""
    cmd = OP_SGN
    cmd |= (b & mask(24)) << 6
    cmd |= (c & mask(24)) << 30
    return cmd.to_bytes(7, "little")


def parse_to_ir(program):
    """Переводит YAML-программу во внутреннее представление."""
    ir = []
    for cmd in program:
        op = cmd["op"]
        arg = cmd["arg"]
        if op == CMD_LOAD:
            ir.append({"op": op, "b": arg["B"], "c": arg["C"]})
        elif op == CMD_READ:
            ir.append({"op": op, "b": arg["B"], "c": arg["C"],
                       "d": arg["D"]})
        elif op == CMD_WRITE:
            ir.append({"op": op, "b": arg["B"], "c": arg["C"]})
        elif op == CMD_SGN:
            ir.append({"op": op, "b": arg["B"], "c": arg["C"]})
        else:
            raise ValueError(f"Неизвестная команда: {op}")
    return ir


def asm(program):
    """Транслирует промежуточное представление в машинный код."""
    mass = b""
    for cmd in program:
        if cmd["op"] == CMD_LOAD:
            mass += asm_const(cmd["b"], cmd["c"])
        elif cmd["op"] == CMD_READ:
            mass += asm_read(cmd["b"], cmd["c"], cmd["d"])
        elif cmd["op"] == CMD_WRITE:
            mass += asm_write(cmd["b"], cmd["c"])
        elif cmd["op"] == CMD_SGN:
            mass += asm_sgn(cmd["b"], cmd["c"])
    return mass


def practice():
    """Проверка функций ассемблера на тестах из спецификации.

    Примечание: в методичке для read указаны байты 0x8E, 0xE8,
    однако при заданном B=58 согласно битовой таблице
    математически верными являются байты 0x8E, 0x8E.
    """
    assert list(asm_const(b=101, c=617)) == EXPECT_LOAD
    assert list(asm_read(b=58, c=577, d=161)) == EXPECT_READ
    assert list(asm_write(b=816, c=452)) == EXPECT_WRITE
    assert list(asm_sgn(b=761, c=200)) == EXPECT_SGN
    print("Все тесты спецификации пройдены успешно!")


def main():
    """Точка входа CLI-приложения ассемблера."""
    if len(sys.argv) < MIN_ARGS:
        print("Использование: py uvm_asm.py <input.yaml> "
              "<output.bin> [--test]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]
    test_mode = TEST_FLAG in sys.argv

    if test_mode:
        practice()
        print("Внутреннее представление (IR):")
        with open(input_path, 'r', encoding='utf-8') as file:
            data = yaml.load(file, Loader=yaml.FullLoader)
        ir = parse_to_ir(data['program'])
        for cmd in ir:
            print(cmd)

    with open(input_path, 'r', encoding='utf-8') as file:
        data = yaml.load(file, Loader=yaml.FullLoader)

    program = parse_to_ir(data['program'])
    binary = asm(program)

    with open(output_path, 'wb') as file:
        file.write(binary)

    print(f"Ассемблировано команд: {len(program)}")
    print(f"Размер бинарного файла: {len(binary)} байт")

    if test_mode:
        print("Байтовый вывод:")
        for b in binary:
            print(f"{b:#04x}", end=" ")
        print()


if __name__ == '__main__':
    main()