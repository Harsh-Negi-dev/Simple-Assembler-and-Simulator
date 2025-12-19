import sys

# Registers Initialization
regs = {
    "zero": "x0", "ra": "x1", "sp": "x2", "gp": "x3", "tp": "x4",
    "t0": "x5", "t1": "x6", "t2": "x7", "s0": "x8", "s1": "x9", 
    "a0": "x10", "a1": "x11", "a2": "x12", "a3": "x13", "a4": "x14", 
    "a5": "x15", "a6": "x16", "a7": "x17", "s2": "x18", "s3": "x19", 
    "s4": "x20", "s5": "x21", "s6": "x22", "s7": "x23", "s8": "x24", 
    "s9": "x25", "s10": "x26", "s11": "x27", "t3": "x28", "t4": "x29", 
    "t5": "x30", "t6": "x31"
}


memory = {hex(i): 0 for i in range(0x00010000, 0x00010080, 4)}
  
instructions = []
# Program Counter Initialization
pc = 0

# Instruction Functions
# Instruction Set (Opcodes)
opcodes = {
    "add": "0110011", "sub": "0110011", "slt": "0110011", "srl": "0110011", 
    "or": "0110011", "and": "0110011", "lw": "0000011", "addi": "0010011", 
    "jalr": "1100111", "sw": "0100011", "beq": "1100011", "bne": "1100011", 
    "blt": "1100011", "jal": "1101111"
}

funct7_dict = {
    "add": "0000000", "sub": "0100000", "slt": "0000000", "srl": "0000000", 
    "or": "0000000", "and": "0000000"
}

funct3_dict = {
    "add": "000", "sub": "000", "slt": "010", "srl": "101", "or": "110", 
    "and": "111", "lw": "010", "addi": "000", "jalr": "000", "sw": "010", 
    "beq": "000", "bne": "001", "blt": "100"
}

# Helper Functions for Instruction Handling
def register_name(register):
    """Convert register name to binary representation."""
    reg_map = {
        "x0": "00000", "x1": "00001", "x2": "00010", "x3": "00011", "x4": "00100", 
        "x5": "00101", "x6": "00110", "x7": "00111", "x8": "01000", "x9": "01001", 
        "x10": "01010", "x11": "01011", "x12": "01100", "x13": "01101", "x14": "01110", 
        "x15": "01111", "x16": "10000", "x17": "10001", "x18": "10010", "x19": "10011", 
        "x20": "10100", "x21": "10101", "x22": "10110", "x23": "10111", "x24": "11000", 
        "x25": "11001", "x26": "11010", "x27": "11011", "x28": "11100", "x29": "11101", 
        "x30": "11110", "x31": "11111"
    }
    return reg_map[register]

def decimal_to_32bit_binary(num):
    
    # Handle negative numbers using two's complement
    if num < 0:
        num = (1 << 32) + num
    
    # Convert to binary and remove '0b' prefix
    binary_str = bin(num)[2:]
    
    # Pad with leading zeros to 32 bits
    padded_binary = binary_str.zfill(32)
    
    # Add '0b' prefix
    return '0b' + padded_binary

def to_signed_32(value):
    """Convert 32-bit unsigned to signed"""
    return value if value < 2**31 else value - 2**32

def to_unsigned_32(value):
    """Convert signed to 32-bit unsigned"""
    return value & 0xFFFFFFFF

registers = {key: 0 for key in regs.values()}
registers["x2"] = to_unsigned_32(380)   
# Instruction Function
# R-Type
def add(rd, rs1, rs2):
    registers[rd] = to_unsigned_32(registers[rs1] + registers[rs2])

def sub(rd, rs1, rs2):
    registers[rd] = to_unsigned_32(registers[rs1] - registers[rs2])

def slt(rd, rs1, rs2):
    val1 = to_signed_32(registers[rs1])
    val2 = to_signed_32(registers[rs2])
    registers[rd] = 1 if val1 < val2 else 0

def srl(rd, rs1, rs2):
    registers[rd] = registers[rs1] >> registers[rs2]

