import sys

types = {
    "R": ["add", "sub", "slt", "srl", "or", "and"],
    "I": ["lw", "addi", "jalr"],
    "S": ["sw"],
    "B": ["beq", "bne", "blt"],
    "J": ["jal"]}

opcodes = {
    "add": "0110011","sub": "0110011","slt": "0110011", "srl": "0110011", "or" : "0110011", "and": "0110011","lw" : "0000011", "addi" : "0010011", "jalr": "1100111",
    "sw": "0100011", "beq": "1100011", "bne" : "1100011", "blt" : "1100011", "jal" : "1101111"}

funct7_dict = {
    "add": "0000000", "sub": "0100000", "slt": "0000000", "srl": "0000000", "or":  "0000000","and": "0000000",}

funct3_dict = {
    "add": "000", "sub": "000", "slt": "010", "srl": "101", "or":  "110", "and": "111", "lw" : "010", "addi" : "000",
    "jalr": "000", "sw": "010", "beq": "000", "bne": "001","blt": "100"
}

regs = {
    "zero": "x0", "ra": "x1", "sp": "x2", "gp": "x3", "tp": "x4", 
    "t0": "x5", "t1": "x6", "t2": "x7", "s0": "x8", "s1": "x9", 
    "a0": "x10", "a1": "x11", "a2": "x12", "a3": "x13", "a4": "x14", 
    "a5": "x15", "a6": "x16", "a7": "x17", "s2": "x18", "s3": "x19", 
    "s4": "x20", "s5": "x21", "s6": "x22", "s7": "x23", "s8": "x24", 
    "s9": "x25", "s10": "x26", "s11": "x27", "t3": "x28", "t4": "x29", 
    "t5": "x30", "t6": "x31"
}

def register_name(register):
    regisnum = {
        "x0": "00000", "x1": "00001", "x2": "00010", "x3": "00011", "x4": "00100",
        "x5": "00101", "x6": "00110", "x7": "00111", "x8": "01000", "x9": "01001",
        "x10": "01010", "x11": "01011", "x12": "01100", "x13": "01101", "x14": "01110",
        "x15": "01111", "x16": "10000", "x17": "10001", "x18": "10010", "x19": "10011",
        "x20": "10100", "x21": "10101", "x22": "10110", "x23": "10111", "x24": "11000",
        "x25": "11001", "x26": "11010", "x27": "11011", "x28": "11100", "x29": "11101",
        "x30": "11110", "x31": "11111",
    }
    if register in regisnum:
        return regisnum[register]
    else:
        raise ValueError(f"Invalid register: {register}")
    
def Rtype(instruction, rd, rs1, rs2):
    opcode = opcodes[instruction]
    funct7 = funct7_dict[instruction]
    funct3 = funct3_dict[instruction]
    rd_bin = register_name(rd)
    rs1_bin = register_name(rs1)
    rs2_bin = register_name(rs2)
    binary_instruction = f"{funct7}{rs2_bin}{rs1_bin}{funct3}{rd_bin}{opcode}"
    return binary_instruction

def Itype(instruction, rd, rs1, imm):
    opcode = opcodes[instruction]
    funct3 = funct3_dict[instruction]
    rd_bin = register_name(rd)
    rs1_bin = register_name(rs1)
    

    imm = int(imm)
    if imm < 0:
        imm_bin = f"{(imm & 0xFFF) & 0xFFF:012b}" 
    else:
        imm_bin = f"{imm:012b}" 
    
    binary_instruction = f"{imm_bin}{rs1_bin}{funct3}{rd_bin}{opcode}"
    return binary_instruction
def Stype(instruction, rs1, rs2, imm):
    opcode = opcodes[instruction]
    funct3 = funct3_dict[instruction]
    rs1_bin = register_name(rs1)
    rs2_bin = register_name(rs2)

    imm = int(imm)
    imm_bin_upper = f"{(imm >> 5) & 0x7F:07b}" 
    imm_bin_lower = f"{imm & 0x1F:05b}"

    binary_instruction = f"{imm_bin_upper}{rs2_bin}{rs1_bin}{funct3}{imm_bin_lower}{opcode}"
    return binary_instruction


def Btype(instruction, rs1, rs2, imm):
    opcode = opcodes[instruction]
    funct3 = funct3_dict[instruction]
    rs1_bin = register_name(rs1)
    rs2_bin = register_name(rs2)
    
    imm = int(imm)  
    imm_bin = f"{imm & 0xFFF:012b}"  
   
    imm_12 = imm_bin[0]          
    imm_10_5 = imm_bin[1:7]      
    imm_4_1 = imm_bin[7:11]      
    imm_11 = imm_bin[11]         

    binary_instruction = f"{imm_12}{imm_10_5}{rs2_bin}{rs1_bin}{funct3}{imm_4_1}{imm_11}{opcode}"
    
    return binary_instruction




def Jtype(instruction, rd, imm):
    opcode = opcodes[instruction]
    rd_bin = register_name(rd)
    
    imm = int(imm)
    imm_bin = f"{imm & 0xFFFFF:020b}"  

    imm_20   = imm_bin[0]        
    imm_10_1 = imm_bin[9:19]     
    imm_11   = imm_bin[8]        
    imm_19_12 = imm_bin[1:9]     

    binary_instruction = f"{imm_20}{imm_10_1}{imm_11}{imm_19_12}{rd_bin}{opcode}"
    
    return binary_instruction

def InstruCheck(instruction):
    if instruction not in opcodes:
        raise ValueError(f"Error: Invalid instruction '{instruction}' encountered.")

def RegisCheck(register):
    if register not in regs:
        raise ValueError(f"Error: Invalid register '{register}' encountered.")

