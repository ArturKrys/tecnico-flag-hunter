import requests

SERVER = "http://mustard.stt.rnl.tecnico.ulisboa.pt"
PORT = 25052

link = f"{SERVER}:{PORT}"

# Create a session to persist cookies
s = requests.Session()

# Access initial page to set cookie
s.get(link)

low = 0
high = 100_000

while low <= high:
    mid = (low + high) // 2
    response = s.get(f"{link}/number/{mid}")
    text = response.text

    if "SSof" in text:
        print("Found:", text)
        print(f"website: {link}/number/{mid}")
        break

    elif "Higher" in text:
        low = mid + 1

    elif "Lower" in text:
        high = mid - 1

    else:
        print("Unexpected response:", text)
        break