def or_func(rd, rs1, rs2):
    a = registers[rs1]
    b = registers[rs2]
    result = 0
    for i in range(32):  # For 32-bit numbers
        # Check if either number has the bit set
        if (a % 2 == 1) or (b % 2 == 1):
            result += (1 << i)
        a = a // 2
        b = b // 2
    registers[rd] = result

def and_func(rd, rs1, rs2):
    a = registers[rs1]
    b = registers[rs2]
    result = 0
    for i in range(32):  # For 32-bit numbers
        # Check if both numbers have the bit set
        if (a % 2 == 1) and (b % 2 == 1):
            result += (1 << i)
        a = a // 2
        b = b // 2
    registers[rd] = result

# I-Type
def lw(rd, rs1, imm):
    address = to_unsigned_32(registers[rs1] + imm)
    if address % 4 != 0:
        print(f"Error: Address {hex(address)} not word-aligned for lw")
        return
    hex_address = hex(address)
    registers[rd] = memory.get(hex_address, 0) 
    
def addi(rd, rs1, imm):
    registers[rd] = to_unsigned_32(registers[rs1] + imm)

def jalr(rd, rs1, imm):
    global pc

    imm = imm if not (imm & 0x800) else imm - 0x1000

    base = registers[rs1]
    target = (base + imm) & 0xFFFFFFFE
    
    if rd != "x0":
        registers[rd] = pc + 4

    pc = target 

# S-Type
def sw(rs1, rs2, imm):
    address = to_unsigned_32(registers[rs1] + imm)
    if address % 4 != 0:
        print(f"Error: Address {hex(address)} not word-aligned for sw")
        return
    hex_address = hex(address)
    memory[hex_address] = to_unsigned_32(registers[rs2])

# B-Type
def beq(rs1, rs2, imm):
    global pc
    if registers[rs1] == registers[rs2]:
        pc += imm - 4
        
def bne(rs1, rs2, imm):
    global pc
    if registers[rs1] != registers[rs2]:     
        pc += imm-4

# def blt(rs1, rs2, imm):
#     global pc
#     val1 = to_signed_32(registers[rs1])
#     val2 = to_signed_32(registers[rs2])
#     if val1 < val2:
#         pc += imm - 4


# J-Type
def jal(rd, imm):
    global pc
    registers[rd] = pc + 4
    pc += imm -4

def print_registers(output_file=None, binary_output=False):
    """Print registers in decimal or binary based on binary_output flag"""
    if binary_output:
        # Format PC and all registers in 32-bit binary
        pc_binary = decimal_to_32bit_binary(pc)
        output = pc_binary
        for i in range(32):
            val = registers[f"x{i}"]
            output += f" {decimal_to_32bit_binary(val)}"
    else:
        # Format PC and all registers in decimal
        output = f"{pc}"
        for i in range(32):
            output += f" {registers[f'x{i}']}"
    
    if output_file:
        with open(output_file, 'a') as f:
            f.write(output + '\n')
    else:
        print(output)

def reset_simulator():
    global pc, registers, memory
    pc = 0
    registers = {f"x{i}": 0 for i in range(32)}
    registers["x2"] = 380  # sp
    memory = {hex(i): 0 for i in range(0x00010000, 0x00010080, 4)}
