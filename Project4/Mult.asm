// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/4/Mult.asm

// Multiplies R0 and R1 and stores the result in R2.
// (R0, R1, R2 refer to RAM[0], RAM[1], and RAM[2], respectively.)
// The algorithm is based on repetitive addition.

//// Replace this comment with your code.

// Multiply R0 and R1, store result in R2
// Algorithm: R2 = R0 * R1 (add R0 to itself R1 times)

// Initialize result to 0
@R2
M=0

// Initialize counter i to 0
@i
M=0

// Check if R1 is 0 (edge case)
@R1
D=M
@END
D;JEQ

(LOOP)
    // Check if i == R1 (loop R1 times)
    @i
    D=M
    @R1
    D=M-D   // D = R1 - i
    // If D == 0, we've looped R1 times, so end
    @END
    D;JEQ

    // Add R0 to R2: R2 = R2 + R0
    @R0
    D=M
    @R2
    M=D+M

    // Increment counter: i = i + 1
    @i
    M=M+1

    // Jump back to loop
    @LOOP
    0;JMP

(END)
    // Infinite loop to end program
    @END
    0;JMP
