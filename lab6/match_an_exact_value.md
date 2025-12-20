# Challenge `simple Overflow` writeup

- Vulnerability: What type of vulnerability is being exploited
  - Stack buffer overflow: unchecked input overwrites adjacent stack variables
- Where: Where is the vulnerability present
  - The input from `gets(buffer)` copies user data into a fixed-size buffer without bounds checking
    - The vulnerable buffer is located at address `0xffffc5cc`
    - Target variable `test` is at address `0xffffc58c`
- Impact: What results of exploiting this vulnerability
  - User can modify variables exactly the way he wants, that he shouldn't have access that could be really dangerous for integrety of the program

## Steps to reproduce

1. Calculate the offset between the varaibles `buffer` and `start`
  This is possible because we disaabled canaries, we added `-no-pie` and disabled ASLR which made the adresses being allocated in ordedr
  Using GDB with pwndbg we can:
  - `(gdb) break main`: set a breaking point
  - `(gdb) run`: run the prject
  - `(gdb) next` $\times$ 3: go to the line of code `gets(buffer);`
  - `(gdb) print &buffer`: prints the starting adress of buffer
  - `(gdb) print &test`: prints the adress of tets
  buffer starts at `0xffffc5cc` and the `test` variable is at `0xffffc58c`: 64 bytes
2. Craft a payload with 64 bytes of padding (to fill the buffer)
3. Append 4 bytes to overwrite `test`
   Our target variable is `0x61626364` but it is used little-endian which means the value is read from left to write
   So we overwrite test with `\x64\x63\x62\x61`
4. Send the payload to the server
4. The program detects `test == 0x61626364` and returns the flag

[POC](match_an_exact_value.py)