# def validate_immediate(instruction, imm, instruction_type):
#     try:
#         imm = int(imm)
#     except ValueError:
#         raise ValueError(f"Error: Invalid immediate value '{imm}' for instruction '{instruction}'.")
    
#     if instruction_type == "I":
#         if imm < -2048 or imm > 2047:
#             raise ValueError(f"Error: Immediate '{imm}' out of range for I-Type instruction '{instruction}' (12-bit signed).")
#     elif instruction_type == "S":
#         if imm < -2048 or imm > 2047:
#             raise ValueError(f"Error: Immediate '{imm}' out of range for S-Type instruction '{instruction}' (12-bit signed).")
#     elif instruction_type == "B":
#         if imm < -4096 or imm > 4095:
#             raise ValueError(f"Error: Immediate '{imm}' out of range for B-Type instruction '{instruction}' (12-bit signed).")
#     elif instruction_type == "J":
#         if imm < -1048576 or imm > 1048575:
#             raise ValueError(f"Error: Immediate '{imm}' out of range for J-Type instruction '{instruction}' (20-bit signed).")
#     return imm



def LabelCall(instructions):
    labels = {}  
    instructions_list = []  
    address = 0  
    binary_instructions = []  

    for instruction_str in instructions:
    
        if ":" in instruction_str:
            label_name = instruction_str.split(":")[0]
            labels[label_name] = address 
            instruction_str = instruction_str.split(":")[1].strip() 
        
        instructions_list.append(instruction_str)  
        address += 4 

    address = 0  
    for instruction_str in instructions_list:
        instruction_parts = instruction_str.split()
        instruction = instruction_parts[0]

        
        if instruction in types["B"] or instruction in types["J"]:
            if instruction in types["B"]:
                rs1, rs2, rs2_or_imm = instruction_parts[1].split(",")
                imm = rs2_or_imm
                if imm in labels:
                    imm = labels[imm] - address 
                else:
                    imm = int(imm) 
                binary_instr = Instr(instruction_str, labels, address, imm)
                binary_instructions.append(binary_instr)
                address += 4
                continue
            elif instruction in types["J"]:
                rd, rs2_or_imm = instruction_parts[1].split(",")
                imm = rs2_or_imm
                if imm in labels:
                    imm = labels[imm] - address  
                else:
                    imm = int(imm)  
                binary_instr = Instr(instruction_str, labels, address, imm)
                binary_instructions.append(binary_instr)
                address += 4
                continue

        binary_instr = Instr(instruction_str, labels, address)
        binary_instructions.append(binary_instr)
        address += 4

    return binary_instructions


def Instr(instruction_str, labels, current_address, imm=None):
    instruction_parts = instruction_str.split()
    instruction = instruction_parts[0]
    InstruCheck(instruction)
    if instruction in types["R"]:
        rd, rs1, rs2 = instruction_parts[1].split(",")
        RegisCheck(rd)
        RegisCheck(rs1)
        RegisCheck(rs2)
        return Rtype(instruction, regs[rd], regs[rs1], regs[rs2])

    elif instruction in types["I"]:

        if instruction == "lw":
            rd, rs1_imm = instruction_parts[1].split(",")

            imm_value ,rs1 = rs1_imm.split("(") 
            rs1 = rs1.rstrip(")")
            RegisCheck(rd)
            RegisCheck(rs1)
            # if imm_value is not None:
            #     imm_value = validate_immediate(instruction, imm_value, "I")
            return Itype(instruction, regs[rd], regs[rs1], imm_value)
            
        else:

            rd, rs1, rs1_imm = instruction_parts[1].split(",")
            imm_value = rs1_imm
            RegisCheck(rd)
            RegisCheck(rs1)
            # if imm_value is not None:
            #     imm_value = validate_immediate(instruction, imm_value, "I")
            return Itype(instruction, regs[rd], regs[rs1], imm_value)
            
    elif instruction in types["S"]:
        rs2, imm_rs1 = instruction_parts[1].split(",")
        imm, rs1 = imm_rs1.split("(")
        rs1 = rs1.rstrip(")")  
        RegisCheck(rs1)
        RegisCheck(rs2)
        # imm = validate_immediate(instruction, imm, "S")
        return Stype(instruction, regs[rs1], regs[rs2], imm)

    elif instruction in types["B"]:
        rs1, rs2, imm = instruction_parts[1].split(",")
        RegisCheck(rs1)
        RegisCheck(rs2)
        # imm = validate_immediate(instruction, imm, "B")
        
        if imm in labels:
            imm = labels[imm] - current_address  
        return Btype(instruction, regs[rs1], regs[rs2], imm)

    
    elif instruction in types["J"]:
        rd, imm = instruction_parts[1].split(",")
        RegisCheck(rd)
        # imm = validate_immediate(instruction, imm, "J")
    
        if imm in labels:
            imm = labels[imm] - current_address 
        return Jtype(instruction, regs[rd], imm)

    else:
        raise ValueError(f"Invalid instruction: {instruction}")

def readIn(input_file):
    with open(input_file, "r") as file:
        instructions = [line.strip() for line in file if line.strip()]
    return instructions

def Writefile(output_file, binary_instructions):
    with open(output_file, "w") as file:
        for binary in binary_instructions:
            file.write(binary + "\n")

def main():
    if len(sys.argv) != 3:
        print("Usage: python assembler.py <input_file> <output_file>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    instructions = readIn(input_file)
    binary_instructions = LabelCall(instructions)
    Writefile(output_file, binary_instructions)
    
    print(f"Binary instructions written to {output_file}")

main()
