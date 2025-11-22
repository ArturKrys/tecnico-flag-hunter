# Challenge `Python Requests` writeup

* **Vulnerability:** What type of vulnerability is being exploited

  Unrestricted Endpoint Brute-Force
  The server exposes unrestricted endpoints (/more, /finish) that can be programmatically abused to complete the game and retrieve the flag.

* **Where:** Where is the vulnerability present

  On the HTTP endpoints:

  * `/hello` — initializes the game and sets the cookie
  * `/more` — returns random increments
  * `/finish` — rewards you with the flag *only if the sum reached the target*

  So we can brute force and always increment until we reach the target

* **Impact:** What results of exploiting this vulnerability

  If you automate the requests correctly (maintaining cookies), you can accumulate values until reaching the target, and then claim the flag.
  If cookies were not preserved, the server would reset your game and redirect to `/hello`.

---

## Steps to reproduce

1. Access the challenge’s root URL.
   This automatically redirects you to `/hello`, where the server tells:

   * a **target number**
   * the **current value**

2. Maintain the same session when making requests.
  Using requests.Session() ensures that the cookie set at /hello is automatically sent with every subsequent request.
  If you don’t send the cookie, the server resets you back to /hello.

3. Request /more repeatedly.
  Each call to /more returns a random number (positive or negative) and updates the current sum stored server-side under your session cookie.

4. Loop until the current sum equals the target.
  Because there is no rate limiting or request restrictions, you can brute-force this by repeatedly calling /more until randomness lines up with the target.

5. Access /finish using the same session.
Once the current sum matches the target, the server validates the session state and reveals the flag.

6. **Now something bad happened:**
  The challenge’s intended "protection" is bypassed because the endpoint /more can be brute-forced with unlimited automated requests, allowing the flag to be obtained programmatically.

[(POC)](python_requests.py)
