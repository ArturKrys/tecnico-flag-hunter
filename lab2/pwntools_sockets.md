# Challenge `PwnTools Sockets` writeup

* **Vulnerability:** What type of vulnerability is being exploited

  - Design Vulnerability: Missing Authentication
  - Unrestricted Brute-Force

  The server exposes a socket-based game that gives the flag to *any* client who completes it.
  There is:

  * No authentication
  * No access control
  * No restriction on the number of `MORE` requests. Allowing full brute-force automation.

* **Where:** Where is the vulnerability present

  * The raw socket service at: `mustard.stt.rnl.tecnico.ulisboa.pt:25055`
  * The server accepts unauthenticated commands: `MORE` and `FINISH`
  * No limit on the number of commands  allowing brute-force

* **Impact:** What results of exploiting this vulnerability

  Anyone can connect, brute-force until the sum reaches the target, and receive the flag.
  This leaks sensitive data to unauthenticated users.

* **NOTE:**

  * This is the same logic as the previous challenges, but now fully exposed over a raw TCP socket.

---

## Steps to reproduce

1. Connect to the server using pwntools:

   ```python
   s = remote(SERVER, PORT)
   ```

2. Read the target from the intro line

3. Each time the server prints `CURRENT = X`, send:

   * `MORE` if `current != target`
   * `FINISH` when `current == target`

4. Parse numbers from:

   ```
   Here you have: <num>
   ```

   Add them to the sum.

5. Once the sum equals the target, send `FINISH` to get the flag.

6. **Now something bad happened:**
   A fully unauthenticated client can brute-force the game and obtain the flag.

[(POC)](pwntools_sockets.py)
