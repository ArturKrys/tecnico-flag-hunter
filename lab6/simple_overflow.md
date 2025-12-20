# Challenge `Simple Overflow` writeup

- Vulnerability: What type of vulnerability is being exploited
  - Stack buffer overflow: unchecked input overwrites adjacent stack variables
- Where: Where is the vulnerability present
  - The input from `gets(buffer)` copies user data into a fixed-size buffer without bounds checking
    - The vulnerable buffer is located at address `0xffffc58c`
    - Target variable `test` is at address `0xffffc60c`
- Impact: What results of exploiting this vulnerability
  - User can modify variables that he shouldn't have access that could be really dangerous for integrety of the program

## Steps to reproduce

1. Calculate the offset between the varaibles `buffer` and `start`
  This is possible because we disaabled canaries, we added `-no-pie` and disabled ASLR which made the adresses being allocated in ordedr
  Using GDB with pwndbg we can:
  - `(gdb) break main`: set a breaking point
  - `(gdb) run`: run the prject
  - `(gdb) next` $\times$ 3: go to the line of code `gets(buffer);`
  - `(gdb) print &buffer`: prints the starting adress of buffer
  - `(gdb) print &test`: prints the adress of tets
  buffer starts at `0xffffc58c` and the `test` variable is at `0xffffc60c`: 128 bytes
2. Craft a payload with 128 bytes of padding (to fill the buffer) followed by 4 bytes to overwrite `test`
3. Send the payload to the server
4. The program detects `test != 0` and returns the flag

[POC](simple_overflow.py)