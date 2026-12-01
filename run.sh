#!/usr/bin/env bash
# Скрипт запуска ассемблера и интерпретатора УВМ.

echo "=== Этап 1-2: Тест спецификации ==="
py src/uvm_asm.py tests/test_spec.yaml uvm-output.bin --test

echo ""
echo "=== Этап 3: Копирование массива ==="
py src/uvm_asm.py tests/test_copy.yaml copy.bin
py src/uvm_interp.py copy.bin dump_copy.json 0 15
cat dump_copy.json

echo ""
echo "=== Этап 4-5: Тестовая задача (sgn) ==="
py src/uvm_asm.py tests/test_sgn_1.yaml test_sgn_1.bin
py src/uvm_interp.py test_sgn_1.bin dump_sgn_1.json 10 15
cat dump_sgn_1.json

echo ""
echo "=== Этап 5: Пример 2 (только положительные) ==="
py src/uvm_asm.py tests/test_sgn_2.yaml test_sgn_2.bin
py src/uvm_interp.py test_sgn_2.bin dump_sgn_2.json 20 25
cat dump_sgn_2.json

echo ""
echo "=== Этап 5: Пример 3 (только нули) ==="
py src/uvm_asm.py tests/test_sgn_3.yaml test_sgn_3.bin
py src/uvm_interp.py test_sgn_3.bin dump_sgn_3.json 30 35
cat dump_sgn_3.json