def execute_instruction(instructions,output_file, binary_output = False):
    global pc
    while pc < len(instructions) * 4:
        instruction = instructions[pc // 4]
        opcode = instruction[-7:]
        funct3 = instruction[17:20]
        funct7 = instruction[:7]

        rd = "x" + str(int(instruction[20:25], 2))
        rs1 = "x" + str(int(instruction[12:17], 2))
        rs2 = "x" + str(int(instruction[7:12], 2))
        
        # R-Type Instructions
        if opcode == "0110011":
            if funct3 == "000":
                if funct7 == "0000000":
                    add(rd, rs1, rs2)
                elif funct7 == "0100000":
                    sub(rd, rs1, rs2)
            elif funct3 == "010":
                slt(rd, rs1, rs2)
            elif funct3 == "101":
                srl(rd, rs1, rs2)
            elif funct3 == "110":
                or_func(rd, rs1, rs2)
            elif funct3 == "111":
                and_func(rd, rs1, rs2)
            pc += 4

        # I-Type Instructions (ADDI, LW, JALR)
        elif opcode in ["0000011", "0010011", "1100111"]:
            imm = int(instruction[:12], 2)
            if imm & 0x800:  # Sign extend
                imm |= 0xFFFFF000
                
            if opcode == "0010011":  # ADDI
                addi(rd, rs1, imm)
                pc += 4
            elif opcode == "0000011":  # LW
                lw(rd, rs1, imm)
                pc += 4
            elif opcode == "1100111":  # JALR
                jalr(rd, rs1, imm)
                # jalr handles PC update internally
        
        # S-Type Instructions (SW)
        elif opcode == "0100011":
            imm_11_5 = int(instruction[:7], 2)
            imm_4_0 = int(instruction[20:25], 2)
            imm = (imm_11_5 << 5) | imm_4_0
            rs2 = "x" + str(int(instruction[7:12], 2))
            if imm & 0x800:  # Sign extend
                imm |= 0xFFFFF000
            sw(rs1, rs2, imm)
            pc += 4
            
        # B-Type Instructions
        elif opcode == "1100011":
            imm_12 = int(instruction[0], 2)
            imm_10_5 = int(instruction[1:7], 2)
            imm_4_1 = int(instruction[20:24], 2)
            imm_11 = int(instruction[24], 2)
            imm = (imm_12 << 12) | (imm_11 << 11) | (imm_10_5 << 5) | (imm_4_1 << 1)
            if imm & 0x1000:  
                imm -= 0x2000
            if funct3 == "000" and rs1 == "x0" and rs2 == "x0" and imm == 0:
                with open(output_file, 'a') as f:
                    if binary_output:
                        f.write(f"{decimal_to_32bit_binary(pc)} " + " ".join([decimal_to_32bit_binary(registers[f"x{i}"]) for i in range(32)]) + "\n")
                    else:
                        f.write(f"{pc} " + " ".join([str(registers[f"x{i}"]) for i in range(32)]) + "\n")
                break 
            if funct3 == "000":
                beq(rs1, rs2, imm)
            elif funct3 == "001":
                bne(rs1, rs2, imm)
            # elif funct3 == "100":
            #     blt(rs1, rs2, imm)
            pc += 4
        
        # J-Type Instructions (JAL)
        elif opcode == "1101111":
            imm_20 = int(instruction[0], 2)
            imm_10_1 = int(instruction[1:11], 2)
            imm_11 = int(instruction[11], 2)
            imm_19_12 = int(instruction[12:20], 2)
            imm = (imm_20 << 20) | (imm_19_12 << 12) | (imm_11 << 11) | (imm_10_1 << 1)
            if imm & 0x100000:  # Sign extend
                imm |= 0xFFE00000
            jal(rd, imm)
            pc += 4
        
        print_registers(output_file, binary_output)


def memory11(output_file, binary_output):
        with open(output_file, 'a') as f:
            for i in range(0x00010000, 0x00010080, 4):
                hex_address = hex(i).upper()[2:].zfill(8)
                value = to_signed_32(memory.get(hex(i), 0))
                if binary_output:
                    f.write(f"0x{hex_address}:{decimal_to_32bit_binary(value)}\n")
                else:
                    f.write(f"0x{hex_address}:{value}\n")

def read_instructions_from_file(filename):
    """Read instructions from file, handling both binary and register output files"""
    try:
        with open(filename, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
            
            # Check if this is a register output file (simple_1_r.txt)
            if '_r.' in filename:

                return lines[1:]

            return lines
    except FileNotFoundError:
        raise FileNotFoundError(f"Input file '{filename}' not found")

def main():

    if len(sys.argv) != 4:
        print("Usage: python assembler.py <input_file> <output_file>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]

    try:

        Instr = read_instructions_from_file(input_file)
        with open(output_file, 'w') as f:
            f.close()
        execute_instruction(Instr,output_file, binary_output = True)
        memory11(output_file, binary_output=True)


    except Exception as e:
        error_message = f"Error: {str(e)}\n"
        with open(output_file, "w") as file:  
            file.write(error_message)
        print(f"An error occurred. Check '{output_file}' for details.")
    
main()
  


        
