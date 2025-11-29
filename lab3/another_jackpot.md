# Challenge `Another jackpot` writeup

- **Vulnerability:** What type of vulnerability is being exploited

   Time-of-check / time-of-use (TOCTOU) race condition (a **design vulnerability** where the atomicity of authentication is broken)

- **Where:** Where is the vulnerability present

   - `POST /login` updates the session in the database **before** validating the password
   
   - `/jackpot` reads a temporarily incorrect session state.

- **Impact:** What results of exploiting this vulnerability

  An attacker can momentarily become **admin** without knowing the password, allowing access to **/jackpot** and leaking the **flag**.

- **Note:** Any other observation

  The fact that the two operations (session update + password check) are separated, allows another request to access the intermediate inconsistent state.

---

## Steps to reproduce

1. Start a session to receive a session cookie

2. Send a `POST` of `/login` with username `admin` and **any** password

   * The server **immediately commits** `session.username = "admin"` *before checking password*

3. Quickly (in parallel) send `GET` of `/jackpot` **using the same session cookie**

   3.1. If the `GET` of `/jackpot` arrives **before** the login code removes the username, the server thinks the user is `admin`

5. The `/jackpot` endpoint returns the **flag** and we get access to the information in admin page

[(POC)](another_jackpot_poc.py)