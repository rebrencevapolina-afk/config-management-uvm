cat > run.sh <<'EOF'
#!/usr/bin/env bash
# Скрипт запуска ассемблера и интерпретатора УВМ.

py src/uvm_asm.py tests/test_spec.yaml uvm-output.bin --test
EOF
chmod +x run.sh