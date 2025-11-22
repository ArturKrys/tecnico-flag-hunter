# Challenge `Python requests Again` writeup

* **Vulnerability:** What type of vulnerability is being exploited

  Design Vulnerability — Security policy enforced on the client side in conjuction with Unrestricted Endpoint Brute-Force.
  The server stores the number of allowed attempts (remaining_tries) in a client-modifiable cookie, and therefore trusts the client with enforcing the rate limit.
  This makes the system vulnerable to cookie manipulation and Brute-force abuse of the /more endpoint.

* **Where:** Where is the vulnerability present

  - The vulnerability is present in the cookie:

    ```
    remaining_tries=<number>
    ```

  - Just like the last exercise also on the HTTP endpoints:

    * `/more`
    * `/finish`

    where we can brute force once again

* **Impact:** What results of exploiting this vulnerability

  An attacker can arbitrarily increase the number of remaining attempts by **directly editing the cookie**, removing the intended difficulty constraint.
  This allows infinite brute-force calls to `/more` until the target value is reached, which leads to obtaining the flag.

* **NOTE:**

  * The server does **not** cryptographically sign or validate the cookie.
  * Therefore, the rate-limiting mechanism provides no actual protection.

---

## Steps to reproduce

1. **Access the challenge’s root URL.**
   This sets two pieces of information:

   * the **target** number
   * the **current** accumulated value
     And it also sets a cookie containing:

   ```
   remaining_tries=1
   ```

   which is supposed to limit how often you may call `/more`.

2. **Observe the cookie value.**
  By printing the session cookies, you can see how many attempts the server "allows".

  2.1 **Multiple sessions (NOT CORRECT)** 
    At first i thought i could brute force again but just creating a new cookie everytime

    ```python
    import requests

    def extract_text_between(text, start, end):
        return text.split(start)[1].split(end)[0]

    SERVER = "http://mustard.stt.rnl.tecnico.ulisboa.pt"
    PORT = 25054

    root_link = f"{SERVER}:{PORT}"
    more_link = f"{root_link}/more"
    finish_link = f"{root_link}/finish"

    current = 0  # different from target
    target = 1   # different from current

    while (current != target):
        s = requests.Session()
        response = s.get(root_link)

        text = response.text

        target = int(extract_text_between(text, "target ", "."))
        current = int(extract_text_between(text, "current value is: ", "<"))

        print("Target =", target, "\nCurrent =", current)

        if current != target:
            response = s.get(more_link)
            text = response.text
            current = int(extract_text_between(text, "current value is: ", "<"))
            print("Current =", current)

    response = s.get(finish_link)
    print("FLAG:")
    print(response.text)
    ```

  After running this for several minutes, it became clear that **random chance alone is extremely unlikely** to reach the target quickly.

  The correct approach was instead to reuse the solution from the previous challenge, but **modify the cookie** to increase the number of allowed tries.
      

  2.2. **Modify the cookie locally.**
    Using Python’s `requests.Session()`, you can overwrite the cookie:

    ```python
    s.cookies.set("remaining_tries", "1000", ...)
    ```

    No server validation occurs — the server blindly trusts this value.

4. **Automate repeated calls to `/more`.**
   With the artificially increased number of attempts, brute-force becomes trivial.
   Continue making requests until the current value equals the target just like it was done last exercise.

5. **Access `/finish` with the same modified cookie.**
   Once the current sum matches the target, the server returns the flag.

6. **Now something bad happened:**
   The server’s intended limitation (number of tries) is bypassed.
   Since the rate limit was enforced only by a **client-side cookie**, the attacker can trivially escalate it and retrieve the flag.


**[(POC)](python_requests_again.py)**
