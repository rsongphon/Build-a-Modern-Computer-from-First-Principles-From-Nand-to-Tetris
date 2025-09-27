import re
import sys



class Paser:
    """
    Parser: Encapsulates access to the input code. Reads an assembly language command, parses it, and provides convenient access to the command’s components
    (fields and symbols). In addition, removes all white space and comments.
    
    """
    
    def __init__(self, asmFile, encoding='utf-8', auto_load=True,skip_empty_lines=False):
        """
        Initialize the class instance.
        
        Args:
            asmFile (str): Assembly Language text file, Assume that no error.
        """
        self.asmFile = asmFile
        self.encoding = encoding
        self.skip_empty_lines = skip_empty_lines
        
        # Initialize data containers
        self.content = None
        self.lines = []
        self.current_line = -1  # Change from 0 to -1
        self.current_command = None
        self.current_command_type = None
        self.is_loaded = False
        self.file_info = {}
        self.terminate = False
        self.A_COMMAND_pattern = re.compile(r'^@([A-Za-z_.$:][A-Za-z0-9_.$:]*|\d+)$')
        self.C_COMMAND_pattern = re.compile(r'^(?:([AMD]+)=)?([^;]+)(?:;([A-Z]+))?$')
        self.L_COMMAND_pattern = re.compile(r'^\(([A-Za-z_.$:][A-Za-z0-9_.$:]*)\)$')
        
        self.destMnemonics = [
                                    "null",
                                    "M",
                                    "D", 
                                    "MD",
                                    "A",
                                    "AM",
                                    "AD",
                                    "AMD"
                            ]
        
        self.compMnemonics = [
                                    # When a=0
                                    "0",
                                    "1", 
                                    "-1",
                                    "D",
                                    "A",
                                    "!D",
                                    "!A",
                                    "-D",
                                    "-A",
                                    "D+1",
                                    "A+1",
                                    "D-1",
                                    "A-1",
                                    "D+A",
                                    "D-A",
                                    "A-D",
                                    "D&A",
                                    "D|A",
                                    # When a=1
                                    "M",
                                    "!M",
                                    "-M",
                                    "M+1",
                                    "M-1",
                                    "D+M",
                                    "D-M",
                                    "M-D",
                                    "D&M",
                                    "D|M"
                             ]  # Hack language
        self.jumpMnemonics = [
                                    "null",
                                    "JGT",
                                    "JEQ",
                                    "JGE",
                                    "JLT",
                                    "JNE",
                                    "JLE",
                                    "JMP"
                            ]
        
        # Auto-load if requested
        if auto_load:
            self.loadFile()
        
    def loadFile(self):
        """Load the file content into memory."""
        try:
            with open(self.asmFile, 'r', encoding=self.encoding) as file:
                self.content = file.read()
                
                # Split into lines
                all_lines = self.content.splitlines()
                
                if self.skip_empty_lines:
                    self.lines = [line.strip() for line in all_lines if line.strip()]
                else:
                    self.lines = [line.rstrip() for line in all_lines]
                
                
                # Some condition check
                if len(self.lines) == 0:
                    print("Error: Empty Program!")
                    sys.exit(1)  # Exit with error code 1 (non-zero indicates error)
                else:
                    self.is_loaded = True
                    print(f"Successfully loaded {len(self.lines)} lines from '{self.asmFile} and set currnet commant at line 0'")
                
        except UnicodeDecodeError as e:
            raise UnicodeDecodeError(
                f"Encoding error with '{self.encoding}'. "
                f"Try 'latin-1' or 'cp1252': {e}"
            )
        except Exception as e:
            raise Exception(f"Error loading file '{self.asmFile}': {e}")
        
        
    def getContent(self):
        """
        Show content of the assembly after extraction
        """
        
        print(self.current_command)
        print(self.current_command_type)
        
    def hasMoreCommands(self):
        """
        Check if there still more command in file    
        """
        if self.current_line + 1 < len(self.lines):
            self.terminate = False   
        else:
            self.terminate = True
            
    def cleanComment(self):
        # Only remove comments that start with //
        if '//' in self.current_command:
            cleaned_command = self.current_command[:self.current_command.find('//')].strip()
        else:
            cleaned_command = self.current_command.strip()
        return cleaned_command
    
    def advance(self):
        """
        Reads the next command from the input and makes it the current command. Should be called only if hasMoreCommands() is true.
        Initially there is no current command
        
        """
        self.current_line += 1
        if self.current_line >= len(self.lines):
            self.terminate = True
            return
            
        self.current_command = self.lines[self.current_line]
        self.current_command = self.cleanComment()
        
        # Skip empty lines and pure comment lines
        while self.current_command == "" or self.current_command.startswith('//'):
            self.current_line += 1
            if self.current_line >= len(self.lines):
                self.terminate = True
                return
            self.current_command = self.lines[self.current_line]
            self.current_command = self.cleanComment()

        
    def commandType(self):
        """
        Returns the type of the current command:
        - A_COMMAND for @Xxx where Xxx is either a symbol or a decimal number
        - C_COMMAND for dest=comp;jump
        - L_COMMAND (actually, pseudocommand) for (Xxx) where Xxxis a symbol.
        """

        if self.L_COMMAND_pattern.match(self.current_command):  # Check L_COMMAND FIRST
            self.current_command_type = "L_COMMAND"
            print('L_COMMAND')
        elif self.A_COMMAND_pattern.match(self.current_command):
            self.current_command_type = "A_COMMAND"
            print("A_COMMAND")
        elif self.C_COMMAND_pattern.match(self.current_command):
            self.current_command_type = "C_COMMAND"
            print('C_COMMAND')
        else:
            print("Error: Invalid Command Type")
            sys.exit(1)
            
    
    def dest(self):
        """
        Returns the dest mnemonic in the current C-command (8 possibilities). 
        Should be called only when commandType() is C_COMMAND.
        """
        match = self.C_COMMAND_pattern.match(self.current_command)
        
        # Check if regex matched at all
        if match is None:
            print(f"Error: Invalid syntax (dest) at line {self.current_line}")
            sys.exit(1)
        
        try:
            dest = match.group(1)  # Get the destination part
            
            # If no destination, that's valid - return "null"
            if dest is None:
                return 'null'
            
            # Validate that the destination is in the allowed list
            if dest not in self.destMnemonics:
                print(f"Error: Invalid destination '{dest}' at line {self.current_line}")
                print(f"Valid destinations are: {', '.join(self.destMnemonics)}")
                sys.exit(1)
            
            return dest
            
        except (AttributeError, IndexError):
            print(f"Error: Invalid syntax (dest) at line {self.current_line}")
            sys.exit(1)
    
    def comp(self):
        """
        Returns the comp mnemonic in the current C-command (28 possibilities). 
        Should be called only when commandType() is C_COMMAND.
        """
        match = self.C_COMMAND_pattern.match(self.current_command)
        
        # Check if regex matched at all
        if match is None:
            print(f"Error: Invalid syntax (comp) at line {self.current_line}")
            sys.exit(1)
        
        try:
            comp = match.group(2)  # Get the computation part
            
            # Check if comp is None (shouldn't happen with valid C-commands, but be safe)
            if comp is None:
                print(f"Error: Missing computation part at line {self.current_line}")
                sys.exit(1)
            
            # Validate that the computation is in the allowed list
            if comp not in self.compMnemonics:
                print(f"Error: Invalid computation '{comp}' at line {self.current_line}")
                print(f"Valid computations are: {', '.join(self.compMnemonics)}")
                sys.exit(1)
            
            return comp
            
        except (AttributeError, IndexError):
            print(f"Error: Invalid syntax (comp) at line {self.current_line}")
            sys.exit(1)
            
    def jump(self):
        """
        Returns the jump mnemonic in the current C-command (8 possibilities). 
        Should be called only when commandType() is C_COMMAND.
        """
        match = self.C_COMMAND_pattern.match(self.current_command)
        
        # If regex doesn't match at all, it's a malformed command
        if match is None:
            print(f"Error: Invalid syntax (jmp) at line {self.current_line}")
            sys.exit(1)
        
        try:
            jmp = match.group(3)  # Get the jump part
            
            # If there's no jump condition, that's valid - return "null"
            if jmp is None:
                return 'null'
            
            # If there is a jump condition, validate it's one of the 7 valid ones
            if jmp not in self.jumpMnemonics:
                print(f"Error: Invalid jump condition '{jmp}' at line {self.current_line}")
                print(f"Valid jump conditions are: {', '.join(self.jumpMnemonics)}")
                sys.exit(1)
            
            return jmp
            
        except (AttributeError, IndexError):
            print(f"Error: Invalid syntax (jmp) at line {self.current_line}")
            sys.exit(1)
            
    def symbol(self):
        """
        Returns the symbol or decimal Xxx of the current command @Xxx or (Xxx). Should be called only when commandType () is A_COMMAND or L_COMMAND.
        """
        """Debug version to see what's happening"""

        if self.current_command_type == 'A_COMMAND':
            return self.current_command[1:]  # Remove '@'
        elif self.current_command_type == 'L_COMMAND':
            return self.current_command[1:-1]  # Remove '(' and ')'
        else:
            print(f"Error: symbol() called on {self.current_command_type}")
            sys.exit(1)

