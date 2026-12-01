"""Ассемблер для учебной виртуальной машины (Вариант 27)."""

import sys
import yaml


def mask(n):
    """Возвращает двоичную маску из n единиц."""
    return 2 ** n - 1


def asm_const(B, C):
    """Команда загрузки константы (6 байт)."""
    cmd = 12
    cmd |= (B & mask(24)) << 6
    cmd |= (C & mask(16)) << 30
    return cmd.to_bytes(6, "little")


def asm_read(B, C, D):
    """Команда чтения значения из памяти (8 байт)."""
    cmd = 14
    cmd |= (B & mask(9)) << 6
    cmd |= (C & mask(24)) << 15
    cmd |= (D & mask(24)) << 39
    return cmd.to_bytes(8, "little")


def asm_write(B, C):
    """Команда записи значения в память (7 байт)."""
    cmd = 50
    cmd |= (B & mask(24)) << 6
    cmd |= (C & mask(24)) << 30
    return cmd.to_bytes(7, "little")


def asm_sgn(B, C):
    """Унарная операция sgn() (7 байт)."""
    cmd = 30
    cmd |= (B & mask(24)) << 6
    cmd |= (C & mask(24)) << 30
    return cmd.to_bytes(7, "little")


def parse_to_ir(program):
    """Переводит YAML-программу во внутреннее представление."""
    ir = []
    for cmd in program:
        op = cmd["op"]
        arg = cmd["arg"]
        if op == "load":
            ir.append({"op": op, "B": arg["B"], "C": arg["C"]})
        elif op == "read":
            ir.append({"op": op, "B": arg["B"], "C": arg["C"],
                       "D": arg["D"]})
        elif op == "write":
            ir.append({"op": op, "B": arg["B"], "C": arg["C"]})
        elif op == "sgn":
            ir.append({"op": op, "B": arg["B"], "C": arg["C"]})
        else:
            raise ValueError(f"Неизвестная команда: {op}")
    return ir


def asm(program):
    """Транслирует промежуточное представление в машинный код."""
    mass = b""
    for cmd in program:
        if cmd["op"] == "load":
            mass += asm_const(cmd["B"], cmd["C"])
        elif cmd["op"] == "read":
            mass += asm_read(cmd["B"], cmd["C"], cmd["D"])
        elif cmd["op"] == "write":
            mass += asm_write(cmd["B"], cmd["C"])
        elif cmd["op"] == "sgn":
            mass += asm_sgn(cmd["B"], cmd["C"])
    return mass


def practice():
    """Проверка функций ассемблера на тестах из спецификации."""
    assert list(asm_const(B=101, C=617)) == [
        0x4C, 0x19, 0x00, 0x40, 0x9A, 0x00]
    # ВНИМАНИЕ: В методичке для read указаны байты 0x8E, 0xE8,
    # но при B=58 математически получается 0x8E, 0x8E. 
    # Оставляем математически верное значение.
    assert list(asm_read(B=58, C=577, D=161)) == [
        0x8E, 0x8E, 0x20, 0x01, 0x80, 0x50, 0x00, 0x00]
    assert list(asm_write(B=816, C=452)) == [
        0x32, 0xCC, 0x00, 0x00, 0x71, 0x00, 0x00]
    assert list(asm_sgn(B=761, C=200)) == [
        0x5E, 0xBE, 0x00, 0x00, 0x32, 0x00, 0x00]
    print("Все тесты спецификации пройдены успешно!")

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Использование: py uvm_asm.py <input.yaml> "
              "<output.bin> [--test]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]
    test_mode = "--test" in sys.argv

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