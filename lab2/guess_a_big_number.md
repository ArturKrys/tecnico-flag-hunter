# Challenge `Guess a BIG Number` writeup

* **Vulnerability:** What type of vulnerability is being exploited

  The endpoint is vulnerable to **brute-force enumeration** (specifically, a <ins>binary-search optimized</ins> brute force).
  The system offers predictable feedback (“Higher”, “Lower”, “SSof”) that leaks information to the user, enabling efficient guessing of the secret number.

* **Where:** Where is the vulnerability present

  On the HTTP endpoint:
  `/number/<guess>`

* **Impact:** What results of exploiting this vulnerability

  An attacker can *determine the secret number* chosen by the server in $\log_2(100000) \approx 17 \text{ requests}$, instead of testing all values from 0–100000.
  This means the “secret” (the flag) is not actually secret... it can be retrieved by anyone without authorization.

* **NOTE:**

  * The vulnerability arises from improper design: information disclosure via deterministic responses.
  * This is a logical vulnerability: the server provides too much feedback (“Higher/Lower”).

---

## Steps to reproduce

1. Navigate to the [site of the challenge server root](http://mustard.stt.rnl.tecnico.ulisboa.pt:25052) is given how the challange is going to work

2. If we start guessing numbers, by adding an endpoint with `/number/<guess>`, it gives us clues

3. Observe server responses:

   * If it replies **“Higher”**, increase your guess range.
   * If it replies **“Lower”**, decrease your guess range.
   * If the page contains **“SSof”**, you found the secret.

4. we can automate the process using Python script. instead of brute forcing every number between 0 and 100000 O(n), we can take advantage of the algorithm binary search O($\log_2(n)$).

5. Within ~17 requests, the script returns the correct number and exposes the hidden flag or page.

6. **Now something bad happened:**
   The attacker retrieves the secret flag, meaning the protection is bypassed.

[(POC)](guess_a_big_number.py)