class Comp():
    """
    Code: Translates Hack assembly language mnemonics into binary codes
    
    """
    def __init__(self, instruction, command_type):
        self.intruction = instruction # string for a case, array in c case
        self.command_type = command_type
        self.comp_to_binary_a0 = {
                                '0': '101010',
                                '1': '111111',
                                '-1': '111010',
                                'D': '001100',
                                'A': '110000',
                                '!D': '001101',
                                '!A': '110001',
                                '-D': '001111',
                                '-A': '110011',
                                'D+1': '011111',
                                'A+1': '110111',
                                'D-1': '001110',
                                'A-1': '110010',
                                'D+A': '000010',
                                'D-A': '010011',
                                'A-D': '000111',
                                'D&A': '000000',
                                'D|A': '010101',
                                }
        self.comp_to_binary_a1 = {
                                'M': '110000',      # when a=1
                                '!M': '110001',
                                '-M': '110011',
                                'M+1': '110111',
                                'M-1': '110010',
                                'D+M': '000010',
                                'D-M': '010011',
                                'M-D': '000111',
                                'D&M': '000000',
                                'D|M': '010101'
                            }
        
        self.dest_to_binary = {
                                'null': '000',
                                'M': '001',
                                'D': '010',
                                'MD': '011',
                                'A': '100',
                                'AM': '101',
                                'AD': '110',
                                'AMD': '111'
                            }
        
        self.jump_to_binary = {
                                'null': '000',
                                'JGT': '001',
                                'JEQ': '010',
                                'JGE': '011',
                                'JLT': '100',
                                'JNE': '101',
                                'JLE': '110',
                                'JMP': '111'
                            }
    
    # helper
    def decimal_to_15bit_binary(self,decimal_string):
        # Convert string to integer
        decimal_value = int(decimal_string)
        
        # Convert to binary (remove '0b' prefix) and pad to 15 bits
        binary = format(decimal_value, '015b')
        
        return binary
    
    def translate(self):
        if self.command_type == 'A_COMMAND':
            decimal_val =  self.intruction.split('@')
            binary = self.decimal_to_15bit_binary(decimal_val[1])
            
            return "0"+binary
        elif self.command_type == 'C_COMMAND':
            dest, comp, jmp = self.intruction[0], self.intruction[1], self.intruction[2]
            
            des_binary = self.dest_to_binary[dest]
            
            if comp in self.comp_to_binary_a0:
                comp_binary = self.comp_to_binary_a0[comp]
                a = '0'
            else:
                comp_binary = self.comp_to_binary_a1[comp]
                a = '1'
            
            jmp_binary = self.jump_to_binary[jmp]
            
            return '111'+ a + comp_binary + des_binary + jmp_binary
        
