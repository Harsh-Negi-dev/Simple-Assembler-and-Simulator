# Simple RISC-V Assembler and Simulator

Project info: turns a small RV32I subset into binary and simulates it to watch registers/memory.

# What it does
- Supports: add, sub, slt, srl, or, and, lw, sw, addi, jal, jalr, beq, bne, blt.
- Two steps: assemble, then simulate; labels work for branches/jumps.
- Memory window 0x00010000-0x0001007C; all x0-x31, x2 (sp) starts at 380.

# Files
- SimpleAssembler/Assembler.py
- SimpleSimulator/Simulator.py
- Automated Testing/ (placeholder), src/ (notes)

# Run it
```bash
python SimpleAssembler/Assembler.py program.s out.bin
python SimpleSimulator/Simulator.py out.bin trace.txt
```

# Quick notes
- Comma-separated operands; labels end with `:`.
- Simulator prints PC/registers (binary) each step and memory dump at end.
