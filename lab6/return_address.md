# Challenge `Return Address` writeup

- **Vulnerability:** What type of vulnerability is being exploited
  - Stack Smashing: Stack-based buffer overflow allowing return address overwrite
- **Where:** Where is the vulnerability present
  - The `gets()` function in `challenge()` function copies user data into a fixed-size buffer without bounds checking
- **Impact:** What results of exploiting this vulnerability
  - Allows user to have control over other variables. In this case we overwrite the saved return address on the stack, redirecting program flow to the `win()` function without it being explicitly called, acessing a function that wasn't meant to be acessed by us and in other programs it could lead to privacy and integrety problems
- **NOTE:** Any other observation
  - Tthis is only possible beacuse the binary was compiled with `-fno-stack-protector` (no canaries), `-no-pie` (no position independence) and with ASLR (Address Space Layout Randomisation) disabled.

## Steps to reproduce

1. This time `gets(buffer)` (once again reads input without checking the buffer size, allowing us to write beyond the allocated 10 bytes) is inside `challange()`, so let's try to understand it better:
  pwndbg> disassemble challenge

  ```asm
   0x08048733 <+0>:     push   ebp
   0x08048734 <+1>:     mov    ebp,esp
   0x08048736 <+3>:     push   ebx
   0x08048737 <+4>:     sub    esp,0x14
   0x0804873a <+7>:     call   0x8048550 <__x86.get_pc_thunk.bx>
   0x0804873f <+12>:    add    ebx,0x18c1
   0x08048745 <+18>:    sub    esp,0xc
   0x08048748 <+21>:    lea    eax,[ebx-0x174c]
   0x0804874e <+27>:    push   eax
   0x0804874f <+28>:    call   0x8048480 <puts@plt>
   0x08048754 <+33>:    add    esp,0x10
   0x08048757 <+36>:    sub    esp,0xc
   0x0804875a <+39>:    lea    eax,[ebp-0x12]
   0x0804875d <+42>:    push   eax
   0x0804875e <+43>:    call   0x8048460 <gets@plt>
   0x08048763 <+48>:    add    esp,0x10
   0x08048766 <+51>:    nop
   0x08048767 <+52>:    mov    ebx,DWORD PTR [ebp-0x4]
   0x0804876a <+55>:    leave
   0x0804876b <+56>:    ret
  ```

  - Stack Frame Structure
    - `push   ebp` + `mov    ebp,esp` this means we are putting the resturn adress on top of the stack
    - `lea    eax,[ebp-0x12]` this gives exactly where buffer starts relative to EBP (0x12 = 18 in decimal)

    ```
    High Memory
    +----------------------+
    | Return Address       |
    +----------------------+ <- EBP + 4
    | Saved EBP            |
    +----------------------+ <- EBP
    | EBX and other things |
    | buffer[9]            | 
    | ...                  |
    | buffer[0]            |
    +----------------------+ <- EBP - 18
    Low Memory
    ```
    So to overwrite the return adress we need 18 + 4 = 22 bytes of padding and then add the adress of win function which will be inside of return adress

2. Craft a payload with 22 bytes of padding (to fill the buffer)
3. Append win adress as a string in little-endian to the payload. We can use `p32(0x80486f1)`. this will overwrite the returning adress
4. Send the payload to the server
5. When the programs runs, instead of returning back to the main it will be redirect4ed to the address we put (win function)
6. Receive the flag

[(POC)](return_address.py)