class SymboTable:
    
    """
    SymbolTable: Keeps a correspondence between symbolic labels and numeric addresses.
    
    """
    def __init__(self):
        self.symtable = {
                            "SP": 0,
                            "LCL": 1,
                            "ARG": 2,
                            "THIS": 3,
                            "THAT": 4,
                            "R0": 0,
                            "R1": 1,
                            "R2": 2,
                            "R3": 3,
                            "R4": 4,
                            "R5": 5,
                            "R6": 6,
                            "R7": 7,
                            "R8": 8,
                            "R9": 9,
                            "R10": 10,
                            "R11": 11,
                            "R12": 12,
                            "R13": 13,
                            "R14": 14,
                            "R15": 15,
                            "SCREEN": 16384,
                            "KBD": 24576
                        } # Predefine symbol
    
    
    def addEntry(self,symbol,address):
        """
        Adds the pair (symbol, address) to the table.
        """
        self.symtable[symbol] = address
        print(f'add {symbol} to address {address}')
        
    def contains(self,symbol):
        """
         Does the symbol table contain the given symbol?
        """
        
        if symbol in self.symtable:
            return True
        else:
            return False
        
    def GetAdress(self, symbol):
        
        """
        Returns the address associated with the symbol.
        """
        if self.contains(symbol):
            return self.symtable[symbol]
        else:
            print(f"No symbol {symbol} in database")
            sys.exit(1)

            
