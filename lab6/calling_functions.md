# Challenge `Calling Functions` writeup

- Vulnerability: What type of vulnerability is being exploited
  - Stack buffer overflow/function-pointer clobbering: unchecked input overwrites adjacent stack variables which made it possible to write the adress of a function
- Where: Where is the vulnerability present
  - The input from `gets(buffer)` copies user data into a fixed-size buffer without bounds checking
    - The vulnerable win function is located at address `0x80486f1`
- Impact: What results of exploiting this vulnerability
  - User can modify variables exactly the way he wants, that he shouldn't have access. This could be really dangerous for integrety of the program

## Steps to reproduce

1. run `gdb functions` and fnd the adress of the function win
  ```
  pwndbg> print win
  $4 = {void ()} 0x80486f1 <win>
  ```
2. Craft a payload with 32 bytes of padding (to fill the buffer)
3. Append win adress as a string in little-endianto the payload. We can use `p32(0x80486f1)`
4. Send the payload to the server
5. When the programs runs, in the if statement, it will run the win function 
6. Receive the flag

[POC](calling_functions.py)