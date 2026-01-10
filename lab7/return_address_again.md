# Challenge `Return Address Again` writeup

- Vulnerability: What type of vulnerability is being exploited
  - Format String Injection: Uncontrolled user input.
- Where: Where is the vulnerability present
  - The `vuln` function, specifically, the line: `printf(buffer);`
- Impact: What results of exploiting this vulnerability
  - Allows arbitrary memory write, enabling the overwriting of the return address to hijack control flow and execute the `win` function.

## Steps to reproduce

1. **Analyze Binary:**
  Identified `printf(buffer)` as the vulnerability. The goal is to redirect execution to `win()`.
  Before we took advantage of the function `put`, this time we will take advantage of the `return` address

2. **Determine the Stack Offset**:
  To write to this address, we first need to know where our input buffer is located relative to the stack arguments of `printf`. We sent a probe string:
  ```text
  AAAA.%08x.%08x.%08x.%08x.%08x.%08x.%08x.%08x
  ```
  The output was:
  ```text
  AAAA.ff86433c.0000007f.08049343.00000000.f63d4e2e.f7facc28.41414141.3830252e
  ```
  The value `41414141` (hex for "AAAA") appeared as the **7th** output. This confirms our buffer starts at the 7th argument offset.

3. **Locate Target Address (Local):**
  We took advantage of the binary code provided and used GDB to find the address where the return pointer (EIP) is saved.
  We put a break on `vuln` (b vuln), then run, and when it stop we do `info frame`

  This is the output
  ```text
  Stack level 0, frame at 0xffffc5e0:
  eip = 0x8049250 in vuln (08_return.c:14); saved eip = 0x80492d3
  called by frame at 0xffffc5f0
  source language c.
  Arglist at 0xffffc5d8, args: 
  Locals at 0xffffc5d8, Previous frame's sp is 0xffffc5e0
  Saved registers:
  ebx at 0xffffc5d0, ebp at 0xffffc5d8, edi at 0xffffc5d4, eip at 0xffffc5dc 
  ```
  
  * Found local return address at `0xffffc5dc`.

4. **Calculate Remote Offset:**
  * The remote stack differs from the local stack.
  * Leaked a stack address locally (`0xffffc54c`) and on the remote server (`0xffffdc6c`). To leak the remote server you just need to input `%x`. 
  * Calculated the constant distance: `0x90` bytes.
  * Calculated the real remote target address: `0xffffdc6c + 0x90 = 0xffffdcfc`.

5. **Construct Payload:**
  Created a format string payload using `pwntools` to overwrite the calculated return address (`0xffffdcfc`) with the address of `win` (`0x80491f6`).

6. **Exploit:**
  Send the payload to the server, overwriting the return address. When `vuln` returned, it should jump to `win`, printing the flag.

[(POC)](`return_address_again.py`)
