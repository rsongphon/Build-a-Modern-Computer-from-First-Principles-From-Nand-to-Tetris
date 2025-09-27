// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/4/Fill.asm

// Runs an infinite loop that listens to the keyboard input. 
// When a key is pressed (any key), the program blackens the screen,
// i.e. writes "black" in every pixel. When no key is pressed, 
// the screen should be cleared.

//// Replace this comment with your code.


(LOOP)

    // Get key board value
    @KBD
    D=M

    @WHITE
    D;JEQ // if KBD == 0 (no key is pressed) write screen white
    @BLACK
    D;JGT // if KBD != 0 (key is presseed) write screen black

    (WHITE)
    // if KBD == 0 (no key press) write screen white
    // set all display memory map to 0

    //Start writing 0 from base adress = KBD = 16384
    //
        // Initialize counter i to 0
        @i
        M=0
        
        (LOOPWHITE)
            // Check if i == 8192 (entire screen)
            @i
            D=M
            @8192
            D=D-A   // D = D - 8192
            // If D == 0, we've looped 8192 times, so end -> get back to listen keyboard
            @LOOP
            D;JEQ

            // If not, Write white at SCREEN+i position
            @i
            D=M    // Pointer increment
            M=M+1 // increment by 1
            @SCREEN
            A=D+A   //Increment Current pixel location
            M=0    //At desire location -> turn all 16 pixel to zero

            @LOOPWHITE
            0;JMP   // Jump back coninue write white pixel

    (BLACK)
        // Initialize counter i to 0
        @i
        M=0
        
        (LOOPBLACK)
            // Check if i == 8192 (entire screen)
            @i
            D=M
            @8192
            D=D-A   // D = D - 8192
            // If D == 0, we've looped 8192 times, so end -> get back to listen keyboard
            @LOOP
            D;JEQ

            // If not, Write Black at SCREEN+i position
            @i
            D=M    // Pointer increment
            M=M+1 // increment by 1
            @SCREEN
            A=D+A   //Increment Current pixel location
            M=-1    //At desire location -> turn all 16 pixel to black

            @LOOPBLACK
            0;JMP   // Jump back coninue write black pixel




    0;JMP   