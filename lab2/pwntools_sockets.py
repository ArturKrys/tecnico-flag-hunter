from pwn import *

SERVER = "mustard.stt.rnl.tecnico.ulisboa.pt"
PORT = 25055

# Connect to server
s = remote(SERVER, PORT, timeout=9999)

current = 0
target = None

while True:
    line = s.recvline().decode()
    print(line, end="")

    # Detect the target once printed at start
    if "Ask for numbers until you get to" in line:
        target = int(line.strip().split()[-1].replace(".", ""))
        print(f"[+] Target detected: {target}")

    if line.startswith("CURRENT"):
        # Always request a new number until we hit target
        if current != target:
            s.sendline(b"MORE")
        else:
            s.sendline(b"FINISH")

    # Parse response line: "Here you have: X"
    if "Here you have:" in line:
        num = int(line.split(":")[1])
        current += num
        print(f"[+] New number: {num} | Current total = {current}")

    # If FLAG is printed, exit
    if "GREAT JOB" in line:
        print("[+] FLAG RECEIVED")
        s.close()
        break
