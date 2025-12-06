# Challenge `Just my boring cookies` writeup

- **Vulnerability:** What type of vulnerability is being exploited

This challenge exploits a reflected Cross-Site Scripting (XSS) by improper sanitization of input during Web page generation

- **Where:** Where is the vulnerability present

The vulnerability exists in the improper sanitization of the search bar

- **Impact:** What results of exploiting this vulnerability

- Allows execution of arbitrary JavaScript in victim's browser, therefore unauthorized actions
- Enables theft of session cookies

## Steps to reproduce

1. **Identify injection point**: Visit the blog application and observe any type of vulnerability on places where there is user input

2. **Verify XSS vulnerability**: Notice when you put a script like`"><script>alert(1)</script>` in search box, the value is not sanitized
   - The payload breaks out of the `value=""` attribute
   - The `<script>` tag is injected into the page
   - Browser executes the JavaScript, showing alert box

3. **Display cookies**: Use payload `"><script>alert(document.cookie)</script>`
   - Alert box displays cookies including the SSof flag
   - This could be much more dangerous if for example the atacker can inject any script and get more private information