# Challenge `Simple Local Read` writeup

- Vulnerability: What type of vulnerability is being exploited
  - Format String Injection: Uncontrolled user input.

- Where: Where is the vulnerability present
  - In the `printf` function call inside `vuln()`, where the user input is passed directly as an argument.

- Impact: What results of exploiting this vulnerability
  - Allows reading arbitrary memory content (Information Leakage), writing to arbitrary memory addresses, and hijacking the execution control flow. In this exercise allows me to read `secret_value` that i shouldn't have access

- NOTE: Any other observation
  - The exploit relies on the stack layout being predictable; therefore, ASLR (Address Space Layout Randomization) must be disabled on the host system using `echo 0 | sudo tee /proc/sys/kernel/randomize_va_space`.


## Steps to reproduce

1. Stack Analysis
    We first try to understand the stack to have a better idea of the memory layout by sending a string of `%08x` prefixed with `AAAA`.

    **Payload:**

    ```text
    AAAA.%08x.%08x.%08x.%08x.%08x.%08x.%08x.%08x.%08x.%08x
    ```

    **Output:**

    ```text
    AAAA.0804c000.ffffc5c8.0804930a.0804c000.08049380.f7ffcb80.0804d1a0.00000000.0804c000.ffffc5d8
    ```

2. Identifying the Target
    We analyzed the leaked values to find a pointer to the `secret_value`.

    | Memory Region | 32-bit Address (This Lab) | What lives here? |
    | --- | --- | --- | --- |
    | **Program Code** | `08048...` | The executable instructions (Assembly). |
    | **Global Data** | `0804b...`, `0804c...`, `0804d...` | **Global variables and Strings** (like the Flag). |
    | **Heap** | `08xxxxxx` (varies) | Dynamic memory (malloc). |
    | **Libraries (libc)** | `f7...` | System functions like `printf` or `system`. |
    | **Stack** | `ff...` | Local variables and return addresses. |

    So the most likely candidates are first (0804c000), forth (0804c000) and seventh (0804d1a0)

    We used the **Direct Parameter Access** feature of `printf` to treat the argumentd on the stack as a string pointer (`%s`) rather than a value.

    **Final Payload:**

    ```text
    AAAA.%1$s.%4$s.%7$s
    ```

    **Output:**

    ```text
    AAAA.P:����� ���`�����.P:����� ���`�����.STT{The_correct_flag_is_on_the_server}
    ```

    Which means `secret_value` is being stored on the on the 7th argument on the stack.

3. Send to the server
    By identifying the offset of the `secret_value` pointer on the stack (offset 7), we just need to connect and send `%7$s` to the server and we successfully leaked the format.

[(POC)](simple_local_read.py)