def main_debug():
    fileParser = Paser(r'C:\Users\rsong\OneDrive\Documents\NAND2TERTIS\Project6\Max.asm')
    
    # DEBUG: Show all loaded lines
    print("=== ALL LOADED LINES ===")
    for i, line in enumerate(fileParser.lines):
        print(f"{i:2d}: '{line}'")
        if '(' in line and ')' in line:
            print(f"    ^^ POTENTIAL LABEL!")
    
    symbolTable = SymboTable()
    
    print("\n=== PROCESSING COMMANDS ===")
    command_count = 0
    rom_address = 0
    
    while not fileParser.terminate:
        print(f"\n--- Command {command_count} ---")
        print(f"Before advance: current_line = {fileParser.current_line}")
        
        fileParser.advance()
        
        print(f"After advance: current_line = {fileParser.current_line}")
        print(f"Raw command: '{fileParser.current_command}'")
        
        if fileParser.terminate:
            print("Reached end of file")
            break
            
        fileParser.commandType()
        print(f"Command type: {fileParser.current_command_type}")
        
        if fileParser.current_command_type == "L_COMMAND":
            print("*** L_COMMAND FOUND ***")
            symbol = fileParser.symbol()
            print(f"Symbol: '{symbol}'")
            if not symbolTable.contains(symbol):
                symbolTable.addEntry(symbol, rom_address)
            
        elif fileParser.current_command_type == "A_COMMAND":
            rom_address += 1
            print(f"ROM address incremented to {rom_address}")
            
        elif fileParser.current_command_type == "C_COMMAND":
            rom_address += 1
            print(f"ROM address incremented to {rom_address}")

        fileParser.hasMoreCommands()
        command_count += 1
        
        if command_count > 25:  # Safety break
            print("Safety break - too many commands")
            break
    
    print(f"\nFinal symbol table: {symbolTable.symtable}")

# Quick test to verify the issue
def test_line_indexing():
    # Simulate your lines
    lines = ['// comment', '@R0', 'D=M', '@R1', 'D=D-M', '(LABEL)', '@END', '0;JMP']
    
    print("Testing current logic:")
    current_line = 0  # Your current initialization
    
    for step in range(8):
        print(f"\nStep {step}:")
        print(f"  current_line before increment: {current_line}")
        current_line += 1  # Your advance() logic
        print(f"  current_line after increment: {current_line}")
        
        if current_line >= len(lines):
            print("  Would terminate (out of bounds)")
            break
            
        print(f"  Processing: '{lines[current_line]}'")

