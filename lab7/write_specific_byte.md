# Challenge `Write specific Byte` writeup

- **Vulnerability**: What type of vulnerability is being exploited
  - Format String Injection: Uncontrolled user input.

- **Where**: Where is the vulnerability present
  - The `vuln` function, *Specifically, the line: `printf(buffer);*`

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

      if (((target >> 24) & 0xff) == 2) {
          // Win condition
      }
  }

  ```
  The C code uses `target >> 24`. This takes the bits from the top (24 to 31) and shifts them down to check them. This refers to the **Most Significant Byte**.
  The goal is to change the most significant byte of `target` (initially 0) to 2.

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
  4.1 Look for the right memory address
    We need to modify the most significant byte (msb) of `target` variable to be equal to 2. 
  
    Here is how that number is mapped to physical memory addresses when`target` starts at `0x0804c044`:

    | logical Part | Byte Value | Memory Offset | Actual Address |
    | --- | --- | --- | --- |
    | **Least Significant** | `00` | `+0` | `0x0804c044` |
    | Middle-Low | `00` | `+1` | `0x0804c045` |
    | Middle-High | `00` | `+2` | `0x0804c046` |
    | **Most Significant** | **`02`** | **`+3`** | **`0x0804c047`** |

    Because of Little Endian, that "top" byte is physically located at the **last** memory address belonging to that integer.

    So, if `target` lives at `...44`, the specific byte that controls the "top" of the number lives at `...44 + 3 = ...47`.

    * Address `+0` controls the number's value in the 1s place (0-255).
    * Address `+3` controls the number's value in the millions place (which is what the `>> 24` check is looking at).

    Final address: `0x0804c047`

  4.2 Write the right value
    We no longer can use `%n` (writes the number of characters printed so far) because we already wrote 4 (size of the address) and we need the value 2
    We will use a trick where we write only one byte `%hhn` (0-255) and we will overflow to make it look like it's a 2
    Like before we will use `%7$` to say we want to write on the 7th argument of the stack which is where the target address is located.
    So to say we want to write one byte of the value on the 7th argument of the stack we write: `%7$hhn`.

    255 in binary is `1111 1111`
    We want to overflow it and make it seem like a 2 `10`
    So our objective is `1 0000 0010` (add 3 to 255)

    We already wrote 4 bytes so our padding needs to be (255 + 3) - 4 = 254

    So our padding needs to be `b"%254x"`

  4.3 Final payload
    `\x44\xc0\x04\x08` + `%254x` + `%7$n`

5. **Attack**:
  Now we just need to connect to the server and send the payload, which hopefully it should rewrite the the most significant byte of `target` to 2, allowing us to effectevely have total manipulation over that variable and have access to the flag.

[(POC)](write_specific_byte.py)






