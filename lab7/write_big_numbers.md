# Challenge `Write Big Numbers` writeup

- **Vulnerability**: What type of vulnerability is being exploited
  - Format String Injection: Uncontrolled user input.

- **Where**: Where is the vulnerability present
  - The `vuln` function, specifically, the line: `printf(buffer);`

- **Impact**: What results of exploiting this vulnerability
  - Arbitrary Memory Write (and Read). Allows an attacker to overwrite global variables (like `target`) to modify program flow and retrieve the flag.

- **NOTE**: Any other observation
  - This is only possible because the binary was compiled with ASLR disabled (`echo 0 | sudo tee /proc/sys/kernel/randomize_va_space`), but the binary itself is not PIE (Position Independent Executable), meaning global variable addresses are static.

## Steps to reproduce

1. **Analyze the Source Code**:
  The source code provided in `03_write.c` shows a clear format string vulnerability:

  ```c
  void vuln() {
      char buffer[BUFFER_LEN] = {0};
      read(0, buffer, BUFFER_LEN-1);
      printf(buffer); // VULNERABILITY: User input passed directly to printf

      if (((target == 0xdeadbeef) & 0xff) == 2) {
          // Win condition
      }
  }

  ```
  We need to change target to be exactly `0xdeadbeef`.

2. **Locate the Target Address**:
  Since the binary is not PIE and ASLR is disabled for the system, we can find the static address of the `target` variable using `gdb`.
  Running `gdb ./05_write_specific_byte` and executing `p &target` revealed the address: `0x804c040`.

3. **Determine the Stack Offset**:
  To write to this address, we first need to know where our input buffer is located relative to the stack arguments of `printf`. We sent a probe string:
  ```text
  AAAA.%08x.%08x.%08x.%08x.%08x.%08x.%08x.%08x
  ```
  The output was:
  ```text
  AAAA.ff86433c.0000007f.08049343.00000000.f63d4e2e.f7facc28.41414141.3830252e
  ```
  The value `41414141` (hex for "AAAA") appeared as the **7th** output. This confirms our buffer starts at the 7th argument offset.
  
4. **Construct the Exploit Payload**:

  - **4.1 The Strategy: Divide and Conquer**
    The goal is to write `0xdeadbeef` (3,735,928,559 in decimal) into the `target` variable.
    Attempting to print ~3.7 billion characters using a single `%n` would be impossible because of BUFFER_LEN. Instead, we use the `hhn` modifier to write the integer one byte at a time.
    
    We split the 4-byte integer `0xdeadbeef` into four separate 1-byte writes. Since the system is Little Endian, the bytes are stored in reverse order in memory:
    
    | Byte Index | Hex Value | Decimal Value | Target Address |
    | --- | --- | --- | --- |
    | **Byte 0 (LSB)** | `0xef` | 239 | `target + 0` |
    | **Byte 1** | `0xbe` | 190 | `target + 1` |
    | **Byte 2** | `0xad` | 173 | `target + 2` |
    | **Byte 3 (MSB)** | `0xde` | 222 | `target + 3` |
    
  - **4.2 Payload Structure**
    To perform these 4 writes in a single payload, we structure the format string as follows:
    
    1. **Inject Addresses:** We place all four target addresses (`target`, `target+1`, `target+2`, `target+3`) at the beginning of the payload. This ensures they are available on the stack (starting at offset 7, 8, 9, and 10).
    2. **Sequential Writing:** We use padding (`%Nx`) to increment the character counter to the specific decimal value required for each byte, then trigger a write (`%hhn`).
    

  - **4.4 Final Payload Generation**
    The counter of `%hhn`is cumulative. This means we would need to calculate the padding needed to "wrap around" (overflow) to the next target value.
    Calculating these cumulative offsets manually is error-prone, we utilize `pwntools` to automate the construction. The function `fmtstr_payload` handles the address placement and the padding math.
    
    ```python
    target_addr = 0x804c040
    writes = {target_addr: 0xdeadbeef}
    payload = fmtstr_payload(offset=7, writes=writes, write_size='byte')
    
    ```
    
    This generates a payload that looks like:
    `[Addr + 0][Addr + 1][Addr + 2][Addr + 3][padding1]%7$hhn[padding2]%8$hhn...`

5. **Attack**:
  Now we just need to connect to the server and send the payload, which hopefully it should rewrite the the most significant byte of `target` to 2, allowing us to effectevely have total manipulation over that variable and have access to the flag.

[(POC)](write_big_numbers.py)