print("=== TESTING LINE INDEXING ISSUE ===")
test_line_indexing()


        
        
def main():

    
    fileParser = Paser(r'C:\Users\rsong\OneDrive\Documents\NAND2TERTIS\Project6\Rect.asm')
    
    
    symbolTable =  SymboTable()
    
    
    # First Pass
    num_actual_current_command = 0
    current_symbol_address = 16 #symbol address start at 16
    
    while (not fileParser.terminate):
        fileParser.advance() # go to next command
        fileParser.commandType() # extract commad type
        if fileParser.current_command_type == "L_COMMAND":
            symbol = fileParser.symbol()
            if symbolTable.contains(symbol):
                continue
            else:
                symbolTable.addEntry(symbol, num_actual_current_command)
        elif fileParser.current_command_type == "A_COMMAND":
            num_actual_current_command += 1 
        elif fileParser.current_command_type == "C_COMMAND":
            #print(f'current {fileParser.current_command}')
            num_actual_current_command += 1 

        fileParser.hasMoreCommands() # for terminate program
        
    #print(symbolTable.symtable)
    
    fileParser = Paser(r'C:\Users\rsong\OneDrive\Documents\NAND2TERTIS\Project6\Rect.asm') # Reintialize Parser
    
    # Second Pass
    binary_code = []
    num_actual_current_command = 0
    
    while (not fileParser.terminate):
        fileParser.advance() # go to next command
        fileParser.commandType() # extract commad type
        #print(fileParser.current_command)
        if fileParser.current_command_type == "C_COMMAND":
            dest = fileParser.dest()
            comp = fileParser.comp()
            jmp = fileParser.jump()
            c_instruction = Comp([dest,comp,jmp],fileParser.current_command_type)
            c_instruction_binary = c_instruction.translate()
            binary_code.append(c_instruction_binary)
            num_actual_current_command += 1
        elif fileParser.current_command_type == "A_COMMAND":
            
            if fileParser.current_command[1:].isdigit(): # decimal
                a_instruction = Comp(fileParser.current_command,fileParser.current_command_type)
                a_instruction_binary = a_instruction.translate()
                binary_code.append(a_instruction_binary)
                num_actual_current_command += 1
            else:
                if symbolTable.contains(fileParser.current_command[1:]): # already assign
                    # Replace with numeric
                    a_instruction_numeric = '@' + str(symbolTable.GetAdress(fileParser.current_command[1:]))
                    a_instruction = Comp(a_instruction_numeric,fileParser.current_command_type)
                    a_instruction_binary = a_instruction.translate()
                    binary_code.append(a_instruction_binary)
                    num_actual_current_command += 1
                else: # new variable
                    # add a new pair add the pair (Xxx, n) to the symbol table, where n is the next available RAM address
                    # The allocated RAM addresses are consecutive numbers, starting at address 16 ( just after the addresses allocated to the predefined symbols).
                    symbolTable.addEntry(fileParser.current_command[1:], current_symbol_address)
                    
                    # and complete the command’s translation.
                    a_instruction_numeric = '@' + str(current_symbol_address)
                    a_instruction = Comp(a_instruction_numeric,fileParser.current_command_type)
                    a_instruction_binary = a_instruction.translate()
                    binary_code.append(a_instruction_binary)
                    num_actual_current_command += 1
                    current_symbol_address += 1
            
        fileParser.hasMoreCommands() # for terminate program
    
    print(binary_code)
    
    # Write to .hack file
    with open(r'C:\Users\rsong\OneDrive\Documents\NAND2TERTIS\Project6\Rect.hack', 'w') as file:
        for line in binary_code:
            file.write(line + '\n')
        
        
if __name__ == "__main__":
    main()
    #main_debug()
    #test_line_indexing()
    

