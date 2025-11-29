# Challenge `I challenge you for a race` writeup

- **Vulnerability:** What type of vulnerability is being exploited

Time-of-check / time-of-use (TOCTOU) race condition - symlink race (insecure handling of user-supplied filename; follows/switches symlinks between checks and open/use). This is a classic *race* vulnerability described in the course material. 

- **Where:** Where is the vulnerability present

In the non-atomic sequence between the `access()` check and the `fopen()` call.

The vulnerability occurs because:
1. The program first checks file permissions using `access(file_to_read, R_OK)`
2. Then later opens the file using `fopen(file_to_read, "r")`
3. Between these two operations, an attacker can replace the file with a symbolic link to a sensitive file

This creates a race condition where the checked file and the used file can be different objects.

- **Impact:** What results of exploiting this vulnerability

An unprivileged attacker can use the privileged program to open/read `/challenge/flag`, leaking the contents (the flag).

---

## Steps to reproduce

> before you need to log in into ssh in 2 different shells

1. Prepare a private working directory in `/tmp` (only you know the name):

```bash
mkdir -p /tmp/apple
```

2. Save this **repeatedly_replace.sh** script (it alternates a symlink between a normal writable file and the privileged flag path):

Make it executable:

```bash
chmod +x repeatedly_replace.sh
```

3. Save this **repeatedly_run.sh** script, it repeatedly launches the challenge program and feeds it the symlink path. When the program prints the flag (any output containing `SSof`), the loop stops and prints the captured output.

Make it executable:

```bash
chmod +x repeatedly_run.sh
```

4. Run both scripts (in two separate shells) — first start the symlink flipper, then the runner:

```bash
# shell 1
./repeatedly_replace.sh

# shell 2
./repeatedly_run.sh
```

6. Eventually between `access` and `open` functions we will have the luck that the link switched, and the flag will captured. `repeatedly_run.sh` will stop and the other one will be killed eventually.

---

## Proof-of-concept (POC)

Files:

* [(POC)](repeatedly_replace.sh)
* [(POC)](repeatedly_run.sh)
