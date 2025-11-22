# Challenge `Secure by Design` writeup

* **Vulnerability:** What type of vulnerability is being exploited

  Design Vulnerability - Security decision based solely on client-side cookies.
  The server uses a cookie named `user` to determine whether the visitor is an administrator.
  This cookie is **not protected, not validated, and not bound to the server’s own logic**, allowing attackers to modify it freely.
  This results in **cookie manipulation** leading to **privilege escalation**.

* **Where: Where is the vulnerability present**

  * In the cookie:

    ```
    user=<base64-encoded-username>
    ```
  * And in the server logic that implicitly trusts this value to determine if the user is "admin".

* **Impact:** What results of exploiting this vulnerability

  An attacker can manually encode `"admin"` using Base64 and directly place that value in the `user` cookie.
  By doing this, the attacker impersonates an administrator and gains access to a page that should not be accessible.

* **NOTE:**

  * The server does **not** verify the authenticity or integrity of the cookie.
  * Relying on Base64 as a security measure is not secure — Base64 is an *encoding*, not encryption.
  * This is a **Design Vulnerability**, because the security decision (who is admin) is made entirely on client-controlled data.

---

## Steps to reproduce

1. **Access the challenge’s main page.**
   You see a simple form asking for a nickname:

   ```html
   <form method="POST">
       <input type="text" id="nameBox" name="username">
       <input type="submit" value="Go!">
   </form>
   ```

2. **Submit a username (e.g., `admin`).**
   The page updates your displayed nickname.
   When inspecting cookies (for example using `labs/code/requests_template.py`), you find something like:

   ```
   user: ZmFrZS1hZG1pbg==
   ```

   When decoded, this corresponds to:

   ```
   fake-admin
   ```

   → The server is **encoding your name in Base64 and trusting it as identity**.

3. **Decode the cookie to confirm the pattern.**
   Any Base64 input becomes the user’s identity on the server.
   The only exception is "admin" which is changed to "fake-admin" but the rest it encodes exactly the user input.

4. **Modify the cookie locally.**
   Replace the `user` cookie with a Base64-encoded of "admin":

   ```python
   session.cookies.set("user", "YWRtaW4=") # "admin"
   ```

5. **Try multiple admin-like usernames.**
   The challenge is solved when the page **no longer shows** the message:

   ```
   under construction
   ```

   and instead reveals the admin page with the flag.

6. **Now something bad happened:**
   The attacker becomes "admin" simply by overwriting a cookie value.
   The system failed to authenticate and validate privileges properly.

[(POC)](secure_by_design.py)
