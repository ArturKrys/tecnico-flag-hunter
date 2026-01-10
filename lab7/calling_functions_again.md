# Challenge `Calling Functions Again` writeup

- **Vulnerability**: What type of vulnerability is being exploited
  - Format String Injection: Uncontrolled user input.

- **Where**: Where is the vulnerability present
  - The `vuln` function, specifically, the line: `printf(buffer);`

- **Impact**: What results of exploiting this vulnerability
  - Execution flow hijacking. It allows the attacker to redirect the program to execute the uncalled win function.

- **NOTE**: Any other observation
  - The binary is compiled with Partial RELRO, which leaves the Global Offset Table (GOT) writable, and No PIE, meaning addresses are static.

## Steps to reproduce

1. **Analyze Vulnerability**:
    The source code shows `printf(buffer)` is called on user input, immediately followed by `puts("Bye!\n")`. This allows for arbitrary memory writes using the `%n` format specifier.

2. **Idea**:
    Overwrite the **GOT entry** for `puts`. When the program attempts to execute `puts("Bye!\n")` after the `printf`, it will jump to our target address instead (`win` function).

3. **Gather Addresses**:
    Using the executable given
    ```python
    from pwn import *

    elf = ELF(PROG_NAME)
    win_address = elf.symbols['win']
    puts_address = elf.got['puts']
    ```
    * Target Function (`win`): `0x08049216` (Static address due to No PIE).
    * Target GOT Entry (`puts`): `0x804c018` (Writable due to Partial RELRO).

4. **Determine the Stack Offset**:
  To write to this address, we first need to know where our input buffer is located relative to the stack arguments of `printf`. We sent a probe string:
  ```text
  AAAA.%08x.%08x.%08x.%08x.%08x.%08x.%08x.%08x
  ```
  The output was:
  ```text
  AAAA.ff86433c.0000007f.08049343.00000000.f63d4e2e.f7facc28.41414141.3830252e
  ```
  The value `41414141` (hex for "AAAA") appeared as the **7th** output. This confirms our buffer starts at the 7th argument offset.

5. **Exploit**:
    Generate a payload using `fmtstr_payload(7, {puts_got: win_addr})`. This writes the address of `win` into the `puts` GOT entry.

6. **Execution**:
    Now we just need to connect to the server and send the payload, which hopefully instead of the stack redirecting to `put` it should redirect to `win`, allowing us to effectevely have total manipulation over that variable and the flow of the program.

[(POC)](calling_functions_again.py)